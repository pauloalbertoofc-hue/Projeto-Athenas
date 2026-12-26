# Athenas Zero

Laboratório independente de inteligência artificial própria. Sem modelos pré-treinados, sem APIs de IA integradas e, nesta etapa, sem bibliotecas externas.

**Versão 0.0.2 — neurônio artificial.** O núcleo numérico foi preservado; agora existem um neurônio com parâmetros fixos, quatro funções de ativação e derivadas analíticas verificadas por diferenças finitas. Ainda não há treinamento, rede multicamadas ou interface de conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo numérico](src/athenas_zero/numerics.py)
- [Funções de ativação](src/athenas_zero/activations.py)
- [Neurônio](src/athenas_zero/neuron.py)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior. A implementação usa apenas a biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python experiments/check_neuron_gradients.py
python experiments/benchmark_numerics.py
```

## Primeiro neurônio

Com `PYTHONPATH=src`, abra o interpretador Python:

```python
from athenas_zero import Activation, Neuron, Vector

n = Neuron(Vector([0.6, -0.3]), bias=0.1, activation=Activation.SIGMOID)
x = Vector([0.8, 0.4])
print(n.evaluate(x))  # z ≈ 0.46, saída ≈ 0.613014
print(n.derivatives(x))  # derivadas em relação à entrada, pesos e viés
```

O neurônio não altera sozinho seus parâmetros. `derivatives` calcula as derivadas da saída escalar, não o gradiente de uma perda. Em ReLU, a derivada em zero não existe; o núcleo adota 0 como convenção de subgradiente.

Os objetos permanecem imutáveis; operações devolvem valores ou objetos novos. Entradas não finitas e dimensões incompatíveis são rejeitadas. É uma implementação de referência educacional em CPU, não uma biblioteca de tensores otimizada.
