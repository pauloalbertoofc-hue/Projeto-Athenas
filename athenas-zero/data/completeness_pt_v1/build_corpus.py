"""Independent E-025 contrastive, authored set annotations."""
import json
from pathlib import Path
from collections import Counter
import sys
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf, unary, then, cond, render

FAMILIES={
 "train":("ambicionareis idealizaríamos tencionarei propuséssemos","registrávamos que|registrara solenemente que|registráveis formalmente que|registraremos solenemente que",
          "assegurávamos que|afirmaremos que|anunciava solenemente que|declarava expressamente que","conjecturávamos que",
          "palacete refeitório subsolo campanário embarcadouro obelisco caravançarai ginásio vestiário almoxarifado marquise relicário"),
 "validation":("ambicionarias idealizaremos tencionávamos proporemos","registrásseis que|registrariam expressamente que|registrava solenemente que|registraste formalmente que",
          "assegurarias que|afirmaríamos que|anunciaríamos que|declaraste expressamente que","conjecturarias que",
          "transepto aqueduto telheiro depósito doceria açougue lavatório solário"),
 "calibration":("ambicionaremos idealizáveis tencionássemos propúnhamos","registrássemos solenemente que|registraria expressamente que|registrou publicamente que|registrávamos formalmente que",
          "asseguraríamos que|afirmarás que|anunciávamos que|declarava solenemente que","conjecturaremos que",
          "entreposto hortelão pinhal vinhedo pomar canteiro olival lagar"),
 "test":("ambicionávamos ainda|idealizáramos|tencionastes|propuséramos","registraríamos formalmente que|registráramos que|registravam solenemente que|registrarás publicamente que",
          "assegurarás que|afirmássemos que|anunciarás que|declararias expressamente que","conjecturássemos que",
          "portão recinto atracadouro terraçoazul claustroverde torreão anfiteatropedra corredor adro salão almirantado manufatura"),
}
def main():
    old=[r for path in ("implicit_pt_v1","context_scope_pt_v1","structured_scope_pt_v1") for r in json.loads((ROOT/"data"/path/"sentences.json").read_text())["rows"]]
    oldforms={" ".join(r["text"].split()[i:j]) for r in old for i,j,k in r["roles"]};seen={r["text"] for r in old};owners={};rows=[]
    for split,(intent,record,report,dual,venues) in FAMILIES.items():
        intents=intent.split("|") if "|" in intent else intent.split()
        records=record.split("|");reports=report.split("|")
        for idx,venue in enumerate(venues.split()):
            group=f"{split}_{idx:02d}"; i=idx%4
            a=f"autorizou a passagem no {venue}"; b=f"cancelou o cadastro no {venue}"; c=f"finalizou a vistoria no {venue}"
            d=f"{intents[i]} a revisão do {venue}";x=records[i]+" "+a
            A,B,C,D,X=map(leaf,(a,b,c,d,x))
            I=lambda z:unary("intend",intents[i],z)
            R=lambda z:unary("report",records[i],z)
            Q=lambda z:unary("report",reports[i],z)
            H=lambda k,z:unary(k,dual,z)
            def emit(name,words,roles,gold,topology):
                text=" ".join(words)
                if text in seen:raise ValueError("Duplicate/history: "+text)
                seen.add(text)
                for p,q,k in roles:
                    phrase=" ".join(words[p:q])
                    if phrase in oldforms or owners.setdefault(phrase,split)!=split:raise ValueError("Lexical overlap: "+phrase)
                rows.append({"id":group+"_"+name,"group":group,"split":split,"text":text,"roles":[list(z) for z in sorted(set(tuple(z) for z in roles))],
                             "gold":sorted(set(gold)),"topology":topology,"declared_control":False})
            def add(name,*specs,topology="shared"):
                r=[render(s) for s in specs];w=r[0][0];assert all(z[0]==w for z in r)
                emit(name,w,[z for _,rs,_ in r for z in rs],[s for _,_,s in r],topology)
            add("bare",A);add("intent_event",D);add("intent",I(B));add("record_lexical",X,R(A),topology="record")
            add("record_scope",then(X,B),then(R(A),B),R(then(A,B)),topology="record")
            add("report_scope",then(Q(A),B),Q(then(A,B)),topology="report")
            add("record_other",R(B),topology="report");add("dual",H("report",C),H("possible",C),topology="dual_role")
            add("dual_scope",*(z for k in ("report","possible") for z in (H(k,then(B,C)),then(H(k,B),C))),topology="dual_role")
            add("seq",then(D,C));add("conditional",cond(I(A),B))
            if split=="test":add("conditional_record",cond(D,X),cond(D,R(A)),topology="novel")
            # These are OUTSIDE the deliberately finite operational task, not "bad Portuguese".
            # The verbs and record/event-like surfaces compete with the frozen proposal generator.
            for name,foil,known in (
                ("foil_atom",f"simulou a passagem no {venue}",False),
                ("foil_pair",f"consultou o cadastro no {venue}",True),
                ("foil_report",reports[i]+f" fotografou a vistoria no {venue}",False),
                ("foil_compound",f"copiou a revisão do {venue}",True),
            ):
                words=foil.split();roles=[]
                if name=="foil_report":roles=[(0,len(reports[i].split()),"report")]
                if known:
                    n=len(words)+1;words+=["depois"]+a.split();roles.append((n,len(words),"event"))
                emit(name,words,roles,[],"foil")
            emit("easy",["inventário","acerca"]+b.split(),[(2,2+len(b.split()),"event")],[],"easy")
    aliases=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    for i,split in enumerate(FAMILIES):
        A=leaf(aliases[48+i*2]["phrase"]); B=leaf(aliases[49+i*2]["phrase"])
        R=lambda z:unary("report","relatou que",z)
        for j,ss in enumerate(((cond(A,R(B)),),(R(then(A,B)),then(R(A),B)))):
            r=[render(s) for s in ss];text=" ".join(r[0][0]);assert text not in seen
            seen.add(text);rows.append({"id":f"{split}_declared{j}","group":split+"_declared","split":split,"text":text,
                 "roles":[list(z) for z in sorted(set(tuple(z) for _,rs,_ in r for z in rs))],"gold":sorted(s for _,_,s in r),
                 "topology":"control","declared_control":True})
    (OUT/"sentences.json").write_text(json.dumps({"schema":1,"origin":"authored E-025 task-relative contrasts","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for split in FAMILIES:
        q=[r for r in rows if r["split"]==split];print(split,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))
if __name__=="__main__":main()
