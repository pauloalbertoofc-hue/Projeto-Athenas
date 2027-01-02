# E-055 — Controles discriminantes de viés compartilhado

## Pergunta e desenho
Dadas fontes replicadas e erros locais limitados (E-054), é possível separar concordância genuína de inversões sistemáticas compartilhadas? Compare controles ordinários fixos com seleção prospectiva de controles discriminantes, sem conhecer respostas. O objetivo é condicional ao contrato, às referências binárias declaradas, aos perfis de exposição e aos limites de erro. Não se afirma independência física das fontes nem validação externa das referências.

O desenho fixa fontes (2–4), custos positivos, limites inteiros de erro (0–2) por fonte e fase (descoberta/validação), até 16 controles com identificador distinto, fonte, fase, valor esperado, custo, papel e orçamento; 2–8 perfis incluindo `no_bias`. Cada perfil não nulo declara inversões compartilhadas nos pontos observáveis e inversões nos controles. Para um ponto, a resposta esperada é o valor desconhecido XOR exposição do ponto; para um controle, referência declarada XOR exposição do controle. Erros locais de pontos e controles consomem o mesmo limite de sua fonte/fase. Pontos reservados não participam.

## Identificabilidade e escolha prospectiva
Para um subconjunto de controles, dois perfis são robustamente separáveis se em alguma fonte/fase suas assinaturas de respostas previstas diferem em mais de duas vezes o limite de erro daquela fonte/fase. Caso contrário, as bolas de Hamming se interceptam em todas as faixas: constrói-se resposta comum aos controles e tabelas de pontos alternativas com respostas comuns. Não se presume que toda inversão nos pontos deixe um sinal nos controles. Os pares indistinguíveis e testemunhas são reportados, inclusive quando todos os candidatos seriam insuficientes.

A política ordinária seleciona todos os controles ordinários, sob orçamento. A discriminante enumera subconjuntos sob orçamento e maximiza lexicograficamente: (1) pares separados entre `no_bias` e perfis não nulos; (2) total de pares separados; (3) menor custo; (4) IDs lexicográficos. Não consulta resultados nem escolhe retroativamente. Contrato, desenho, política, subconjunto e cronograma são vinculados por digest canônico. A auditoria aceita apenas prefixo exato de respostas binárias na ordem vinculada; refaz toda a inferência. Para cada perfil, desconta erros de controles, calcula tabelas efetivas de pontos dentro dos limites restantes, e inverte segundo o perfil para obter tabelas verdadeiras condicionais. Reporta testemunhas, perfis e consenso de todos os sobreviventes.

## Desfechos
Prefixo: sem certificado terminal. História completa: `declared_shared_bias_required_conditionally` apenas quando `no_bias` é incompatível e algum perfil não nulo sobrevive; distinguir incompatibilidade de toda a família de evidência positiva de viés. Perfil único é diferente de necessidade de algum viés. Nenhum certificado atribui a causa a instrumento físico ou promove hipótese científica.

## Corpus e verificação
Calibração: 12 mundos, semente 8552027; teste separado: 24 mundos, semente 9552027. Cada mundo tem 3 fontes, 12 controles (4 ordinários, 8 discriminantes), orçamento 6, 7 perfis. Domínios de 2 a 4 características, limites zero para os menores e limites assimétricos para os demais. Cada mundo tem 14 trajetórias válidas (7 perfis × limpo/com erros limitados), mais conflito fora do modelo e referência incorreta (sem viés instrumental, referências reais invertidas segundo a assinatura de bias_a). Os erros limitados são sorteados prospectivamente por fonte/fase sobre todas as medições potenciais, compartilhadas pelas duas políticas. Referências do avaliador separadas e utilizadas após a trajetória; não incluem resultados reservados.

Oráculo independente enumera subconjuntos e respostas comuns por faixa; enumera tabelas de pontos por fase para verificar perfis e testemunhas, consenso, certificados e estados. Métricas por estrato: necessidade condicional, identificação única correta, incompatibilidade total, custo e observações. Não misturar cenários válidos com stress de referência incorreta, nem interpretar resultados sintéticos como taxas populacionais.

## Reproduzir
Na raiz athenas-zero:
```sh
PYTHONPATH=src python data/shared_bias_controls_v1/build_corpus.py
PYTHONPATH=src python data/shared_bias_controls_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_shared_bias_controls.py
PYTHONPATH=src python -m unittest discover -s tests
```
