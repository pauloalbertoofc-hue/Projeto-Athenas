"""E-021 authored operator markers, rendered trees/spans and independent trace gold.
No Athenas code imported; no parser or learned model used to label cases.
"""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/event_pt_v2"))
from build_corpus import TEMPLATES, ARITIES, EFFECTS, noun_for, normalize

LABELS=("negate","report","intend","possible","unsupported")
SPLITS=("train","validation","marker_calibration","tree_calibration","test")
M={
"train":{
"negate":["não","é falso que","é falso dizer que","era falso que","é incorreto dizer que","era incorreto dizer que","não é verdade que","não ocorreu que","não aconteceu que","é inverídico que"],
"report":["relatou que","disse que","relatavam que","informou que","informava que","noticiou que","alegou que","declarou que","contou que","comunicava que"],
"intend":["planejou","pretendeu","planejava","pretendiam","desejou","desejavam","cogitou","tencionava","almejava","projetou"],
"possible":["talvez","é possível que","era possível que","provavelmente","possivelmente","aparentemente","presumivelmente","pode ocorrer que","há chance de que","é plausível que"],
"unsupported":["relatório de","planejamento de","registro de","possibilidade de","por que","qual é","quem","certamente","de fato","quando"]},
"validation":{
"negate":["foi falso que","não foi verdade que","era inverídico que","foi incorreto dizer que"],
"report":["relatara que","informaram que","noticiava que","disseram que"],
"intend":["planejaram","pretendia","desejava","cogitavam"],
"possible":["foi possível que","provavelmente até","possivelmente mesmo","era plausível que"],
"unsupported":["relatórios do","planejamentos de","qual seria","certificado de"]},
"marker_calibration":{
"negate":["é falsa a alegação de que","não era verdade que","é incorreta a alegação de que","não procede que"],
"report":["declaravam que","contaram que","comunicou que","alegavam que"],
"intend":["pretendera","planejavam","cogitava","tencionou"],
"possible":["é provável que","aparentemente até","presumira que","há possibilidade de que"],
"unsupported":["relato do","projeto de","como","onde"]},
"tree_calibration":{
"negate":["é falsa a afirmação de que","não foi o caso que","era falso dizer que","é incorreto afirmar que"],
"report":["relataram que","declarara que","noticiaram que","informara que"],
"intend":["pretenderam","desejara","almejou","projetava"],
"possible":["muito provavelmente","muito possivelmente","é presumível que","poderia ocorrer que"],
"unsupported":["relatório da","planejamento do","em qual","é certo que"]},
"test":{
"negate":["não verificou que","é falsa a proposição de que","era incorreto afirmar que","foi inverídico que","é mentira que"],
"report":["alegaram que","comunicaram que","noticiara que","informavam que","testemunhou que"],
"intend":["planejara","desejaram","pretendiam realizar","cogitaram","ambicionou"],
"possible":["hipoteticamente","é concebível que","talvez ainda","presumivelmente até","provavelmente mesmo"],
"unsupported":["relato de","planejamento da","qual foi","com certeza","inventário de"]}
}
# "não verificou que" is absence of verification, not event negation; avoid
# claiming equivalence. Use an unambiguous denial construction.
M["test"]["negate"][0]="não é verdadeiro que"
# "presumira que" is uncertain by the operational taxonomy, not verification.

NOVEL={
"tree_calibration":{
"access":["a credencial do cais fluvial","a autorização do celeiro"],
"reserve":["a reserva do refeitório","a marcação do anfiteatro leste"],
"ready":["a preparação da recepção","o preparo da solenidade"],
"trained":["a formação em cartografia","a certificação de topografia"]},
"test":{
"access":["a licença do relato","a permissão do mirante"],
"reserve":["a reserva da reportagem","a marcação do coreto"],
"ready":["o preparo do boletim","a preparação da cavalgada"],
"trained":["a formação em jornalismo","a capacitação em encadernação"]}
}


def event(phrase,p,e):return ("event",phrase,p,e)
def unary(k,m,x):return (k,m,x)
def then(a,b):return ("then",a,b)
def cond(a,b):return ("condition",a,b)


def render(spec):
    tokens=[];leaves=[]
    def emit(s):
        start=len(tokens);kind=s[0];phrase=marker=None;children=[]
        if kind=="event":
            _,phrase,p,e=s;tokens.extend(["[",*phrase.split(),"]"])
            leaves.append({"span":[start,len(tokens)],"phrase":phrase,"predicate":p,"effect":e})
        elif kind in LABELS[:-1]:
            _,marker,child=s;tokens.extend([*marker.split(),"("]);children.append(emit(child));tokens.append(")")
        elif kind=="then":
            tokens.append("(");children.append(emit(s[1]));tokens.extend([")","depois","("]);children.append(emit(s[2]));tokens.append(")")
        elif kind=="condition":
            tokens.extend(["se","("]);children.append(emit(s[1]));tokens.extend([")","então","("]);children.append(emit(s[2]));tokens.append(")")
        else:raise ValueError(s)
        return {"kind":kind,"span":[start,len(tokens)],"phrase":phrase,"marker":marker,"children":children}
    tree=emit(spec)
    return " ".join(tokens),tree,leaves


def gold(tree,leaves,a,initial):
    if any(x["predicate"] is None for x in leaves):return None,None
    state={p:initial.get(p,"unknown") for p in ARITIES if ARITIES[p]==a};trace=[];by={tuple(x["span"]):x for x in leaves}
    def visit(n,blockers):
        k=n["kind"]
        if k=="event":
            l=by[tuple(n["span"])];p=l["predicate"];before=state[p]
            after=before if blockers else l["effect"];state[p]=after
            trace.append({"leaf_span":n["span"],"event":n["phrase"],"predicate":p,"effect":l["effect"],"before":before,
                "after":after,"applied":not blockers,"blocked_by":list(blockers)})
        elif k=="then":
            for c in n["children"]:visit(c,blockers)
        elif k=="condition":
            for c,branch in zip(n["children"],("antecedent","consequent")):
                visit(c,(*blockers,{"operator":"condition","span":n["span"],"branch":branch}))
        else:
            visit(n["children"][0],(*blockers,{"operator":k,"span":n["span"],"marker":n["marker"]}))
    visit(tree,());return dict(sorted(state.items())),trace


def main():
    markers=[];seen=set()
    for split in SPLITS:
        for k in LABELS:
            for i,m in enumerate(M[split][k]):
                n=normalize(m)
                if n in seen or len(m.split())>6 or any(w in ("se","depois","então") for w in m.split()):raise ValueError(("marker",m))
                seen.add(n);markers.append({"id":f"{split}_{k}_{i}","split":split,"label":k,"text":m})
    grammar=json.loads((ROOT/"examples/operators/grammar.json").read_text())
    declared={a["phrase"]:a["operator"] for a in grammar["aliases"]}
    if any(m not in M["train"][k] for m,k in declared.items()):raise ValueError("Declared markers outside treino")
    contract=json.loads((ROOT/"examples/temporal/contract.json").read_text())
    aliases={}
    for r in contract["aliases"]:aliases.setdefault((r["predicate"],r["effect"]),[]).append(r["phrase"])
    hist={(r["arity"],normalize(r["phrase"])) for r in contract["aliases"]}
    for folder in (ROOT/"data").iterdir():
        if folder==OUT or not folder.is_dir() or folder.name=="synthetic_pt_v1":continue
        for f in folder.glob("*.json"):
            for r in json.loads(f.read_text()).get("rows",[]):
                t=r.get("text",r.get("phrase"));a=r.get("arity",r.get("target",{}).get("arity"))
                if isinstance(t,str):hist.add((a,normalize(t)))
    seqseen=set();novel_seen=set()
    for split in ("tree_calibration","test"):
        rows=[]
        for p,a in ARITIES.items():
            other=next(k for k in ARITIES if ARITIES[k]==a and k!=p)
            for j in range(len(M[split]["negate"])):
                group=f"{split}_{p}_{j}";initial={p:("inactive" if j%2 else "active")}
                # Every other family uses new leaves not seen in historical data.
                nov=j in (1,3)
                if nov:
                    noun=NOVEL[split][p][j//2];idx=(j+(2 if split=="test" else 0))%5
                    leaf=[]
                    for e,(fin,inf) in zip(EFFECTS,TEMPLATES[p][idx]):
                        t=noun_for(fin,noun);key=(a,normalize(t))
                        if key in hist or key in novel_seen:raise ValueError(("novel leaf leakage",key))
                        novel_seen.add(key);leaf.append(event(t,p,e))
                    A,B,C=leaf
                else:
                    # test uses a different declared surface for pure-declared controls.
                    i=(j+(1 if split=="test" else 0))
                    A,B,C=(event(aliases[p,e][i%len(aliases[p,e])],p,e) for e in EFFECTS)
                O=event(aliases[other,"active"][0],other,"active")
                n,r,i,q,u=(M[split][k][j] for k in LABELS)
                N=lambda x:unary("negate",n,x);R=lambda x:unary("report",r,x)
                I=lambda x:unary("intend",i,x);P=lambda x:unary("possible",q,x)
                def add(name,spec,pair=None):
                    text,tree,leaves=render(spec);terminal,trace=gold(tree,leaves,a,initial);key=(a,normalize(text),tuple(sorted(initial.items())))
                    if key in seqseen:raise ValueError(("duplicate tree",group,name,key))
                    seqseen.add(key)
                    rows.append({"id":group+"_"+name,"split":split,"group":group,"pair":group+"_"+pair if pair else None,
                        "text":text,"arity":a,"initial":initial,"novel_leaves":nov,"expected_tree":tree,"leaves":leaves,
                        "expected_terminal":terminal,"expected_trace":trace})
                def reject(name,text):
                    key=(a,normalize(text),tuple(sorted(initial.items())))
                    if key in seqseen:raise ValueError(("duplicate invalid",group,name))
                    seqseen.add(key);rows.append({"id":group+"_"+name,"split":split,"group":group,"pair":None,"text":text,
                        "arity":a,"initial":initial,"novel_leaves":nov,"expected_tree":None,"leaves":[],
                        "expected_terminal":None,"expected_trace":None})
                add("neg_report",N(R(A)),"nest");add("report_neg",R(N(A)),"nest")
                add("report_whole",R(then(A,B)),"attach_report");add("report_left",then(R(A),B),"attach_report")
                add("intend_whole",I(then(B,O)),"attach_intend");add("intend_left",then(I(B),O),"attach_intend")
                add("possible_whole",P(then(C,A)),"attach_possible");add("possible_left",then(P(C),A),"attach_possible")
                if split=="test":
                    add("conditional_then",then(cond(A,B),R(N(O))),"new_topology")
                    add("conditional_outer",cond(then(A,B),R(N(O))),"new_topology")
                else:
                    add("conditional",cond(N(A),P(B)))
                    add("mixed_then",then(cond(A,B),O))
                # Pure declared operator control (using distinct declared/event surfaces).
                add("declared_only",then(unary("report","relatou que",A),O))
                add("unbound_leaf",then(unary("negate","não",event("zzqzx",None,None)),A))
                reject("unsupported_marker",u+" ( [ "+A[1]+" ] )")
                reject("missing_group",r+" [ "+A[1]+" ] depois [ "+B[1]+" ]")
                reject("unclosed",r+" ( [ "+A[1]+" ]")
                reject("trailing","[ "+A[1]+" ] [ "+B[1]+" ]")
        (OUT/(split+"_trees.json")).write_text(json.dumps({"schema":1,"origin":"E-021 render of authored trees and independent truth-withholding trace gold","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
        print(split,"trees",len(rows),"supported",sum(r["expected_tree"] is not None for r in rows),"semantic",sum(r["expected_terminal"] is not None for r in rows))
    (OUT/"markers.json").write_text(json.dumps({"schema":1,"origin":"E-021 authored operational marker labels, not free-language grammar","rows":markers},ensure_ascii=False,indent=2)+"\n")
    from collections import Counter
    print("markers",Counter(r["split"] for r in markers))

if __name__=="__main__":main()
