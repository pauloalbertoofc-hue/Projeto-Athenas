# E-029 — Função do modificador e posição de escopo

Corpus sintético autoral de **2.010 frases**, seis divisões, 12 famílias por divisão mais um controle de aliases declarados. Gen_train e guard_train têm 277 cada (169 válidas, 108 OOD); gen_validation e guard_validation 349 cada (217/132), calibração 373 (241/132), teste 385 (253/132, 205 únicas e 48 ambíguas). As quatro formas de núcleos já usadas anteriormente cruzam locais e pares de adverbiais. Nenhuma frase histórica E-022–E-028 nem evento integral não declarado se repete entre as divisões deste corpus; palavras e núcleos conhecidos são compartilhados deliberadamente. A separação não é independência estatística e as contagens de ocorrências não são contagens de palavras distintas.

Os campos `modifiers` anotam pares [índice, classe] com quatro funções na **convenção da tarefa**: neutral (adornos permitidos nos slots internos), possible (marcador de possibilidade explícito em prefixo), negate (negação explícita em prefixo) e other (funções não representadas). Ex.: `supostamente autorizara a passagem...` é possível na convenção; `autorizara supostamente a passagem...` fica fora da representação suportada, não é uma frase inválida em português. Adverbiais rotulados não constituem um dicionário universal. Ambiguidades de escopo da língua natural não são adjudicadas aqui. O gold é o fecho da chart sobre papéis autorais; não é uma anotação independente de português livre.

- Doze superfícies conhecidas (quatro neutras, quatro possíveis, duas negativas e duas other) são compartilhadas entre as famílias de ajuste, validação e teste.
- Cada validação, calibração e teste tem seis superfícies reservadas próprias (duas neutras, duas possíveis, duas other), disjuntas entre si e das superfícies de ajuste E-029. Ineditismo diz respeito ao ajuste E-029, não a todo histórico do projeto nem ao idioma. No teste, 24 positivos contêm neutro novo e 24 contêm prefixo possível novo; seus foils incluem posição interna de possível e other desconhecidos (12+12). Não testamos uma classe funcional inteiramente nova nem negação nova como positivo.
- OOD de teste: 12 possíveis conhecidos em posição não suportada, 24 negativos conhecidos em posição não suportada, 12 other conhecidos, 24 pares/objetos, 36 slots e quantidades não licenciadas, 12 possíveis novos internos e 12 other novos internos. A calibração tem 24 recombinações exclusivas; o teste, 36. Novidade topológica significa recombinação de operadores já existentes na chart.

Ajuste do gerador usa anotações de função do gen_train; o crítico usa apenas os spans positivos do guard_train e conserva a superfície literal dos modificadores, sem consultar os rótulos de função. `stratum`, `topology`, `group` e índices rotulados são usados na avaliação ou ajuste, não na execução normal. A validação seleciona thresholds, a calibração mede os gates antes do teste. O teste não altera pesos/limiares/corpus. Comandos (pasta `athenas-zero`, Python 3.10+):

```bash
export PYTHONPATH=src
python data/functional_scope_pt_v1/build_corpus.py
python experiments/train_functional_scope.py
python -m unittest discover -s tests
```

A regeneração é determinística. Sem flag, o treinador verifica byte a byte os dois relatórios e o checkpoint; `--write-report` regenera somente E-029. Resultado: 205/253 exatos e 0/132 OOD, 36/36 topologias inéditas, mas 0/48 válidos com modificador novo após crítica literal. A sondagem de prefixo sem crítico resolve 229/253, 24/48 inéditos e 0/132 OOD nesta amostra; não é a política publicada e não demonstra semântica de palavras arbitrárias. **E-029 não promovido.**
