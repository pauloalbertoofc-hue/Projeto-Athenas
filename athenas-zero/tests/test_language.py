import hashlib
import json
import math
from pathlib import Path
import tempfile
import unittest
from dataclasses import FrozenInstanceError

from athenas_zero import BOS, EOS, Corpus, Document, NGramModel, Tokenizer, load_corpus


class TokenizerTests(unittest.TestCase):
    def test_byte_ids_and_special_tokens(self):
        tokenizer = Tokenizer()
        self.assertEqual(tokenizer.vocab_size, 258)
        self.assertEqual(tokenizer.encode("ABC"), (65,66,67))
        self.assertEqual(tokenizer.encode("ABC", boundaries=True), (BOS,65,66,67,EOS))

    def test_unicode_roundtrip(self):
        for t in ("Olá, ação!", "e\u0301", "é", "🙂中文", "", "\n\r\t\x00", "a\u2028b"):
            for tok in (Tokenizer(), Tokenizer.fit_bpe(["Olá, Olá!", "ação. ação."],max_merges=8)):
                self.assertEqual(tok.decode(tok.encode(t)),t)
                self.assertEqual(tok.decode(tok.encode(t,boundaries=True),boundaries=True),t)

    def test_preserves_normalization_distinction(self):
        tok = Tokenizer()
        self.assertNotEqual(tok.encode("e\u0301"),tok.encode("é"))

    def test_bpe_deterministic_tie(self):
        a = Tokenizer.fit_bpe(["ab","cd"],max_merges=1,min_frequency=1)
        b = Tokenizer.fit_bpe(["cd","ab"],max_merges=1,min_frequency=1)
        self.assertEqual(a.merges,((97,98),))
        self.assertEqual(a,b)

    def test_bpe_nonoverlapping(self):
        tok = Tokenizer.fit_bpe(["aaaaa"],max_merges=1)
        self.assertEqual(tok.encode("aaaaa"),(258,258,97))
        self.assertEqual(tok.decode((258,258,97)),"aaaaa")

    def test_bpe_nested(self):
        tok = Tokenizer.fit_bpe(["ababab"],max_merges=2)
        self.assertEqual(tok.merges,((97,98),(258,258)))
        self.assertEqual(tok.token_bytes(259),b"abab")
        self.assertEqual(tok.decode(tok.encode("ababab")),"ababab")

    def test_no_document_boundary_merges(self):
        tok = Tokenizer.fit_bpe(["a","a"],max_merges=10,min_frequency=1)
        self.assertEqual(tok.merges,())

    def test_fit_only_passed_documents(self):
        tok = Tokenizer.fit_bpe(["aaaa"],max_merges=1)
        self.assertEqual(tok.merges,((97,97),))
        self.assertEqual(tok.encode("zzzz"),(122,)*4)

    def test_min_frequency_and_merge_budget(self):
        self.assertEqual(Tokenizer.fit_bpe(["ab"],max_merges=2,min_frequency=2).merges,())
        self.assertEqual(Tokenizer.fit_bpe(["aaaa"],max_merges=0).merges,())

    def test_invalid_fit_inputs(self):
        for args in ({"max_merges":-1},{"max_merges":True},{"max_merges":1025},{"min_frequency":0}):
            with self.assertRaises(ValueError):
                Tokenizer.fit_bpe(["a"],**args)
        with self.assertRaises(ValueError):
            Tokenizer.fit_bpe([])
        with self.assertRaises(TypeError):
            Tokenizer.fit_bpe("abc")

    def test_invalid_merge_table(self):
        for merges in (((256,1),),((257,1),),((258,2),),((True,2),),
                       ((1,2),(1,2)),((1,),)):
            with self.subTest(merges=merges), self.assertRaises(ValueError):
                Tokenizer(merges)

    def test_expansion_limit(self):
        merges=[(97,97)]
        for k in range(12):
            merges.append((258+k,258+k))
        with self.assertRaises(ValueError):
            Tokenizer(tuple(merges))

    def test_invalid_tokens_boundaries(self):
        tok=Tokenizer()
        for ids in ([BOS], [EOS], [999], [True], [-1], [65,BOS,66]):
            with self.assertRaises(ValueError):
                tok.decode(ids)
        with self.assertRaises(ValueError):
            tok.decode([65],boundaries=True)
        with self.assertRaises(ValueError):
            tok.decode([BOS,EOS,EOS],boundaries=True)

    def test_invalid_unicode(self):
        with self.assertRaises(UnicodeDecodeError):
            Tokenizer().decode([255])
        with self.assertRaises(UnicodeEncodeError):
            Tokenizer().encode("\ud800")

    def test_tokenizer_persistence_and_immutability(self):
        tok=Tokenizer.fit_bpe(["café café"],max_merges=4)
        self.assertEqual(Tokenizer.from_json(tok.to_json()),tok)
        self.assertEqual(Tokenizer.from_json(tok.to_json()).encode("café"),tok.encode("café"))
        with self.assertRaises(FrozenInstanceError):
            tok.merges=()

    def test_invalid_tokenizer_schema(self):
        for text in ('{"schema":2,"kind":"utf8_byte_bpe","merges":[]}',
                     '{"schema":true,"kind":"utf8_byte_bpe","merges":[]}',
                     '{"schema":1,"schema":1,"kind":"utf8_byte_bpe","merges":[]}',
                     '{"schema":1,"kind":"utf8_byte_bpe","merges":[[256,1]]}'):
            with self.assertRaises(ValueError):
                Tokenizer.from_json(text)


class CorpusTests(unittest.TestCase):
    def test_document_validity(self):
        for args in (("", "a"), ("id",""), ("id", 2)):
            with self.assertRaises(ValueError):
                Document(*args)

    def test_duplicate_ids_or_normalized_text(self):
        for duplicate in (Document("a","different"),Document("b"," E\u0301 ")):
            with self.assertRaises(ValueError):
                Corpus((Document("a","é"),),(duplicate,),(Document("c","test"),))

    def test_empty_split(self):
        with self.assertRaises(ValueError):
            Corpus((),(Document("b","validation"),),(Document("c","test"),))

    def test_exact_manifest_integrity(self):
        root=Path(__file__).resolve().parents[1]/"data"/"synthetic_pt_v1"
        corpus=load_corpus(root)
        self.assertEqual((len(corpus.train),len(corpus.validation),len(corpus.test)),(200,60,60))

    def _write_corpus(self, directory, *, duplicate=False, bad_count=False, bad_path=False):
        splits={}
        for k,name in enumerate(("train","validation","test")):
            text="same" if duplicate else f"document {k}\u2028line"
            payload=(json.dumps({"id":name,"text":text},ensure_ascii=False)+"\n").encode()
            (directory/(name+".jsonl")).write_bytes(payload)
            splits[name]={"file":name+".jsonl","documents":1,"sha256":hashlib.sha256(payload).hexdigest()}
        if bad_count:
            splits["train"]["documents"]=2
        if bad_path:
            splits["train"]["file"]="../elsewhere"
        (directory/"manifest.json").write_text(json.dumps({"schema":1,"splits":splits}))

    def test_manifest_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self._write_corpus(root)
            self.assertIn("\u2028",load_corpus(root).train[0].text)
            (root/"train.jsonl").write_text("other")
            with self.assertRaises(ValueError):
                load_corpus(root)

    def test_hash_valid_but_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self._write_corpus(root,duplicate=True)
            with self.assertRaises(ValueError):
                load_corpus(root)

    def test_manifest_count_and_path(self):
        for args in ({"bad_count":True},{"bad_path":True}):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                self._write_corpus(root,**args)
                with self.assertRaises(ValueError):
                    load_corpus(root)


class NGramTests(unittest.TestCase):
    def setUp(self):
        self.tok=Tokenizer()
        self.unigram=NGramModel.fit(self.tok,["ab","ac"],order=1,alpha=1)
        self.bigram=NGramModel.fit(self.tok,["ab","ac"],order=2,alpha=1)

    def test_unigram_probability_hand_calculated(self):
        self.assertTrue(math.isclose(self.unigram.probability(97),3/263,rel_tol=1e-14))
        self.assertEqual(self.unigram.totals[None],6)

    def test_bigram_probability_hand_calculated(self):
        self.assertTrue(math.isclose(self.bigram.probability(98,97),2/259,rel_tol=1e-14))

    def test_unseen_context_uniform(self):
        self.assertTrue(math.isclose(self.bigram.probability(97,255),1/257,rel_tol=1e-14))

    def test_probabilities_normalized(self):
        for model in (self.unigram,self.bigram):
            for prev in (BOS,97,255):
                total=math.fsum(model.probability(t,prev) for t in range(258) if t!=BOS)
                self.assertTrue(math.isclose(total,1,rel_tol=1e-12))

    def test_no_cross_document_context(self):
        self.assertNotIn(EOS,self.bigram.counts)
        self.assertNotIn(BOS,self.unigram.counts[None])
        self.assertEqual(self.bigram.counts[BOS][97],2)

    def test_invalid_prediction(self):
        for t in (BOS,999,-1,True):
            with self.assertRaises(ValueError):
                self.bigram.probability(t,97)
        with self.assertRaises(ValueError):
            self.bigram.probability(97,EOS)

    def test_invalid_fit(self):
        for order,alpha in ((0,1),(3,1),(True,1),(1,0),(1,-1),(1,math.nan)):
            with self.assertRaises(ValueError):
                NGramModel.fit(self.tok,["a"],order=order,alpha=alpha)
        with self.assertRaises(ValueError):
            NGramModel.fit(self.tok,[],order=1)
        with self.assertRaises(TypeError):
            NGramModel.fit(self.tok,"abc",order=1)

    def test_evaluate_metrics(self):
        m=self.bigram.evaluate(["ab"])
        expected=-sum(self.bigram.log_probability(t,p) for p,t in zip((BOS,97,98),(97,98,EOS)))
        self.assertEqual(m.documents,1)
        self.assertEqual(m.predicted_tokens,3)
        self.assertEqual(m.utf8_bytes,2)
        self.assertTrue(math.isclose(m.cross_entropy_nats,expected/3))
        self.assertTrue(math.isclose(m.perplexity,math.exp(expected/3)))
        self.assertTrue(math.isclose(m.bits_per_byte,expected/(math.log(2)*2)))

    def test_unicode_byte_denominator(self):
        m=self.unigram.evaluate(["é"])
        self.assertEqual(m.utf8_bytes,2)
        self.assertEqual(m.predicted_tokens,3)

    def test_empty_document_predicts_eos(self):
        m=self.bigram.evaluate([""])
        self.assertEqual(m.predicted_tokens,1)
        self.assertIsNone(m.bits_per_byte)
        with self.assertRaises(ValueError):
            self.bigram.evaluate([])

    def test_evaluation_does_not_change_counts(self):
        before=dict(self.bigram.totals)
        self.bigram.evaluate(["unseen text"])
        self.assertEqual(dict(self.bigram.totals),before)
        with self.assertRaises(TypeError):
            self.bigram.counts[BOS][97]=100

    def test_bpe_model_uses_own_tokenizer(self):
        tok=Tokenizer.fit_bpe(["ababab"],max_merges=2)
        model=NGramModel.fit(tok,["ababab"],order=2)
        m=model.evaluate(["ababab"])
        self.assertEqual(model.tokenizer,tok)
        self.assertEqual(m.predicted_tokens,len(tok.encode("ababab"))+1)
        self.assertEqual(m.utf8_bytes,6)


if __name__ == "__main__":
    unittest.main()
