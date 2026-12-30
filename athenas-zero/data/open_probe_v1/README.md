# E-039 — contestação de cobertura

Corpus sintético e determinístico. [Protocolo prefixado](PROTOCOL.md), sementes 1618033 e 3162277, seis famílias, 48 contratos (24 por divisão). Os mundos internos são pares E-038 de hipótese/configuração; padrões externos descrevem vetores de respostas observáveis, com 0/1 ou null (curinga) e pelo menos uma coordenada de identidade desconhecida. Não são hipóteses aprendidas nem prova de que toda realidade esteja representada.

Enumerar por par interno verdadeiro as máscaras admissíveis; para externos, todas palavras compatíveis com padrões em sondas acessíveis, deduplicadas por anotação de identidade e palavra. Internos: 748 por divisão. Externos: 668 calibração, 494 teste. Total 2.658 episódios nas duas divisões por política, 10.632 trajetórias das quatro políticas, além de contraprovas. São contrafactuais dependentes, não dados de população real.

~~~bash
export PYTHONPATH=src
python data/open_probe_v1/build_corpus.py
python experiments/evaluate_open_probe.py
python -m unittest discover -s tests
~~~

Sem flag, verificar nove relatórios byte a byte; --write-report regenera somente E-039. Os oito arquivos detalhados usam formato colunar: `columns` dá os nomes de campos para cada linha em `cases[].rows`, pares são [hipótese, configuração] e `word` tem valores na ordem de IDs acessíveis ordenados. [Relatório principal](../../experiments/results/open_probe_v1.json).

| Política | Teste: pares internos corretos /748 | Falsa aceitação de externo /494 | Externos contestados /494 | Custo |
|---|---:|---:|---:|---:|
| E-038 fechado | 201 | 333 | 0 | 7891 |
| Guarda pós-hoc | 56 | 0 | 0 | 7891 |
| Guarda gulosa | 109 | 0 | 226 | 8662 |
| Guarda ótima | 110 | 0 | 248 | 8877 |

Ótimo: 24/24 oráculo, 1.419 históricos diferentes, 336/336 decisões de cobertura e 60/60 de par garantidas no orçamento (92/92 de conteúdo/fora). Em controle curinga 4/4 contratos sem aceitação interna segura. Calibração: 97 pares internos corretos/748, 310 externos contestados/668, zero falsas sob guarda. 24/24 oráculo, 1.444 históricos; 336/336 cobertura, 76/76 conteúdo e 60/60 par garantidos. A guarda troca cobertura de aceitação por proteção condicional. Contraprova fora dos padrões externos: desconhecidos que imitam vetores internos não cobertos pelas assinaturas externas provocaram 5/9 falsas aceitações em ambas divisões; quatro recusas. Reconhecimento de desconhecido não é universal.
