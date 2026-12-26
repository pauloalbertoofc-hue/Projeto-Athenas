# Athenas Zero

Laboratório independente de inteligência artificial própria, sem modelos pré-treinados, APIs de IA integradas ou dependências externas nesta etapa.

**Versão 0.0.7 — primeiro modelo neural de linguagem.** Athenas possui um MLP causal de 8.561 parâmetros, treinado do zero no próprio corpus sintético BPE64. Inclui embeddings, retropropagação manual, Adam, geração limitada e checkpoint JSON. A rede, a memória simbólica e o modelo de linguagem ainda são independentes; não há conversação ou compreensão geral demonstrada.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo de aprendizado](src/athenas_zero/network.py)
- [Memória e inferência](src/athenas_zero/knowledge.py)
- [Tokenização](src/athenas_zero/tokenization.py)
- [Corpus e manifesto](data/synthetic_pt_v1/manifest.json)
- [Baselines de linguagem](src/athenas_zero/ngram.py)
- [Modelo neural de linguagem](src/athenas_zero/language_model.py)
- [Checkpoint treinado](models/synthetic_pt_v1/causal_mlp_v1.json) e [relatório E-007](models/synthetic_pt_v1/evaluation_v1.json)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior; somente biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/evaluate_language.py
PYTHONPATH=src python experiments/train_language.py
PYTHONPATH=src python experiments/infer_knowledge.py
PYTHONPATH=src python experiments/train_xor.py
PYTHONPATH=src python experiments/train_regression.py
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell: defina `$env:PYTHONPATH = "src"` e execute os mesmos scripts com `python`, sem o prefixo `PYTHONPATH=src`.

Regenerar os dados determinísticos (sobrescreve apenas os artefatos sintéticos de versão 1) e o vocabulário:

```bash
python experiments/build_synthetic_corpus.py
PYTHONPATH=src python experiments/evaluate_language.py --write-tokenizer
```

## Primeiro modelo de linguagem probabilístico

```python
from athenas_zero import NGramModel, Tokenizer, load_corpus

corpus = load_corpus("data/synthetic_pt_v1")
training = tuple(d.text for d in corpus.train)
test = tuple(d.text for d in corpus.test)
tokenizer = Tokenizer.fit_bpe(training, max_merges=64)
ids = tokenizer.encode("Uma questão nova: ação!", boundaries=True)
assert tokenizer.decode(ids, boundaries=True) == "Uma questão nova: ação!"
model = NGramModel.fit(tokenizer, training, order=2, alpha=0.1)
print(model.evaluate(test))
```

O tokenizador possui IDs de bytes 0–255, BOS 256, EOS 257 e, no vocabulário atual, 64 novos IDs de fusões treinadas a partir dos documentos de treino. Os modelos probabilísticos estimam a distribuição do próximo token, não uma compreensão semântica. A perplexidade deve ser comparada diretamente apenas com a mesma tokenização; também relatamos bits por byte a partir do total de perda, incluindo EOS previsto. Os documentos usam modelos sintéticos de frases compartilhadas; não são um benchmark representativo do português em geral.

## Primeiro modelo neural de linguagem (0.0.7)

Janela causal de quatro tokens, embeddings de dimensão 8, camada tanh de largura 16 e softmax completo sobre 321 classes, sem prever BOS. A loss e a retropropagação são implementadas explicitamente em Python; Adam mantém os momentos e selecionamos a época com menor perda de validação. O modelo aprende os pesos, não usa modelos de terceiros.

| Modelo (BPE64) | CE de teste | PPL de teste |
|---|---:|---:|
| Unigrama | 4,307768 | 74,274505 |
| Bigrama | 1,704568 | 5,499012 |
| MLP causal | 1,028011 | 2,795500 |

O experimento incluiu 248 testes aprovados; o ganho de CE frente ao bigrama foi de 39,69%. A geração ainda produz texto deformado e pode resultar em bytes inválidos, explicitamente sinalizados. Os splits compartilham moldes sintéticos e o teste já foi observado no experimento anterior: não constitui prova de generalização para textos naturais.

Executar o checkpoint treinado sem treinar de novo:

```python
from pathlib import Path
from athenas_zero import NeuralLanguageModel

model = NeuralLanguageModel.from_json(
    Path("models/synthetic_pt_v1/causal_mlp_v1.json").read_text(encoding="utf-8"))
result = model.complete("A equipe ", max_tokens=80, temperature=0.0)
print(result.text, result.stopped_by_eos, result.valid_utf8)
```

Para regenerar pesos e relatório: `PYTHONPATH=src python experiments/train_language.py --write-artifacts`. O checkpoint contém os pesos e vocabulário, não o estado do otimizador.

## Memória e rede

Exemplos e resultados dos experimentos anteriores estão preservados na [apostila](docs/APOSTILA.md) e no [registro de evolução](docs/EVOLUCAO.md). A rede e a memória simbólica continuam operando independentemente. O próximo passo será atenção causal e um Transformer pequeno próprio (0.0.8).
