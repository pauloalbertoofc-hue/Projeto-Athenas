# Athenas Zero

Laboratório independente de inteligência artificial própria. Sem modelos pré-treinados, sem APIs de IA integradas e, nesta etapa, sem bibliotecas externas.

**Versão 0.0.4 — primeira rede neural multicamadas.** O núcleo implementa camadas densas, inicialização própria com sementes, retropropagação manual e aprendizado em lote completo. O experimento XOR compara uma rede não linear com um neurônio único e investiga pontos contínuos não vistos no treinamento. Ainda não há compreensão de linguagem, memória cognitiva ou conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo numérico, neurônio, perdas e treinamento](src/athenas_zero/)
- [Rede multicamadas](src/athenas_zero/network.py)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior; apenas biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/train_xor.py
PYTHONPATH=src python experiments/train_regression.py
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python experiments/train_xor.py
python experiments/train_regression.py
python experiments/check_neuron_gradients.py
python experiments/benchmark_numerics.py
```

## Treinar uma rede multicamadas

Com `PYTHONPATH=src`, abra o interpretador Python:

```python
from athenas_zero import Activation, DenseNetwork, NetworkExample, TrainingConfig, Vector, train_network

samples = [NetworkExample(Vector([x,y]), Vector([int(x!=y)]))
           for x,y in ((0,0),(0,1),(1,0),(1,1))]
initial = DenseNetwork.initialized([2,4,1], [Activation.TANH, Activation.SIGMOID], seed=2026)
result = train_network(initial, samples, TrainingConfig(epochs=1200, learning_rate=1.0))
for sample in samples:
    print(sample.inputs.values, result.model.forward(sample.inputs).values)
```

A rede utiliza pesos próprios e uma semente de inicialização explícita. `DenseNetwork.evaluate` retorna os estados intermediários, `network_batch_gradient` calcula gradientes da perda média sobre exemplos e coordenadas de saída e `train_network` devolve um novo modelo (sem modificar o original) e seu histórico. Os pesos de todas as camadas mudam simultaneamente por época. Não há autodiferenciação, aceleração ou garantia de convergência ou generalização universal.

O teste XOR de quatro vértices é um conjunto de treinamento completo da função booleana. Os pontos contínuos do experimento são uma extensão definida por limiar; não são novas entradas booleanas. Veja as limitações observadas no registro E-004.
