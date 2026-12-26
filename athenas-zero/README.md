# Athenas Zero

Laboratório independente de inteligência artificial própria. Sem modelos pré-treinados, sem APIs de IA integradas e, nesta etapa, sem bibliotecas externas.

**Versão 0.0.3 — primeiro aprendizado por gradiente.** O núcleo implementa um neurônio, ativações, perdas quadráticas e treinamento supervisionado em lote completo. A regressão sintética foi comparada a uma solução analítica independente. Ainda não há rede multicamadas, compreensão de linguagem ou conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo numérico](src/athenas_zero/numerics.py)
- [Ativações](src/athenas_zero/activations.py)
- [Neurônio](src/athenas_zero/neuron.py)
- [Perdas](src/athenas_zero/losses.py)
- [Treinamento](src/athenas_zero/training.py)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior; apenas biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/train_regression.py
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python experiments/train_regression.py
python experiments/check_neuron_gradients.py
python experiments/benchmark_numerics.py
```

## Treinar o primeiro neurônio

Com `PYTHONPATH=src`, abra o interpretador Python:

```python
from athenas_zero import Activation, Example, Loss, Neuron, TrainingConfig, Vector, mean_loss, train

initial = Neuron(Vector([0]), bias=0, activation=Activation.IDENTITY)
training = [Example(Vector([x]), 2*x+1) for x in range(-3, 4)]
trained = train(initial, training, TrainingConfig(epochs=200, learning_rate=.1))
test = [Example(Vector([4.5]), 10)]
print(trained.model.weights.values, trained.model.bias)
print(trained.loss_history[0], trained.loss_history[-1])
print(mean_loss(trained.model, test, Loss.SQUARED))
```

O estado inicial permanece inalterado. Cada época produz um novo neurônio com atualização simultânea; o histórico registra a perda média antes da primeira atualização e após cada época. A API de avaliação é separada do treinamento. Taxas de aprendizado excessivas podem aumentar a perda; a biblioteca não garante convergência em qualquer conjunto de dados.

As derivadas em `Neuron.derivatives` são sensibilidades da saída. `batch_gradient` compõe essas sensibilidades com a derivada da perda e calcula o gradiente médio dos parâmetros. Em ReLU, zero é uma convenção de subgradiente. O treinador é uma referência educacional em CPU, sem autodiferenciação nem aceleração externa.
