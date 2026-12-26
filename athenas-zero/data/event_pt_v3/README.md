# E-019 — Contrastes de modalidade em português controlado

Corpus sintético original. O reconhecedor E-018 permanece congelado; sua arquitetura, vocabulário e pesos não se alteram. O gerador reutiliza construções verbais E-018 para variar o objeto, a flexão e o marcador, não os antigos exemplos de teste. Não consulta modelo, parser ou predição para gerar os rótulos. Nenhuma fonte externa. Os rótulos descrevem elegibilidade textual hipotética, não verdade factual.

Cada família nominal contém três efeitos (active, inactive, unknown), cada efeito em cinco versões: finita, infinitiva, de intenção, atribuída, incerta. O infinitivo nu é elegível **apenas pela convenção do contrato temporal**; não afirma ocorrência no português livre. As três modalidades não afirmativas são rótulos de supervisão e alvo de abstenção para o sistema integrado.

| Partição | Famílias | Eventos prefixais | Suportados | Não suportados | Sequências (suportadas) |
|---|---:|---:|---:|---:|---:|
| Treino | 16 | 240 | 96 | 144 | — |
| Validação | 8 | 120 | 48 | 72 | 128 (88) |
| Calibração de evento | 8 | 120 | 48 | 72 | — |
| Calibração de sequência | 8 | 120 | 48 | 72 | 128 (88) |
| Teste | 12 | 180 | 72 | 108 | 192 (132) |

Total: 780 eventos prefixais e 448 sequências, mais 72 variantes sufixais no diagnóstico separado. Cada sequência usa os componentes do próprio split ou aliases declarados de âncora do treino histórico. A trilha esperada resulta de atribuições explícitas; negação conserva estado, ordem cronológica pode inverter superfície. Sequências com qualquer componente não suportado exigem recusa integral.

## Generalização e vieses

- A mesma expressão normalizada por aridade não aparece em corpora históricos nem em outra partição nova. Grupos nominais prefixais são exclusivos. Marcadores exatos são exclusivos de cada partição prefixal; raízes e construções podem reaparecer. Ex.: planejou no treino, planejavam no teste. Há marcadores de raiz inédita no teste do gate, como quiçá; o backbone anterior pode conhecer partes dessas expressões. Isso não é um teste cego de língua portuguesa.
- Compare gate de palavras e gate com caracteres, ambos aprendidos apenas nas 240 linhas novas de treino. Os modelos têm números diferentes de parâmetros e não há garantia de robustez a frases adversariais; não confundir efeito de granularidade com prova de superioridade intrínseca.
- As 72 frases de stress adicionam “supostamente” ou “segundo relatos” ao fim das 36 famílias efeito/evento finito de teste. São deliberadamente dependentes dos casos prefixais de teste. Não entram em treino, seleção, calibração ou critérios principais; são um desafio necessário de escopo. Ambos os gates aceitam erroneamente 34/72; não promover para uso geral.
- Os predicados, efeitos e slots são limitados; não rotulamos contexto discursivo, citação, fato verificável, perguntas livres, ironia, condicionais complexas ou modalidade aninhada. Não se trata de dados IID nem estimativa populacional.
- Os arquivos de resultados guardam decisões por caso, scores completos por evento e classificação de modalidade, trilhas e métricas. SHA-256 dos dados e checkpoints registrados no relatório.

## Reprodução

A partir de athenas-zero, com PYTHONPATH=src:
```sh
python data/event_pt_v3/build_corpus.py
python experiments/train_modality.py
```
O primeiro comando regenera exatamente os três corpora; o segundo reexecuta seis treinos e falha se pesos/relatórios divergirem. A flag --write-report regenera apenas artefatos E-019. O checkpoint E-018 é carregado, jamais sobrescrito.
