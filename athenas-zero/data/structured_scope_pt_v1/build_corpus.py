"""E-024 independent controlled sets for structured review.
Gold from authored alternatives and a consistent operational lexical convention.
"""
import json
from pathlib import Path
from collections import Counter
import sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf, unary, then, cond, render

# New forms, not gold spans in E-022/E-023. Pattern recurrence is deliberate.
# A record marker + approval event is allowed as an atom as well as a report;
# other reporting markers and events do not license that atom.
FAMILIES={'train': (['ambicionávamos', 'idealizasse', 'propunhamos', 'tencionavam'],
           ['registrou que', 'registravam que', 'registrariam que', 'registrou que'],
           ['asseguraria que', 'afirmou solenemente que', 'anunciaria que', 'declaravam solenemente que'],
           'conjecturava que',
           ['desmentiria que', 'contestariam que', 'negou formalmente que', 'é falso pressupor que'],
           ['seria possível que', 'possivelmente hoje', 'aparentemente sim', 'pareceria possível que'],
           ['saguão',
            'cisterna',
            'tapeçaria',
            'lavradio',
            'pátio',
            'mesquita',
            'basílica',
            'mosteiro',
            'silo',
            'dique',
            'galeria',
            'cripta']),
 'validation': (['idealizaria', 'tencionara', 'ambicionássemos', 'proporiam'],
                ['registrassem que', 'registráveis que', 'registrasse que', 'registraste que'],
                ['assegurassem que', 'afirmassem que', 'anunciassem que', 'declaravam publicamente que'],
                'conjecturassem que',
                ['desmentiria ainda que',
                 'contestassem que',
                 'negaria formalmente que',
                 'é falso sugerir que'],
                ['seria plausível que', 'possivelmente amanhã', 'aparentemente ainda', 'é imaginável que'],
                ['varanda', 'terraço', 'pórtico', 'estufa', 'claustro', 'cúpula', 'cobertura', 'arena']),
 'calibration': (['idealizando', 'tencionassem', 'ambicionasse', 'propondo'],
                 ['registrarias que',
                  'registrássemos que',
                  'registrariam formalmente que',
                  'registráreis que'],
                 ['assegurava que',
                  'afirmava solenemente que',
                  'anunciaria publicamente que',
                  'declarasse que'],
                 'conjecturasse que',
                 ['desmentira formalmente que', 'contestaria ainda que', 'negassem que', 'é falso supor que'],
                 ['talvez seja possível que',
                  'possivelmente mais tarde',
                  'aparentemente agora',
                  'é verossímil que'],
                 ['alpendre',
                  'quermesse',
                  'rampa',
                  'sacristia',
                  'reservatório',
                  'passarela',
                  'capela',
                  'nave']),
 'test': (['idealizaste', 'tencionarias', 'ambicionassem', 'propusera'],
          ['registrastes que', 'registrareis que', 'registraremos que', 'registrasteis que'],
          ['assegurasse que', 'afirmastes que', 'anunciaste que', 'declararia publicamente que'],
          'conjecturastes que',
          ['desmentistes que', 'contestara que', 'negastes que', 'é falso imaginar que'],
          ['seria imaginável que', 'possivelmente talvez', 'aparentemente ontem', 'é cogitável que'],
          ['píer',
           'esplanada',
           'arcada',
           'moinho',
           'casarão',
           'doca',
           'chafariz',
           'rotunda',
           'reduto',
           'chalé',
           'bastião',
           'camarote'])}


def main():
    old=[r for path in ("implicit_pt_v1","context_scope_pt_v1") for r in json.loads((ROOT/"data"/path/"sentences.json").read_text())["rows"]]
    old_forms={" ".join(r["text"].split()[i:j]) for r in old for i,j,k in r["roles"]};oldtexts={r["text"] for r in old}
    rows=[];seen=set();owners={}
    for split,(intents,records,reports,dual,negs,possibles,venues) in FAMILIES.items():
        for idx,venue in enumerate(venues):
            group=f"{split}_{idx:02d}";i=idx%4
            a=f"autorizou a passagem no {venue}";b=f"cancelou o cadastro no {venue}";c=f"finalizou a vistoria no {venue}"
            d=f"{intents[i]} a revisão do {venue}";x=records[i]+" "+a
            A,B,C,D,X=map(leaf,(a,b,c,d,x))
            I=lambda z:unary("intend",intents[i],z)
            R=lambda z:unary("report",records[i],z)
            Q=lambda z:unary("report",reports[i],z)
            H=lambda k,z:unary(k,dual,z)
            N=lambda z:unary("negate",negs[i],z)
            P=lambda z:unary("possible",possibles[i],z)
            def record(name,words,roles,gold,topology="shared"):
                text=" ".join(words)
                if text in seen or text in oldtexts:raise ValueError("Duplicate/history "+text)
                seen.add(text)
                for p,q,k in roles:
                    phrase=" ".join(words[p:q])
                    if phrase in old_forms:raise ValueError("Historical positive "+phrase)
                    if owners.setdefault(phrase,split)!=split:raise ValueError("Partition leakage "+phrase)
                rows.append({"id":group+"_"+name,"group":group,"split":split,"text":text,"roles":[list(z) for z in sorted(set(tuple(z) for z in roles))],
                             "gold":sorted(set(gold)),"topology":topology,"declared_control":False})
            def add(name,*specs,topology="shared"):
                r=[render(s) for s in specs];w=r[0][0];assert all(z[0]==w for z in r)
                record(name,w,[z for _,rs,_ in r for z in rs],[s for _,_,s in r],topology)
            add("bare",A);add("intent_event",D);add("intent",I(B));add("possible",P(C))
            add("record_lexical",X,R(A),topology="record")
            add("record_scope",then(X,B),then(R(A),B),R(then(A,B)),topology="record")
            # Similar surface but composite event not licensed.
            add("report_scope",then(Q(A),B),Q(then(A,B)),topology="report")
            add("record_other",R(B),topology="report")
            add("dual",H("report",C),H("possible",C),topology="dual_role")
            add("dual_scope",*(z for k in ("report","possible") for z in (H(k,then(B,C)),then(H(k,B),C))),topology="dual_role")
            add("neg_nested",N(Q(C)))
            add("conditional",cond(I(A),P(B)))
            add("seq",then(D,C))
            if split=="test":
                add("conditional_record",cond(D,X),cond(D,R(A)),topology="novel")
                add("nested_dual",cond(H("report",B),cond(A,C)),cond(H("possible",B),cond(A,C)),topology="novel")
            aw,bw=a.split(),b.split();iw=intents[i].split()
            record("bad_atom",iw+["zzqzx","zz"+venue.replace(" ","")+"zz"],[[0,len(iw),"intend"]],[])
            record("missing_separator",aw+bw,[[0,len(aw),"event"],[len(aw),len(aw)+len(bw),"event"]],[])
            record("dangling",bw+["depois"],[[0,len(bw),"event"]],[])
            record("wrong_marker",["inventário","sobre"]+aw,[[2,2+len(aw),"event"]],[])
    declared=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    for idx,split in enumerate(FAMILIES):
        group=split+"_declared";A=leaf(declared[36+idx*3]["phrase"]);B=leaf(declared[37+idx*3]["phrase"])
        R=lambda x:unary("report","relatou que",x);N=lambda x:unary("negate","não",x)
        for i,ss in enumerate(((N(R(A)),),(R(then(B,A)),then(R(B),A)),(cond(R(A),N(B)),))):
            r=[render(s) for s in ss];text=" ".join(r[0][0]);assert text not in seen and text not in oldtexts
            seen.add(text);rows.append({"id":group+str(i),"group":group,"split":split,"text":text,
                "roles":[list(x) for x in sorted(set(tuple(x) for _,rs,_ in r for x in rs))],"gold":sorted(s for _,_,s in r),
                "topology":"control","declared_control":True})
    (OUT/"sentences.json").write_text(json.dumps({"schema":1,"origin":"authored E-024 operational set targets","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for split in FAMILIES:
        q=[r for r in rows if r["split"]==split];print(split,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))

if __name__=="__main__":main()
