# Athenas Zero

Laboratório independente de inteligência artificial própria. Sem modelos pré-treinados, sem APIs de IA integradas e, nesta etapa, sem bibliotecas externas.

**Versão 0.0.5 — memória simbólica e inferência.** O projeto possui um núcleo numérico, rede neural densa com retropropagação e um mecanismo independente de fatos, relações, regras e procedência. Ainda não integra esses mecanismos em uma inteligência cognitiva generalista ou interface de conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo de aprendizado](src/athenas_zero/network.py)
- [Memória e inferência](src/athenas_zero/knowledge.py)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior; apenas biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/infer_knowledge.py
PYTHONPATH=src python experiments/train_xor.py
PYTHONPATH=src python experiments/train_regression.py
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python experiments/infer_knowledge.py
```

## Consultar a memória simbólica

Com `PYTHONPATH=src`, abra o interpretador Python:

```python
from athenas_zero import Fact, KnowledgeBase, Literal, Rule, Variable

x, y = Variable("x"), Variable("y")
kb = KnowledgeBase(
    [Fact(Literal("edge", ("a", "b")), "exemplo-sintetico")],
    [Rule("direct", (Literal("edge", (x, y)),), Literal("reach", (x, y)))],
)
answer = kb.infer().query(Literal("reach", ("a", "b")))
print(answer.status.value)  # supported
for step in answer.support:
    print(step.literal, step.sources, step.rule)
```

`recall` procura fatos explicitamente armazenados; `infer` calcula consequências por regras seguras e finitas; `match` recupera consequências com variáveis; `query` retorna suporte e refutação para uma proposição concreta. Um resultado desconhecido significa falta de evidência no modelo, não prova de falsidade. Negação explícita e evidências contraditórias são preservadas. O motor registra uma prova acíclica por consequência (mais todas as fontes da mesma afirmação direta), não enumera todas as provas.

`kb.save(path)` e `KnowledgeBase.load(path)` persistem fatos e regras em JSON local com versão de esquema. O arquivo deve estar em um diretório existente; não é banco concorrente, nem realiza sincronização ou atualização automática. Evite dados privados em repositórios públicos. O motor também impõe limites de inferência: se não completar a saturação, lança InferenceLimitError em vez de devolver uma resposta desconhecida enganosa.

## Treinar uma rede

```python
from athenas_zero import Activation, DenseNetwork, NetworkExample, TrainingConfig, Vector, train_network

samples = [NetworkExample(Vector([x,y]), Vector([int(x!=y)]))
           for x,y in ((0,0),(0,1),(1,0),(1,1))]
initial = DenseNetwork.initialized([2,4,1], [Activation.TANH, Activation.SIGMOID], seed=2026)
result = train_network(initial, samples, TrainingConfig(epochs=1200, learning_rate=1.0))
for sample in samples:
    print(sample.inputs.values, result.model.forward(sample.inputs).values)
```

A rede e a memória simbólica operam independentemente nesta versão. Nenhuma integração neuro-simbólica foi demonstrada.
