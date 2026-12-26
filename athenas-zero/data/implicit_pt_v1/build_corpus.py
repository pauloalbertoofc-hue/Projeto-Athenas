"""E-022 controlled flat sentences, independently authored sets of parse trees.
No parser/model imported. Lexical sources retained from disjoint E-018/E-021 splits.
"""
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
OPS=("negate","report","intend","possible")
SPLITS={"train":("train","train"),"validation":("validation","validation"),
        "calibration":("sequence_calibration","tree_calibration"),"test":("test","test")}


def leaf(phrase):return ("event",phrase)
def unary(kind,marker,x):return (kind,marker,x)
def then(a,b):return ("then",a,b)
def cond(a,b):return ("condition",a,b)


def render(spec):
    words=[];roles=[]
    def put(phrase,role):
        i=len(words);words.extend(phrase.split());roles.append([i,len(words),role])
    def visit(s):
        i=len(words);kind=s[0];children=[]
        if kind=="event":put(s[1],kind)
        elif kind in OPS:
            put(s[1],kind);children=[visit(s[2])]
        elif kind=="then":
            children.append(visit(s[1]));words.append("depois");children.append(visit(s[2]))
        elif kind=="condition":
            words.append("se");children.append(visit(s[1]));words.append("então");children.append(visit(s[2]))
        else:raise ValueError(s)
        return f"{kind}:{i}:{len(words)}"+("("+",".join(children)+")" if children else "")
    sig=visit(spec)
    return words,roles,sig


def main():
    event=json.loads((ROOT/"data/event_pt_v2/events.json").read_text())["rows"]
    markers=json.loads((ROOT/"data/operator_pt_v1/markers.json").read_text())["rows"]
    declared=json.loads((ROOT/"examples/temporal/contract.json").read_text())["aliases"]
    grammar=json.loads((ROOT/"examples/operators/grammar.json").read_text())["aliases"]
    declared_phrases={r["phrase"] for r in (*declared,*grammar)}
    seen=set();sources={};rows=[]
    for split,(es,ms) in SPLITS.items():
        pools={k:[r["text"] for r in markers if r["split"]==ms and r["label"]==k] for k in (*OPS,"unsupported")}
        events=[r["text"] for r in event if r["split"]==es and r["variant"]=="finite" and r["target"]["predicate"] is not None]
        # Interleave predicates deterministically to avoid only same-predicate sequences.
        events=events[::2]+events[1::2]
        assert len(events)%3==0
        for phrase in (*events,*(x for p in pools.values() for x in p)):
            if phrase in declared_phrases:continue
            if sources.setdefault(phrase,split)!=split:raise ValueError("Lexical partition leakage "+phrase)
        def record(group,name,words,roles,signatures,declared_control=False):
            text=" ".join(words)
            if text in seen:raise ValueError("Duplicate sentence "+text)
            seen.add(text);rows.append({"id":group+"_"+name,"split":split,"group":group,"text":text,"roles":roles,
                "gold":sorted(signatures),"declared_control":declared_control})
        def family(group,a,b,c,m,n,u,control=False):
            A,B,C=map(leaf,(a,b,c));M=lambda x:unary(*m,x);N=lambda x:unary(*n,x)
            def add(name,*specs):
                data=[render(spec) for spec in specs];words,roles,_=data[0]
                if any((w,r)!=(words,roles) for w,r,_ in data):raise ValueError("Inconsistent ambiguous yield")
                record(group,name,words,roles,[s for _,_,s in data],control)
            add("bare",A);add("unary",M(B));add("nested",M(N(C)))
            add("sequence",then(A,B))
            add("wide_or_narrow",M(then(A,B)),then(M(A),B))
            add("two_markers",M(then(B,N(C))),then(M(B),N(C)))
            add("three_events",then(then(A,B),C),then(A,then(B,C)))
            add("condition",cond(M(A),N(B)))
            add("condition_or_sequence",cond(A,then(B,C)),then(cond(A,B),C))
            add("antecedent_sequence",cond(then(B,C),A))
            if control:return
            aw,bw=a.split(),b.split();uw=u.split()
            record(group,"unsupported_marker",uw+aw,[[len(uw),len(uw)+len(aw),"event"]],[])
            record(group,"bad_leaf",m[1].split()+["zzqzx",str_word(group)],[[0,len(m[1].split()),m[0]]],[])
            record(group,"missing_separator",aw+bw,[[0,len(aw),"event"],[len(aw),len(aw)+len(bw),"event"]],[])
            record(group,"dangling",bw+["depois"],[[0,len(bw),"event"]],[])
        for j in range(len(events)//3):
            m=OPS[j%4];n=OPS[(j+1)%4]
            family(f"{split}_{j:02d}",*events[3*j:3*j+3],(m,pools[m][j%len(pools[m])]),
                   (n,pools[n][(j//2)%len(pools[n])]),pools["unsupported"][j%len(pools["unsupported"])])
        # Disjoint sentences using aliases already in the contract: explicit controls.
        offset=3*list(SPLITS).index(split)
        a,b,c=[r["phrase"] for r in declared[offset:offset+3]]
        family(split+"_declared",a,b,c,("report","relatou que"),("negate","não"),"",True)
    path=OUT/"sentences.json"
    path.write_text(json.dumps({"schema":1,"origin":"authored alternative sets from E-018 and E-021 held-out lexical partitions; not natural language gold","rows":rows},ensure_ascii=False,separators=(",",":"))+"\n")
    for split in SPLITS:
        q=[r for r in rows if r["split"]==split]
        print(split,len(q),Counter("ambiguous" if len(r["gold"])>1 else "unique" if r["gold"] else "ood" for r in q))


def str_word(group):
    return "zz"+''.join(chr(97+int(c)) if c.isdigit() else c for c in group if c!="_")+"zz"

if __name__=="__main__":main()
