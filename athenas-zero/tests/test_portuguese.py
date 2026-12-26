import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unicodedata
import unittest

from athenas_zero import (ControlledPortuguese, Entity, Fact, InterpretationReason,
    InterpretationStatus, KnowledgeBase, Literal, PortugueseLexicon, Relation)
from athenas_zero.portuguese import interpretation_to_object

ROOT=Path(__file__).resolve().parents[1]


class InterpretationTests(unittest.TestCase):
    def setUp(self):
        self.lex=PortugueseLexicon(
            (Entity("ana",("person",),("Ana Lúcia","pessoa","central")),
             Entity("bia",("person",),("Bia","pessoa")),
             Entity("room",("room",),("sala azul","central")),
             Entity("room2",("room",),("sala verde","sala azul"))),
            (Relation("ready",1,("está pronta","está regular"),"person"),
             Relation("trained",1,("está treinada","está regular"),"person"),
             Relation("access",2,("tem acesso a",),"person","room")))
        self.parser=ControlledPortuguese(self.lex)

    def parse(self,text):
        return self.parser.interpret(text)

    def literals(self,text):
        return {c.literal for c in self.parse(text).candidates}

    def reject(self,text,reason):
        result=self.parse(text)
        self.assertEqual((result.status,result.reason,result.candidates),
                         (InterpretationStatus.UNSUPPORTED,reason,()))

    def test_unary(self):
        self.assertEqual(self.literals("Ana Lúcia está pronta?"),{Literal("ready",("ana",))})

    def test_negation(self):
        self.assertEqual(self.literals("Ana Lúcia não está pronta?"),{Literal("ready",("ana",),True)})

    def test_binary(self):
        self.assertEqual(self.literals("Ana Lúcia tem acesso a sala verde?"),{Literal("access",("ana","room2"))})

    def test_binary_negative_ambiguity(self):
        self.assertEqual(self.literals("Ana Lúcia não tem acesso a sala azul?"),
                         {Literal("access",("ana",r),True) for r in ("room","room2")})

    def test_typed_homonym(self):
        self.assertEqual(self.literals("central tem acesso a central?"),{Literal("access",("ana","room"))})

    def test_ambiguous_subject_relation(self):
        result=self.parse("pessoa está regular?")
        self.assertIs(result.status,InterpretationStatus.AMBIGUOUS)
        self.assertEqual(self.literals("pessoa está regular?"),
                         {Literal(p,(s,)) for p in ("ready","trained") for s in ("ana","bia")})

    def test_segmentation_ambiguity(self):
        lex=PortugueseLexicon((Entity("a",("t",),("a","a b")),Entity("d",("t",),("d",))),
                            (Relation("p",2,("b c",)),Relation("q",2,("c",))))
        parsed=ControlledPortuguese(lex).interpret("a b c d?")
        self.assertEqual({c.literal for c in parsed.candidates},{Literal("p",("a","d")),Literal("q",("a","d"))})

    def test_semantic_dedup(self):
        lex=PortugueseLexicon((Entity("a",("t",),("a","a b")),Entity("d",("t",),("d",))),
                            (Relation("p",2,("b c","c")),))
        result=ControlledPortuguese(lex).interpret("a b c d?")
        self.assertIs(result.status,InterpretationStatus.UNIQUE)
        self.assertEqual(len(result.candidates),1)

    def test_prefixes(self):
        for q in ("É verdade que Ana Lúcia está pronta?","Verifique se Ana Lúcia está pronta.",
                  "Confirme se Ana Lúcia está pronta?"):
            with self.subTest(q=q):self.assertEqual(self.literals(q),{Literal("ready",("ana",))})

    def test_nfc_case_whitespace_stable_id(self):
        a=self.parse("Ana Lúcia está pronta?")
        b=self.parse(unicodedata.normalize("NFD","  ANA LÚCIA    ESTÁ PRONTA ? "))
        self.assertEqual(a,b)

    def test_canonical_lexicon_fingerprint(self):
        obj=self.lex.to_object();obj["entities"].reverse();obj["relations"].reverse()
        for item in obj["entities"]:item["aliases"].reverse();item["types"].reverse()
        x=PortugueseLexicon.from_object(obj)
        self.assertEqual(x.fingerprint,self.lex.fingerprint)
        self.assertEqual(ControlledPortuguese(x).interpret("pessoa está regular?"),self.parse("pessoa está regular?"))

    def test_confirmation_exact_candidate(self):
        result=self.parse("pessoa está regular?")
        for c in result.candidates:
            self.assertEqual(result.confirm(c.id).queries,(c.literal,))

    def test_confirmation_wrong_text(self):
        old=self.parse("Ana Lúcia está pronta?").candidates[0].id
        for text in ("Ana Lúcia não está pronta?","É verdade que Ana Lúcia está pronta?"):
            with self.subTest(text=text),self.assertRaises(ValueError):self.parse(text).confirm(old)

    def test_confirmation_changed_lexicon(self):
        obj=self.lex.to_object();obj["entities"][0]["aliases"].append("outra pessoa")
        another=ControlledPortuguese(PortugueseLexicon.from_object(obj))
        old=self.parse("Ana Lúcia está pronta?").candidates[0].id
        with self.assertRaises(ValueError):another.interpret("Ana Lúcia está pronta?").confirm(old)

    def test_confirmation_invalid_ids(self):
        r=self.parse("Ana Lúcia está pronta?")
        for bad in ("","0"*64,r.candidates[0].id[:8]):
            with self.subTest(bad=bad),self.assertRaises(ValueError):r.confirm(bad)
        with self.assertRaises(TypeError):r.confirm(1)

    def test_confirmation_unsupported(self):
        with self.assertRaises(ValueError):self.parse("Quem?").confirm("0"*64)

    def test_unknown_entity(self):
        self.reject("Desconhecida está pronta?",InterpretationReason.NO_MATCH)

    def test_unknown_relation(self):
        self.reject("Ana Lúcia caminha?",InterpretationReason.NO_MATCH)

    def test_type_mismatch(self):
        self.reject("sala verde está pronta?",InterpretationReason.NO_MATCH)
        self.reject("Ana Lúcia tem acesso a Bia?",InterpretationReason.NO_MATCH)

    def test_wrong_arity(self):
        self.reject("Ana Lúcia tem acesso a?",InterpretationReason.NO_MATCH)
        self.reject("Ana Lúcia está pronta sala verde?",InterpretationReason.NO_MATCH)

    def test_reject_unsupported_syntax(self):
        for q in ("","Ana Lúcia está pronta","Ana Lúcia está pronta.","É verdade que Ana Lúcia está pronta.",
                  "Ana Lúcia, está pronta?","Ana Lúcia está pronta??","Ana Lúcia está pronta? Bia está pronta?"):
            with self.subTest(q=q):self.reject(q,InterpretationReason.SYNTAX)

    def test_reject_nonmatching_grammar(self):
        for q in ("Ana Lúcia nao está pronta?","Ana Lucia está pronta?","Ana Lúcia não não está pronta?",
                  "Ana Lúcia está não pronta?","Quem está pronta?","Ana Lúcia está pronta e Bia está pronta?"):
            with self.subTest(q=q):self.reject(q,InterpretationReason.NO_MATCH)

    def test_length_limit(self):
        self.reject("a"*513+"?",InterpretationReason.LIMIT)

    def test_token_limit(self):
        self.reject(" ".join(["a"]*33)+"?",InterpretationReason.LIMIT)

    def test_candidate_limit_not_truncated(self):
        lex=PortugueseLexicon(tuple(Entity(str(i),("t",),("a",)) for i in range(17)),(Relation("p",1,("p",)),))
        result=ControlledPortuguese(lex).interpret("a p?")
        self.assertEqual((result.reason,result.candidates),(InterpretationReason.LIMIT,()))

    def test_exact_candidate_limit(self):
        lex=PortugueseLexicon(tuple(Entity(str(i),("t",),("a",)) for i in range(16)),(Relation("p",1,("p",)),))
        r=ControlledPortuguese(lex).interpret("a p?")
        self.assertIs(r.status,InterpretationStatus.AMBIGUOUS);self.assertEqual(len(r.candidates),16)

    def test_combination_limit_even_when_typed_out(self):
        lex=PortugueseLexicon(tuple(Entity(str(i),("t",),("a",)) for i in range(100))+
                             (Entity("other",("u",),("other",)),),(Relation("p",2,("p",),"u","t"),))
        r=ControlledPortuguese(lex).interpret("a p a?")
        self.assertEqual((r.reason,r.candidates),(InterpretationReason.LIMIT,()))

    def test_json_candidate_signed(self):
        r=interpretation_to_object(self.parse("Ana Lúcia não está pronta?"))
        self.assertEqual(r["candidates"][0]["query"],{"predicate":"ready","terms":["ana"],"negative":True})

    def test_arity_validation_known(self):
        kb=KnowledgeBase((Fact(Literal("access",("ana",)),"fixture"),))
        with self.assertRaises(ValueError):self.lex.validate_against(kb)

    def test_absent_predicates_allowed(self):
        self.lex.validate_against(KnowledgeBase((Fact(Literal("other",("ana",)),"fixture"),)))

    def test_lexicon_invalid_entity(self):
        for args in (("",("t",),("a",)),("a",(),("a",)),("a",("t","t"),("a",)),
                     ("a",("t",),("a","A")),("a",("t",),("não",)),("a",("t",),("a?",)),
                     ("a",("t",),("1 2 3 4 5 6 7",))):
            with self.subTest(args=args),self.assertRaises(ValueError):Entity(*args)

    def test_lexicon_invalid_relation(self):
        for args in (("p",True,("p",)),("p",3,("p",)),("p",1,("p",),None,"t"),
                     ("not valid",1,("p",)),("p",1,()),("p",2,("p",),"not type")):
            with self.subTest(args=args),self.assertRaises(ValueError):Relation(*args)

    def test_lexicon_duplicate_declarations(self):
        for e,r in ((self.lex.entities*2,self.lex.relations),(self.lex.entities,self.lex.relations*2)):
            with self.assertRaises(ValueError):PortugueseLexicon(e,r)

    def test_lexicon_undeclared_type(self):
        with self.assertRaises(ValueError):PortugueseLexicon(self.lex.entities,(Relation("p",1,("p",),"alien"),))

    def test_schema_strict(self):
        for key,val in (("schema",True),("schema",2),("entities",{}),("unknown",1)):
            obj=copy.deepcopy(self.lex.to_object());obj[key]=val
            with self.subTest(key=key,val=val),self.assertRaises(ValueError):PortugueseLexicon.from_object(obj)
        obj=self.lex.to_object();obj["relations"][0]["extra"]=1
        with self.assertRaises(ValueError):PortugueseLexicon.from_object(obj)


class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("evaluate_portuguese",ROOT/"experiments"/"evaluate_portuguese.py")
        cls.suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.suite)
        cls.results=cls.suite.evaluate()
        cls.report=json.loads(cls.suite.OUT.read_text(encoding="utf-8"))

    def test_exact_labels_and_grounding(self):
        c=self.results["counts"]
        self.assertEqual((c["cases"],c["status_correct"],c["exact_candidate_sets"]),(108,108,108))
        self.assertEqual((c["unique_correct"],c["ambiguous_detected"],c["unsupported_rejected"]),(39,21,48))
        self.assertEqual((c["confirmed_grounded_correct"],c["confirmed_candidates"],c["unsafe_unique_on_nonunique"]),(111,111,0))

    def test_report_reproducible(self):
        for field in ("counts","domains","cases"):
            self.assertEqual(self.report[field],self.results[field])
        self.assertEqual(self.report["example_lexicon_sha256"],
                         hashlib.sha256((ROOT/"examples"/"diamond"/"lexicon.json").read_bytes()).hexdigest())

    def test_real_cli(self):
        cases=self.suite.cli_acceptance()
        self.assertEqual(len(cases),15)
        self.assertTrue(all(x["passed"] for x in cases),cases)
        self.assertEqual(cases,self.report["cli_cases"])


if __name__=="__main__":unittest.main()
