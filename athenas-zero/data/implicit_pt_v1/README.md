# E-022 — Fronteiras lexicais e floresta sintática plana

Corpus sintético em português controlado, produzido por `build_corpus.py` sem importar o analisador ou o modelo. Cada linha de `sentences.json` contém ID, partição, grupo, texto, triplas de spans lexicais `[início,fim,papel]`, conjunto ordenado de assinaturas esperadas e indicador de controle declarado. Índices usam palavras normalizadas, fim exclusivo.

| Partição | Única | Ambígua | Fora da gramática (OOD) | Total |
|---|---:|---:|---:|---:|
| Treino | 150 | 100 | 96 | 346 |
| Validação | 78 | 52 | 48 | 178 |
| Calibração | 78 | 52 | 48 | 178 |
| Teste | 126 | 84 | 80 | 290 |

Total: 992 sentenças. As folhas inéditas **para o treino E-022** são as formas finitas válidas de E-018 (`train`, `validation`, `sequence_calibration`, `test`); marcadores vêm de E-021 (`train`, `validation`, `tree_calibration`, `test`). As fontes são históricas e sintéticas, não um corpus natural nem material inédito para todo o projeto. Grupos de três folhas, textos e marcadores não declarados ficam na mesma partição; morfemas e estruturas podem repetir. Há 10 controles por partição com aliases declarados conhecidos. Cada família compartilha palavras e topologias, logo a contagem de linhas não equivale a observações independentes. O grupo de teste inclui 20 famílias de formas não declaradas e uma família declarada; as topologias são conhecidas, não teste de extrapolação estrutural.

Os golds são **conjuntos** escritos por construção: por exemplo, a forma plana de relato de uma sequência e sequência cujo primeiro filho é relato é idêntica. A renderização independente registra as duas árvores, nunca escolhe por frequência. Sequência tripla tem duas associações; condição mais sequência pode ter dois escopos. OOD combina marcador não autorizado, folha artificial desconhecida, ausência de separador ou conector final sem argumento. Algumas frases artificiais têm concordância/estilo pouco naturais; rótulos dizem respeito à gramática operacional, não à interpretação de português natural.

Cada span de até oito palavras sem conector reservado é candidato. Formas anotadas em uma partição têm seu papel lexical positivo; as demais são rejeição. Uma forma positiva que também aparece não anotada em outro contexto é positiva para o modelo sem contexto; há uma colisão desse tipo no treino e na validação. Treino: 75 formas de evento, 10 negação, 10 relato, 5 intenção, 5 possibilidade, 2.669 rejeições; as classes positivas são reamostradas deterministicamente para 5.334 linhas, mantendo os 2.669 negativos uma vez. Validação não reamostrada: 1.537 formas. Modelo usa palavras ou palavras + n-gramas de caracteres, com posição no span; não vê a frase exterior. Os aliases declarados têm prioridade no reconhecimento, sem resolução de predicado ou aridade.

A métrica principal exige igualdade exata do conjunto completo de árvores. Risco = conjunto incorreto entre entradas que retornaram algum candidato; OOD = retorno de candidato entre inválidas; falsa unicidade = somente uma árvore entre os ambíguos. Recusa reduz cobertura; não é acerto em casos válidos. O oráculo recebe os spans anotados sem aprender. Uma árvore única na floresta **não prova** ausência de outra interpretação, pois o reconhecedor pode omitir spans; não há promoção para estado. Relatórios e checkpoints em `experiments/results/implicit_scope_v1.json` e `models/implicit_pt_v1/`.

Reprodução na raiz athenas-zero com `PYTHONPATH=src`:
~~~sh
python data/implicit_pt_v1/build_corpus.py
python experiments/train_implicit_scope.py
python -m unittest discover -s tests
~~~
