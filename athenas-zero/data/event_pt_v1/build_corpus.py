"""Original event paraphrase families. No model training or inference."""
import json
from pathlib import Path
import unicodedata

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
# Each row of the four splits is an independently authored base phrase.
# Two closely related variants are kept in the same family.
SPLITS=("train","validation","calibration","test")
FAMILIES={
("access",2,"active"):(
["ativou a permissão de entrada","autorizou novamente o ingresso","reabriu a passagem permitida","conferiu direito de acesso","deu permissão para ingressar","restituiu o acesso autorizado"],
["habilitou o ingresso na sala","garantiu acesso autorizado"],
["validou a credencial de acesso","permitiu a entrada outra vez"],
["renovou a licença de ingresso","devolveu a autorização de acesso","tornou a entrada permitida novamente"]),
("access",2,"inactive"):(
["suspendeu a permissão de entrada","proibiu novamente o ingresso","fechou a passagem autorizada","retirou direito de acesso","anulou a permissão para ingressar","interditou o acesso autorizado"],
["desabilitou o ingresso na sala","suprimiu o acesso autorizado"],
["invalidou a credencial de acesso","vetou a entrada novamente"],
["extinguiu a licença de ingresso","retirou a autorização de acesso","tornou a entrada proibida novamente"]),
("access",2,"unknown"):(
["extraviou o comprovante de acesso","ficou sem registro da entrada","perdeu o histórico de permissão","apagou os dados da autorização","deixou incerto o direito de ingresso","perdeu a evidência de acesso"],
["ficou sem confirmação do ingresso","extraviou o documento da autorização"],
["perdeu o comprovativo da permissão","tornou indeterminado o estado de acesso"],
["perdeu o arquivo de ingresso","deixou a autorização sem comprovação","ficou sem informação sobre a passagem"]),
("reserve",2,"active"):(
["efetivou a marcação da sala","restaurou o agendamento reservado","reatou a reserva existente","assegurou uma reserva válida","homologou o registro de reserva","reabriu o agendamento confirmado"],
["formalizou a marcação da vaga","ativou o agendamento da sala"],
["revalidou a reserva anteriormente cancelada","assegurou o registro de agendamento"],
["reativou a marcação do espaço","deu validade ao agendamento reservado","recuperou a reserva anteriormente suspensa"]),
("reserve",2,"inactive"):(
["suspendeu a marcação da sala","eliminou o agendamento reservado","anulou a reserva existente","desconstituiu uma reserva válida","invalidou o registro de reserva","fechou o agendamento cancelado"],
["desfez a marcação da vaga","desativou o agendamento da sala"],
["invalidou a reserva anteriormente confirmada","removeu o registro de agendamento"],
["suprimiu a marcação do espaço","retirou validade do agendamento reservado","encerrou a reserva anteriormente vigente"]),
("reserve",2,"unknown"):(
["extraviou o comprovante de reserva","ficou sem registro do agendamento","perdeu o histórico da marcação","apagou os dados da reserva","deixou incerto o estado da reserva","perdeu a evidência da marcação"],
["ficou sem confirmação da reserva","extraviou o documento de agendamento"],
["perdeu o comprovativo da marcação","tornou indeterminado o estado da reserva"],
["perdeu o arquivo de agendamento","deixou a marcação sem comprovação","ficou sem informação sobre a reserva"]),
("ready",1,"active"):(
["terminou os preparativos necessários","alcançou a prontidão requerida","completou as tarefas de preparo","restaurou a condição de prontidão","finalizou a preparação exigida","passou à condição preparada"],
["encerrou com êxito a preparação","atingiu a condição de preparo"],
["completou a rotina preparatória","recuperou a prontidão perdida"],
["cumpriu os preparativos restantes","restabeleceu sua condição de preparo","acabou a preparação necessária"]),
("ready",1,"inactive"):(
["abandonou os preparativos necessários","perdeu a prontidão requerida","interrompeu as tarefas de preparo","desfez a condição de prontidão","suspendeu a preparação exigida","passou à condição despreparada"],
["encerrou sem conclusão a preparação","perdeu a condição de preparo"],
["abortou a rotina preparatória","deixou de possuir prontidão"],
["desistiu dos preparativos restantes","desconstituiu sua condição de preparo","interrompeu a preparação necessária"]),
("ready",1,"unknown"):(
["extraviou o comprovante de prontidão","ficou sem registro do preparo","perdeu o histórico dos preparativos","apagou os dados da preparação","deixou incerto o estado de prontidão","perdeu a evidência de preparo"],
["ficou sem confirmação da prontidão","extraviou o documento de preparação"],
["perdeu o comprovativo dos preparativos","tornou indeterminada a situação de preparo"],
["perdeu o arquivo de preparação","deixou a prontidão sem comprovação","ficou sem informação sobre o preparo"]),
("trained",1,"active"):(
["finalizou o curso de capacitação","adquiriu a habilitação exigida","completou a formação profissional","restaurou a condição de qualificação","conquistou a certificação necessária","passou à condição capacitada"],
["encerrou com êxito a formação","obteve credencial de capacitação"],
["concluiu o percurso formativo","recuperou a habilitação perdida"],
["cumpriu o treinamento profissional","restabeleceu sua condição de qualificação","acabou o curso de formação"]),
("trained",1,"inactive"):(
["teve o curso de capacitação invalidado","perdeu a habilitação exigida","invalidou a formação profissional","desfez a condição de qualificação","perdeu a certificação necessária","passou à condição descapacitada"],
["teve revogada a formação","perdeu credencial de capacitação"],
["invalidou o percurso formativo","deixou de possuir habilitação válida"],
["teve o treinamento profissional revogado","desconstituiu sua condição de qualificação","teve a certificação cassada"]),
("trained",1,"unknown"):(
["extraviou o comprovante de formação","ficou sem registro do treinamento","perdeu o histórico da capacitação","apagou os dados da certificação","deixou incerto o estado de qualificação","perdeu a evidência de formação"],
["ficou sem confirmação da capacitação","extraviou o documento de treinamento"],
["perdeu o comprovativo da formação","tornou indeterminada a situação de qualificação"],
["perdeu o arquivo de certificação","deixou a qualificação sem comprovação","ficou sem informação sobre o treinamento"])
}
# Unsupported: requests, plans, reported speech, speculation; no stated effect.
OOD={
2:(
["pretende liberar o acesso","sonhou com uma reserva confirmada","pediu a autorização de ingresso","espera cancelar a marcação","suspeita da perda de registro de acesso","perguntou sobre o estado da reserva","planeja revogar a licença de entrada","imaginou recuperar o agendamento"],
["talvez reative a reserva","quis bloquear a passagem","ouviu rumores de autorização","deseja apagar os dados do acesso"],
["solicitou o cancelamento da reserva","supôs ter permissão de ingresso","esperava recuperar o comprovante","considerou liberar a passagem"],
["pensou em desativar a reserva","cogitou restringir o ingresso","perguntou se a marcação fora desfeita","imaginou que a passagem estava liberada","planejou buscar o comprovativo de entrada","ouviu dizer que a reserva expirou"]),
1:(
["pretende concluir o preparo","sonhou possuir certificação válida","pediu inscrição no treinamento","espera completar os preparativos","suspeita da perda do documento de formação","perguntou sobre o estado de prontidão","planeja obter credencial profissional","imaginou perder sua classificação"],
["talvez finalize os preparativos","quis adquirir qualificação","ouviu rumores de prontidão","deseja apagar os dados da certificação"],
["solicitou participação no treinamento","supôs ter preparo suficiente","esperava recuperar o certificado","considerou concluir a preparação"],
["pensou em terminar a capacitação","cogitou interromper o preparo","perguntou se a formação fora invalidada","imaginou que estava preparada","planejou buscar o comprovativo de prontidão","ouviu dizer que a formação expirou"])
}

def normalized(text):
    return " ".join(unicodedata.normalize("NFC",text).casefold().split())

def infinitive(text):
    head,*tail=text.split()
    exceptions={"deu":"dar","teve":"ter","obteve":"obter","desfez":"desfazer"}
    if head in exceptions:verb=exceptions[head]
    elif head.endswith("ou"):verb=head[:-2]+"ar"
    elif head.endswith("iu"):verb=head[:-2]+"ir"
    elif head.endswith("eu"):verb=head[:-2]+"er"
    else:raise ValueError("Provide infinitive explicitly: "+head)
    return " ".join([verb,*tail])

def cls(arity,predicate,effect):
    return {"arity":arity,"predicate":predicate,"effect":effect}

def main():
    contract=json.loads((ROOT/"examples/temporal/contract.json").read_text())
    historical=set()
    for i in (1,2,3):
        for r in json.loads((ROOT/f"data/semantic_pt_v{i}/corpus.json").read_text())["rows"]:
            historical.add((r["arity"],normalized(r["phrase"])))
    for r in json.loads((ROOT/"data/temporal_pt_v1/corpus.json").read_text())["rows"]:
        historical.add((r["arity"],normalized(r["text"])))
    seen=set();rows=[]
    def add(split,group,a,text,p,e,*,anchor=False):
        k=(a,normalized(text))
        if k in seen:raise ValueError(("duplicate",k))
        if k in historical and not anchor:raise ValueError(("historical duplicate",k))
        if len(text.split())>8 or len(text)>100:raise ValueError(("length",text))
        seen.add(k)
        rows.append({"id":f"{group}_{sum(r['group']==group for r in rows):02d}","split":split,
                     "group":group,"text":text,"target":cls(a,p,e),"anchor":anchor})
    # Known declared aliases are available to training only; they are
    # historical knowledge, not novel benchmark examples.
    for i,r in enumerate(contract["aliases"]):
        add("train",f"anchor_{i:03d}",r["arity"],r["phrase"],r["predicate"],r["effect"],anchor=True)
    for (p,a,e),splits in FAMILIES.items():
        for split,bases in zip(SPLITS,splits):
            for i,base in enumerate(bases):
                group=f"{split}_{p}_{e}_{i:02d}"
                add(split,group,a,base,p,e)
                add(split,group,a,infinitive(base),p,e)
    for a,splits in OOD.items():
        for split,bases in zip(SPLITS,splits):
            for i,base in enumerate(bases):
                group=f"{split}_unsupported_{a}_{i:02d}"
                add(split,group,a,base,None,None)
                add(split,group,a,"apenas "+base,None,None)
    obj={"schema":1,"origin":"E-017 original synthetic, manually authored class targets and family-held-out event paraphrases. Historical declared aliases train-only.",
         "rows":rows}
    (OUT/"events.json").write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
    # Composition gold is computed from intended event classes, not a parser
    # or a network. Use test-only event rows plus fixed declared anchors.
    test=[r for r in rows if r["split"]=="test" and r["id"].endswith("_00")]
    test_groups={(r["target"]["predicate"],r["target"]["effect"]):[] for r in test if r["target"]["predicate"]}
    for r in test:
        k=(r["target"]["predicate"],r["target"]["effect"])
        if k in test_groups:test_groups[k].append(r)
    variants={r["group"]:r for r in rows if r["split"]=="test" and r["id"].endswith("_01")}
    anchors={}
    for r in rows:
        t=r["target"]
        if r["anchor"] and (t["predicate"],t["effect"]) not in anchors:
            anchors[t["predicate"],t["effect"]]=r
    seq=[];seen_seq=set()
    by_a={1:("ready","trained"),2:("access","reserve")}
    def scenario(group,surface,order,connector,*,negated=(),initial=None):
        a=surface[0]["target"]["arity"];initial=initial or {}
        assert all(r["target"]["arity"]==a for r in surface)
        text=connector.join(("não " if i in negated else "")+r["text"] for i,r in enumerate(surface))
        key=(a,normalized(text),tuple(sorted(initial.items())))
        if key in seen_seq:raise ValueError(("sequence duplicate",key))
        if key[:2] in historical:raise ValueError(("historical sequence",key))
        seen_seq.add(key)
        terminal={p:initial.get(p,"unknown") for p in by_a[a]}
        gold=[]
        for i in order:
            t=surface[i]["target"]
            if t["predicate"] is None:terminal=None;gold=None;break
            before=terminal[t["predicate"]]
            after=before if i in negated else t["effect"]
            terminal[t["predicate"]]=after
            gold.append({"surface_index":i,"predicate":t["predicate"],"effect":t["effect"],"negated":i in negated,"before":before,"after":after})
        seq.append({"id":f"{group}_{sum(x['group']==group for x in seq):02d}","group":group,"arity":a,"text":text,"initial":initial,
                    "parts":[r["id"] for r in surface],"order":order,"negated":list(negated),
                    "expected_terminal":terminal,"expected_trace":gold})
    for a,preds in by_a.items():
        for p in preds:
            other=next(q for q in preds if q!=p)
            on=test_groups[p,"active"];off=test_groups[p,"inactive"];unknown=test_groups[p,"unknown"]
            for i in range(3):
                scenario(f"{p}_reversal_{i}",[on[i],off[i]],[0,1]," depois ")
                scenario(f"{p}_reversal_{i}",[off[i],on[i]],[0,1]," depois ")
                # Identical surface segments, different connector/order.
                scenario(f"{p}_retrospective_{i}",[on[i],variants[off[i]["group"]]],[0,1]," antes de ")
                scenario(f"{p}_retrospective_{i}",[on[i],variants[off[i]["group"]]],[1,0]," depois de ")
                scenario(f"{p}_negated_{i}",[on[i],off[i]],[0,1]," em seguida ",negated=(1,))
                scenario(f"{p}_negated_{i}",[on[i],off[i]],[0,1]," em seguida ",negated=(0,))
                scenario(f"{p}_unknown_{i}",[on[i],unknown[i]],[0,1]," então ")
                scenario(f"{p}_unknown_{i}",[unknown[i],on[i]],[0,1]," então ")
                scenario(f"{p}_multi_{i}",[anchors[other,"active"],on[i],off[i]],[0,1,2]," e depois ")
                scenario(f"{p}_multi_{i}",[anchors[other,"active"],off[i],on[i]],[0,1,2]," e depois ")
                ood=[r for r in test if r["target"]["arity"]==a and r["target"]["predicate"] is None]
                j=i+(0 if p==preds[0] else 3)
                scenario(f"{p}_unsupported_{i}",[anchors[p,"active"],ood[j]],[0,1]," depois ")
                scenario(f"{p}_unsupported_{i}",[ood[j],on[i]],[0,1]," em seguida ")
    (OUT/"sequences.json").write_text(json.dumps({"schema":1,"origin":"Test-only compositions using event targets, not interpreter output.","rows":seq},ensure_ascii=False,indent=2)+"\n")
    from collections import Counter
    print(Counter(r["split"] for r in rows), "sequences",len(seq))

if __name__=="__main__":main()
