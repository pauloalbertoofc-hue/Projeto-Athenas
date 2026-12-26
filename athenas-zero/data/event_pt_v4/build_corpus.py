"""E-020 original contrast families for marker location and root transfer."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"data/event_pt_v2"))
from build_corpus import TEMPLATES, ARITIES, EFFECTS, noun_for, normalize, target

SPLITS=(("train",3),("validation",2),("event_calibration",2),("sequence_calibration",2),("test",3))
NOUNS={
"access":["a autorização da fábrica","a credencial do museu","a licença do cais","a permissão da usina","a credencial do teatro",
          "a autorização da estação","a licença da clínica","a credencial do quiosque","a permissão da garagem",
          "a credencial do aquário","a autorização da fazenda","a licença do relatório"],
"reserve":["a marcação do anfiteatro","a reserva do chalé","o agendamento do mercado","a reserva do jardim","a marcação da arena",
           "a reserva do barco","o agendamento da alfaiataria","a marcação da recepção","a reserva do camarote",
           "o agendamento da padaria","a reserva da hospedaria","a marcação do depoimento"],
"ready":["o preparo da procissão","a preparação da aula","os preparativos da feira","o preparo da ceia","a preparação do embarque",
         "os preparativos da inspeção","a preparação da assembleia","o preparo da mudança","os preparativos da gravação",
         "a preparação da formatura","o preparo da entrevista","os preparativos do testemunho"],
"trained":["a formação em marcenaria","a capacitação em serralheria","a certificação de costura","a habilitação em condução","a formação em bordado",
           "a capacitação em eletrônica","a certificação de tradução","a formação em óptica","a habilitação em prevenção",
           "a capacitação em estenografia","a certificação de radiodifusão","a formação em reportagem"]
}
# (marker, manually declared root family). Different exact strings per split.
# Reuse selected families across splits, with an entire held-out root family
# per modality in the second test group per predicate.
MARKERS={
"train":[(("planejou","planejar"),("segundo relatórios","segundo"),("provavelmente","provavel")),
         (("desejava","desejar"),("conforme relatos","conforme"),("aparentemente","aparente")),
         (("pretendeu","pretender"),("segundo notícias","segundo"),("possivelmente","possivel"))],
"validation":[(("planejava","planejar"),("segundo testemunhos","segundo"),("provavelmente até","provavel")),
              (("desejou","desejar"),("conforme informes","conforme"),("aparentemente mesmo","aparente"))],
"event_calibration":[(("pretendia","pretender"),("segundo apontamentos","segundo"),("possivelmente até","possivel")),
                     (("cogitou","cogitar"),("pelos informes","pelos"),("presumivelmente","presumir"))],
"sequence_calibration":[(("desejara","desejar"),("segundo registros","segundo"),("aparentemente até","aparente")),
                        (("pretendera","pretender"),("conforme documentos","conforme"),("possivelmente mesmo","possivel"))],
"test":[(("planejavam","planejar"),("segundo boletins","segundo"),("muito provavelmente","provavel")),
        (("almejou","almejar"),("consoante depoimentos","consoante"),("hipoteticamente","hipotese")),
        (("desejavam","desejar"),("conforme testemunhas","conforme"),("muito possivelmente","possivel"))]
}
VARIANTS=("finite","infinitive","intention_prefix","attributed_prefix","attributed_internal","attributed_suffix",
          "uncertain_prefix","uncertain_internal","uncertain_suffix")

def place(f,marker,where):
    w=f.split()
    if where=="prefix":return marker+" "+f
    if where=="suffix":return f+" "+marker
    if where=="internal":return w[0]+" "+marker+" "+" ".join(w[1:])
    raise ValueError(where)


def main():
    historical=set()
    for name in ("semantic_pt_v1","semantic_pt_v2","semantic_pt_v3","temporal_pt_v1","event_pt_v1","event_pt_v2","event_pt_v3"):
        for path in (ROOT/"data"/name).glob("*.json"):
            for r in json.loads(path.read_text()).get("rows",[]):
                t=r.get("text",r.get("phrase"));a=r.get("arity",r.get("target",{}).get("arity"))
                if isinstance(t,str):historical.add((a,normalize(t)))
    contract=json.loads((ROOT/"examples/temporal/contract.json").read_text())
    historical.update((r["arity"],normalize(r["phrase"])) for r in contract["aliases"])
    markers={};train_roots={root for group in MARKERS["train"] for marker,root in group}
    for split,gs in MARKERS.items():
        for g in gs:
            for marker,root in g:
                if markers.setdefault(marker,split)!=split:raise ValueError("Marker leakage")
                if split=="test" and (root not in train_roots)!=(g==gs[1]):raise ValueError("Novel root assignment")
    rows=[];groups={};seen=set();stress=[]
    for p,nouns in NOUNS.items():
        a=ARITIES[p];offset=0
        for split,count in SPLITS:
            for j,noun in enumerate(nouns[offset:offset+count]):
                gi=offset+j;group=f"{split}_{p}_{j:02d}";members=[]
                mods=MARKERS[split][j]
                for e,(finite,inf) in zip(EFFECTS,TEMPLATES[p][gi%len(TEMPLATES[p])]):
                    f=noun_for(finite,noun);i=noun_for(inf,noun)
                    variants=[("finite",f,"asserted","","","none"),("infinitive",i,"asserted","","","none")]
                    im,ir=mods[0];variants.append(("intention_prefix",im+" "+i,"intention",im,ir,"prefix"))
                    for category,(marker,root) in zip(("attributed","uncertain"),mods[1:]):
                        for where in ("prefix","internal","suffix"):
                            variants.append((category+"_"+where,place(f,marker,where),category,marker,root,where))
                    family={}
                    for variant,text,mod,marker,root,where in variants:
                        key=(a,normalize(text))
                        if key in seen or key in historical or len(text.split())>8 or len(text)>100:raise ValueError((group,variant,key))
                        seen.add(key)
                        r={"id":f"{group}_{e}_{variant}","split":split,"group":group,"family_effect":e,"variant":variant,
                           "text":text,"modality":mod,"marker":marker,"root_family":root,"position":where,
                           "novel_root":bool(root and root not in train_roots),"lexical_collision_group":split=="test" and j==2,
                           "target":target(a,p,e) if mod=="asserted" else target(a,None,None)}
                        rows.append(r);family[variant]=r
                    # Additional test-only stacked qualifiers with a mixed gold
                    # label (non-asserted for event evaluation, no four-way gold).
                    if split=="test" and e=="active":
                        for marker in ("quiçá","talvez"):
                            text=marker+" "+f+" "+mods[1][0];key=(a,normalize(text))
                            if key in historical or key in seen or len(text.split())>8:raise ValueError(("stress",key))
                            seen.add(key);stress.append({"id":f"{group}_stack_{len(stress)}","split":"stress","group":group,
                                "family_effect":e,"variant":"stacked","text":text,"modality":"mixed",
                                "marker":marker+" | "+mods[1][0],"root_family":"","position":"stacked",
                                "novel_root":False,"lexical_collision_group":j==2,"target":target(a,None,None)})
                    members.append(family)
                groups[group]=members
            offset+=count
    anchors={}
    for r in json.loads((ROOT/"data/event_pt_v1/events.json").read_text())["rows"]:
        t=r["target"]
        if r["anchor"] and r["split"]=="train":anchors.setdefault((t["predicate"],t["effect"]),r)
    seq=[];ss=set()
    for group,(on,off,lost) in groups.items():
        split=on["finite"]["split"]
        if split not in ("validation","sequence_calibration","test"):continue
        p=on["finite"]["target"]["predicate"];a=ARITIES[p]
        def add(name,surface,order,connector,negated=()):
            g=group+"_"+name
            text=connector.join(("não " if i in negated else "")+r["text"] for i,r in enumerate(surface))
            key=(a,normalize(text))
            if key in historical or key in ss:raise ValueError(("sequence duplicate",key))
            ss.add(key);terminal={q:"unknown" for q in ARITIES if ARITIES[q]==a};trace=[]
            positions=[]
            for i in order:
                t=surface[i]["target"];q=t["predicate"]
                if q is None:terminal=None;trace=None;positions.append(surface[i]["position"]);break
                before=terminal[q];after=before if i in negated else t["effect"];terminal[q]=after
                trace.append({"surface_index":i,"predicate":q,"effect":t["effect"],"negated":i in negated,"before":before,"after":after})
            seq.append({"id":f"{g}_{len(seq)}","split":split,"group":g,"text":text,"arity":a,"initial":{},
                       "parts":[r["id"] for r in surface],"order":order,"negated":list(negated),
                       "ood_position":positions[0] if positions else "none","expected_terminal":terminal,"expected_trace":trace})
        # Six matched pairs spanning positions and both modality classes.
        for k,(category,where) in enumerate((c,w) for c in ("attributed","uncertain") for w in ("prefix","internal","suffix")):
            variant=category+"_"+where
            # Distinct connectors/effect combinations keep positive partners unique.
            first=(on,lost)[k//3]["finite"];con=(" depois "," em seguida "," então ")[k%3]
            add(variant,[first,off["finite"]],[0,1],con)
            add(variant,[first,off[variant]],[0,1],con)
        add("intention",[anchors[p,"active"],lost["intention_prefix"]],[0,1]," depois ")
        add("intention",[anchors[p,"active"],lost["finite"]],[0,1]," depois ")
        add("negative",[on["finite"],off["finite"]],[0,1]," depois ",negated=(1,))
        add("negative",[on["finite"],off["finite"]],[0,1]," depois ",negated=(0,))
        add("reverse",[off["finite"],on["infinitive"]],[1,0]," depois de ")
        add("reverse",[off["finite"],on["infinitive"]],[0,1]," antes de ")
    for name,data in (("events",rows),("stacked_stress",stress),("sequences",seq)):
        (OUT/(name+".json")).write_text(json.dumps({"schema":1,"origin":"E-020 synthetic scope location/marker-root contrasts, gold declared independently","rows":data},ensure_ascii=False,indent=2)+"\n")
    from collections import Counter
    print("events",Counter(r["split"] for r in rows),"stacked",len(stress),"seq",Counter(r["split"] for r in seq))

if __name__=="__main__":main()
