"""E-027 controlled lexical frame recombination and unseen condition topologies."""
import json,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/implicit_pt_v1"))
from build_corpus import leaf,unary,then,cond,render

# Each partition has different full spans, but known morphological roots and
# licensed objects recur. Test foils use known-but-incompatible object pairs
# and unfamiliar nouns, not ungrammatical strings.
FAMILIES={
 "gen_train":("cuidadosa e","meticulosamente","parque hípica clube hotel telhado açougueiro lagoa viveiroalto estânciaazul tapeçariaalta espigão costão"),
 "review_train":("sabiamente","ponderadamente","casaquente casaamarela casarãonovo mercadoalto mercadoverde quiosqueazul barragembaixa ranchinho sítio montado palheiro mangue"),
 "guard_train":("detalhadamente","rigorosamente","armazémnovo tenda varandaalta arcadaverde cantina escola castelo salãoazul docanova aquedutoalto catedral corral"),
 "gen_validation":("pausadamente","reservadamente","creche estalagem gráfica fiação hangaralto saguãoazul"),
 "review_validation":("certamente","bruscamente","carvoaria ferragista limoeiro quiosquenovo fábrica aldeola"),
 "guard_validation":("formalizadamente","sucintamente","hortícola ensecadeira redil casamata estrelário oratório"),
 "calibration":("criteriosamente","sucessivamente","esplanadanova caserna atalaia boticário ourivesaria galpãonovo pousada rouparia"),
 "test":("enfaticamente","expressivamente","cercado ferradura passarelaalta moradia casinhola siloalto forte passadiçoalto entrepostoazul ruína fortalezaalta igrejola"),
}
ROOTS=[("declarara","desmentira","registrara","idealizara","conjecturara"),
       ("afirmariam","negariam","registrariam","tencionariam","conjecturariam"),
       ("anunciassem","contestassem","registrassem","ambicionassem","conjecturassem"),
       ("assegurará","desmentirá","registrará","proporá","conjecturará")]
EVENTS=[("autorizara","cancelara","finalizara","confirmara"),("autorizariam","cancelariam","finalizariam","confirmariam"),
        ("autorizassem","cancelassem","finalizassem","confirmassem"),("autorizará","cancelará","finalizará","confirmará")]
# Different foil object vocabulary at test time. Wrong pair permutations
# differ in calibration/test; all objects in the wrong pair are licensed with another head.
NOVEL_OBJECTS={
 "gen_train":("consulta","inscrição","contagem","encomenda"),
 "review_train":("visitação","ficha","medição","caixa"),
 "guard_train":("excursão","matrícula","checagem","compra"),
 "gen_validation":("entrada","licença","pesagem","volume"),
 "review_validation":("saída","reserva","auditoria","nota"),
 "guard_validation":("viagem","agenda","observação","coleta"),
 "calibration":("trânsito","pedido","pesquisa","mercadoria"),
 "test":("visita","anotação","triagem","entrega"),
}
def main():
    old=[r for p in ("implicit_pt_v1","context_scope_pt_v1","structured_scope_pt_v1","completeness_pt_v1","recovery_pt_v1")
         for r in json.loads((ROOT/"data"/p/"sentences.json").read_text())["rows"]]
    oldforms={" ".join(r["text"].split()[i:j]) for r in old for i,j,k in r["roles"]}
    seen={r["text"] for r in old};owners={};rows=[]
    for split,(adv,other,venues) in FAMILIES.items():
        # No non-grammar connector in lexical marker. First descriptor is fixed.
        adv=adv.replace("cuidadosa e","cuidadosamente ainda")
        for idx,venue in enumerate(venues.split()):
            rep,neg,record,intent,dual=ROOTS[idx%4];v1,v2,v3,v4=EVENTS[idx%4]
            # Two adverbs would exceed 8 words for compound record; use one.
            q=f"{rep} {adv} que";n=f"{neg} {other} que";r=f"{record} {other} que";i=f"{intent} {adv}";h=f"{dual} {other} que"
            p=f"seria {other} possível que"
            a=f"{v1} a passagem no {venue}";b=f"{v2} o cadastro no {venue}";c=f"{v3} a vistoria no {venue}";d=f"{i} a revisão do {venue}";e=f"{v4} a remessa no {venue}";x=r+" "+a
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
            add("seq",then(D,C))
            add("cond_report_right",cond(A,Q(B)),topology="conditional")
            add("cond_neg_left",cond(N(E),B),topology="conditional")
            add("cond_intent_possible",cond(I(A),P(B)),topology="conditional")
            add("cond_intent_atom",cond(D,C),topology="conditional")
            add("cond_record_left",cond(X,B),cond(R(A),B),topology="conditional")
            if split=="calibration":
                add("cond_neg_report",cond(N(A),Q(E)),topology="challenge")
                add("cond_nested_left",cond(cond(A,B),P(C)),topology="challenge")
            if split=="test":
                add("cond_record_right",cond(D,X),cond(D,R(A)),topology="novel")
                add("cond_report_neg",cond(Q(E),N(B)),topology="novel")
                add("cond_nested_right",cond(N(A),cond(B,R(C))),topology="novel")
            # OOD: lexical head correct, object outside the licensed frame.
            lex=[("a","passagem"),("o","cadastro"),("a","vistoria"),("a","remessa")];verbs=(v1,v2,v3,v4)
            shift=2 if split=="test" else 3 if split=="calibration" else 1
            for z,verb in enumerate(verbs):
                det,obj=lex[(z+shift)%4];unknown=NOVEL_OBJECTS[split][z]
                for name,foil in (("wrong_pair",f"{verb} {det} {obj} no {venue}"),("unseen_object",f"{verb} a {unknown} no {venue}")):
                    w=foil.split();rs=[]
                    if z%2:
                        k=len(w)+1;w+=["depois"]+a.split();rs.append((k,len(w),"event"))
                    emit(name+str(z),w,rs,[],"foil_pair" if name=="wrong_pair" else "foil_object")
            emit("easy",["resumo","de"]+b.split(),[(2,2+len(b.split()),"event")],[],"easy")
    aliases=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    for k,split in enumerate(FAMILIES):
        A=leaf(aliases[8+k]["phrase"]);B=leaf(aliases[36+k]["phrase"])
        s=cond(unary("report","relatou que",A),unary("negate","não",B))
        w,rs,g=render(s);text=" ".join(w)
        if text in seen:raise ValueError("Duplicate control "+text)
        seen.add(text);rows.append({"id":split+"_declared","group":split+"_declared","split":split,"text":text,
             "roles":rs,"gold":[g],"topology":"control","declared_control":True})
    (OUT/"sentences.json").write_text(json.dumps({"schema":1,"origin":"authored E-027 compositional lexical frame contrasts","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for s in FAMILIES:
        q=[r for r in rows if r["split"]==s];print(s,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))
if __name__=="__main__":main()
