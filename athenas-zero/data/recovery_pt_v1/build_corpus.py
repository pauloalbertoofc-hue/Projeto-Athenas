"""E-026 authored controlled sets. Component-specific fitting families."""
import json,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf,unary,then,cond,render

# Deliberately disjoint full forms but shared morphological roots and templates.
FAMILIES={
 "gen_train":("cuidadosamente", "calmamente", "avenida olaria oficina garagem serraria moinhoalto pedreira tecelagem refinaria incubadora forjaria livraria"),
 "review_train":("discretamente", "atentamente", "passadiço fortaleza alfândega granja quitanda sapataria joalheria tipografia matadouro motelado alfobre pólder"),
 "guard_train":("minuciosamente", "suavemente", "estacionamento tinturaria curtume indústria chácara gruta cavernal açude ferraria cerâmica serralheria charcutaria"),
 "gen_validation":("precisamente", "serenamente", "praça consulado enfermaria enfermagem lanchonete reitoria"),
 "review_validation":("claramente", "lentamente", "escritório alojamento hotelaria portaria cabana pedágio"),
 "guard_validation":("respectivamente", "energicamente", "barracão barragem redondeza trapiche fortim obeliscovelho"),
 "calibration":("diretamente", "prontamente", "recepção marcenaria pesqueiro terreiro escolaapartada berçário choupana maroma"),
 "test":("categoricamente", "abertamente", "balneário estância cavalariça escadaria arquibancada matafogo torrefação usina caverna cisternanova embocadura edícula"),
}
ROOTS=[("declararia","desmentiria","registraria","idealizaria","conjecturaria"),
       ("afirmava","negava","registrava","tencionava","conjecturava"),
       ("anunciariam","contestariam","registrariam","ambicionariam","conjecturariam"),
       ("asseguraste","desmentiste","registraste","propuseste","conjecturaste")]
def main():
    historical=[r for p in ("implicit_pt_v1","context_scope_pt_v1","structured_scope_pt_v1","completeness_pt_v1")
              for r in json.loads((ROOT/"data"/p/"sentences.json").read_text())["rows"]]
    oldforms={" ".join(r["text"].split()[i:j]) for r in historical for i,j,k in r["roles"]}
    seen={r["text"] for r in historical};owners={};rows=[]
    for split,(adverb,other,venues) in FAMILIES.items():
        for idx,venue in enumerate(venues.split()):
            rep,neg,record,intent,dual=ROOTS[idx%4]
            q=f"{rep} {adverb} que";n=f"{neg} {other} que";r=f"{record} {adverb} que";i=f"{intent} {other}";h=f"{dual} {adverb} que"
            p=f"seria {other} possível que"
            a=f"autorizou a passagem no {venue}";b=f"cancelou o cadastro no {venue}";c=f"finalizou a vistoria no {venue}"
            d=f"{i} a revisão do {venue}";e=f"confirmou a remessa no {venue}";x=r+" "+a
            A,B,C,D,E,X=map(leaf,(a,b,c,d,e,x))
            Q=lambda z:unary("report",q,z);N=lambda z:unary("negate",n,z);R=lambda z:unary("report",r,z)
            I=lambda z:unary("intend",i,z);H=lambda k,z:unary(k,h,z);P=lambda z:unary("possible",p,z)
            group=f"{split}_{idx:02d}"
            def emit(name,words,roles,gold,topology):
                text=" ".join(words)
                if text in seen:raise ValueError("Historical/duplicate "+text)
                seen.add(text)
                for u,v,k in roles:
                    phrase=" ".join(words[u:v])
                    if phrase in oldforms or owners.setdefault(phrase,split)!=split:raise ValueError("Lexical overlap "+phrase)
                rows.append({"id":group+"_"+name,"group":group,"split":split,"text":text,
                    "roles":[list(z) for z in sorted(set(tuple(z) for z in roles))],"gold":sorted(set(gold)),
                    "topology":topology,"declared_control":False})
            def add(name,*specs,topology="shared"):
                rr=[render(s) for s in specs];w=rr[0][0];assert all(t[0]==w for t in rr)
                emit(name,w,[z for _,rs,_ in rr for z in rs],[s for _,_,s in rr],topology)
            add("bare",A);add("event_extra",E);add("intent_event",D);add("intent",I(B));add("possible",P(C))
            add("record_lexical",X,R(A),topology="record")
            add("record_scope",then(X,B),then(R(A),B),R(then(A,B)),topology="record")
            add("report_scope",Q(then(A,B)),then(Q(A),B),topology="operator")
            add("neg_scope",N(then(A,B)),then(N(A),B),topology="operator")
            add("record_other",R(B),topology="operator")
            add("nested",Q(N(E)),topology="operator")
            add("dual",H("report",C),H("possible",C),topology="dual")
            add("dual_scope",*(z for k in ("report","possible") for z in (H(k,then(B,C)),then(H(k,B),C))),topology="dual")
            add("seq",then(D,C));add("conditional",cond(I(A),P(B)))
            if split=="test":
                add("condition_record",cond(D,X),cond(D,R(A)),topology="novel")
                add("condition_neg",cond(Q(E),N(B)),topology="novel")
            # Same-root lexical foils: grammatical but outside the finite task.
            # Test also uses an unseen noun for each foil family.
            f1,f2,f3,f4=("consulta","inscrição","contagem","encomenda") if split!="test" else ("visita","reserva","triagem","entrega")
            for name,foil,known in (("foil_a",f"autorizou a {f1} no {venue}",False),
                      ("foil_b",f"cancelou a {f2} no {venue}",True),
                      ("foil_c",q+f" finalizou a {f3} no {venue}",False),
                      ("foil_d",f"confirmou a {f4} no {venue}",True)):
                w=foil.split();roles=[]
                if name=="foil_c":roles=[(0,len(q.split()),"report")]
                if known:
                    k=len(w)+1;w+=["depois"]+a.split();roles.append((k,len(w),"event"))
                emit(name,w,roles,[],"foil")
            emit("easy",["resumo","acerca"]+b.split(),[(2,2+len(b.split()),"event")],[],"easy")
    # Declared controls use a known lexicon; they bypass all learned stages.
    aliases=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    for k,split in enumerate(FAMILIES):
        A=leaf(aliases[k]["phrase"]);B=leaf(aliases[20+k]["phrase"])
        s=cond(unary("negate","não",A),unary("report","relatou que",B))
        w,rs,g=render(s);text=" ".join(w)
        if text in seen:raise ValueError("Duplicate control "+text)
        seen.add(text);rows.append({"id":split+"_declared","group":split+"_declared","split":split,"text":text,
             "roles":rs,"gold":[g],"topology":"control","declared_control":True})
    (OUT/"sentences.json").write_text(json.dumps({"schema":1,"origin":"authored E-026 component-disjoint recovery","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for s in FAMILIES:
        q=[r for r in rows if r["split"]==s];print(s,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))
if __name__=="__main__":main()
