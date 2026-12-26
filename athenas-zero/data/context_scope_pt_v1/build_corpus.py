"""E-023 independent authored lexical/structural ambiguity sets, not natural-language gold."""
import json
from pathlib import Path
from collections import Counter
import sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf, unary, then, cond, render

# Markers are deliberately disjoint at surface level between groups of splits.
# The exact same intent word is an operator or the beginning of an atomic
# description of planning activity, depending on its surrounding words.
FAMILIES={
 "train": (["ambicionava","propunha","tencionou","idealizava"],["assegurou que","registrava que","afirmavam que","anunciou que"],
           ["desmentiu que","é falso declarar que","negou que","contestou que"],["é provável que","possivelmente sim","aparenta que","pode ser que"],
           ["planetário","viveiro","armazém","biblioteca","teatro","aquário","ateliê","arquivo","museu","estaleiro","jardim","pavilhão"]),
 "validation": (["ambicionariam","idealizou","propunham","tencionaria"],["asseguravam que","registraram que","afirmara que","anunciavam que"],
           ["desmentiam que","é falso afirmar que","negavam que","contestaram que"],["era provável que","possivelmente ainda","aparentava que","podia ser que"],
           ["pinacoteca","herbário","cloister","anfiteatro","planetário sul","celeiro","redação","mercado"]),
 "calibration": (["ambicionavam","idealizaram","proporia","tencionariam"],["assegurara que","registraria que","afirmaria que","anunciaram que"],
           ["desmentiram que","foi falso declarar que","negaria que","contestava que"],["seria provável que","possivelmente agora","aparentaria que","poderia ser que"],
           ["hangar","observatório","orquidário","conservatório","auditório","santuário","horto","armazém oriental"]),
 "test": (["ambicionara","idealizariam","propuseram","tencionáramos"],["assegurariam que","registrara que","afirmariam que","anunciaram publicamente que"],
           ["desmentira que","seria falso declarar que","negariam que","contestaria que"],["é provável ainda que","possivelmente mesmo aqui","aparentaram que","poderia muito bem ser que"],
           ["farol","monastério","coreto","cais","camarim","torre","galpão","palácio","mirante","túnel","estação","quiosque"])
}

def main():
    rows=[];seen=set();owners={}
    old=json.loads((ROOT/"data/implicit_pt_v1/sentences.json").read_text())["rows"]
    old_forms={" ".join(r["text"].split()[i:j]) for r in old for i,j,k in r["roles"]}
    for split,(intents,reports,negs,possibles,venues) in FAMILIES.items():
        for idx,venue in enumerate(venues):
            group=f"{split}_{idx:02d}";i=idx%4
            a=f"autorizou a passagem no {venue}";b=f"cancelou o cadastro no {venue}";c=f"finalizou a vistoria no {venue}"
            d=f"{intents[i]} a revisão do {venue}"
            # Interpreting the report itself as an atomic description is
            # deliberately licensed in two contrastive templates (not factual).
            composite=reports[i]+" "+a
            A,B,C,D,X=map(leaf,(a,b,c,d,composite))
            I=lambda x:unary("intend",intents[i],x)
            R=lambda x:unary("report",reports[i],x)
            N=lambda x:unary("negate",negs[i],x)
            P=lambda x:unary("possible",possibles[i],x)
            def record(name,words,roles,gold,topology="shared",control=False):
                text=" ".join(words)
                if text in seen:raise ValueError("Duplicate "+text)
                seen.add(text)
                for x,y,k in roles:
                    phrase=" ".join(words[x:y])
                    if not control and phrase in old_forms:raise ValueError("Historical form "+phrase)
                    if not control and owners.setdefault((phrase,k),split)!=split:raise ValueError("Split leakage "+phrase)
                rows.append({"id":group+"_"+name,"group":group,"split":split,"text":text,
                    "roles":[list(x) for x in sorted(set(tuple(x) for x in roles))],"gold":sorted(set(gold)),
                    "topology":topology,"declared_control":control})
            def add(name,*specs,topology="shared"):
                rs=[render(spec) for spec in specs];words=rs[0][0]
                assert all(x[0]==words for x in rs)
                record(name,words,[q for _,roles,_ in rs for q in roles],[s for _,_,s in rs],topology)
            add("event",A);add("intention_event",D);add("intent_operator",I(B))
            add("nested",N(R(B)));add("possible",P(C))
            add("sequence",then(D,C))
            add("intent_scope",I(then(A,C)),then(I(A),C))
            add("possible_scope",P(then(B,D)),then(P(B),D))
            add("condition",cond(N(A),R(C)))
            add("lexical",X,R(A),topology="lexical")
            add("lexical_sequence",then(X,B),then(R(A),B),R(then(A,B)),topology="lexical")
            add("conditional_scope",cond(A,then(B,D)),then(cond(A,B),D))
            # Dual role: operationally an attribution of a conjecture or a
            # possibility operator; no semantic choice is asserted.
            dual={"train":"conjecturou que","validation":"conjecturavam que","calibration":"conjecturara que","test":"conjecturariam que"}[split]
            H=lambda k,x:unary(k,dual,x)
            add("dual_role",H("report",B),H("possible",B),topology="dual_role")
            add("dual_role_scope",*(s for k in ("report","possible") for s in (H(k,then(C,D)),then(H(k,C),D))),topology="dual_role")
            # Nested-condition and prefix-conditional-sequence templates NEVER
            # occur in train/validation/calibration: a test-only topology probe.
            if split=="test":
                add("nested_cond",cond(cond(A,B),C),topology="novel")
                add("prefix_cond_seq",I(cond(A,then(B,C))),I(then(cond(A,B),C)),then(I(cond(A,B)),C),topology="novel")
                add("cond_antecedent_prefix",cond(I(then(B,C)),D),cond(then(I(B),C),D),topology="novel")
            aw,bw=a.split(),b.split();iw=intents[i].split()
            record("bad_leaf",iw+["zzqzx","zz"+venue.replace(" ","")+"zz"],[[0,len(iw),"intend"]],[])
            record("missing_separator",aw+bw,[[0,len(aw),"event"],[len(aw),len(aw)+len(bw),"event"]],[])
            record("dangling",bw+["depois"],[[0,len(bw),"event"]],[])
            record("bad_marker",["inventário","sobre"]+aw,[[2,2+len(aw),"event"]],[])
    # Explicit controls use disjoint surface text from historical E-022. Their
    # lexical forms are known and excluded from the novel lexical claim.
    declared=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    oldtexts={r["text"] for r in old}
    for index,split in enumerate(FAMILIES):
        group=split+"_declared";A=leaf(declared[20+index*3]["phrase"]);B=leaf(declared[21+index*3]["phrase"])
        R=lambda x:unary("report","relatou que",x);N=lambda x:unary("negate","não",x)
        specs=[(N(R(A)),),(R(then(B,A)),then(R(B),A)),(cond(R(A),N(B)),)]
        for i,ss in enumerate(specs):
            r=[render(s) for s in ss];text=" ".join(r[0][0])
            assert text not in seen and text not in oldtexts and all(x[0]==r[0][0] for x in r)
            seen.add(text);rows.append({"id":group+str(i),"group":group,"split":split,"text":text,
                "roles":[list(x) for x in sorted(set(tuple(x) for _,rs,_ in r for x in rs))],
                "gold":sorted(s for _,_,s in r),"topology":"control","declared_control":True})
    assert not any(r["text"] in oldtexts for r in rows)
    (OUT/"sentences.json").write_text(json.dumps({"schema":1,"origin":"authored E-023 controlled lexical and structural alternatives","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for split in FAMILIES:
        q=[r for r in rows if r["split"]==split]
        print(split,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))

if __name__=="__main__":main()
