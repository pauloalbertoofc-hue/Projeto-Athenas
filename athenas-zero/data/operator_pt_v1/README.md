# E-021 — Operadores explicitamente delimitados e árvores hipotéticas

Corpus sintético original. Os marcadores são rótulos operacionais da gramática de pesquisa (negate, report, intend, possible, unsupported), não uma ontologia universal de português. O gerador usa especificações de árvore e renderiza texto/intervalos de tokens de forma independente do parser. Calcula gabarito de trilha por visita à árvore declarada, com bloqueio de descendentes de qualquer operador modal, negação ou condição. A condição não tem avaliação de verdade; não há simplificação de dupla negação.

## Dados e partições

| Partição | Marcadores | Válidos |
|---|---:|---:|
| Treino | 50 | 40 |
| Validação | 20 | 16 |
| Calibração de marcador | 20 | 16 |
| Calibração de árvore | 20 | 16 |
| Teste | 25 | 20 |

135 marcadores distintos normalizados. Oito aliases explícitos em examples/operators/grammar.json são do treino; o restante deve ser reconhecido apenas como proposta ou recusado. Alguns radicais, palavras e famílias reaparecem; retenção de formas exatas não equivale a retenção de toda raiz. O modelo de marcador é treinado só nas 50 linhas novas. O baseline congelado E-020 foi treinado em eventos completos e não possui classe negate: a tradução de argmax é apenas diagnóstico de inadequação de tarefa.

| Árvores | Grupos | Total | Sintaticamente válidas | Semanticamente válidas com oráculo |
|---|---:|---:|---:|---:|
| Calibração | 16 | 256 | 192 | 176 |
| Teste | 20 | 320 | 240 | 220 |

Cada grupo combina 4 marcadores de modalidades distintas e um fragmento não suportado, pares mínimos de aninhamento e anexação, controle declarado, átomo não reconhecido sob negação, marcador não suportado, expressão sem delimitadores e expressões inválidas. O teste contém novas topologias de condicionais/seqüência. Os 100 pares de teste têm a mesma bag de palavras; 60 também têm a mesma ordem de palavras sem delimitadores. Todos possuem árvores distintas, 40 têm terminal distinto. Os delimitadores tornam as estruturas explícitas; não ensinamos o modelo a adivinhar anexação sem evidência.

Os 20 casos com átomo zzqzx são sintaticamente válidos mas semanticamente recusados; não são falsos aceites da proposta sintática por existirem na árvore. A avaliação de estados rejeita a árvore inteira se uma folha não puder ser vinculada, mesmo sob operador bloqueador. Alguns grupos usam eventos novos (alias não declarado; construções verbais E-018 com sintagmas novos), cujo alvo hipotético é anotado pelo gerador. Verifica-se não repetir essas expressões nos corpora anteriores e entre partições. Aliases conhecidos são controles reutilizados. Há 88 casos semanticamente válidos com folhas novas no teste. Grupos são dependentes, marcadores e topologias reaparecem dentro de cada grupo; não se trata de amostra IID ou língua livre.

## Semântica e fronteiras

A árvore possui intervalos em tokens normalizados (início inclusivo/fim exclusivo, delimitadores contam como tokens), tipo, marcador, frase atômica, filhos. A função de avaliação vincula todas as folhas primeiro e só então calcula os estados locais. Negação, relato, intenção, possibilidade e condição acumulam bloqueadores, impedindo a atualização hipotética de cada folha descendente. Uma sequência fora do bloqueador pode atualizar o estado local; isso não é resposta parcial à falha — se alguma folha não é resolvida, não sai estado algum. Um ramo corretamente reconhecido e retido por um operador é diferente de ramo inválido.

A gramática só aceita átomos entre colchetes, operadores com parênteses e conectores binários explícitos. Não infere anexação em texto sem delimitadores. A proposta aprendida identifica o tipo de um marcador delimitado; não produz terminal, trilha, base de fatos nem execução. O modo de estados trabalha apenas com aliases declarados. Os diagnósticos offline que combinam propostas e folhas oraculares/congeladas não autorizam execução via CLI.

## Reprodução

A partir da raiz athenas-zero, com PYTHONPATH=src:
```sh
python data/operator_pt_v1/build_corpus.py
python experiments/train_operator_scope.py
```
O primeiro regenera três corpora; o segundo reexecuta seis treinos e verifica dois checkpoints e dois relatórios exatamente. --write-report regenera apenas E-021; checkpoints E-018 e E-020 são lidos, não modificados.
