# E-024 — Revisão de conjuntos por grupos de análise lexical

716 superfícies artificiais, com ID, grupo, partição, texto, união de spans/papéis anotados, conjunto ordenado de assinaturas, família de topologia e indicador de controle declarado. O gerador usa o renderizador de especificações E-022, não o analisador ou o modelo.

| Partição | Únicos | Ambíguos | OOD | Total |
|---|---:|---:|---:|---:|
| Treino | 98 | 61 | 48 | 207 |
| Validação | 66 | 41 | 32 | 139 |
| Calibração | 66 | 41 | 32 | 139 |
| Teste | 98 | 85 | 48 | 231 |

Formas não declaradas não repetem spans positivos dos corpora E-022/E-023 nem atravessam divisões E-024; nomes de locais, variantes verbais e marcadores formam famílias por partição. São palavras e construções controladas, por vezes artificiais ou pouco naturais, não material linguístico natural. Morfemas e templates se repetem entre famílias. Há três controles de aliases declarados por partição. O grupo gold de registro licencia de maneira operacional tanto um átomo longo (descrição de registro) como relato + evento quando o marcador de registro precede a descrição de autorização; demais relatos não licenciam essa fusão. "Conjecturar que" recebe dois papéis operacionais. Essas convenções não representam equivalência semântica geral ou verificação factual. O teste contém 24 frases de topologia inédita (registro dentro de condição e condições aninhadas com dual role) não usadas em desenvolvimento.

O congelado E-023 contextual multi é usado **internamente** apenas como gerador de candidatos: limiares CORE fixos do diagnóstico histórico e EXPANDED mais permissivo, sem alteração de pesos. Uma expansão lexical única propõe a fusão de dois spans report + event adjacentes em um possível event composto, sem cruzar conectores e sem contrariar alias exato. Não há inserção de palavras, verdade ou efeito. As duas árvores que tenham a mesma sequência de spans/papéis são agrupadas; nunca se retorna parte desse grupo. Enumeram-se todos os subconjuntos não vazios (até sete grupos) mais rejeição. Se o gold não é representável, o alvo correto seria rejeição. No treino e validação realizados, todos os envelopes com alternativas competitivas continham o gold: **nenhum alvo de rejeição competiu com conjuntos não vazios**, porque inválidos e válidos não recuperados já não tinham árvore. Esta é uma limitação central da avaliação; não alegamos aprendizado específico de rejeição quando falta hipótese.

A modalidade aditiva soma features de cada grupo; a estruturada acrescenta interações do subconjunto. Softmax listwise e gradiente manual, loss uma por sentença, dois seeds por modo. Seleção por CE validação e calibração separada dos limiares de confiança e margem. O teste não é usado no ajuste. O revisor aditivo recuperou 152/183 conjuntos, risco 3/155, OOD 0/48 e falsa unicidade 0/85; o estruturado 146/183, risco 12/158, OOD 0/48 e falsa unicidade 0/85. O oráculo de seleção limitado ao envelope só recupera 155/183. Zero OOD aceitos decorre também da ausência de árvore para os inválidos; não prova capacidade robusta de detectar OOD com envelope espúrio. As três falhas aditivas têm um marcador de relato de três palavras interpretado como negação; a árvore correta não estava no envelope.

Reprodução (raiz athenas-zero, PYTHONPATH=src):
~~~sh
python data/structured_scope_pt_v1/build_corpus.py
python experiments/train_structured_scope.py
python -m unittest discover -s tests
~~~
