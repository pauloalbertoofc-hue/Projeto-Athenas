"""Original E-018 contrast families. No model or parser imported."""
import json
import unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
SPLITS=(("train",6),("validation",3),("event_calibration",3),("sequence_calibration",3),("test",5))
# Distinct setting/nominal families per predicate. All three effects in every
# family refer to the same noun; contrast with unsupported modal variants.
NOUNS={
 "access":["a permissão do almoxarifado","a licença da galeria","a credencial do arquivo","a autorização do anexo","a passagem do depósito","a permissão do pavilhão",
           "a credencial da oficina","a licença do terraço","a permissão do mezanino",
           "a autorização do vestíbulo","a credencial do estúdio","a passagem do salão",
           "a licença da biblioteca","a autorização da cabine","a passagem do corredor",
           "a credencial do observatório","a permissão do saguão","a licença do auditório","a autorização do laboratório","a passagem do camarim"],
 "reserve":["a marcação do salão","a reserva da oficina","o agendamento do anexo","a reserva do pavilhão","a marcação do depósito","o agendamento da galeria",
            "a reserva do auditório","a marcação do estúdio","o agendamento do terraço",
            "a reserva do mezanino","o agendamento da cabine","a marcação do vestíbulo",
            "a reserva do camarim","a marcação da biblioteca","o agendamento do corredor",
            "a reserva do laboratório","a marcação do saguão","o agendamento do observatório","a reserva do arquivo","a marcação do almoxarifado"],
 "ready":["o preparo para recepção","a preparação de bancada","os preparativos do ensaio","a preparação de plantão","o preparo da equipe","os preparativos da sessão",
          "a preparação do turno","o preparo para atendimento","os preparativos da reunião",
          "o preparo para partida","a preparação para vistoria","os preparativos da oficina",
          "o preparo para abertura","a preparação do evento","os preparativos da cerimônia",
          "o preparo para exposição","a preparação de inventário","os preparativos do recital","a preparação do espetáculo","o preparo para auditoria"],
 "trained":["a capacitação em manutenção","a formação em arquivo","a certificação de atendimento","a habilitação de condução","a formação em inventário","a capacitação de recepção",
            "a certificação de inspeção","a capacitação de laboratório","a formação em logística",
            "a habilitação em suporte","a formação em secretariado","a certificação de soldagem",
            "a capacitação em atendimento","a formação em conservação","a habilitação de operador",
            "a certificação em instrumentação","a capacitação em almoxarifado","a formação em portaria","a habilitação em desenho","a certificação de auditoria"]
}
# Three separate effects, each tuple explicitly finite and infinitive.
TEMPLATES={
 "access":[(("conferiu","conferir"),("cassou","cassar"),("extraviou registro de","extraviar registro de")),
           (("revalidou","revalidar"),("suspendeu","suspender"),("perdeu comprovante de","perder comprovante de")),
           (("habilitou","habilitar"),("invalidou","invalidar"),("apagou dados de","apagar dados de")),
           (("restaurou","restaurar"),("revogou","revogar"),("extraviou prova de","extraviar prova de")),
           (("concedeu","conceder"),("interditou","interditar"),("perdeu registro de","perder registro de"))],
 "reserve":[(("efetivou","efetivar"),("anulou","anular"),("extraviou registro de","extraviar registro de")),
            (("formalizou","formalizar"),("suspendeu","suspender"),("perdeu comprovante de","perder comprovante de")),
            (("reativou","reativar"),("invalidou","invalidar"),("apagou dados de","apagar dados de")),
            (("homologou","homologar"),("cancelou","cancelar"),("extraviou prova de","extraviar prova de")),
            (("restaurou","restaurar"),("revogou","revogar"),("perdeu registro de","perder registro de"))],
 "ready":[(("finalizou","finalizar"),("interrompeu","interromper"),("extraviou registro de","extraviar registro de")),
          (("concluiu","concluir"),("abandonou","abandonar"),("perdeu comprovante de","perder comprovante de")),
          (("completou","completar"),("abortou","abortar"),("apagou dados de","apagar dados de")),
          (("terminou","terminar"),("desfez","desfazer"),("extraviou prova de","extraviar prova de")),
          (("restabeleceu","restabelecer"),("suspendeu","suspender"),("perdeu registro de","perder registro de"))],
 "trained":[(("certificou","certificar"),("invalidou","invalidar"),("extraviou registro de","extraviar registro de")),
            (("concluiu","concluir"),("revogou","revogar"),("perdeu comprovante de","perder comprovante de")),
            (("revalidou","revalidar"),("cassou","cassar"),("apagou dados de","apagar dados de")),
            (("renovou","renovar"),("anulou","anular"),("extraviou prova de","extraviar prova de")),
            (("restabeleceu","restabelecer"),("suspendeu","suspender"),("perdeu registro de","perder registro de"))]
}
ARITIES={"access":2,"reserve":2,"ready":1,"trained":1}
EFFECTS=("active","inactive","unknown")
MODALS={
 "train":(("alegou que","finite"),("planejou","inf"),("supostamente","finite"),("tentou","inf"),("pretendia","inf")),
 "validation":(("alegou que","finite"),("cogitou","inf"),("supostamente","finite")),
 "event_calibration":(("tentou","inf"),("disse que","finite"),("possivelmente","finite")),
 "sequence_calibration":(("planejou","inf"),("considerou","inf"),("alegou que","finite")),
 "test":(("pretendia","inf"),("relatou que","finite"),("supostamente","finite"),("desejou","inf"),("há rumores que","finite"))
}
# "há rumores que" and longer unknown phrases may exceed the 8-word
# segment bound. Use a compact marker in those contexts, predeclared.
def normalize(s):return " ".join(unicodedata.normalize("NFC",s).casefold().split())
def target(a,p,e):return {"arity":a,"predicate":p,"effect":e}
def noun_for(prefix,noun):
    # "de a" -> "da"; "de o" -> "do"; etc.
    if prefix.endswith(" de"):
        first,rest=noun.split(" ",1)
        return prefix[:-3]+" "+{"a":"da","o":"do","os":"dos","as":"das"}[first]+" "+rest
    return prefix+" "+noun

def main():
    hist=set()
    for i in (1,2,3):
        for r in json.loads((ROOT/f"data/semantic_pt_v{i}/corpus.json").read_text())["rows"]:
            hist.add((r["arity"],normalize(r["phrase"])))
    for r in json.loads((ROOT/"data/temporal_pt_v1/corpus.json").read_text())["rows"]:hist.add((r["arity"],normalize(r["text"])))
    old=json.loads((ROOT/"data/event_pt_v1/events.json").read_text())["rows"]
    for r in old:hist.add((r["target"]["arity"],normalize(r["text"])))
    for r in json.loads((ROOT/"data/event_pt_v1/sequences.json").read_text())["rows"]:hist.add((r["arity"],normalize(r["text"])))
    rows=[];groups={};seen=set()
    for p,nouns in NOUNS.items():
        a=ARITIES[p];offset=0
        for split,count in SPLITS:
            for j,noun in enumerate(nouns[offset:offset+count]):
                gi=offset+j;group=f"{split}_{p}_{j:02d}"
                templates=TEMPLATES[p][gi%len(TEMPLATES[p])]
                members=[]
                for k,(effect,(finite,inf)) in enumerate(zip(EFFECTS,templates)):
                    f=noun_for(finite,noun);i=noun_for(inf,noun)
                    marker,mode=MODALS[split][(j+k)%len(MODALS[split])]
                    modal=marker+" "+(f if mode=="finite" else i)
                    if len(modal.split())>8:modal=("supostamente" if split=="train" else "possivelmente")+" "+f
                    trio=[]
                    for variant,text,label in (("finite",f,target(a,p,effect)),("infinitive",i,target(a,p,effect)),("modal",modal,target(a,None,None))):
                        key=(a,normalize(text))
                        if key in seen or key in hist or len(text.split())>8 or len(text)>100:
                            raise ValueError(("duplicate/limit",key,text))
                        seen.add(key)
                        r={"id":f"{group}_{effect}_{variant}","split":split,"group":group,"text":text,
                           "target":label,"family_effect":effect,"variant":variant}
                        rows.append(r);trio.append(r)
                    members.append(trio)
                groups[group]=members
            offset+=count
    (OUT/"events.json").write_text(json.dumps({"schema":1,"origin":"E-018 original synthetic paired occurrence/effect families. No model or parser used for gold.","rows":rows},ensure_ascii=False,indent=2)+"\n")
    anchors={}
    for r in old:
        t=r["target"]
        if r["anchor"] and r["split"]=="train":
            anchors.setdefault((t["predicate"],t["effect"]),r)
    seq=[];seen_seq=set()
    for group,members in groups.items():
        split=members[0][0]["split"]
        if split not in ("validation","sequence_calibration","test"):continue
        on,off,lost=members;p=on[0]["target"]["predicate"];a=ARITIES[p];other=next(q for q in ARITIES if ARITIES[q]==a and q!=p)
        def add(name,surface,order,connector,negated=(),initial=None):
            group_id=group+"_"+name;initial=initial or {}
            text=connector.join(("não " if i in negated else "")+r["text"] for i,r in enumerate(surface))
            key=(a,normalize(text),tuple(sorted(initial.items())))
            if key in seen_seq or key[:2] in hist:raise ValueError(("sequence duplicate",key))
            seen_seq.add(key);terminal={q:initial.get(q,"unknown") for q in ARITIES if ARITIES[q]==a};trace=[]
            for i in order:
                t=surface[i]["target"];q=t["predicate"]
                if q is None:terminal=None;trace=None;break
                before=terminal[q];after=before if i in negated else t["effect"]
                terminal[q]=after
                trace.append({"surface_index":i,"predicate":q,"effect":t["effect"],"negated":i in negated,"before":before,"after":after})
            seq.append({"id":f"{group_id}_{sum(x['group']==group_id for x in seq):02d}","split":split,"group":group_id,
                        "arity":a,"text":text,"initial":initial,"parts":[r["id"] for r in surface],"order":order,
                        "negated":list(negated),"expected_terminal":terminal,"expected_trace":trace})
        add("reversal",[on[0],off[0]],[0,1]," depois ")
        add("reversal",[off[0],on[0]],[0,1]," depois ")
        add("retrospection",[on[0],off[1]],[0,1]," antes de ")
        add("retrospection",[on[0],off[1]],[1,0]," depois de ")
        add("unknown",[on[0],lost[0]],[0,1]," então ")
        add("unknown",[lost[0],on[0]],[0,1]," então ")
        add("negation",[on[0],off[0]],[0,1]," em seguida ",negated=(1,))
        add("negation",[on[0],off[0]],[0,1]," em seguida ",negated=(0,))
        add("multi",[anchors[other,"active"],on[0],off[0]],[0,1,2]," e depois ")
        add("multi",[anchors[other,"active"],off[0],on[0]],[0,1,2]," e depois ")
        # Minimal contrast: the same event at the end as asserted or modal.
        add("modal",[on[0],off[0]],[0,1]," em seguida ")
        add("modal",[on[0],off[2]],[0,1]," em seguida ")
        add("modal2",[anchors[p,"active"],lost[0]],[0,1]," depois ")
        add("modal2",[anchors[p,"active"],lost[2]],[0,1]," depois ")
        # An OOD initial segment despite valid final event.
        add("ood_first",[on[2],off[0]],[0,1]," depois ")
        add("ood_first",[off[2],on[0]],[0,1]," depois ")
    (OUT/"sequences.json").write_text(json.dumps({"schema":1,"origin":"Distinct validation/calibration/test compositions from matching event families and declared anchors.","rows":seq},ensure_ascii=False,indent=2)+"\n")
    from collections import Counter
    print("events",Counter(r["split"] for r in rows),"sequences",Counter(r["split"] for r in seq))

if __name__=="__main__":main()
