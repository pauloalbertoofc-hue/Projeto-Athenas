# Athenas Zero

Laboratório independente de inteligência artificial própria, sem modelos pré-treinados, APIs de IA integradas ou dependências externas nesta etapa.

**Versão 0.0.6 — representação linguística.** Além do núcleo neural e da memória simbólica independentes, o projeto possui um corpus sintético original, tokenizador UTF-8 reversível (bytes e BPE aprendido no treino) e baselines probabilísticos de unigramas/bigramas. Ainda não há modelo neural de linguagem treinado, integração neuro-simbólica ou conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Núcleo de aprendizado](src/athenas_zero/network.py)
- [Memória e inferência](src/athenas_zero/knowledge.py)
- [Tokenização](src/athenas_zero/tokenization.py)
- [Corpus e manifesto](data/synthetic_pt_v1/manifest.json)
- [Baselines de linguagem](src/athenas_zero/ngram.py)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar

Requisito: Python 3.10 ou superior; somente biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/evaluate_language.py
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

## Memória e rede

Exemplos e resultados dos experimentos anteriores estão preservados na [apostila](docs/APOSTILA.md) e no [registro de evolução](docs/EVOLUCAO.md). A rede e a memória simbólica continuam operando independentemente. A etapa seguinte será o primeiro modelo neural de linguagem próprio.
