# E-028 — Constituintes, modificadores e composição

Corpus sintético autoral, 2.178 frases e seis partições. As divisões gen_train, guard_train, gen_validation e guard_validation possuem 349 frases cada (217 válidas, 132 OOD); calibração 373 (241/132); teste 409 (253/156, sendo 169 únicas e 84 ambíguas). Há 12 famílias e um controle de aliases declarados por divisão. Em cada divisão, quatro formas verbais são cruzadas com contagens de 0, 1 e 2 modificadores, quatro famílias por contagem. Modificadores e locais completos mudam de divisão; o marcador de registro usa adverbial próprio, mantendo o composto dentro de oito palavras. Não é um teste de verbos, objetos válidos, afixos ou sintaxe livre inéditos: núcleos e relações licenciadas são deliberadamente compartilhados, inclusive marcadores sem modificador. Nome do local e adverbiais podem estar correlacionados com família; não interpretar as variações como observações independentes.

A geração autoral marca intervalos semiabertos e papéis. O gold é a floresta **fechada** pela chart sobre esses papéis, não anotação humana de língua livre; não escolhe arbitrariamente entre alternativas permitidas. O gerador recusa frases repetidas/históricas E-022–E-027, modificadores históricos, repetição de spans event/modificados entre divisões e violações dos limites. O treinador revalida intervalos, papéis, consistência gold/chart, separação de famílias e contagens. Marcadores de zero modificador são exceção declarada à disjunção superficial, pois o objetivo é transferir os mesmos núcleos.

O teste reserva três composições (36 válidas) que não aparecem nas outras divisões: sequência à esquerda de condicional, condicional modal aninhado e registro à direita de condicional em sequência. Calibração tem duas formas próprias (24 entradas). São novas combinações de operadores da mesma chart, não novas produções gramaticais. Teste OOD: 48 pares núcleo/objeto incompatíveis, 48 objetos nunca licenciados, 36 violações de posição/quantidade de modificadores e 24 exemplos com modificadores de postura epistêmica (`supostamente`, `hipoteticamente`). Estes últimos foram reservados como contraprova da hipótese de invariância e não usados para escolher parâmetros. OOD é relativo à tarefa artificial e não equivale a erro de português.

Campos: id, group, split, text, roles, gold, topology, modifier_count, declared_control. Contagens são metadados do desenho, não features de inferência; certas frases mantêm também o evento A sem modificador e o registro com um. A crítica rederiva a floresta de texto e licenças obtidas em outras famílias; o stress offline retira assinaturas do candidato, nunca apresenta gold ou uma floresta de referência ao algoritmo.

Reproduzir a partir da pasta `athenas-zero` (Python 3.10+, sem dependências externas):

```bash
export PYTHONPATH=src
python data/constituent_scope_pt_v1/build_corpus.py
python experiments/train_constituent_scope.py
python -m unittest discover -s tests
```

A geração do corpus é determinística. O treino enumera contagens de suporte, sem rede neural adicional. A execução sem flag verifica os bytes de checkpoint e relatórios; `--write-report` regenera apenas E-028. Resultado: 253/253 válidos, 36/36 composições inéditas, mas 24/156 OOD aceitos, todos de postura epistêmica (24/24). **Experimento não promovido.**
