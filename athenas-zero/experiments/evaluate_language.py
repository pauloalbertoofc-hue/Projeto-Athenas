"""Evaluate fixed unigram/bigram baselines using disjoint original text splits."""
import argparse
from pathlib import Path
import platform
from athenas_zero import NGramModel, Tokenizer, load_corpus

ROOT=Path(__file__).resolve().parents[1]/"data"/"synthetic_pt_v1"
MERGES=64
ALPHA=0.1


def texts(documents):
    return tuple(d.text for d in documents)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write-tokenizer",action="store_true",help="write the train-only learned vocabulary")
    args=parser.parse_args()
    corpus=load_corpus(ROOT)
    train,valid,test=(texts(corpus.train),texts(corpus.validation),texts(corpus.test))
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"split documents train={len(train)} validation={len(valid)} test={len(test)} alpha={ALPHA}")
    byte=Tokenizer()
    bpe=Tokenizer.fit_bpe(train,max_merges=MERGES,min_frequency=2)
    target=ROOT/"tokenizer_bpe64.json"
    if args.write_tokenizer:
        target.write_text(bpe.to_json(), encoding="utf-8")
    saved=Tokenizer.from_json(target.read_text(encoding="utf-8"))
    if saved != bpe:
        raise ValueError("Vocabulary differs from train-only reconstruction")
    print(f"saved BPE vocabulary verified: {len(bpe.merges)} merges, vocab={bpe.vocab_size}")
    checks=0
    all_pass=True
    for name,tok in (("bytes",byte),("bpe64",saved)):
        for text in (*train,*valid,*test,"acentuação 🌎 漢字", "e\u0301", ""):
            if tok.decode(tok.encode(text,boundaries=True),boundaries=True) != text:
                raise AssertionError('Lossless round-trip failed')
            checks+=1
        print(f"{name}: vocabulary={tok.vocab_size} merges={len(tok.merges)}")
        test_metrics={}
        for order in (1,2):
            model=NGramModel.fit(tok,train,order=order,alpha=ALPHA)
            for split,docs in (("validation",valid),("test",test)):
                m=model.evaluate(docs)
                print(f"  order={order} {split:10} tokens={m.predicted_tokens} bytes={m.utf8_bytes} "
                      f"CE={m.cross_entropy_nats:.6f} PPL={m.perplexity:.6f} bits/byte={m.bits_per_byte:.6f}")
                if split=="test":
                    test_metrics[order]=m
        improved=test_metrics[2].cross_entropy_nats<test_metrics[1].cross_entropy_nats
        print(f"  H-03 within-tokenizer comparison: {'PASS' if improved else 'FAIL'}")
        all_pass=all_pass and improved
    print(f"lossless round-trip checks={checks}/{checks}")
    return 0 if all_pass else 1


if __name__=="__main__":
    raise SystemExit(main())
