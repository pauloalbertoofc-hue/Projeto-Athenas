import copy
from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import unittest

from athenas_zero import Event, EventAlias, SemanticLabel, State, TemporalContract, temporal_agreement

ROOT=Path(__file__).resolve().parents[1]


class TemporalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj=json.loads((ROOT/"examples/temporal/contract.json").read_text())
        cls.c=TemporalContract.from_object(cls.obj)

    def result(self,text,arity=2,initial=None):
        return self.c.interpret(text,arity,initial)

    def test_contract_roundtrip(self):
        self.assertEqual(TemporalContract.from_object(self.c.to_object()),self.c)

    def test_contract_schema_strict(self):
        for change in ({"schema":True},{"schema":2},{"kind":"other"},{"extra":1},{"labels":[]},{"aliases":[]},{"aliases":{}}):
            with self.subTest(change=change),self.assertRaises(ValueError):TemporalContract.from_object({**self.obj,**change})

    def test_alias_shape_validation(self):
        for phrase in ("","antes de","liberou depois","não liberou","a b c d e f g h i"):
            with self.subTest(phrase=phrase),self.assertRaises(ValueError):
                TemporalContract.from_object({**self.obj,"aliases":[{**self.obj["aliases"][0],"phrase":phrase}]})

    def test_ambiguous_normalized_alias_rejected(self):
        duplicate={**self.obj["aliases"][0],"phrase":"  LIBEROU O ACESSO  ","effect":"inactive"}
        with self.assertRaises(ValueError):TemporalContract.from_object({**self.obj,"aliases":[*self.obj["aliases"],duplicate]})

    def test_wrong_arity_contract(self):
        obj=copy.deepcopy(self.obj);obj["aliases"][0]["arity"]=1
        with self.assertRaises(ValueError):TemporalContract.from_object(obj)

    def test_duplicate_labels_rejected(self):
        with self.assertRaises(ValueError):TemporalContract.from_object({**self.obj,"labels":[*self.obj["labels"],self.obj["labels"][0]]})

    def test_invalid_effect_rejected(self):
        obj=copy.deepcopy(self.obj);obj["aliases"][0]["effect"]="invented"
        with self.assertRaises(ValueError):TemporalContract.from_object(obj)

    def test_all_labels_require_alias(self):
        obj={**self.obj,"aliases":[a for a in self.obj["aliases"] if a["predicate"]!="access"]}
        with self.assertRaises(ValueError):TemporalContract.from_object(obj)

    def test_event_alias_validates_type(self):
        for args in (("a",True,("abre",),State.ACTIVE),("a",2,["abre"],State.ACTIVE),("a",2,("ABRE",),State.ACTIVE),("a",2,("abre",),"active")):
            with self.subTest(args=args),self.assertRaises(ValueError):EventAlias(*args)

    def test_event_validates_index(self):
        a=self.c.aliases[0]
        for i in (-1,12,True):
            with self.assertRaises(ValueError):Event(a,False,i)

    def test_event_validates_negation(self):
        with self.assertRaises(ValueError):Event(self.c.aliases[0],1,0)

    def test_initial_default(self):
        self.assertEqual(self.c.initial_state(2),{"access":State.UNKNOWN,"reserve":State.UNKNOWN})

    def test_bad_initial(self):
        for initial in ({"ready":"active"},{"access":"maybe"},{"access":True},[],{"access":None}):
            with self.subTest(initial=initial),self.assertRaises(ValueError):self.result("liberou o acesso",initial=initial)

    def test_arity_bool_rejected(self):
        with self.assertRaises(ValueError):self.result("ficou pronta",True)

    def test_state_set_and_preserved_other(self):
        a=self.result("liberou o acesso",initial={"reserve":"inactive"})
        self.assertEqual(a["terminal"],{"access":"active","reserve":"inactive"})
        self.assertEqual(a["active_predicates"],["access"])
        self.assertEqual(a["trace"][0]["before"],"unknown")
        self.assertEqual(a["trace"][0]["after"],"active")

    def test_initial_not_mutated(self):
        initial={"access":"active"}
        self.result("bloqueou o acesso",initial=initial)
        self.assertEqual(initial,{"access":"active"})

    def test_chronological_reversal(self):
        for con in (" depois "," e depois "," em seguida "," então "," e então "):
            with self.subTest(con=con):
                a=self.result("liberou o acesso"+con+"bloqueou o acesso")
                b=self.result("bloqueou o acesso"+con+"liberou o acesso")
                self.assertEqual(a["terminal"]["access"],"inactive")
                self.assertEqual(b["terminal"]["access"],"active")
                self.assertEqual([e["surface_index"] for e in a["trace"]],[0,1])

    def test_after_before_order(self):
        before=self.result("liberou o acesso antes de bloquear o acesso")
        after=self.result("liberou o acesso depois de bloquear o acesso")
        self.assertEqual(before["terminal"]["access"],"inactive")
        self.assertEqual(after["terminal"]["access"],"active")
        self.assertEqual([s["surface_index"] for s in after["trace"]],[1,0])
        self.assertEqual([s["chronological_index"] for s in after["trace"]],[0,1])

    def test_last_effect_not_last_token(self):
        a=self.result("bloqueou o acesso depois de liberar o acesso")
        self.assertEqual(a["terminal"]["access"],"inactive")
        self.assertEqual(a["trace"][1]["event"],"bloqueou o acesso")

    def test_multistate_commutation(self):
        a=self.result("confirmou a reserva depois liberou o acesso")
        b=self.result("liberou o acesso depois confirmou a reserva")
        self.assertEqual(a["terminal"],b["terminal"])
        self.assertEqual(a["active_predicates"],["access","reserve"])

    def test_three_event_trace(self):
        a=self.result("liberou o acesso depois bloqueou o acesso depois restabeleceu o acesso")
        self.assertEqual([s["after"] for s in a["trace"]],["active","inactive","active"])

    def test_unknown_not_inactive(self):
        a=self.result("liberou o acesso depois perdeu a informação de acesso")
        self.assertEqual(a["terminal"]["access"],"unknown")
        self.assertEqual(a["trace"][-1]["declared_effect"],"unknown")
        self.assertEqual(a["active_predicates"],[])

    def test_negation_is_identity(self):
        for state in ("active","inactive","unknown"):
            with self.subTest(state=state):
                a=self.result("não bloqueou o acesso",initial={"access":state})
                self.assertEqual(a["terminal"]["access"],state)
                self.assertTrue(a["trace"][0]["negated_event"])
                self.assertEqual(a["trace"][0]["declared_effect"],"inactive")

    def test_negation_not_inverse(self):
        a=self.result("não liberou o acesso")
        self.assertEqual(a["terminal"]["access"],"unknown")
        self.assertEqual(a["status"],"interpreted")

    def test_negated_unknown_preserves_state(self):
        a=self.result("não perdeu a informação de acesso",initial={"access":"active"})
        self.assertEqual(a["terminal"]["access"],"active")

    def test_negated_retro_event(self):
        a=self.result("não bloqueou o acesso depois de liberar o acesso")
        self.assertEqual(a["terminal"]["access"],"active")
        self.assertEqual([s["negated_event"] for s in a["trace"]],[False,True])

    def test_normalization(self):
        a=self.result("  LIBEROU  O ACESSO   EM SEGUIDA  BLOQUEOU O ACESSO ")
        self.assertEqual(a,self.result("liberou o acesso em seguida bloqueou o acesso"))

    def test_arity_separation(self):
        self.assertEqual(self.result("concluiu o preparo",1)["active_predicates"],["ready"])
        self.assertEqual(self.result("concluiu o preparo",2)["status"],"abstained")

    def test_abstention_atomic(self):
        for text in ("liberou o acesso depois talvez bloqueou o acesso","liberou o acesso depois",
                     "depois liberou o acesso","liberou o acesso depois de bloquear o acesso depois restabeleceu o acesso",
                     "liberou o acesso e bloqueou o acesso","liberou o acesso, depois bloqueou o acesso",
                     "não não liberou o acesso","se liberou o acesso","liberou o acesso?"):
            with self.subTest(text=text):
                a=self.result(text)
                self.assertEqual(a["status"],"abstained")
                self.assertIsNone(a["terminal"])
                self.assertEqual(a["trace"],[])
                self.assertEqual(a["active_predicates"],[])

    def test_explicit_reasons(self):
        self.assertEqual(self.result("liberou o acesso depois")["reason"],"empty_event")
        self.assertEqual(self.result("liberou o acesso antes de bloquear o acesso então liberou o acesso")["reason"],"mixed_or_nested_temporal_scope")
        self.assertEqual(self.result("liberou o acesso,")["reason"],"unsupported_syntax")

    def test_event_limit(self):
        # single-token aliases ensure event bound can be hit below word bound.
        c=TemporalContract((SemanticLabel("x",1),),(EventAlias("x",1,("abriu",),State.ACTIVE),))
        self.assertEqual(len(c.interpret(" depois ".join(["abriu"]*12),1)["trace"]),12)
        self.assertEqual(c.interpret(" depois ".join(["abriu"]*13),1)["reason"],"event_limit")

    def test_word_limit(self):
        self.assertEqual(self.result("x "*65)["reason"],"word_limit")

    def test_text_bound(self):
        for text in ("", "x"*513, None):
            with self.subTest(text=text),self.assertRaises(ValueError):self.result(text)

    def test_no_executable_envelope(self):
        a=self.result("liberou o acesso")
        self.assertEqual(a["scope"],"hypothetical_temporal_description_only")
        self.assertFalse({"candidates","confirmation","execution","selected_id"} & set(a))

    def test_agreement_only(self):
        a=self.result("liberou o acesso")
        self.assertEqual(temporal_agreement(("access",),a),(frozenset({"access"}),None))
        self.assertEqual(temporal_agreement((),a),(frozenset(),"proposer_abstained"))
        self.assertEqual(temporal_agreement(("reserve",),a)[1],"temporal_state_unknown")

    def test_temporal_inactive_vs_unknown(self):
        self.assertEqual(temporal_agreement(("access",),self.result("bloqueou o acesso"))[1],"temporal_state_inactive")
        self.assertEqual(temporal_agreement(("access",),self.result("não bloqueou o acesso"))[1],"temporal_state_unknown")

    def test_no_partial_or_extra_agreement(self):
        a=self.result("liberou o acesso depois confirmou a reserva")
        self.assertEqual(temporal_agreement(("access",),a),(frozenset(),"temporal_set_disagreement"))
        self.assertEqual(temporal_agreement(("access","ready"),a)[1],"temporal_label_contract_mismatch")

    def test_gate_refuses_abstention(self):
        self.assertEqual(temporal_agreement(("access",),self.result("talvez libere o acesso")),(frozenset(),"temporal_abstention"))

    def test_gate_malformed_results(self):
        a=self.result("liberou o acesso")
        for bad in ({**a,"scope":"other"},{**a,"status":"other"},{**a,"active_predicates":[]},{**a,"terminal":{"access":"maybe"}}):
            with self.subTest(bad=bad),self.assertRaises(ValueError):temporal_agreement(("access",),bad)
        with self.assertRaises(ValueError):temporal_agreement("access",a)


class TemporalExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("experiment_016",ROOT/"experiments/evaluate_temporal.py")
        cls.e=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.e)
        e=cls.e
        from athenas_zero import SelectiveSemanticModel, SemanticReview
        cls.contract=TemporalContract.from_object(e.load(e.CONTRACT))
        cls.proposer=SelectiveSemanticModel.from_object(e.load(e.PROPOSER))
        cls.critic=SemanticReview.from_object(e.load(e.CRITIC))
        cls.report=e.load(e.REPORT)
        cls.rows=e.load_rows(cls.contract)

    def test_artifact_hashes(self):
        for path,expected in self.report["artifact_sha256"].items():
            self.assertEqual(self.e.sha(ROOT/path),expected)

    def test_splits_frozen(self):
        self.assertEqual({k:len(v) for k,v in self.rows.items()},{"development":64,"test":136})
        groups={k:{r["group"] for r in v} for k,v in self.rows.items()}
        self.assertFalse(groups["development"]&groups["test"])

    def test_test_metrics_reproduce(self):
        t=self.e.evaluate(self.rows["test"],self.contract,self.proposer,self.critic)
        self.assertEqual(t,self.report["splits"]["test"])
        self.assertEqual(t["state"]["valid_terminal_exact"],88)
        self.assertEqual(t["semantic"]["symbolic"]["supported_exact"],48)
        self.assertEqual(t["families"]["lexical_gap"]["supported_exact"],0)
        self.assertEqual(t["semantic"]["symbolic"]["accepted_wrong"],0)
        self.assertEqual(t["semantic"]["v2_temporal_gate"]["supported_exact"],13)

    def test_legacy_subset_and_no_new_labels(self):
        t=self.report["splits"]["test"]
        self.assertEqual(t["legacy_compatible"],107)
        for r in t["rows"]:
            self.assertLessEqual(set(r["v2_temporal_gate"]),set(r["v2"]))
            if r["legacy_incompatible"] is not None:self.assertEqual(r["v2"],[])

    def test_real_cli(self):
        self.assertEqual(self.e.cli_checks(),self.report["cli_cases"])
        self.assertTrue(all(x["passed"] for x in self.report["cli_cases"]))


if __name__=="__main__":unittest.main()
