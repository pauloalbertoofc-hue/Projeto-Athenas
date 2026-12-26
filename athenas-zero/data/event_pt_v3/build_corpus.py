"""E-019 synthetic original prefix modality families; gold independent of the models."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
# Reuse fixed event verb constructions, not the former evaluation phrases/labels.
sys.path.insert(0,str(ROOT/"data/event_pt_v2"))
from build_corpus import TEMPLATES, ARITIES, EFFECTS, noun_for, normalize, target

SPLITS=(("train",4),("validation",2),("event_calibration",2),("sequence_calibration",2),("test",3))
NOUNS={
"access":["a licença da torre","a autorização da estufa","a credencial da recepção","a permissão do viveiro",
          "a autorização da garagem","a licença da guarita","a credencial da portaria","a permissão do ateliê",
          "a autorização da câmara","a licença do hangar","a credencial da cantina","a permissão da fundição","a autorização da doca"],
"reserve":["a reserva da pousada","o agendamento da barbearia","a marcação da quadra","a reserva da suíte",
           "a marcação da churrasqueira","o agendamento da cantina","a reserva da sala","a marcação da varanda",
           "o agendamento da piscina","a reserva da mesa","a marcação do consultório","a reserva da barraca","o agendamento da estufa"],
"ready":["o preparo da feira","a preparação da mostra","os preparativos da viagem","a preparação da coleta",
         "o preparo da colheita","a preparação da banca","os preparativos da visita","o preparo da triagem",
         "a preparação da ronda","os preparativos da exposição","o preparo da conferência","a preparação da oficina","os preparativos da palestra"],
"trained":["a formação em cerâmica","a capacitação em cerimonial","a certificação de pintura","a habilitação em costura",
           "a formação em carpintaria","a capacitação em jardinagem","a certificação de montagem","a habilitação em triagem",
           "a formação em tradução","a capacitação em cerâmica","a certificação de refrigeração","a habilitação em marcenaria","a formação em fotografia"]
}
# Exact marker forms do not cross partitions; some roots recur while others
# are held out. These are construction annotations, never a production lexicon.
MARKERS={
"train":{
    "intention":("planejou","pretendeu","desejava","cogitava"),
    "attributed":("relatava que","alegava que","noticiava que","informava que"),
    "uncertain":("provavelmente","possivelmente","aparentemente","talvez")},
"validation":{
    "intention":("planejava","pretendia","tencionou"),
    "attributed":("relatou que","alegou que","declarou que"),
    "uncertain":("provavelmente mesmo","possivelmente até","supostamente")},
"event_calibration":{
    "intention":("planejara","desejou","cogitou"),
    "attributed":("noticiou que","informou que","afirmou que"),
    "uncertain":("aparentemente mesmo","presumivelmente","alegadamente")},
"sequence_calibration":{
    "intention":("pretendera","desejara","considerou"),
    "attributed":("informara que","relataram que","declarara que"),
    "uncertain":("possivelmente mesmo","ao que parece","presumiu que")},
"test":{
    "intention":("planejavam","desejavam","resolveu cogitar"),
    "attributed":("alegaram que","noticiaram que","comunicou que"),
    "uncertain":("aparentava que","presumiam que","quiçá")}
}

def main():
    historical=set()
    for name in ("semantic_pt_v1","semantic_pt_v2","semantic_pt_v3","temporal_pt_v1","event_pt_v1","event_pt_v2"):
        for path in (ROOT/"data"/name).glob("*.json"):
            for r in json.loads(path.read_text()).get("rows",[]):
                text=r.get("text",r.get("phrase"));a=r.get("arity",r.get("target",{}).get("arity"))
                if isinstance(text,str):historical.add((a,normalize(text)))
    contract=json.loads((ROOT/"examples/temporal/contract.json").read_text())
    historical.update((r["arity"],normalize(r["phrase"])) for r in contract["aliases"])
    markers={}
    for split,ms in MARKERS.items():
        for m in (x for group in ms.values() for x in group):
            if m in markers:raise ValueError("Repeated marker: "+m)
            markers[m]=split
    rows=[];groups={};seen=set();stress=[]
    for p,nouns in NOUNS.items():
        a=ARITIES[p];offset=0
        for split,count in SPLITS:
            for j,noun in enumerate(nouns[offset:offset+count]):
                gi=offset+j;group=f"{split}_{p}_{j:02d}";members=[]
                for k,(e,(finite,inf)) in enumerate(zip(EFFECTS,TEMPLATES[p][gi%len(TEMPLATES[p])])):
                    f=noun_for(finite,noun);i=noun_for(inf,noun)
                    variants=[("finite",f,"asserted",""),("infinitive",i,"asserted","")]
                    for mod,ms in MARKERS[split].items():
                        m=ms[(j+k)%len(ms)]
                        variants.append((mod,m+" "+(i if mod=="intention" else f),mod,m))
                    family=[]
                    for variant,text,mod,marker in variants:
                        key=(a,normalize(text))
                        if key in historical or key in seen or len(text.split())>8 or len(text)>100:
                            raise ValueError((split,group,variant,key,len(text.split())))
                        seen.add(key)
                        r={"id":f"{group}_{e}_{variant}","split":split,"group":group,"family_effect":e,
                           "variant":variant,"text":text,"modality":mod,"marker":marker,
                           "target":target(a,p,e) if mod=="asserted" else target(a,None,None)}
                        rows.append(r);family.append(r)
                    if split=="test":
                        for marker in ("supostamente","segundo relatos"):
                            text=f+" "+marker;key=(a,normalize(text))
                            if key in historical or key in seen or len(text.split())>8:raise ValueError(("stress",key))
                            seen.add(key);stress.append({"id":f"{group}_{e}_suffix_{len(stress)}","split":"stress","group":group,
                             "family_effect":e,"variant":"suffix","text":text,"modality":"uncertain" if marker=="supostamente" else "attributed",
                             "marker":marker,"target":target(a,None,None)})
                    members.append(family)
                groups[group]=members
            offset+=count
    anchors={}
    for r in json.loads((ROOT/"data/event_pt_v1/events.json").read_text())["rows"]:
        t=r["target"]
        if r["anchor"] and r["split"]=="train":anchors.setdefault((t["predicate"],t["effect"]),r)
    seq=[];ss=set()
    for group,m in groups.items():
        split=m[0][0]["split"]
        if split not in ("validation","sequence_calibration","test"):continue
        on,off,lost=m;p=on[0]["target"]["predicate"];a=ARITIES[p]
        def add(name,surface,order,connector,negated=()):
            g=group+"_"+name
            text=connector.join(("não " if i in negated else "")+r["text"] for i,r in enumerate(surface))
            key=(a,normalize(text))
            if key in historical or key in ss:raise ValueError(("sequence duplicate",key))
            ss.add(key);terminal={q:"unknown" for q in ARITIES if ARITIES[q]==a};trace=[]
            for i in order:
                t=surface[i]["target"];q=t["predicate"]
                if q is None:terminal=None;trace=None;break
                before=terminal[q];after=before if i in negated else t["effect"];terminal[q]=after
                trace.append({"surface_index":i,"predicate":q,"effect":t["effect"],"negated":i in negated,"before":before,"after":after})
            seq.append({"id":f"{g}_{len(seq)}","split":split,"group":g,"text":text,"arity":a,"initial":{},
                        "parts":[r["id"] for r in surface],"order":order,"negated":list(negated),
                        "expected_terminal":terminal,"expected_trace":trace})
        for k,category in enumerate(("intention","attributed","uncertain"),2):
            add(category,[on[0],off[0]],[0,1],(" depois "," então "," em seguida ")[k-2])
            add(category,[on[0],off[k]],[0,1],(" depois "," então "," em seguida ")[k-2])
        add("reverse",[off[0],on[0]],[0,1]," depois ")
        add("reverse",[on[0],off[1]],[1,0]," depois de ")
        add("unknown",[on[0],lost[0]],[0,1]," então ")
        add("unknown",[lost[0],on[0]],[0,1]," então ")
        add("negation",[on[0],off[0]],[0,1]," depois ",negated=(1,))
        add("negation",[on[0],off[0]],[0,1]," depois ",negated=(0,))
        add("first_modal",[lost[2],on[0]],[0,1]," depois ")
        add("first_modal",[lost[0],on[0]],[0,1]," depois ")
        add("anchor",[anchors[p,"active"],lost[4]],[0,1]," depois ")
        add("anchor",[anchors[p,"active"],lost[0]],[0,1]," depois ")
    for name,data in (("events",rows),("suffix_stress",stress),("sequences",seq)):
        (OUT/(name+".json")).write_text(json.dumps({"schema":1,"origin":"E-019 synthetic manually declared modality contrasts and compositional gold","rows":data},ensure_ascii=False,indent=2)+"\n")
    from collections import Counter
    print("Events",Counter(r["split"] for r in rows),"stress",len(stress),"sequences",Counter(r["split"] for r in seq))

if __name__=="__main__":main()
