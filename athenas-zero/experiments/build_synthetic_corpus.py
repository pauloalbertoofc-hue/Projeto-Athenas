"""Build original Portuguese template corpus; no material fetched from outside."""
import hashlib
import itertools
import json
from pathlib import Path
from random import Random

SEED = 20261225
ROOT = Path(__file__).resolve().parents[1]/"data"/"synthetic_pt_v1"
PLACES = ("no laboratório","na biblioteca","na sala de estudos","no jardim",
          "na oficina","no corredor","na varanda","na sala de reuniões")
ACTIONS = (
    "a equipe registra uma observação",
    "um estudante compara duas medidas",
    "a pesquisadora revisa os resultados",
    "o técnico organiza os instrumentos",
    "uma visitante analisa o mapa",
    "o aprendiz escreve uma pergunta",
    "a professora examina uma hipótese",
    "um colega confere os cálculos",
    "a monitora prepara uma demonstração",
    "o grupo discute uma explicação",
)
ENDINGS = (
    "O registro permanece disponível para revisão.",
    "A conclusão depende da evidência apresentada.",
    "Uma nova tentativa poderá esclarecer a dúvida.",
    "O próximo passo exige uma comparação cuidadosa.",
)


def main():
    documents = []
    for i,(place,action,ending) in enumerate(itertools.product(PLACES,ACTIONS,ENDINGS)):
        text = f"{place.capitalize()}, {action}. {ending}" if i%3 else f"{action.capitalize()} {place}. {ending}"
        documents.append({"id":f"pt-{i+1:04d}", "text":text})
    Random(SEED).shuffle(documents)
    partitions = {"train":documents[:200],"validation":documents[200:260],"test":documents[260:]}
    ROOT.mkdir(parents=True,exist_ok=True)
    manifest = {"schema":1,"corpus":"synthetic_pt_v1","language":"pt-BR",
                "source":"Textos sintéticos originais gerados por experiments/build_synthetic_corpus.py; sem material externo.",
                "usage":"Material de pesquisa deste projeto. Nenhuma licença de redistribuição nova foi definida nesta etapa.",
                "split_seed":SEED,"split_method":"Embaralhamento determinístico, antes de ajustar tokenizador ou modelo.",
                "limitations":"Frases artificiais com moldes compartilhados; separação por documentos, não por famílias de moldes.",
                "splits":{}}
    for name, docs in partitions.items():
        filename=name+".jsonl"
        payload="".join(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n" for d in docs).encode("utf-8")
        (ROOT/filename).write_bytes(payload)
        manifest["splits"][name]={"file":filename,"documents":len(docs),
                                  "sha256":hashlib.sha256(payload).hexdigest()}
    (ROOT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print({name:len(docs) for name,docs in partitions.items()})


if __name__ == "__main__":
    main()
