# E-040 — expansão controlada de hipóteses

Corpus sintético determinístico. [Protocolo prefixado](PROTOCOL.md). Sementes 2645751/3316624, seis famílias, 96 mundos por divisão (64 representáveis na família estruturada, 32 fora). Cada contrato tem quatro atributos, 16 pontos, duas bases afins, correções de grau máximo 2 e até dois termos. Papéis fixados antes da geração: 4 pontos discovery, 3 validation, 9 reserved.

`cases.json`: contratos, observações de descoberta e observações de validação separadas. `references.json`: tabelas verdadeiras completas, somente para pontuação offline, inclusive valores reserved. O avaliador fixa todas as propostas antes de usar as observações validation e lê a referência apenas depois de validar. O-ANF (oráculo inverso de Möbius) recupera coeficientes da diferença de tabelas de forma independente da enumeração de termos do proponente.

~~~bash
export PYTHONPATH=src
python data/induction_v1/build_corpus.py
python experiments/evaluate_induction.py
python -m unittest discover -s tests
~~~

Sem flag verifica três relatórios e os oito artefatos do exemplo; --write-report regenera apenas E-040 e exemplos correspondentes. Arquivos [induction_v1.json](../../experiments/results/induction_v1.json), induction_cases_calibration_v1.json e induction_cases_test_v1.json incluem IDs de candidatos/sobreviventes, pins, métricas por mundo, famílias, consenso hipotético em pontos reserved e contraprovas.

Teste, 96 mundos:

| Política | Verdade mantida nos 64 representáveis | Unicidades corretas (todos) | Unicidades falsas (todos) | Refutados/sem candidato |
|---|---:|---:|---:|---:|
| Memorização pontual | 16 | 29 | 19 | 42 |
| Mínimo esparso | 43 | 35 | 9 | 41 |
| Família completa | 64 | 7 | 10 | 11 |

A família completa não perde a verdade representável, zero unicidade falsa entre os 64 representáveis, mas tem 10 falsas unicidades entre os 32 fora da gramática e 68 mundos ambíguos. Predições de consenso em reserved: 243/243 corretas nos representáveis, 80/118 corretas fora. E-039 curinga: 0 aceites, 76 coberturas internas contestadas, 20 ambíguas no teste. Calibração: completo 64/64 representáveis preservados, 23 corretas/9 falsas fora da gramática, 54 ambíguas. Contraprovas: mundo coerente em descoberta/validação mas alterado em reserved causou 1/16 falsa unicidade no teste (3/16 calibração); inverter valor de uma validação causou 3/16 (6/16 calibração). As metas matemáticas delimitadas passam, mas **não** há evidência para promover o método a conhecimento factual, generalizar fora da gramática ou declarar superioridade global.
