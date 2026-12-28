"""E-028: crossed modifier counts, disjoint adverbs and held-out compositions.

Gold is the complete bounded chart over authored span roles; this is a controlled
grammar experiment, not independent human annotation of free Portuguese.
"""
import json
import sys
from pathlib import Path
from collections import Counter
from athenas_zero.implicit_scope import flat_tokens, chart_result
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf,unary,then,cond,render

FAMILIES={
 "gen_train":("alvor","perseverantemente","pacientemente","zelosamente"),
 "guard_train":("cobre","diligentemente","ordeiramente","pontualmente"),
 "gen_validation":("duna","habilmente","urbanamente","regularmente"),
 "guard_validation":("fenda","acuradamente","moderadamente","respeitosamente"),
 "calibration":("gruta","escrupulosamente","prudentemente","disciplinadamente"),
 "test":("horizonte","corretamente","ordenadamente","atenciosamente"),
}
ROOTS=[("declarara","desmentira","registrara","idealizara","conjecturara"),
       ("afirmariam","negariam","registrariam","tencionariam","conjecturariam"),
       ("anunciassem","contestassem","registrassem","ambicionassem","conjecturassem"),
       ("assegurará","desmentirá","registrará","proporá","conjecturará")]
EVENTS=[("autorizara","cancelara","finalizara","confirmara"),("autorizariam","cancelariam","finalizariam","confirmariam"),
        ("autorizassem","cancelassem","finalizassem","confirmassem"),("autorizará","cancelará","finalizará","confirmará")]
PLACES="mirante olaria estábulo recanto pomar coreto chácara estufa celeiro farol muralha terraço".split()
FOILS=(("caderneta","expedição","inventário","pacote"),("bilhete","refeição","protocolo","balança"),
       ("catálogo","recibo","perícia","bilhar"),("cartilha","fatura","estimativa","caixote"),
       ("dossiê","requisição","avaliação","frasco"),("pasta","cota","sondagem","bandeja"))

def main():
    history=[r for d in ("implicit_pt_v1","context_scope_pt_v1","structured_scope_pt_v1","completeness_pt_v1","recovery_pt_v1","factor_scope_pt_v1")
             for r in json.loads((ROOT/"data"/d/"sentences.json").read_text())["rows"]]
    seen={r["text"] for r in history}
    historical_adverbs={w for r in history for w in r["text"].split() if w.endswith("mente")}
    adverbs=[w for _,a,b,c in FAMILIES.values() for w in (a,b,c)]
    if len(adverbs)!=len(set(adverbs)) or set(adverbs)&historical_adverbs:
        raise ValueError("Non-novel modifier")
    rows=[]; owners={}
    for ix,(split,(loc,a1,a2,a3)) in enumerate(FAMILIES.items()):
        for idx in range(12):
            count=idx//4; root=idx%4; venue=PLACES[idx]+loc
            rep,neg,record,intent,dual=ROOTS[root];v1,v2,v3,v4=EVENTS[root]
            mods=[(),(a1,),(a1,a2)][count]
            # A compound atom has <=8 words, so keep its inner nucleus bare and
            # cross one fixed modifier in the outer marker independently.
            a=f"{v1} a passagem no {venue}"
            def fill(head,*tail):return " ".join((head,*mods,*tail))
            b=fill(v2,"o","cadastro","no",venue);c=fill(v3,"a","vistoria","no",venue)
            d=fill(intent,"a","revisão","do",venue);e=fill(v4,"a","remessa","no",venue)
            q=fill(rep,"que");n=fill(neg,"que");i=fill(intent);h=fill(dual,"que")
            p=fill("seria","possível","que");record_mark=f"{record} {a3} que"
            A,B,C,D,E,X=map(leaf,(a,b,c,d,e,record_mark+" "+a))
            Q=lambda z:unary("report",q,z);N=lambda z:unary("negate",n,z)
            I=lambda z:unary("intend",i,z);P=lambda z:unary("possible",p,z)
            R=lambda z:unary("report",record_mark,z);H=lambda k,z:unary(k,h,z)
            group=f"{split}_{idx:02d}"
            def emit(name,words,roles,topology,valid):
                text=" ".join(words)
                if text in seen:raise ValueError("Repeated/historical sentence: "+text)
                seen.add(text)
                rs=sorted({tuple(z) for z in roles});gold_roles={}
                for u,v,k in rs:
                    part=tuple(words[u:v]);gold_roles.setdefault((u,v),set()).add(k)
                    # Zero-modifier non-event markers intentionally share bare
                    # lexical roots; full events and modified spans cannot.
                    if k=="event" or any(w.endswith("mente") for w in part):
                        if owners.setdefault(part,split)!=split:raise ValueError("Surface leakage "+str(part))
                gold=chart_result(flat_tokens(text),{ij:tuple(sorted(ks)) for ij,ks in gold_roles.items()})
                if bool(gold["signatures"])!=valid or gold["reason"] in ("chart_alternative_limit","chart_operation_limit"):
                    raise ValueError("Invalid authored roles "+name+" "+text)
                rows.append({"id":group+"_"+name,"group":group,"split":split,"text":text,
                             "roles":[list(z) for z in rs],"gold":gold["signatures"],"topology":topology,
                             "modifier_count":count,"declared_control":False})
            def add(name,*specs,topology="shared"):
                rr=[render(s) for s in specs]
                assert all(z[0]==rr[0][0] for z in rr)
                emit(name,rr[0][0],[role for _,rs,_ in rr for role in rs],topology,True)
            add("bare",A);add("modified_event",E);add("intent_atom",D)
            add("intent_prefix",I(B));add("possible",P(C))
            add("report",Q(B));add("negate",N(E))
            add("record",X,R(A),topology="record")
            add("record_seq",then(X,B),then(R(A),B),topology="record")
            add("dual",H("report",C),H("possible",C),topology="dual")
            add("dual_seq",then(H("report",B),C),then(H("possible",B),C),topology="dual")
            add("seq",then(D,C))
            add("scoped_seq",Q(then(A,B)),topology="operator")
            add("nested_prefix",Q(N(E)),topology="operator")
            add("conditional",cond(I(A),P(B)),topology="conditional")
            add("cond_right",cond(A,Q(B)),topology="conditional")
            add("cond_left",cond(N(E),B),topology="conditional")
            add("cond_intent",cond(D,C),topology="conditional")
            if split=="calibration":
                add("challenge_nested",cond(cond(A,B),P(C)),topology="challenge")
                add("challenge_sequence",cond(A,then(N(B),D)),topology="challenge")
            if split=="test":
                add("novel_left_seq",cond(then(N(A),B),I(C)),topology="novel")
                add("novel_nested_modal",cond(P(A),cond(I(B),Q(C))),topology="novel")
                add("novel_right_record",then(cond(D,X),N(B)),then(cond(D,R(A)),N(B)),topology="novel")
            shift=2 if split=="test" else 3 if split=="calibration" else 1
            verbs=(v1,v2,v3,v4);lex=(("a","passagem"),("o","cadastro"),("a","vistoria"),("a","remessa"))
            for k,v in enumerate(verbs):
                det,obj=lex[(k+shift)%4]
                emit("pair"+str(k),fill(v,det,obj,"no",venue).split(),[],"foil_pair",False)
                emit("object"+str(k),fill(v,"a",FOILS[ix][k],"no",venue).split(),[],"foil_object",False)
            emit("not_modifier",f"{v4} relatório a remessa no {venue}".split(),[],"foil_slot",False)
            emit("after_que",f"{rep} que {a1} {a}".split(),[(3,8,"event")],"foil_slot",False)
            emit("too_many",f"{v4} {a1} {a2} {a3} a remessa no {venue}".split(),[],"foil_slot",False)
            # Diagnostic deliberately tests whether suffix invariance silently
            # neutralizes scope-bearing adverbs; not used for threshold choice.
            if split=="test":
                emit("stance",f"{v1} supostamente a passagem no {venue}".split(),[],"foil_stance",False)
                emit("stance2",f"{v4} hipoteticamente a remessa no {venue}".split(),[],"foil_stance",False)
        # Controls are new sentence combinations but use the declared lexicon.
        aliases=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
        A=leaf(aliases[ix]["phrase"]);B=leaf(aliases[28+ix]["phrase"])
        w,rs,sig=render(cond(unary("report","relatou que",A),B))
        text=" ".join(w)
        if text in seen:raise ValueError("Repeated declared sample")
        seen.add(text)
        rows.append({"id":split+"_declared","group":split+"_declared","split":split,"text":text,
                     "roles":rs,"gold":[sig],"topology":"control","modifier_count":None,"declared_control":True})
    obj={"schema":1,"origin":"E-028 authored lexical roles, chart-closed controlled gold","rows":rows}
    (OUT/"sentences.json").write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n")
    for split in FAMILIES:
        q=[r for r in rows if r["split"]==split]
        print(split,len(q),Counter("valid" if r["gold"] else "ood" for r in q))
if __name__=="__main__":main()
