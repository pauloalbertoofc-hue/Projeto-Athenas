# Athenas Zero 0.2.42 — Manual de operação local

O protótipo oferece uma **interface de linha de comando** (CLI) e um protocolo JSON versionado, sem servidor, login, acesso à rede ou dependência externa em tempo de execução. Ele recebe fatos, regras e consultas estruturadas, verifica evidências e apresenta uma resposta auditável. Interpreta apenas uma gramática explícita de português controlado, com confirmação anterior à inferência. Pedidos compostos têm perguntas controladas separadas por ponto e vírgula e referências declaradas; não interpreta perguntas livres nem verifica a verdade das fontes no mundo.

## 1. Obter e executar

Requisitos: Python 3.10+; Git é opcional se você já baixou o repositório como ZIP.

~~~bash
git clone https://github.com/pauloalbertoofc-hue/Projeto-Athenas.git
cd Projeto-Athenas/athenas-zero
~~~

Linux/macOS:

~~~bash
export PYTHONPATH=src
python -m athenas_zero --version
python -m athenas_zero demo
~~~

Windows PowerShell, na pasta `athenas-zero`:

~~~powershell
$env:PYTHONPATH = "src"
python -m athenas_zero --version
python -m athenas_zero demo
~~~

Use `python3` se o seu ambiente chamar o interpretador dessa forma. Nenhuma instalação de biblioteca de ML é necessária. A distribuição atual é por código-fonte: não há instalador gráfico ou pacote publicado em registro.

## 2. Comandos principais

| Comando | Finalidade |
|---|---|
| `python -m athenas_zero demo` | Executa um exemplo fictício, em texto |
| `python -m athenas_zero demo --alternative --no-repair` | Verifica uma prova alternativa válida, sem repará-la |
| `python -m athenas_zero query --base ... --request ...` | Executa consulta em arquivos JSON, saída JSON por padrão |
| `python -m athenas_zero verify-proof --base ... --certificate ...` | Verifica um certificado de uma polaridade |
| `python -m athenas_zero interpret --lexicon ... --text ...` | Exibe consultas possíveis sem inferir |
| `python -m athenas_zero ask --base ... --lexicon ... --text ...` | Prévia; execute com `--confirm ID` para selecionar uma consulta |
| `python -m athenas_zero interpret-many --lexicon ... --text ... [--context ...]` | Prévia de planos ordenados de perguntas independentes |
| `python -m athenas_zero ask-many --base ... --lexicon ... --text ... [--context ...]` | Confirmar plano inteiro com `--confirm ID` |
| `python -m athenas_zero propose --lexicon ... --checkpoint ... --subject ... --phrase ...` | Sugestões semânticas não verificadas, sem inferência |
| `python -m athenas_zero --help` | Mostra opções disponíveis |

A flag `--format text` habilita apresentação para leitura em query; `--format json` produz protocolo de integração. Para ativar o ranker treinado da Athenas, acrescente:

~~~bash
python -m athenas_zero demo --checkpoint models/synthetic_pt_v1/causal_mlp_v1.json
~~~

O checkpoint é opcional. Sem ele, são usadas formulações fixas. A rede escolhe somente formulações aprovadas pelo estado verificado; não decide os fatos. O CLI reconhece os formatos próprios MLP e Transformer; o carregador verifica estrutura, dimensões e números finitos segundo os contratos dos modelos, mas o formato sozinho não autentica a procedência de pesos fornecidos por alguém. Use os checkpoints identificados no repositório.

## 3. Exemplo completo

Os arquivos já estão em [examples/diamond](../examples/diamond):

~~~bash
python -m athenas_zero query --base examples/diamond/base.json --request examples/diamond/request.json --format text

python -m athenas_zero query --base examples/diamond/base.json --request examples/diamond/request.json --candidate examples/diamond/candidate.json --no-repair

python -m athenas_zero verify-proof --base examples/diamond/base.json --certificate examples/diamond/certificate.json
~~~

O cenário fictício contém as arestas A→B→D e A→C→D, além de um fato explícito negativo de alcance A→D. A consulta `reach('A', 'D')` resulta em CONFLICT, a consulta A→B em SUPPORTED e D→A em UNKNOWN. O rascunho de exemplo usa C como vértice intermediário em vez da prova canônica via B. Na versão 0.1.0 é aceito sem reparo; as duas evidências são mantidas.

## 4. Contrato JSON 1

Todos os arquivos são UTF-8 e têm limite de leitura de 8 MiB por arquivo. Campos desconhecidos, chaves duplicadas, valores numéricos não finitos e strings com substitutos Unicode isolados são rejeitados pelo protocolo do CLI.

### Base

Exemplo mínimo (fato e regra):

~~~json
{
  "schema": 1,
  "facts": [
    {
      "literal": {"predicate": "registered", "terms": ["ana"], "negative": false},
      "source": "example-record"
    }
  ],
  "rules": [
    {
      "name": "example-rule",
      "premises": [
        {"predicate": "registered", "terms": [{"variable": "x"}], "negative": false}
      ],
      "conclusion": {"predicate": "eligible", "terms": [{"variable": "x"}], "negative": false}
    }
  ]
}
~~~

Os predicados e nomes de variáveis são identificadores Python válidos. Termos constantes são strings não vazias; variáveis são objetos explícitos `{"variable": "x"}`. O sinal é um booleano real, não 0 ou 1. A conclusão não pode conter variáveis ausentes das premissas. O exemplo é abstrato, não representa autorização real.

### Consulta

~~~json
{
  "schema": 1,
  "queries": [
    {"predicate": "eligible", "terms": ["ana"], "negative": false}
  ]
}
~~~

São admitidas de 1 a 32 consultas ground distintas. Uma consulta negativa usa o mesmo predicado/termos com `negative: true`.

### Candidato e certificado

Use o exemplo [candidate.json](../examples/diamond/candidate.json). Cada elemento de `answers` contém `query`, `status`, `support`, `refutation`. O estado é um dentre `supported`, `refuted`, `conflict`, `unknown`.

Cada etapa da prova possui `literal`, `sources`, `rule`, `premises` e `round`. Uma etapa base tem fonte não vazia, regra nula, premissas vazias e rank zero. Uma etapa derivada tem fontes vazias, nome da regra, premissas ground na ordem declarada na regra e rank estritamente superior aos das premissas. A ordem das etapas na lista pode variar. Fontes citadas podem ser um subconjunto não vazio das fontes efetivamente fornecidas para aquele literal assinado. O certificado não admite passos duplicados ou irrelevantes ao seu literal raiz.

O certificado isolado ([certificate.json](../examples/diamond/certificate.json)) contém `schema`, `root` e `proof`. A sua validação demonstra **uma derivação dentro da base**, e não ausência ou presença da outra polaridade. Para obter o estado da consulta, use query, que calcula o fecho completo e verifica as duas polaridades.

### Resposta

O JSON é versionado por `schema: 1` e `version: "0.2.4"`. Contém:

- `status`: `verified` ou `abstained`. O primeiro indica conformidade lógica e estrutural dentro da base, não verdade externa.
- `scope`: `supplied_knowledge_base_only`.
- `verified_answer`: objeto de respostas e provas aprovadas, ou `null` na abstenção.
- `initial_review` e `final_review`: aprovação e problemas tipados por consulta.
- `revised`: indica que houve reconstrução pelo fecho após reprovação.
- `closure_facts`, `match_attempts`: instrumentação do motor.
- `phrases`: expressão selecionada, origem neural/determinística e pontuações de linguagem, quando aplicável.
- `reason`: explicação da abstenção, ou `null`.

Rascunhos não verificados não são retornados como respostas. O verificador de certificado retorna outro envelope: `valid`, `root`, `scope: certificate_only_not_truth_status`, `checked_steps` e `issues`.

### Códigos de saída

| Código | Interpretação |
|---:|---|
| 0 | Resposta verificada, certificado válido ou interpretação única (interpret/interpret-many) ou sugestões não verificadas (propose) |
| 2 | Sintaxe/entrada inválida, arquivo não acessível ou checkpoint incompatível; diagnóstico em stderr |
| 3 | Abstenção (query/demo/ask/ask-many confirmado) ou certificado inválido (verify-proof) |
| 4 | Interpretação não única/não suportada, confirmação ausente ou incompatível, ou abstenção de propose; nenhuma inferência |

Para capturar o retorno: Bash `echo $?`; PowerShell `$LASTEXITCODE`. Não trate qualquer saída textual como confirmação: use os códigos e campos de status.

## 5. Limites e abstenção

O CLI aceita `--max-rounds` de 1 a 1024 (padrão 128), `--max-facts` de 1 a 10.000 (padrão 10.000), `--max-matches` de 1 a 1.000.000 (padrão 100.000). O verificador de certificados admite até 10.000 etapas por prova, ajustável para menos por `--max-steps`.

~~~bash
python -m athenas_zero demo --max-facts 1 --format json
~~~

Esse comando se abstém com código 3, sem resposta parcial. A opção `--no-repair` rejeita rascunhos incorretos, permitindo examinar falhas de revisão. Sem a opção, respostas são reconstruídas pelo fecho e submetidas à segunda verificação.

## 6. Reproduzir aceitação

Na pasta `athenas-zero` com PYTHONPATH definido:

~~~bash
python -m unittest discover -s tests -q
python experiments/evaluate_prototype.py
python experiments/evaluate_portuguese.py
python experiments/evaluate_composition.py
python experiments/train_semantic.py
python experiments/train_robust_semantic.py
python experiments/train_semantic_critic.py
python experiments/evaluate_temporal.py
python experiments/train_event_learning.py
python experiments/train_factored_events.py
# Regenerar o relatório E-010
python experiments/evaluate_prototype.py --write-report
# Regenerar o relatório E-011
python experiments/evaluate_portuguese.py --write-report
# Regenerar o relatório E-012
python experiments/evaluate_composition.py --write-report
# Regenerar modelo e relatório E-013 (treina todas as sementes)
python experiments/train_semantic.py --write-report
# Regenerar exclusivamente checkpoint e relatório v2
python experiments/train_robust_semantic.py --write-report
python experiments/train_semantic_critic.py --write-report
python experiments/evaluate_temporal.py --write-report
python experiments/train_event_learning.py --write-report
python experiments/train_factored_events.py --write-report
~~~

[Relatório por caso](../experiments/results/prototype_v1.json). A suíte histórica E-009 preserva explicitamente o modo canônico, para reproduzir o resultado negativo de 0.0.9; o protótipo 0.1.0 usa validação geral por padrão.

## 7. Interpretação controlada e confirmação

Use o [léxico de exemplo](../examples/diamond/lexicon.json).

~~~bash
python -m athenas_zero interpret --lexicon examples/diamond/lexicon.json --text "A não alcança nó central?"
python -m athenas_zero ask --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --text "A alcança D?"
~~~

A primeira frase tem duas interpretações assinadas: negação de reach(A,B) ou reach(A,C). A segunda possui apenas reach(A,D), mas mesmo assim exige confirmação. Copie o ID completo de 64 dígitos hexadecimais e repita:

~~~bash
python -m athenas_zero ask --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --text "A alcança D?" --confirm ID_COPIADO
~~~

Substitua ID_COPIADO pelo valor exibido, sem alterar o texto ou léxico. O estado de evidência é CONFLICT nesta base. A ausência de evidência para D alcança A? é UNKNOWN após confirmação; já uma entidade sem alias produz interpretação unsupported antes da inferência. Não são o mesmo diagnóstico.

### Léxico JSON (schema 1)

~~~json
{
  "schema": 1,
  "entities": [
    {"constant": "ana", "types": ["pessoa"], "aliases": ["Ana Lúcia", "Ana"]},
    {"constant": "sala-a", "types": ["sala"], "aliases": ["Sala Azul"]}
  ],
  "relations": [
    {"predicate": "access", "arity": 2, "aliases": ["tem acesso a"], "subject_type": "pessoa", "object_type": "sala"},
    {"predicate": "ready", "arity": 1, "aliases": ["está pronta"], "subject_type": "pessoa", "object_type": null}
  ]
}
~~~

Cada constante e predicado aparece uma única vez; aliases podem coincidir entre declarações. Os tipos são identificadores definidos no léxico; null significa ausência de restrição naquela posição. Predicados unários exigem object_type null. A aridade de predicados conhecidos na base deve coincidir. O léxico não acrescenta fatos à base nem prova que uma entidade possui propriedade.

Gramática: sujeito, opcionalmente NÃO, relação e, se a relação for binária, objeto. Termine com ?. Prefixo opcional É verdade que em perguntas. Também aceita Verifique se ou Confirme se com ponto ou interrogação. Acentos são preservados (NFC), diferenças de maiúsculas/minúsculas e espaços normalizadas. Não há correção automática de palavras, pronomes, quantificadores, consultas múltiplas, perguntas abertas ou coordenação. Os prefixos e a negação têm tratamento reservado.

Limites: 512 caracteres, 32 tokens, 6 tokens por alias, 16 aliases por declaração, 256 entidades, 128 predicados, 16 candidatos distintos, 4096 combinações examinadas. Exceder o orçamento de interpretação não retorna lista parcial.

Com --format json, o envelope contém schema, version, interpretation (status, reason, normalized, lexicon_sha256, candidates), confirmation, selected_id e execution. Antes da confirmação, execution é null. Os estados de interpretação são unique, ambiguous e unsupported; confirmation pode ser null (interpret), confirmation_required, clarification_required, unavailable, confirmation_mismatch ou confirmed. O ID vincula a versão da gramática, léxico canônico, texto normalizado e literal assinado; não é assinatura digital, autenticação, autorização ou compromisso com uma versão da base. Não armazena sessão. A confirmação não valida a veracidade de fatos. O comando interpret não lê a base. Mesmo ask só abre a base após confirmação compatível.

O [relatório E-011](../experiments/results/portuguese_v1.json) apresenta os casos individuais e estados observados.

## 8. Consultas compostas e contexto explícito (0.1.2)

Use o arquivo [context.json](../examples/diamond/context.json), juntamente com o léxico e a base do exemplo.

~~~bash
python -m athenas_zero interpret-many --lexicon examples/diamond/lexicon.json --context examples/diamond/context.json --text "@origem alcança @destino?; @origem não alcança nó central?"
~~~

O primeiro componente é reach(A,D); o segundo é ambíguo entre a negação de reach(A,B) e de reach(A,C). A saída mostra os dois planos ordenados completos. Selecione o ID de um plano e execute:

~~~bash
python -m athenas_zero ask-many --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --context examples/diamond/context.json --text "@origem alcança @destino?; @origem não alcança nó central?" --confirm ID_COPIADO
~~~

A consulta A→D tem conflito; as duas negações alternativas são refutadas nessa base. Use o ID completo mostrado na prévia. Sem confirmação, ask-many retorna código 4 e não abre a base. O contexto é opcional; sem ele, use aliases normais do léxico, nunca referências desconhecidas.

### Contexto JSON (schema 1)

~~~json
{
  "schema": 1,
  "bindings": [
    {"name": "origem", "constant": "A"},
    {"name": "destino", "constant": "D"}
  ]
}
~~~

O nome é único, com 1 a 32 caracteres ASCII: começa com a-z e continua com a-z, 0-9 ou sublinhado. Use @nome no texto, sujeito à normalização de caixa da gramática. A constante deve corresponder exatamente a uma entidade do léxico; tipos continuam sendo verificados. A referência é resolvida diretamente para a entidade, não expandida para um alias que poderia ter homônimos. Pode haver até 32 vínculos. Campos extras, duplicatas, IDs ausentes e tipos errados são rejeitados. Nada é gravado entre invocações. Não há referência implícita a respostas anteriores.

### Composição e protocolo

Uma mensagem tem 1 a 8 cláusulas, separadas por ponto e vírgula ASCII, cada uma com a pontuação e gramática individual do §7 intactas. Não se aceita cláusula vazia, ponto e vírgula final, conjunção implícita ou mistura de consultas com atualizações de fatos. Todo o texto tem limite de 2048 caracteres; cada cláusula mantém os limites do interpretador anterior. O máximo de planos completos é 16. O interpretador calcula o tamanho do produto de candidatos antes de enumerá-lo. Cláusula inválida ou limite excedido implica nenhuma opção executável, sem resultados parciais.

Em --format json, interpretation contém:

- semantics: ordered_independent_queries, sem valor lógico agregado;
- status, reason, normalized, lexicon_sha256, context_sha256 e context canônico;
- clauses: diagnóstico por índice de cláusula, status, razão e número de candidatos locais;
- candidates: ID do plano, clause_queries em ordem, query_request deduplicado na primeira ocorrência e clause_to_query, vetor de índices a partir de zero.

Exemplo: se três cláusulas produzem [P,Q,P], query_request é [P,Q] e clause_to_query é [0,1,0]. P e ¬P são consultas distintas. Planos com requisições deduplicadas idênticas, mas correspondências diferentes, continuam distintos. Após confirmação, execution.verified_answer.answers segue a ordem de query_request. Em abstenção, verified_answer é null, sem respostas de parte da lista.

O identificador de plano depende da gramática batch-1, léxico, contexto inteiro, texto normalizado e sequência assinada de cláusulas. Uma mudança de vínculo, ainda que não utilizado, exige seleção nova. IDs de interpret/ask individuais não confirmam um plano composto, nem o inverso; a compatibilidade dos IDs individuais existentes é preservada.

As consultas são independentes e respondidas em uma execução de inferência/revisão; não representam P ∧ Q, não criam fatos e não são um fluxo de ações. Os estados de interpretação e execução não se confundem. A base permanece fora do hash de confirmação, que não é assinatura nem controle de acesso. Veja [E-012](../experiments/results/composition_v1.json).

## 9. Sugestões semânticas neurais (0.1.3)

O comando propose é uma interface de pesquisa separada, não uma extensão automática de ask. Ele usa um checkpoint de classificação de relações, que não pode ser usado como ranker de provas ou frases.

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v1/relation_mlp_v1.json --subject "Ana Lúcia" --phrase "tem credencial de acesso a" --object "Sala Azul"
~~~

A frase intermediária é uma paráfrase não cadastrada como alias exato da relação. O checkpoint selecionado sugere access('ana','room_a'), com score aproximado 0,908. Isso não prova que Ana tenha acesso à sala. O modelo só classifica a frase da relação em quatro conceitos (access, reserve, ready, trained). Entidades são resolvidas por alias exato, utilizando o léxico; a aridade é determinada pela presença de --object. Use --negative para indicar polaridade negativa explicitamente. O token português “não” é reservado e proibido na frase intermediária; a gramática não aprende a interpretar negação implícita. O comando não aceita --base nem --confirm e não executa consultas.

Em JSON: scope unverified_neural_suggestions_only; status proposed ou abstained; reason, subject, phrase, object, negative, threshold, scores e candidates. Scores são ativações sigmoid não calibradas; não são probabilidades confiáveis de intenção ou verdade. Candidatos são literais assinados, mas não contêm IDs de confirmação. A saída de propose não possui o contrato de entrada de query; seu checkpoint não serve como ranker de inferência. As interfaces anteriores continuam inalteradas. Caso uma pessoa queira consultar uma base, deve formular deliberadamente uma consulta estruturada ou uma pergunta controlada e confirmá-la pelo protocolo correspondente; não há transferência automática.

Limites: frase de até 160 caracteres e 16 palavras; aliases de entidade até 512 caracteres; vocabulário de até 4096 features, largura interna até 32, até 16 etiquetas; no máximo 16 candidatos concretos e 4096 tentativas de combinação de entidades. Ao exceder os limites de candidatos ou tentativas, nenhuma proposta parcial é retornada. Entidades ausentes e ausência de features léxicas reconhecidas provocam abstenção. Um predicado só pode ser sugerido se estiver no léxico e tiver aridade/tipos compatíveis.

**Resultado e advertência:** 43/54 conjuntos de teste exatos; 9/22 frases fora do domínio receberam sugestões indevidas (p.ex., revogação de acesso). Trata-se de corpus sintético pequeno, com famílias separadas, mas vocabulário compartilhado. Não é adequado usá-lo como árbitro autônomo da intenção, autorização, negação, fatos ou decisões reais. A separação entre sugestões e inferência é intencional.

[Relatório E-013](../experiments/results/semantic_v1.json) · [corpus](../data/semantic_pt_v1/README.md) · [checkpoint](../models/semantic_pt_v1/relation_mlp_v1.json).

## 10. Proposta seletiva e contraste semântico (0.1.4)

A CLI propose aceita o formato legado semantic_relation_mlp (schema 1, e schema 2 para features ordenadas), ou o envelope selective_semantic_relation (schema 1) contendo model e policy. Os checkpoints v1 continuam funcionando; nenhum modelo novo é escolhido automaticamente pelo sistema. Use explicitamente:

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v2/selective_relation_v2.json --subject "Ana Lúcia" --phrase "tem acesso a" --object "Sala Azul"
~~~

O envelope policy contém low, high e always_abstain. Para cada score elegível, abaixo de low exclui a etiqueta; a partir de high inclui; na faixa [low,high) recusa todas as sugestões. Quando low=high, a faixa é vazia e temos limiar simples. always_abstain true recusa tudo, inclusive score 1. Não existe resposta parcial em faixa de dúvida e a filtragem por aridade, tipo, alias e orçamento permanece. A ausência de features léxicas também força recusa; a saída inclui policy, feature_mode e reason (uncertain_score_band, below_policy_threshold, policy_always_abstain ou outras razões já existentes). Sem acesso à base; nenhum ID de confirmação.

O modelo experimental fornecido usa low=high=0,50 (modo ordered, semente 43). Foi escolhido pela validação de 46 frases, com 18/24 suportados exatos, 1/22 falsos aceites OOD e risco 1/19. No teste de 64 frases, 18/32 suportados exatos, 13/32 falsos aceites OOD e risco 16/34. A meta empírica de 10% para cada risco não transferiu. A política alternativa de faixa, também selecionada pela validação dessa semente (0,5–0,6), obteve 9/32 falsos aceites e 11/29 risco no teste, igualmente acima das metas. Não a substituímos retrospectivamente.

**Atenção:** apenas pesquisa. Os scores sigmoid continuam não calibrados como probabilidade de significado. A seleção de limiar foi empírica e não dá limite estatístico garantido. O checkpoint v2 registra a arquitetura/política, enquanto o relatório registra transfer_limits_passed=false. Não use sugestões sem revisão humana para decidir fatos ou intenção; o motor auditável anterior é separado. O script retorna sucesso de execução/reprodução, não certificação da hipótese de transferência. Artefatos: [corpus contrastivo](../data/semantic_pt_v2/README.md), [relatório E-014](../experiments/results/robust_semantic_v2.json), [checkpoint](../models/semantic_pt_v2/selective_relation_v2.json).

## 11. Capacidade e fronteiras

- Entrada estruturada e raciocínio finito, com prova/fonte e tratamento de conflitos.
- Verificação de certificados de regras assinadas, substituições e dependências, inclusive derivações alternativas.
- Proposta neural experimental de quatro relações com slots explícitos, sem acoplamento automático à inferência.
- Interpretação de gramática controlada com léxico e contexto explícitos; composição de perguntas independentes e confirmação atômica do plano; sem perguntas livres ou verificação de fatos externos; não usa modelos existentes, serviços de IA ou retrieval na internet.
- Não há aplicação web, servidor público, autenticação, conversação livre, processo autônomo ou execução de comandos fornecidos em textos. A interface desta edição é CLI local.
- Não é recomendável usar este protótipo como única autoridade em decisões reais críticas. A lógica é relativa à base, que pode estar incorreta ou incompleta.

Consulte a [apostila](APOSTILA.md) e o [registro de evolução](EVOLUCAO.md) para fundamentos, limitações e próximos experimentos.

## 11. Crítico recorrente opcional (0.1.5)

~~~bash
python -m athenas_zero review-proposal --lexicon examples/semantic/lexicon.json --proposer models/semantic_pt_v2/selective_relation_v2.json --critic models/semantic_pt_v3/recurrent_critic_v3.json --subject 'Ana Lúcia' --phrase 'tem acesso a' --object 'Sala Azul'
~~~

`--object` define aridade 2; omita-o para aridade 1. `--negative` é sinal explícito, não forneça negação na expressão. O crítico usa seu próprio modelo recorrente e aceita somente o conjunto não vazio exatamente igual ao proponente. Se o grounding estiver incompleto, recusa tudo. Não substitui candidatos, não consulta fatos, não executa ferramentas. O checkpoint da revisão exige o SHA-256 da representação canônica do proponente e contrato de etiquetas correspondente. Alterar pesos ou política do proponente exige nova revisão experimental.

O envelope JSON contém `review.proposer_sha256`, `review.proposed_predicates`, `review.critic_order`, `review.critic_scores`, `review.critic_policy`, `review.status` e `review.reason`. Acordo e grounding retornam 0; abstenção retorna 4 com lista de candidatos vazia; incompatibilidade de checkpoint ou entrada inválida retorna 2. O escopo permanece `unverified_neural_suggestions_only`. Nem o acordo, nem a recusa representam uma decisão sobre a verdade da proposição. Não há ID de confirmação.

**Limitação experimental importante:** E-015 não conseguiu transferir as metas de risco de 10% ao teste. O filtro preservou 0/22 propostas corretas e rejeitou 18/19 erradas; a única proposta preservada estava errada. Não habilite automaticamente, nem substitua `propose`, `ask` ou `query`. Para reprodução, use `python experiments/train_semantic_critic.py` com PYTHONPATH=src; `--write-report` sobrescreve exclusivamente os artefatos v3.

## 12. Interpretar estado terminal de eventos (0.1.6)

Modo isolado para descrições hipotéticas, com os mesmos slots em todas as cláusulas (aridade 1 ou 2). Não há grounding de nomes, execução de eventos, consulta a uma base, prova ou confirmação. Não confundir com `ask`.

~~~bash
python -m athenas_zero interpret-state --contract examples/temporal/contract.json --arity 2 --text 'liberou o acesso depois de bloquear o acesso'
python -m athenas_zero interpret-state --contract examples/temporal/contract.json --arity 2 --initial examples/temporal/initial.json --text 'não bloqueou o acesso'
python -m athenas_zero interpret-state --contract examples/temporal/contract.json --arity 1 --text 'concluiu o preparo em seguida concluiu o treinamento'
~~~

**Gramática controlada:** uma expressão de evento declarada no contrato, opcionalmente precedida por `não`; uma cadeia separada por `depois`, `e depois`, `em seguida`, `então` ou `e então`; ou um par binário `X antes de Y` / `X depois de Y`. O binário é exclusivo (não admitem-se encaixes ou mistura de operadores). No binário retrospectivo, a ordem cronológica é Y→X. Toda descrição representa a hipótese de que a sequência indicada foi considerada até o final, e não uma afirmação sobre futuro ou passado reais. `não X` nega apenas a ocorrência do evento, preservando o estado. Não confundir com negação de uma proposição de estado. Pontuação e palavras modais não declaradas provocam abstenção; não normalizamos retirando acentos nem adivinhamos apelidos. A entrada usa até 512 caracteres, 64 palavras e 12 eventos.

Contrato JSON (schema 1, kind controlled_temporal_contract): `labels` contém objetos predicate/arity; `aliases` contém predicate/arity/phrase/effect. Efeitos válidos: active, inactive, unknown. Aliases são únicos por aridade; todos os rótulos têm ao menos um alias. Conectores temporais reservados e a palavra de negação não podem ocorrer dentro de alias. O estado inicial, se fornecido, é objeto predicate→estado, limitado aos predicados da aridade; omissões começam unknown. Nenhum estado é persistido ou alterado externamente.

Saída: `scope=hypothetical_temporal_description_only`; `status` interpreted ou abstained; `reason`, `arity`, `initial`, `terminal` (mapa completo ou null na recusa), `active_predicates` e `trace`. Cada passo da trilha contém chronological_index/surface_index (base zero), predicate, event, declared_effect, negated_event, before, after. Mesmo quando todos os estados estão inativos/desconhecidos, pode haver interpretação válida (exit 0). Recusa integral (exit 4) nunca emite trilha parcial. Entrada inválida (exit 2) não emite saída JSON. `--base`, `--confirm` e checkpoints neurais não fazem parte do modo.

No experimento, `temporal_agreement` apenas compara o conjunto de um proponente com o estado interpretado: rejeita ausência de suporte, estado inativo, estado desconhecido e conjuntos parciais, sem produzir novos rótulos. Essa revisão não integra o CLI de inferência nem substitui automaticamente outros módulos. E-016 passou os critérios empíricos do interpretador dentro de uma amostra sintética com contrato conhecido, não certifica português livre. 16 paráfrases positivas ficaram sem interpretação.

## 13. Reconhecimento aprendido de eventos experimental (0.1.7)

O comando `interpret-learned-state` é semelhante ao modo contratual `interpret-state`, mas exige adicionalmente um checkpoint de evento próprio. Preserva a gramática, a aridade e o estado inicial da versão anterior. Aliases exatos têm prioridade. Segmentos restantes são classificados numa cabeça softmax por aridade (dois predicados × três efeitos e uma classe unsupported, 7 por aridade no contrato atual). Sua política tem confiança mínima, diferença mínima dos dois maiores scores e fallback always_abstain. Segmentos de até 100 caracteres e oito palavras, sem marcadores internos de escopo; nunca truncamos ou removemos negação. A negação externa permanece identidade de ocorrência.

~~~bash
python -m athenas_zero interpret-learned-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v1/learned_events_v1.json --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
python -m athenas_zero interpret-learned-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v1/learned_events_v1.json --arity 2 --text 'renovou a licença de ingresso'
~~~

Pode-se fornecer `--initial examples/temporal/initial.json` para uma hipótese de aridade 2. O envelope inclui `recognition_scope=experimental_learned_event_suggestions_only`, `learned_contract_sha256`, `learned_policy` e `learned_rejection`. Cada passo de uma interpretação completa informa recognition.source declared ou learned (confidence e margin se aprendido). Se qualquer segmento for recusado, não há trilha, terminal ou candidatos parciais. Código 0: interpretação completa; 4: recusa; 2: entrada/checkpoint inválido, inclusive se o contrato divergir do SHA-256 canônico vinculado aos pesos. Hash vincula versões, não certifica autenticidade de origem.

**Checkpoint publicado:** `always_abstain=true` na política aprendida, pois todos os limiares que atendiam às restrições na calibração apresentaram zero aceites. Aliases declarados são processados normalmente; o segundo exemplo recusa. Não substituir a política por limiar fixo do relatório em operação: apesar de 42/72 eventos inéditos exatos no diagnóstico, houve risco 31/73 e 11/24 falsos aceites OOD. O compositor com eventos anotados acertou 120/120 trilhas e estados; com a decisão neural fixa acertou somente 36/120. Não habilitar esse modo no caminho de confirmação/inferência. Não emite fatos, ID de confirmação ou execução.

Reprodução: `python data/event_pt_v1/build_corpus.py` reescreve os dois corpora; `python experiments/train_event_learning.py` reproduz pesos e relatório E-017 sem gravá-los. A opção `--write-report` regenera esses dois artefatos. Todos os dados e métricas do teste já publicados são históricos para a próxima etapa.

## 14. Cabeças condicionais e revisão de sequência (0.1.8)

~~~bash
python -m athenas_zero interpret-factored-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v2/factored_events_v1.json --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
python -m athenas_zero interpret-factored-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v2/flat_comparison_v1.json --arity 2 --text 'concedeu a autorização do laboratório'
~~~

O comando novo, explícito e experimental, aceita checkpoint conditional_temporal_events com rede factored_event_mlp ou event_softmax_mlp, política de evento e política de sequência; exige fingerprint canônico e classes do contrato. O arquivo fatorado inclui cabeças de ocorrência, predicado e efeito condicional por predicado, compondo scores de classe conjunta. O checkpoint plano é a baseline retreinada em E-018. Aridade, gramática e `--initial` mantêm a semântica hipotética anterior. Não há slots de entidades reais, `--base`, confirmação, certificados ou execução.

Eventos declarados continuam prioritários. Para eventos aprendidos, a decisão local considera confiança, margem e classe OOD; somente após interpretação integral, aplica-se a regra de sequência ao produto dos scores conjuntos dos componentes aprendidos (aliases exatos não entram no produto). Essa pontuação é heurística, não garantia de correção, e não presume independência. Se a regra de sequência recusar, o estado terminal, os predicados ativos e toda a trilha são removidos, mesmo se todos os eventos isolados foram aceitos. Nenhuma proposta parcial é emitida.

O envelope JSON acrescenta `recognition_scope`, `learned_contract_sha256`, `learned_event_policy`, `learned_sequence_policy`, `learned_sequence_score` (null se falhou antes do cálculo) e `learned_rejection`. Passos completos indicam recognition.source declared ou learned; para aprendidos, confidence/margin e, na rede fatorada, occurrence_score/predicate_score/effect_score. Os três fatores multiplicam o score da classe aceita. Código 0 interpretação hipotética, 4 abstenção integral, 2 contrato/entrada/checkpoint inválido.

**Limites publicados:** a rede plana passou os critérios empíricos de evento em E-018, mas não a cobertura de sequência (93/240). A rede fatorada passou risco e cobertura de evento, mas não OOD (7/60); a política de sequência fatorada `learned_abstain=true` é explícita. A variante com apenas regra local aceitou 146/240 sequências corretamente no teste, mas falhou as restrições na calibração separada; não substituir pela regra local retrospectivamente. Dessa forma o artefato publicado fatorado resolve aliases conhecidos e recusa fallback aprendido. Nenhum modo é padrão do motor de inferência.

Reprodução: `python data/event_pt_v2/build_corpus.py` regenera corpora v2; `python experiments/train_factored_events.py` compara pesos, casos e relatório; `--write-report` sobrescreve apenas esses artefatos E-018.

## 15. Revisão de modalidade independente (0.1.9)

Não é uma interpretação de língua livre. A revisão primeiro classifica a modalidade da expressão candidata pelo prefixo, depois o backbone fatorado avalia predicado e efeito, e por fim a regra de sequência decide se a trilha completa pode ser apresentada. A ocorrência afirmada é uma categoria textual do corpus, não verificação do acontecimento no mundo.

~~~bash
python -m athenas_zero interpret-modal-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v3/subword_modality_v1.json --arity 2 --text 'conferiu a credencial da cantina'
~~~

Se a entrada for aceita, a trilha hipotética traz `recognition.source` declared ou learned; em passos learned, `modality_scores` (asserted, intention, attributed, uncertain), confiança e margem do evento. O hash canônico do backbone inteiro é verificado; trocar pelo checkpoint plano ou editar o contrato resulta em entrada inválida. O resultado explicita `recognition_scope: experimental_modality_review_only`, `modality_policy`, `learned_event_policy`, `learned_sequence_policy`, `learned_sequence_score` e `learned_rejection`.

- **0:** interpretação hipotética completa.
- **4:** recusa integral (terminal nulo, trilha vazia); nenhuma alteração de estado externa.
- **2:** argumentos, esquema, backbone ou contrato inválidos.
- Aliases declarados continuam prioritários, inclusive quando o fallback aprendido é recusado. `--initial arquivo.json` informa apenas hipóteses iniciais. Não aceita `--base` ou confirmação de execução.
- Para comparação, troque apenas `--checkpoint` para `models/event_pt_v3/word_modality_v1.json`. Ambos têm os mesmos limiares selecionados; as representações e pesos são distintos.
- Limitação constatada: “conferiu a credencial da cantina segundo relatos” pode ser interpretado como afirmado mesmo com a ressalva. Ambos os modelos erraram 34/72 casos sufixais. A aprovação nos testes prefixais não autoriza uso em linguagem livre, nem no lugar dos comandos explícitos anteriores.

Reprodução (ambiente sem serviços externos):
~~~bash
python data/event_pt_v3/build_corpus.py
python experiments/train_modality.py
python -m unittest discover -s tests
~~~
A execução normal verifica igualdade dos artefatos publicados; `--write-report` regenera exclusivamente E-019. Os pesos E-018 permanecem congelados.

## 16. Escopo de modalidade do segmento (0.2.0)

~~~bash
python -m athenas_zero interpret-scope-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v4/relative_scope_v1.json --arity 2 --text 'liberou o acesso'
~~~

O formato novo exige um checkpoint scope_temporal_review, um backbone E-018 exato e o contrato correspondente. Não é o formato modal_temporal_review E-019. O núcleo de revisão foi compartilhado sem alterar a saída antiga; a chave recognition_scope passa a experimental_full_segment_modality_review_only apenas no comando novo. Em passos aprendidos, mantém recognition.modality_scores, confidence e margin. O hash canônico vincula a versão exata; aliases declarados continuam prioritários. O modo não produz fatos verificados, não aceita --base nem --confirm e não executa. Códigos 0/4/2 e --initial seguem a semântica anterior; recusa integral tem terminal nulo e trilha vazia.

Para comparação, use --checkpoint com outro arquivo de models/event_pt_v4: prefix_scope_v1.json, global_scope_v1.json, attention_scope_v1.json. Os modelos global e relativo atingiram as metas prefixal, interna e sufixal no experimento sintético; prefixo e atenção tiveram política de sequência de recusa aprendida. Não remover o fallback com base em observação posterior do teste. Pesos de atenção são diagnóstico de pooling, não explicação causal; estão no relatório de casos, não são justificativa factual.

Reprodução independente do serviço:
~~~bash
python data/event_pt_v4/build_corpus.py
python experiments/train_scope.py
python -m unittest discover -s tests
~~~
O treino verifica igualdade de quatro checkpoints e três relatórios; --write-report regenera só E-020. Os checkpoints E-018 e E-019 não são modificados. Não há suporte a discurso livre, escopo aninhado de múltiplos eventos ou verdade no mundo; os casos empilhados não testam aninhamento, só múltiplas ressalvas no segmento.

## 17. Árvore explícita de operadores (0.2.1)

Sintaxe fechada: átomo [ frase de evento ]; operador declarado ( expressão ); sequência ( expressão ) depois ( expressão ); condicional se ( expressão ) então ( expressão ). Colchetes delimitam o conteúdo da folha; parênteses tornam o escopo explícito. Espaços são opcionais junto aos delimitadores; pontuação não prevista é recusada. Limites: 512 caracteres, 128 tokens (delimitadores incluídos), 8 níveis, 32 nós, marcador de até 6 palavras; átomo segue limite anterior de 8 palavras/100 caracteres. A árvore contém spans de índices de tokens normalizados, não offsets de caracteres.

~~~bash
python -m athenas_zero interpret-operator-state --contract examples/temporal/contract.json --grammar examples/operators/grammar.json --arity 2 --text 'não ( relatou que ( [ liberou o acesso ] ) )'
python -m athenas_zero interpret-operator-state --contract examples/temporal/contract.json --grammar examples/operators/grammar.json --arity 2 --text 'relatou que ( não ( [ liberou o acesso ] ) )'
~~~

Ambas preservam o estado hipotético inicial; a ordem dos bloqueadores na trilha é diferente. Relato, negação, intenção, possibilidade e condições (antecedente e consequente) não efetivam seus descendentes. Dupla negação é retida conservadoramente; não calculamos lógica booleana/predicativa de condições. Um ramo independente fora do escopo pode efetivar seu efeito local. Se qualquer folha for desconhecida, inclusive dentro de relato ou condição, a operação recusa tudo. Só aliases declarados de marcador e evento são aceitos na interpretação. O hash liga o contrato temporal à gramática. --initial aceita arquivo de estados hipotéticos; 0 significa interpretação completa, 4 recusa integral e 2 entrada inválida. Saída tree, trace, terminal; trace registra bloqueadores, applied, antes/depois e span. Sem confirmação, base de conhecimento ou execução real.

Modo de proposta:
~~~bash
python -m athenas_zero propose-operator-tree --grammar examples/operators/grammar.json --checkpoint models/operator_pt_v1/subword_operators_v1.json --text 'informavam que ( [ liberou o acesso ] )'
~~~
O formato operator_tree_proposer vincula hash canônico da gramática. Aliases declarados têm prioridade; marcadores desconhecidos podem ser classificados e recusados pelo modelo. A saída só contém tree, learned_markers, tree_score, status, reason e escopo de proposta. **Não contém terminal, trace ou initial, nem aceita --arity, --base, --confirm ou estado inicial.** A proposta não pode ser reinjetada automaticamente no modo declarado; o interpretador recebe texto e gramática explicitamente. O checkpoint word_operators_v1.json é controle com recusa aprendida de marcadores. Subword atingiu metas de proposta em dados sintéticos; não reconhece anexação sem parênteses nem resolve folhas.

Reprodução com PYTHONPATH=src:
~~~bash
python data/operator_pt_v1/build_corpus.py
python experiments/train_operator_scope.py
python -m unittest discover -s tests
~~~
O treinador reexecuta os seis treinos, calibra marcador e árvore em partições distintas e verifica dois checkpoints e dois relatórios E-021. --write-report regenera só E-021, sem alterar E-018/E-020. Os diagnósticos de semântica com árvores propostas e folhas oraculares ou congeladas são offline e não ampliam o modo publicado.


## 18. Floresta de escopo sem delimitadores (0.2.2)

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-implicit-tree --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/implicit_pt_v1/subword_spans_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

Somente palavras, sem pontuação, parênteses ou colchetes. A gramática plana artificial é E := EVENTO | MARCADOR E | E depois E | se E então E. O marcador antecede o seu filho e pode ter escopo sobre uma sequência completa ou sobre somente a primeira parte. A saída JSON inclui tokens normalizados, candidates (árvores com spans de fim exclusivo, marker ou phrase), signatures topológicas, operations (adições de árvores ao chart), scope e reason. Sempre lista todas as árvores sobreviventes dentro dos limites; não apresenta ranking, score de verdade ou árvore escolhida entre múltiplas. Markers e eventos exatos do contrato/gramática são prioritários; o fallback classifica spans em evento, quatro operadores ou rejeição. Hash da gramática e do contrato vinculado são exigidos; não aceita --arity, --initial, --base ou --confirm.

- **0 / proposed:** um único parse entre os spans aceitos; isto NÃO certifica interpretação única no texto.
- **4 / ambiguous:** dois ou mais parses; `reason: multiple_complete_parses`. Nenhuma escolha, nenhuma execução.
- **4 / abstained:** zero parse ou entrada fora dos limites; nenhuma árvore parcial. `chart_alternative_limit` se qualquer célula superar 24 árvores, `chart_operation_limit` se mais de 60.000 adições; ambos descartam a floresta toda.
- **2:** contrato, checkpoint, esquema ou argumentos inválidos. Nenhum JSON parcial. Limite textual 512 caracteres/40 palavras, span até oito palavras, marcador até seis.

O exemplo retorna duas árvores: relato da sequência inteira e sequência de relato da liberação seguido do bloqueio. Com `não relatou que liberou o acesso`, a estrutura conhecida é aninhada. Não use o resultado aprendido para o modo `interpret-operator-state`: ele exige a notação delimitada e aliases declarados. Nenhum resultado externo, efeito hipotético ou terminal é calculado. O checkpoint `word_spans_v1.json` é controle experimental com risco de conjunto acima da meta no teste; `subword_spans_v1.json` passou metas sintéticas, mas omitiu ou confundiu spans em casos novos e produziu uma falsa unicidade.

Reprodução independente (PYTHONPATH=src):
~~~bash
python data/implicit_pt_v1/build_corpus.py
python experiments/train_implicit_scope.py
python -m unittest discover -s tests
~~~
Não se treina durante a CLI. O treinador valida igualdade exata de dois checkpoints e dois relatórios; --write-report regenera exclusivamente E-022. Pesos anteriores são preservados.


## 19. Proposta contextual e lattice multi-rótulo (0.2.3)

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-context-tree --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/context_scope_pt_v1/context_multi_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

O comando usa palavras normalizadas, mesmos limites e gramática de E-022, sem pontuação ou delimitadores. Exige checkpoint `context_lattice_proposer`, gramática e contrato vinculados por hash. Os formatos E-022 e E-023 não são intercambiáveis. O classificador contextual observa até duas palavras adjacentes por lado, com posição, n-gramas e features de fronteira. Alvos podem ser distribuídos entre vários rótulos; política de lattice admite múltiplos papéis acima dos limiares relativos e de rejeição. Evidência exclusivamente contextual/ comprimento não licencia span. Aliases exatos continuam prioritários.

A saída JSON tem scope experimental_context_lattice_proposal_only, tokens, signatures, candidates, status, reason, operations, lexical_spans, lexical_roles e multi_role_spans (lista de intervalos com mais de um papel). Códigos 0/4/2 e recusa atômica por limites seguem E-022. Nenhum candidato é escolhido entre alternativas. Um parse único não prova unicidade. A lista de papéis é diagnóstico lexical, não probabilidade de verdade, efeito ou aridade.

**Estado experimental importante:** local_single, local_multi, context_single e context_multi foram treinados; todas as políticas aprovadas pela calibração são declared_only. Isto significa que para texto não declarado o fallback aprendido permanece desativado, mesmo com um modelo treinado. A comparação de cobertura sem restrição de risco consta no relatório apenas como análise retrospectiva e não é checkpoint de uso. Não altere a política como forma de contornar essa decisão. Em modo declarado, o exemplo retorna duas árvores; não prova utilização de hipótese aprendida. Não há --initial, --arity, --base, --confirm nem estado de saída.

Reprodução com PYTHONPATH=src:
~~~bash
python data/context_scope_pt_v1/build_corpus.py
python experiments/train_context_scope.py
python -m unittest discover -s tests
~~~
Execução normal verifica igualdade exata dos quatro checkpoints e dois relatórios E-023, (--write-report regenera apenas esses arquivos). Pesos e testes de etapas anteriores permanecem congelados.


## 20. Revisão estruturada de conjuntos (0.2.4)

~~~bash
export PYTHONPATH=src
python -m athenas_zero review-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/structured_scope_pt_v1/additive_review_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

A rota declarada prioritária não usa os pesos de revisão quando há parse conhecido completo. Se não houver, usa apenas o gerador E-023 com hash vinculado, na geração interna de envelope, com CORE/EXPANDED fixos e uma etapa não recursiva de fusão de report + event em candidato event composto. A revisão não altera os pesos ou a política do comando E-023. Cada grupo contém todas as árvores com a mesma assinatura de spans e papéis, e as hipóteses de conjunto são os subconjuntos de grupos mais uma alternativa rejeição. Aditivo usa soma de descritores de grupo; structured_review_v1.json acrescenta interações de subconjunto. Ambos são modelos próprios e calibrados neste corpus; não são intercambiáveis com checkpoints E-021/E-022/E-023.

Resultado inclui tokens normalizados, candidates, signatures, source (declared/review), envelope_trees, lexical_groups, review_confidence, status, reason e scope experimental_structured_set_proposal_only. Em rota declarada a confiança aprendida é nula. A confiança do revisor é condicional à lista de opções; ausência de outro candidato, especialmente fora do envelope, não prova unicidade. Se score, margem ou opção rejeição não passarem a política, não há candidato parcial: review_rejected. Limite de sete grupos e 128 opções (127 conjuntos + rejeição), além dos limites anteriores de 40 palavras, 24 árvores por célula, 60.000 adições; review_group_limit ou chart_* dão recusa integral. O conjunto pode representar uma árvore ou várias; status 0/4/2 tem semântica igual ao modo plano.

O teste sintético mostrou melhoria, mas três conjuntos aditivos errados por tipo de operador, 28 golds fora da seleção oracular representável e nenhum alvo de rejeição competitivo no treino. OOD vazio não demonstra detecção de envelope não vazio incorreto. Não use para estados ou verdade; não aceita --initial, --arity, --base nem --confirm. A saída não pode ser reinjetada automaticamente em E-021. 
Reprodução com PYTHONPATH=src:
~~~bash
python data/structured_scope_pt_v1/build_corpus.py
python experiments/train_structured_scope.py
python -m unittest discover -s tests
~~~
A execução normal verifica os dois checkpoints e relatórios E-024 byte a byte; --write-report regenera exclusivamente E-024. O gerador anterior é somente lido.


## 21. Guarda de completude (0.2.5)

~~~bash
export PYTHONPATH=src
python -m athenas_zero guard-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --reviewer models/structured_scope_pt_v1/additive_review_v1.json --checkpoint models/completeness_pt_v1/competitive_guard_v1.json --text 'simulou a passagem no portão'
~~~

O novo comando recebe a mesma gramática e contrato, o gerador E-023 e o revisor aditivo E-024 congelados e um checkpoint `completeness_guard`. Valida os hashes canônicos e o vínculo do gerador/gramática. Não intercambiar checkpoints. Em caso de erro de entrada, retorna 2 sem JSON parcial; proposta única 0; ambiguidade/recusa 4. Nenhuma opção de injetar um envelope, label, aridade, hipótese inicial ou confirmação existe na CLI.

Fluxo: parse declarado prioritário → envelope/revisão E-024 → classificação binária de exatidão da proposta → conservar inteiro ou recusar inteiro. Se a política anterior não emitir proposta, não tenta substituí-la. Em recusa do guarda, status abstained, reason completeness_rejected, signatures e candidates vazios. Saída preserva source, envelope_trees, lexical_groups, review_confidence, tokens e adiciona upstream_status, guard_score e scope experimental_completeness_guard_proposal_only. guard_score nulo significa que a proposta não passou pela classificação (rota declarada ou ausência de candidato). Natural_guard_v1.json é ablação com disabled=true: bloqueia a rota aprendida; competitive_guard_v1.json tem limiar .5 selecionado antes do teste. Não modificar o checkpoint para contornar a política.

No teste de 206 superfícies artificiais, a guarda competitiva preservou 125 dos 125 conjuntos exatos de E-024 (146 válidos), 2 erros em 127 propostas versus 48 em 173; 0/60 OOD versus 45/60. Corrige a recusa, não a geração; três casos stress com gold originalmente ausente tiveram dois falsos aceites. A classificação é relativa ao contrato artificial, não certifica verdade, unicidade, língua livre nem ações. Os testes contrafactuais usam referência intacta comparável a envelope apresentado modificado; não são uma garantia contra perda invisível do próprio gerador.

Reprodução:
~~~bash
python data/completeness_pt_v1/build_corpus.py
python experiments/train_completeness.py
python -m unittest discover -s tests
~~~
A execução sem flag verifica dois checkpoints e dois relatórios E-025; --write-report regenera somente E-025. Nenhum componente histórico é retreinado.


## 22. Recuperação por gerador independente (0.2.6)

~~~bash
export PYTHONPATH=src
python -m athenas_zero recover-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/recovery_pt_v1/recovery_v1.json --text 'declararia categoricamente que autorizou a passagem no balneário depois cancelou o cadastro no balneário'
~~~

O novo modo utiliza checkpoint independent_recovery_proposer com pesos próprios do gerador multilabel, revisor listwise e guarda binária. O gerador E-023 e sua gramática são vinculados por hash; o contrato é validado pelo hash da gramática, e E-024/E-025 não são alterados. Nenhum modelo externo. A prioridade de análise declarada é mantida. Se não existir análise declarada completa, processa lattice E-024 (CORE + EXPANDED + fusão não recursiva) e lattice independente; une papéis por span e executa chart novamente, sem poda silenciosa. Se estoura limites de gráfico/alternativas/grupos (incluindo falha na geração antiga quando usada na união), recusa integralmente. Cap: 40 palavras, spans até 8, 24 árvores por célula, 60.000 adições e 7 grupos ao máximo (128 opções de união incluindo recusa). Em seguida, revisor pondera subconjuntos fechados e guarda só pode conservar ou recusar o conjunto inteiro.

A saída JSON scope experimental_independent_recovery_proposal_only tem tokens, signatures, candidates, source, lexical_groups, envelope_trees, review_confidence, upstream_status, guard_score, envelope_sources (contagens de grupos que têm todos os papéis no lattice antigo, independente, ambos ou cruzado) e old_role_count/independent_role_count. Em rota declarada os campos de proveniência e guard_score são nulos. Códigos 0 (proposta unitária), 4 (ambiguidade ou recusa) e 2 (entrada inválida). Nenhuma opção CLI de injeção de candidatos, labels, aridade, estado, confirmação. A guarda é classificadora, não um verificador formal de verdade.

O exemplo de relato recupera duas análises corretas no corpus sintético, retornando 4 por ambiguidade. No teste completo, E-026 atinge 187/205 válidos, 2/189 emitidos errados, 2/60 OOD, 0/84 falsa unicidade; 15 válidos fora do envelope da união e três dentro dele recusados pelo revisor. Em casos artificiais com gold retirado das duas referências, o guarda aceitou erroneamente 12/154; o teste não remove toda evidência lexical. Não usar em linguagem livre ou para executar estados. Não alterar limiares após examinar teste. E-025 e anteriores permanecem acessíveis nos comandos respectivos.

Reproduzir (PYTHONPATH=src):
~~~bash
python data/recovery_pt_v1/build_corpus.py
python experiments/train_recovery.py
python -m unittest discover -s tests
~~~
A execução sem flag verifica integralmente o checkpoint e dois relatórios. --write-report regenera exclusivamente E-026. O peso do E-023 é apenas lido.


## 23. Quadros fatorados e invariância local (0.2.7, pesquisa não promovida)

~~~bash
export PYTHONPATH=src
python -m athenas_zero factor-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/factor_scope_pt_v1/factor_scope_v1.json --text 'se declarara enfaticamente que confirmara a remessa no cercado então desmentira expressivamente que cancelara o cadastro no cercado'
~~~

Novo modo experimental explicitamente selecionado, checkpoint factor_scope_proposer. Não necessita modelos anteriores durante a execução; o experimento usa E-026 congelado como baseline. A gramática é vinculada por hash e valida contrato. A prioridade de aliases declarados permanece. O classificador de cinco cabeças observa somente o interior do span, com features invariantes a relocação lexical. O evento não declarado precisa que passagem pelo escore de papel (.55) e de quadro (.85) e suporte positivo aprendido da chave (prefixo exterior, prefixo interno, artigo, objeto literal, relação) sejam simultâneos. O quadro assume cauda artigo/objeto/relação/local de uma palavra e, para composto, último que separa núcleo interno. O vocabulário de pares é finito e adquirido no gen_train. Operadores não passam pelo gate de quadro; não confundir com gramática portuguesa geral.

Chart e fecho de grupos conservam os limites históricos e recusa atômica; revisor listwise .9/.05 e guarda binária .9 calibrados em partições exclusivas. Saída JSON scope experimental_factor_scope_proposal_only, signatures/candidates, source, tokens, lexical_groups, envelope_trees, review_confidence, upstream_status, guard_score, lexical_role_count e frame_supported_spans. Campos do caminho aprendido nulos na rota declarada; códigos 0 proposta unitária, 4 ambiguidade/recusa, 2 erro de entrada. Sem possibilidade de injetar gold, label, árvore ou estado. O exemplo retorna uma proposta no domínio artificial; não autoriza ação.

Teste: 181/265 exatos, 0/181 risco, 0/108 OOD, 0/96 falsa unicidade, mas 12/36 topologias inéditas, aquém de 50%. O guarda recusou 12 nested_right que o revisor acertava. O novo gerador perdeu 72 golds, todos de moldes com intenção; a evidência de intenção com adverbial inédito e mudança de comprimento falhou. A política foi preservada, sem ajuste após o teste. O modelo não é promovido a substituto de E-026. Os comandos E-026 e anteriores permanecem acessíveis. Não use linguagem livre, estado ou ação; a recusa pode refletir limitação de dados, não invalidade da frase.

Reproduzir (PYTHONPATH=src):
~~~bash
python data/factor_scope_pt_v1/build_corpus.py
python experiments/train_factor_scope.py
python -m unittest discover -s tests
~~~
Sem flag, o treinador verifica checkpoint e dois relatórios. --write-report regenera somente E-027.


## 24. Licenças por constituintes e crítica independente (0.2.8, pesquisa não promovida)

~~~bash
export PYTHONPATH=src
python -m athenas_zero constituent-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/constituent_scope_pt_v1/constituent_scope_v1.json --text 'registrara atentamente que autorizara a passagem no jardim'
~~~

O comando experimental usa duas tabelas de licenças com suporte mínimo 3 em famílias diferentes, derivação limitada e igualdade de assinaturas completas. Retorna `scope=experimental_constituent_scope_proposal_only`, `status`, `reason`, `tokens`, `signatures`, `candidates`, `source`, `envelope_trees`, `lexical_groups`, `review_confidence` (nulo nesse método), `generator_operations`, `critic_operations`, `critic_trees` e `critic_agrees` (nulos quando a rota não os usa). `proposed` unitário: código 0; `ambiguous` ou `abstained`: código 4; erro de entrada/checkpoint: código 2. O exemplo é ambíguo (registro composto e relato sobre evento). Para autoavaliação, compare com `autorizara a remessa no jardim`, que recusa o par não licenciado. Não há estado, ação ou execução de inferência temporal nesta rota.

A tabela não é uma rede neural nem uma certificação semântica. O sufixo `-mente` em slot elegível é tratado como hipótese de adorno e pode mudar significado (por exemplo, postura epistêmica). 24/24 foils dessa classe foram aceitos incorretamente: 24/156 OOD no teste, embora 253/253 válidos e 36/36 composições inéditas estejam corretos. **Não usar este checkpoint como política promovida**, nem para texto livre. As rotas experimentais anteriores permanecem disponíveis com seus checkpoints.

Reproduzir (PYTHONPATH=src):
~~~bash
python data/constituent_scope_pt_v1/build_corpus.py
python experiments/train_constituent_scope.py
python -m unittest discover -s tests
~~~

Sem flag, o treinador verifica checkpoint e os dois relatórios E-028 byte a byte; `--write-report` regenera apenas E-028. O checkpoint E-027 é lido, mas nunca alterado. Ambiente avaliado: Python local, 981 testes e 4/4 verificações CLI/API.


## 25. Modificadores funcionais e crítica literal (0.2.9, pesquisa não promovida)

~~~bash
export PYTHONPATH=src
python -m athenas_zero functional-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/functional_scope_pt_v1/functional_scope_v1.json --text 'supostamente autorizara a passagem no jardim'
~~~

A proposta de possibilidade explícita retorna árvore `possible(event)` na convenção finita. Compare `autorizara supostamente a passagem no jardim` (posição interna não licenciada, recusa) e `autorizara atentivamente a passagem no jardim` (sondagem de prefixo estima neutral, mas o crítico literal não licencia a nova superfície, recusa). `modifier_evidence` indica índice, classe e origem de evidência (`exact`, `prefix`, `no_evidence` ou recusa por conflito/apoio); palavras desconhecidas sem sufixo mente podem ficar sem marcação e não recebem licença. `critic_agrees`, `critic_trees`, `generator_operations` e `critic_operations` descrevem a comparação; campos de rota não executada são nulos. Demais campos `scope`, `status`, `reason`, `tokens`, `signatures`, `candidates`, `source`, `envelope_trees`, `lexical_groups`, `review_confidence`: o escopo é `experimental_functional_scope_proposal_only`; proposta unitária código 0, ambiguidade ou recusa código 4, erro de entrada código 2. Sem estado, ação ou execução temporal.

O checkpoint contém 12 formas supervisionadas, apoio funcional 2, licenças funcionais com mínimo 3 e críticas literais com mínimo 1, selecionadas na validação. O teste novo teve 205/253 válidos, 0/132 OOD e 36/36 topologias inéditas, mas 0/48 frases válidas com superfície inédita após crítica. O checkpoint **não foi promovido** e não serve para língua livre. A sondagem isolada não é a política operacional.

Reproduzir (PYTHONPATH=src):
~~~bash
python data/functional_scope_pt_v1/build_corpus.py
python experiments/train_functional_scope.py
python -m unittest discover -s tests
~~~

Sem flag, verifica checkpoint e dois relatórios byte a byte. `--write-report` regenera somente E-029; E-028 é lido, nunca modificado. 1019 testes e 5/5 checagens CLI/API no ambiente avaliado.


## 26. Transferência contextual com evidências locais (0.2.10, pesquisa não promovida)

~~~bash
export PYTHONPATH=src
python -m athenas_zero contextual-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --evidence examples/contextual_function/evidence.json --text 'autorizara suavemente a passagem no jardim'
~~~

O [arquivo de exemplo](../examples/contextual_function/evidence.json) é uma demonstração local, não uma fonte de veracidade. A entrada exige o envelope JSON `{"schema":1,"contexts":[{"word":"...","text":"..."}],"pairs":[{"word":"...","source":"...","reference":"..."}]}`. Cada texto contém a palavra normalizada uma única vez, e cada referência deve diferir em apenas sua substituição. Há limite de 64 testemunhos, textos e chart bounded; evidência malformada é erro de entrada. Exigem-se dois contextos distintos e dois pares com esqueletos e âncoras distintos para licenciar função nova. Nenhum rótulo de classe/gold é aceito no envelope. Para ausência de apoio, use `{"schema":1,"contexts":[],"pairs":[]}` em arquivo JSON; a mesma frase inédita será recusada. Os testemunhos deste exemplo são autorais, não verificações independentes do português. A classificação temporária não altera o checkpoint nem é acumulada entre chamadas.

Saída `scope=experimental_contextual_function_proposal_only`, `status` (proposed/ambiguous/abstained), `reason`, `signatures`, `candidates`, `source`, `tokens`, `context_evidence`, `pair_evidence`, `needs_evidence`, `critic_agrees`, `generator_operations`, `critic_operations`, campos comuns de proposta. `needs_evidence` enumera candidatos reconhecíveis de modificador sem apoio em uma rota, não todos os vocábulos desconhecidos. Índices e scores não representam verdade nem autorização para agir. Proposta unitária código 0, ambiguidade ou recusa 4, erro de entrada 2. Somente pesquisa, sem estado/ação.

Teste: 185/185 válidos com apoio requerido e 48/48 válidos de superfície inédita, 40/40 topologias inéditas; 112/120 recusas corretas. **8/8 corrupções conjuntas aceitas; experimento não promovido.** A segunda fonte só verifica alinhamento e classe da âncora; não autentica sua veracidade. Não confie em alegações fornecidas por fontes desconhecidas, nem utilize esta rota para texto livre.

Reproduzir (PYTHONPATH=src):
~~~bash
python data/contextual_function_pt_v1/build_corpus.py
python experiments/train_contextual_function.py
python -m unittest discover -s tests
~~~

Sem flag, verifica checkpoint e relatórios byte a byte; `--write-report` regenera exclusivamente E-030. E-028/E-029 são apenas lidos na comparação. 1061 testes, 5/5 CLI/API.


## 27. Proveniência de evidências (0.2.11, pesquisa não promovida)

Usar modelo E-030 congelado, pacote com `schema=1`, `contexts` e `pairs`, cada item com `record` e `witness` (o testemunho E-030 original). Registro separado `schema=1`, `sources`: itens com `id`, `parents` (lista de IDs), `trust` (authorized/unverified/revoked para raízes; derived para fontes com pais); `records`: itens com `id`, `source`, `sha256` (digest do JSON canônico de objeto com channel e witness). Máximo 512 fontes, 16 pais/fonte, 1024 registros e 64 testemunhos. IDs ASCII alfanuméricos, hífen e sublinhado, 1–96 caracteres. Use uma referência do SHA-256 canônico controlada separadamente pelo operador, não um pin recebido com alegações não confiáveis. O exemplo inclui os três arquivos apenas para fins didáticos.

~~~bash
export PYTHONPATH=src
python -m athenas_zero provenance-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara gentilmente a passagem no pântanoprateado' --evidence examples/provenance/evidence.json --registry examples/provenance/registry.json --registry-sha256 "$(cat examples/provenance/registry.sha256)"
~~~

PowerShell: substitua a leitura final por `--registry-sha256 (Get-Content examples/provenance/registry.sha256).Trim()`. O comando público sempre usa independência completa. Campos de saída E-030 mais `scope=experimental_provenance_proposal_only` e `provenance`: passed, mode, registry_sha256, records (raízes, canal, origem, autorização), issues, truth_verified=false. Recusa `provenance_rejected` se testemunhos desconhecidos, alterados, duplicados, com raiz não autorizada ou comum. Auditoria aprovada ainda pode resultar em recusa/ambiguidade pelo modelo. 0 = proposta única; 4 = ambiguidade/recusa; 2 = entrada inválida (incluindo pin incompatível, grafo cíclico ou malformado), sem JSON parcial. Não há estado, ação, acesso a fontes externas ou autorização persistente.

**Limite:** quatro raízes formalmente distintas e autorizadas podem mentir ou omitir uma dependência. 8/8 falsos independentes aceitos no teste, 8/192 total, risco 8/64; não promovido. Um pin apenas confirma que o registro coincide com o arquivo esperado, não a sua veracidade.

~~~bash
python data/provenance_pt_v1/build_corpus.py
python experiments/evaluate_provenance.py
python -m unittest discover -s tests
~~~

Sem flag, verifica ambos os relatórios byte a byte. `--write-report` regenera exclusivamente E-031. 1104 testes e 10/10 CLI/API; corpus e exemplos reproduzidos.


## 28. Contestação formal de função (0.2.12, pesquisa não promovida)

Preserva gramática, contrato, modelo E-030 e pacote/registro/pin E-031. Acrescenta um arquivo de referência JSON com schema=1, kind="boolean_modifier_probe", target_sha256 (SHA-256 canônico da lista de tokens normalizados da frase), observations (lista até 256, itens com word, a, b, observed, três últimos inteiros 0/1; booleano JSON não é aceito). A palavra deve estar no alvo e ser normalizada. As quatro entradas possíveis são (0,0),(0,1),(1,0),(1,1). Pin da referência deve ser obtido de modo controlado separadamente das alegações; o exemplo mantém pins em arquivos por reprodutibilidade didática.

~~~bash
export PYTHONPATH=src
python -m athenas_zero formal-challenge-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara amavelmente a passagem no colinacobre' --evidence examples/formal_challenge/evidence.json --registry examples/formal_challenge/registry.json --registry-sha256 "$(cat examples/formal_challenge/registry.sha256)" --reference examples/formal_challenge/reference.json --reference-sha256 "$(cat examples/formal_challenge/reference.sha256)"
~~~

No PowerShell, substitua os dois usos de cat por (Get-Content caminho).Trim(). O comando sempre usa política exaustiva. Campos E-031 mais scope=experimental_formal_challenge_proposal_only e formal_challenge: domínio, digest, status, modo, checks (hipótese, classes compatíveis, entradas distintas, completude, contraexemplos), verified_challenged_functions (somente função relativamente à tabela), reference_truth_verified=false, tree_verified=false, event_truth_verified=false. Status de função: no_observations, underdetermined, identified_partial, inconsistent_reference, outside_function_family, refuted, verified_finite_function. Propostas anteriores sem confirmação formal são marcadas prior_proposal_not_formally_verified. Saída 0 proposta única, 4 ambiguidade/recusa, 2 entrada inválida (pin/target incompatível etc., sem JSON parcial). Não há modo público que ignore contraprova ou permita resultado parcial.

**Limitação:** a verificação completa aceita 16/16 referências falsas íntegras no teste; não certifica veracidade da tabela, da interpretação geral nem estado. Sempre interpretar como resultado relativo à referência estipulada, apenas pesquisa.

~~~bash
python data/formal_challenge_pt_v1/build_corpus.py
python experiments/evaluate_formal_challenge.py
python -m unittest discover -s tests
~~~

Sem flag, verifica dois relatórios byte a byte. --write-report regenera apenas E-032. 1142 testes, 19/19 CLI/API, dados e cinco exemplos reproduzidos. Protocolo com meta de risco 10% falhou (16/56=28,57%); não promovido.


## 29. Reprodução de observações por circuito (0.2.13, pesquisa não promovida)

Além do pacote, registro, referência e pins E-032, fornecer program (JSON schema=1, kind="boolean_circuit_reference", target_sha256, circuits). Cada circuito possui word (palavra normalizada no alvo), gates (lista ordenada de até 64 portas), output (ID de a, b ou porta). Até 64 palavras/circuitos. Entradas implícitas a,b. Cada porta tem id (ASCII válido, único, não a/b), op (const0, const1 sem argumentos; not com um; and/or/xor/nand com dois) e args (IDs de entradas/portas anteriores). Sem ciclos, referências futuras, execução de código arbitrário ou I/O. Program-sha256 = digest de JSON canônico (pin controlado separadamente pelo operador). O exemplo usa declaração vazia e circuito de dupla negação da entrada a.

~~~bash
export PYTHONPATH=src
python -m athenas_zero replay-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara habilmente a passagem no riachorubi' --evidence examples/replay/evidence.json --registry examples/replay/registry.json --registry-sha256 "$(cat examples/replay/registry.sha256)" --reference examples/replay/reference.json --reference-sha256 "$(cat examples/replay/reference.sha256)" --program examples/replay/program.json --program-sha256 "$(cat examples/replay/program.sha256)"
~~~

PowerShell: substitua os três usos de cat por (Get-Content caminho).Trim(). Política pública = reconcile: executar todas as quatro entradas por palavra, verificar cada declaração, recusar ausência de circuito obrigatório ou divergência e aplicar E-032 à tabela calculada. Ausência de declaração é aceita somente se circuito válido e demais condições passam. Saída inclui scope=experimental_replay_proposal_only e replay: mode, pins, digest da tabela reproduzida, missing_circuits, checks (entradas declaradas distintas, contagem, faltas, divergências, portas), reconciliation_passed, reproduced_observations, verified_reproduced_functions, program_grounding_verified=false, event_truth_verified=false, tree_verified=false. reconciliation_passed indica ausência de divergências e circuitos exigidos presentes, inclusive se não há alegações; não confirma uma observação empírica. Status functions_reproduced_relative_to_program ou prior_proposal_not_reproduced para propostas; replay_rejected ou upstream_or_function_refusal para recusas. Código 0 proposta única, 4 ambiguidade/recusa, 2 erro de entrada (incluindo pin/alvo incompatível e circuito inválido), sem JSON parcial.

**Limitação:** 16/16 circuitos e tabelas falsos porém coerentes aceitos; informações de entrada rigorosamente idênticas às dos 16 positivos correspondentes. Não há garantia de correspondência factual, inferência de estado ou ação. Não promovido.

~~~bash
python data/replay_pt_v1/build_corpus.py
python experiments/evaluate_replay.py
python -m unittest discover -s tests
~~~

Sem flag, verifica os dois relatórios byte a byte. --write-report regenera somente E-033. 1190 testes, 24/24 CLI/API. Corpus e sete exemplos reproduzidos.


## 30. Planejamento adaptativo de observações (0.2.14, pesquisa consultiva)

Comando isolado; não requer modelo linguístico nem o altera. Contrato JSON schema=1, kind="finite_binary_probe", budget (inteiro 0–64), probes (1–8 itens id,cost inteiro 1–64,available booleano), hypotheses (1–16 itens id,predictions mapa de todos os IDs de sonda para 0/1 inteiro). IDs ASCII válidos e únicos. Previsões repetidas são permitidas entre hipóteses diferentes (equivalência). Histórico JSON schema=1, contract_sha256, observations (itens probe,observed inteiro 0/1, sem repetição, só sondas disponíveis, soma de custos <= orçamento). Fixe pin SHA-256 de JSON canônico de cada arquivo em canal controlado pelo operador. Os exemplos são sintéticos; não use respostas simuladas como se fossem observadas.

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-active-probe --probe-contract examples/active_probe/contract.json --probe-contract-sha256 "$(cat examples/active_probe/contract.sha256)" --transcript examples/active_probe/transcript.json --transcript-sha256 "$(cat examples/active_probe/transcript.sha256)"
~~~

A primeira recomendação é p01 (custo 1, 16 hipóteses divididas em 8/8). Para exercício com resposta simulada 0, substitua o histórico e seu pin por transcript_simulated.json e transcript_simulated.sha256; restam 8 e recomenda p02. Em uso real, anexar somente observação obtida de fonte própria, recalcular pin canônico pelo procedimento controlado do operador (não confiar em pin fornecido pela origem da alegação), reexecutar a CLI. O código não adquire dado nem aciona experimento. No PowerShell, substitua cat por (Get-Content caminho).Trim().

Saída scope=experimental_advisory_probe_planning_only, status, survivors, spent, remaining_budget, minimum_guaranteed_identification_cost (null se inexistente), optimal_worst_residual, guaranteed_identification_within_budget, accessible_equivalence_classes, available_discriminants, inaccessible_discriminants e recommendation com probe, custo, if_0, if_1, pior resíduo imediato e ótimo restante. Estado request_observation/identified_relative_to_contract retorna 0, indistinguishable/budget_limited/inconsistent_observations retorna 4, entrada inválida 2 sem JSON parcial. Identificação é relativa ao contrato; flags observations_acquired e hypothesis_truth_verified sempre falsas. CLI usa ótimo; ablações são apenas experimentais na API. Nenhum estado ou ação.

**Limitação:** respostas falsamente coerentes podem selecionar hipótese errada (12/12 no teste). Não confundir o objetivo minimax com menor custo médio. Metas finitas foram atingidas, mas mantém-se módulo consultivo experimental. 

~~~bash
python data/active_probe_v1/build_corpus.py
python experiments/evaluate_active_probe.py
python -m unittest discover -s tests
~~~

Sem flag verifica três relatórios byte a byte; --write-report regenera apenas E-034. 1241 testes, 7/7 CLI/API, corpus e seis exemplos reproduzidos.


## 31. Planejamento sob observações falíveis (0.2.15, pesquisa consultiva)

Comando isolado de E-034 e rotas linguísticas. Contrato tem os campos da seção 30, mas kind="finite_noisy_binary_probe" e max_errors inteiro 0–2 (limite global de respostas divergentes da hipótese verdadeira); histórico vinculado ao digest do novo contrato e pinado conforme E-034. Cada sonda tem ID único e é consumida uma vez; previsões redundantes em sondas distintas são permitidas e cobram custo. O limite e a família são pressupostos do operador, não estimados nem validados pelo mecanismo.

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-noisy-probe --probe-contract examples/noisy_probe/contract.json --probe-contract-sha256 "$(cat examples/noisy_probe/contract.sha256)" --transcript examples/noisy_probe/transcript.json --transcript-sha256 "$(cat examples/noisy_probe/transcript.sha256)"
~~~

Exemplo e=1, quatro hipóteses, garantia 8 unidades de custo, primeira sonda p00. O histórico transcript_simulated.json com digest transcript_simulated.sha256 registra resposta explicitamente simulada contrária a h00; quatro candidatos permanecem e h00 tem folga zero. Substitua os dois argumentos de histórico para o exercício. Em uso real, observações devem vir de fonte própria separada, nunca do planejador. PowerShell: substitua cat por (Get-Content caminho).Trim().

Saída scope=experimental_advisory_bounded_error_planning_only; status, survivors, max_errors, discrepancies_by_hypothesis, remaining_error_allowances, spent, remaining_budget, minimum_guaranteed_identification_cost (null se impossível), guaranteed_identification_within_budget, optimal_worst_residual, accessible_response_equivalence_classes, overlapping_response_pairs (distância e soma das folgas), remaining_accessible_probes, two_answer_probes, recommendation com ramos 0 e 1, sobreviventes e folgas condicionais. Status request_observation/identified_under_error_bound código 0; budget_limited/indistinguishable_under_error_bound/inconsistent_under_error_bound código 4; erro de entrada 2 sem JSON parcial. Flags error_bound_verified, hypothesis_truth_verified, observations_acquired sempre falsas. CLI usa ótimo; API possui baselines de laboratório.

**Limitação:** zero identificação errada sob pressupostos no corpus, mas 6/6 contraprovas de falsidade coerente além do limite induzem erro. Nenhuma certificação factual, aquisição automática, estado ou ação. O ótimo minimiza pior resíduo, não custo médio ou número médio de acertos.

~~~bash
python data/noisy_probe_v1/build_corpus.py
python experiments/evaluate_noisy_probe.py
python -m unittest discover -s tests
~~~

Sem flag verifica nove relatórios byte a byte; --write-report regenera somente E-035. 1288 testes, 7/7 CLI/API e corpus/seis exemplos reproduzidos.

## 32. Planejamento sob perfis de erro por origem (0.2.16, pesquisa consultiva)

Contrato JSON: schema 1, kind finite_grouped_binary_probe, budget inteiro 0–64, probes (1–8: id, cost inteiro 1–64, available booleano), hypotheses (1–16: id, predictions binárias para todas as sondas), origins (mapa id de sonda → id de origem, exatamente uma por sonda), profiles (1–4: id único, global_max_errors inteiro 0–2, group_max_errors mapa de todas as origens a inteiro 0–2). O histórico contém schema 1, contract_sha256 e observations, cada elemento probe e observed (0/1 inteiro, distinto, acessível, custo acumulado dentro do orçamento). Os pins SHA-256 são calculados com a serialização JSON canônica usada por `athenas_zero.portuguese._digest`; alteração em contrato ou histórico exige novo pin. O pin protege integridade frente ao valor fornecido, não autentica a origem. Para gerar pins de arquivos próprios use, da pasta athenas-zero com PYTHONPATH=src:

~~~bash
python -c "import json,sys; from athenas_zero.portuguese import _digest; print(_digest(json.load(open(sys.argv[1],encoding='utf-8'))))" caminho.json
~~~

Exemplo (Linux/macOS):

~~~bash
python -m athenas_zero plan-grouped-probe \
  --probe-contract examples/grouped_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/grouped_probe/contract.sha256)" \
  --transcript examples/grouped_probe/transcript.json \
  --transcript-sha256 "$(cat examples/grouped_probe/transcript.sha256)"
~~~

No exemplo vazio as quatro hipóteses sobrevivem em ambos os perfis, pior resíduo ótimo 2, custo de identificação garantida null, recomendação p01. Substitua os dois últimos arquivos pelos correspondentes `transcript_simulated.json` e `transcript_simulated.sha256` para ver uma observação sintética: o perfil assumption0 mantém h01/h03; assumption1 mantém todas; união mantém todas e destaca h00/h02 como sensíveis. Em PowerShell, substitua cada cat por (Get-Content caminho).Trim(). Não confunda exemplo simulado com observação adquirida.

**Interpretação de campos:**

- survivors: união de hipóteses compatíveis com pelo menos um perfil durante todo o histórico;
- survivors_by_profile, survivors_under_every_profile, profile_sensitive_hypotheses, inconsistent_profiles: diagnósticos de sensibilidade, não distribuição de probabilidades;
- discrepancies_by_hypothesis: contagens total e por origem, inclusive para eliminadas;
- minimum_guaranteed_identification_cost: custo adicional mínimo para unicidade em toda resposta admissível, null se impossível ou inconsistente; guaranteed_identification_within_budget compara ao orçamento;
- optimal_worst_residual: menor pior número de sobreviventes no orçamento; accessible_response_equivalence_classes e overlapping_response_pairs revelam equivalência e impossibilidade de separação quando há futuro comum;
- recommendation: sonda, origem, custo, ramos 0/1 com sobreviventes por perfil/união e pior resíduo ótimo após pedido. Pode ser null. O CLI usa ótimo; API também permite guloso para laboratório.

Scope experimental_advisory_grouped_error_envelope_only. Códigos: 0 request_observation ou identified_under_profile_envelope; 4 budget_limited, inconsistent_under_all_profiles ou indistinguishable_under_profile_envelope; 2 entrada inválida sem JSON parcial. As flags error_bounds_verified, origin_assignments_verified, observations_acquired, hypothesis_truth_verified permanecem falsas. Se nenhuma premissa vale, é possível uma falsa identificação mesmo com sobrevivente único. Em E-036, 8/12 contraprovas fora dos perfis induziram erro no teste. O planejador não tem acesso a fontes, estado, linguagem livre ou ação externa.

Reprodução:

~~~bash
python data/grouped_probe_v1/build_corpus.py
python experiments/evaluate_grouped_probe.py
python -m unittest discover -s tests
~~~

1.340 testes aprovados, 7/7 testes CLI (incluídos na bateria). Sem flag o avaliador verifica nove relatórios byte a byte; --write-report regenera apenas E-036. 48 contratos e 11.920 trajetórias simuladas. Mantenha E-035 intacto.

## 33. Planejamento por topologias alternativas (0.2.17, pesquisa consultiva)

Contrato JSON schema 1, kind finite_topology_binary_probe, budget inteiro 0–64, probes (1–8: id, cost inteiro 1–64, available booleano), hypotheses (1–16: id, predictions binárias para todas as sondas), configurations (1–4). Cada configuração contém id único, global_max_errors inteiro 0–2, groups (1–12), cada grupo com id único dentro da configuração, probes (subconjunto não vazio de IDs distintos) e max_errors inteiro 0–2. Cobrir todas as sondas inclusive indisponíveis; grupos podem se sobrepor, mas dois grupos com subconjunto idêntico na mesma configuração são inválidos. O mesmo erro conta uma vez no global e uma vez em cada restrição que contém a sonda. Históricos e pins como na seção anterior, vinculados ao contrato correspondente.

Exemplo em Linux/macOS:

~~~bash
python -m athenas_zero plan-topology-probe \
  --probe-contract examples/topology_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/topology_probe/contract.sha256)" \
  --transcript examples/topology_probe/transcript.json \
  --transcript-sha256 "$(cat examples/topology_probe/transcript.sha256)"
~~~

Histórico vazio: quatro hipóteses compatíveis com ambas configurações, pior resíduo ótimo 2, custo garantido null, recomendação p02, oito pares com coassociação sensível. Troque os dois arquivos de histórico pelos `transcript_simulated.json` e `transcript_simulated.sha256`. A observação simulada deixa h01/h02 em configuration0 e quatro hipóteses em configuration1; a união preserva quatro, h00/h03 são sensíveis, próxima recomendação p04. PowerShell: substitua cat por (Get-Content caminho).Trim(). Para pins de arquivos próprios veja seção 32.

**Campos novos:** survivors_by_configuration e configurations_by_hypothesis indicam compatibilidade em ambas direções; compatible_configurations e inconsistent_configurations listam configurações viáveis/inviáveis; survivors_under_every_configuration e configuration_sensitive_hypotheses fornecem estabilidade, mas a decisão usa survivors (união). conditional_configuration_equivalence_classes compara conjuntos de vetores por hipótese, não topologias reais. constraint_co_membership_pairs lista pares de sondas, configurações viáveis em que compartilham/não compartilham grupo e status; não compartilhamento não implica independência. discrepancies_by_hypothesis traz total e, por configuração, contagens locais/violações. Custo mínimo garantido adicional, pior resíduo, classes de equivalência de hipóteses, sobreposições de respostas e recommendation mantêm semântica das versões anteriores. Ramos da recomendação mostram candidatos e configurações condicionais.

Scope experimental_advisory_topology_envelope_only. Códigos: 0 request_observation ou identified_under_topology_envelope; 4 budget_limited, inconsistent_under_all_configurations ou indistinguishable_under_topology_envelope; 2 erro de entrada sem JSON parcial. Flags error_bounds_verified, source_topology_verified, source_independence_verified, observations_acquired, hypothesis_truth_verified sempre falsas. A CLI usa ótimo, API inclui guloso. O estado de uma hipótese única não certifica proveniência nem fato. Contraprovas fora de todas configurações induziram erro em 10/12 no teste e 10/12 na calibração.

Reprodução:

~~~bash
python data/topology_probe_v1/build_corpus.py
python experiments/evaluate_topology_probe.py
python -m unittest discover -s tests
~~~

1.397 testes aprovados, sete novos CLI incluídos. Sem flag, onze relatórios verificados byte a byte; --write-report regenera somente E-037. As 12.570 trajetórias são simuladas. E-036 permanece congelado.

## 34. Auditoria ativa e investigação conjunta (0.2.18, pesquisa consultiva)

Contrato JSON: schema 1, kind finite_audit_binary_probe, budget inteiro 0–64, probes (2–8: id, cost 1–64 inteiro, available booleano, channel content ou audit; pelo menos uma de cada no contrato, ainda que indisponível). hypotheses (1–16: id e predictions binárias para todo conteúdo, sem previsões de auditoria). configurations (1–4: id, content_max_errors e audit_max_errors inteiros 0–2, total_max_errors inteiro 0–4, groups como seção 33 cobrindo somente sondas de conteúdo, audit_predictions binárias para todas as auditorias). Histórico e pins como seção 32. O limite total restringe a soma das discrepâncias dos canais e pode ser menor que a soma de suas cotas individuais. Não duplicar observações e não observar sondas bloqueadas; grupos de conteúdo podem sobrepor e não contêm sondas de auditoria.

~~~bash
python -m athenas_zero plan-audit-probe \
  --probe-contract examples/audit_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/audit_probe/contract.sha256)" \
  --transcript examples/audit_probe/transcript.json \
  --transcript-sha256 "$(cat examples/audit_probe/transcript.sha256)"
~~~

No exemplo vazio há quatro hipóteses, duas configurações e oito pares sobreviventes; custos garantidos adicionais hipótese=9, configuração=1, par=9, pior dupla lexicográfica (1,1); recomenda auditoria p02. Troque os dois últimos arquivos pelos `transcript_simulated.json` e `transcript_simulated.sha256`: observação simulada mantém c00 e as quatro hipóteses (quatro pares), custos adicionais hipótese=8, configuração=0, par=8 e próxima recomendação p00 de conteúdo. Use PowerShell substituindo cat por (Get-Content caminho).Trim(). A observação simulada não constitui fonte real.

**Interpretação:** surviving_pairs e projeções surviving_hypotheses/surviving_configurations, configurations_by_hypothesis preserva a relação admissível. As três flags identified_conditionally indicam unicidade no contrato (não verificação do mundo). minimum_guaranteed_identification_costs informa custos adicionais separados de hypothesis, configuration, pair, null para impossível ou inconsistente; guaranteed_identification_within_budget compara cada alvo ao orçamento. optimal_lexicographic_residual minimiza o máximo lexicográfico (hipóteses, pares). O primeiro alvo tem prioridade, não confunda com cálculo de custo médio ou maximização isolada de configuração. discrepancies_by_pair mostra contagens content, audit, total, grupos de conteúdo violados e cotas excedidas, inclusive pares eliminados. recommendation especifica canal, sonda, custo e ramos condicionais. Os testes audit_first/greedy são opções da API para laboratório; CLI usa ótimo.

Scope experimental_advisory_joint_audit_planning_only. Código 0 request_observation, identified_pair_under_joint_contract ou identified_hypothesis_only_under_joint_contract; 4 budget_limited, indistinguishable_under_joint_contract ou inconsistent_under_joint_contract; 2 entrada inválida (sem JSON parcial). Pode continuar recomendando após hipótese única para distinguir configuração. Flags error_bounds_verified, source_configuration_verified, audit_predictions_verified, observations_acquired, hypothesis_truth_verified sempre falsas. Sondas representam observações que o operador pode fornecer; a Athenas não realiza auditorias, autentica fontes nem verifica previsões. Contraprovas de auditorias adulteradas fora das cotas induziram configuração incorreta em 6/8 teste e calibração.

~~~bash
python data/audit_probe_v1/build_corpus.py
python experiments/evaluate_audit_probe.py
python -m unittest discover -s tests
~~~

1.458 testes aprovados, oito CLI incluídos; sem flag verifica nove relatórios, --write-report regenera apenas E-038. Detalhes de episódio usam formato colunar descrito em data/audit_probe_v1/README.md (sem perda). 18.320 trajetórias simuladas, E-037 congelado.

## 35. Contestação de cobertura (0.2.19, pesquisa consultiva)

Contrato schema 1, kind finite_open_audit_probe, probes/hypotheses/configurations/budget de E-038 (seção 34) e outside_patterns (1–8): id único, hypothesis ID conhecido ou null, configuration ID conhecido ou null, pelo menos uma coordenada null; responses mapa com todos os IDs de sondas a inteiro 0/1 ou null. Null de resposta é curinga, referente a resposta efetivamente observada (não previsão ideal sujeita às cotas E-038). Um padrão todo null é válido, mas impede aceitação interna garantida. Coordenadas anotadas são premissas externas e não impõem automaticamente predições internas. Histórico, orçamento e pins como seção 32.

~~~bash
python -m athenas_zero plan-open-probe \
  --probe-contract examples/open_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/open_probe/contract.sha256)" \
  --transcript examples/open_probe/transcript.json \
  --transcript-sha256 "$(cat examples/open_probe/transcript.sha256)"
~~~

Histórico vazio: oito pares conhecidos e u00/u01 externos compatíveis, coverage ambiguous, custos mínimos adicionais de decisão coverage=2, content_decision=6, pair_decision=7, pior resíduo ótimo (0,1,1), próxima observação p02. Substitua os dois últimos arquivos por `transcript_simulated.json` e `transcript_simulated.sha256`: duas respostas de sentinela simuladas excluem os internos, mantêm u00/u01 e produzem outside_only_under_declared_envelope. Não identifica qual realidade desconhecida ocorreu. PowerShell: substitua cat por (Get-Content caminho).Trim().

**Interpretação:** coverage inside_only/ambiguous/outside_only/inconsistent conforme presença de internos/externos. surviving_known_pairs, suas projeções, compatible_outside_pattern_ids e annotations expõem compatibilidade. known_pair_identified_conditionally exige par único e externos excluídos; flags de conteúdo/configuração parcial exigem inside_only e projeção única. outside_only_conditionally contesta cobertura dos internos sob premissas, não confirma identidade desconhecida. coverage_overlapping_known_pairs lista pares internos com palavra externa comum, o que impede garantia de separação. minimum_guaranteed_decision_costs (coverage, content_decision, pair_decision) são custos adicionais para resolver cobertura, decidir conteúdo conhecido ou fora, decidir par conhecido ou fora; null se impossível/inconsistência. Uma garantia de decisão não é garantia de aceite conhecido. optimal_worst_residual minimiza lexicograficamente ambiguidade de cobertura, número de hipóteses internas, pares internos. recommendation recomenda sonda, canal, custo e ramos condicionais; não executa a observação.

Scope experimental_advisory_open_coverage_only. Código 0 request_observation ou identified_known_pair_under_envelope; código 4 outside_only_under_declared_envelope (contestação), coverage_unresolved, known_pair_unresolved ou inconsistent_under_all_envelopes; 2 entrada inválida sem JSON parcial. outside_family_complete_verified, inside_error_bounds_verified, observations_acquired, hypothesis_truth_verified, unknown_identity_verified sempre falsas. Se um mundo desconhecido imitar respostas internas e não pertencer aos padrões externos, falsa aceitação ainda é possível (5/9 contraprovas no teste).

~~~bash
python data/open_probe_v1/build_corpus.py
python experiments/evaluate_open_probe.py
python -m unittest discover -s tests
~~~

1.512 testes aprovados (oito CLI novos); sem flag, verifica nove relatórios byte a byte, --write-report regenera apenas E-039. Detalhes de episódio em formato colunar descrito no README do corpus. 10.632 trajetórias simuladas. E-038 permanece congelado.

## 36. Geração e validação prospectiva de hipóteses (0.2.20, pesquisa consultiva)

Contrato schema 1, kind finite_sparse_correction, features (2–4 IDs únicos), max_degree (1–2 inteiro), max_terms (0–2 inteiro); points (todos os 2^n vetores de atributos distintos, id, values mapa de features a 0/1 inteiros, role discovery/validation/reserved, todos papéis não vazios), bases (1–4 hipóteses, id único e predictions mapa de todos os pontos 0/1). As bases são previsões, não fatos autenticados. Discovery: schema 1, contract_sha256 e observations com point e observed 0/1, todos os pontos discovery exatamente uma vez. Proposal contém contrato/discovery vinculados, modo, lista de candidatos com tabela prevista, representações, bases equivalentes, pontos validation/reserved, pin canônico de todo objeto. Validação: schema 1, contract_sha256, proposal_sha256 e observations apenas de pontos validation (sem duplicação). Observações parciais aceitas, mas não resultam em unicidade confirmada.

**Fase de proposta, Linux/macOS:**

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-correction \
  --contract examples/induction/contract.json \
  --contract-sha256 "$(cat examples/induction/contract.sha256)" \
  --discovery examples/induction/discovery.json \
  --discovery-sha256 "$(cat examples/induction/discovery.sha256)"
~~~

A saída contém proposal e proposal_sha256. Para armazenar propostas próprias, redirecione a saída a arquivo temporário `proposta_saida.json` e extraia o objeto proposal (não o wrapper) e seu pin:

~~~bash
python -c "import json; p=json.load(open('proposta_saida.json',encoding='utf-8')); json.dump(p['proposal'],open('proposal.json','w',encoding='utf-8'),ensure_ascii=False); print(p['proposal_sha256'])"
~~~

**Fase de validação:** exemplos já têm proposta integral pinada e validação posterior separada. Em uso próprio obtenha observações de validação sem fornecer ao proponente, vincule transcript ao hash de proposta e use pin canônico (seção 32). Não modifique proposal.

~~~bash
python -m athenas_zero validate-correction \
  --contract examples/induction/contract.json \
  --contract-sha256 "$(cat examples/induction/contract.sha256)" \
  --discovery examples/induction/discovery.json \
  --discovery-sha256 "$(cat examples/induction/discovery.sha256)" \
  --proposal examples/induction/proposal.json \
  --proposal-sha256 "$(cat examples/induction/proposal.sha256)" \
  --validation examples/induction/validation.json \
  --validation-sha256 "$(cat examples/induction/validation.sha256)"
~~~

No exemplo sintético: discrepâncias b00=1, b01=3; 13 candidatos novos (nenhum equivalente à base); depois da validação completa ficam dois sobreviventes, status ambiguous_after_validation, sem unicidade. Consenso reserved indica previsão somente nos pontos em que os dois concordam; os demais null. PowerShell: substitua cada cat por (Get-Content caminho).Trim().

**Saídas e códigos:** proposta scope experimental_advisory_hypothesis_proposal_only, código 0 proposal_ready ou 4 no_candidate_after_discovery. Validação scope experimental_advisory_hypothesis_validation_only, 0 unique_supported_under_family, 4 validation_pending, no_candidate_after_discovery, all_candidates_refuted ou ambiguous_after_validation. Ambos retornam 2 para entrada inválida sem JSON parcial. Candidate_count, novel_candidate_count, base_discrepancies, representações da proposta; survivor_ids, refuted_ids, validation_complete, pending_validation_point_ids, reserved_consensus_predictions na validação. unique_supported_conditionally e novel_unique_supported_conditionally indicam condição formal, não verdade. Flags hypothesis_truth_verified, new_hypothesis_promoted, reserved_outcomes_used sempre falsas; validation_independence_verified e family_complete_verified também falsas na validação. O CLI propõe família completa; modos mínimo/memorização são controles de laboratório pela API. Não reinterpretar previsões reservadas como dados.

**Limitações observadas:** 64/64 verdades representáveis preservadas no teste, apenas sete unicidades corretas, dez falsas fora da gramática; nenhuma validação parcial pode autorizar unicidade. A proposta e a validação pinadas vinculam conteúdo mas não verificam cronologia ou independência. Não promover candidatos automaticamente.

~~~bash
python data/induction_v1/build_corpus.py
python experiments/evaluate_induction.py
python -m unittest discover -s tests
~~~

1.571 testes aprovados (oito novos CLI). Sem flag verifica os três relatórios e oito artefatos de exemplo; --write-report regenera somente E-040 e exemplos. Dois arquivos de corpus separados de referência; 13 arquivos reproduzidos byte a byte.

## 37. Seleção prospectiva de validação (0.2.21, pesquisa consultiva)

E-041 não é um executor de experimentos. Recebe proposta estruturada completa E-040 e objetos pinados. Usa as mesmas partições; nunca solicita discovery/reserved. Design schema 1, kind budgeted_validation_design, contract_sha256, proposal_sha256, strategy (fixed, greedy, minimax), budget (inteiro 0–40), costs mapa de todos os 1–8 IDs validation para custo inteiro 1–5. Transcript schema 1, design_sha256 e observations (lista cronológica de objetos point/observed, inteiro 0 ou 1). Pins são SHA-256 de JSON canônico em UTF-8 (mesma função _digest).

```bash
export PYTHONPATH=src
ex=examples/validation_design
python -m athenas_zero plan-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

Para operar com observações próprias, copiar os arquivos a um diretório de trabalho; não modificar exemplos versionados. Commitar design/custos/pins antes da primeira observação; guardar pin em registro externo de tempo se necessário. Após obter resposta ao ponto exato de next_observation, acrescentar somente esse par point/observed no fim de observations e recalcular pin, por exemplo `PYTHONPATH=src python -c 'import json,sys; from athenas_zero.portuguese import _digest; print(_digest(json.load(open(sys.argv[1]))))' caminho/transcript.json`. Repetir o comando com novo transcript/pin; não mexer nos demais. Não usar valores de previsões como se fossem observações. Desvio de política, ponto repetido/indevido, resposta após término e falsificação de proposta são rejeitados mesmo se os objetos forem repinados. Alterar o design inicia outro experimento; não prova cronologia de uma sessão anterior.

Status request_observation: recomendação com custo e contagem dos dois ramos; budget_exhausted: saldo insuficiente para próximos pontos; validation_complete: todos validation consultados com sobreviventes; all_candidates_refuted: nenhum sobrevivente; no_candidate_after_discovery: proposta vazia. Código 0 para recomendação ou unicidade condicional após validação completa, 4 para demais resultados consultivos, 2 para entrada inválida. singleton_under_family pode ser verdadeiro antes do fim, mas não confundir com unique_supported_conditionally (todos validation observados). minimax_worst_terminal_survivors calculado para a estratégia minimax a partir do estado atual; não é probabilidade nem garantia de realidade. O algoritmo continua recomendando mesmo para singleton até terminar por custo/refutação/observações esgotadas. reserved_consensus_predictions contém previsões, não observações. Sem aquisição automática, autenticação, independência ou promoção factual.

Reproduzir os 19 arquivos experimentais e testes:

```bash
export PYTHONPATH=src
python data/validation_design_v1/build_corpus.py
python experiments/evaluate_validation_design.py
python -m unittest discover -s tests
```

As metas condicionais do E-041 são delimitadas pelo domínio booleano e custos conhecidos; a validação exata não tolera sequer uma resposta invertida sem risco de eliminar a verdade. Não interpretar a melhor garantia minimax como maior acurácia. Ver [protocolo prefixado](../data/validation_design_v1/PROTOCOL.md) e [relatório](../experiments/results/validation_design_v1.json).

## 38. Validação robusta de hipóteses (0.2.22, pesquisa consultiva)

E-042 recebe proposta integral estruturada E-040 com descoberta exata. Design schema 1, kind robust_validation_design, contract_sha256 e proposal_sha256; strategy fixed/minimax; budget 0–40 inteiro; costs de todos e somente 1–8 IDs validation (1–5 inteiro); max_errors 0–2 inteiro, cota de discrepâncias **apenas em validation** e individual por alternativa; outside_patterns lista de 0–8 objetos {id, predictions}, IDs únicos, predictions todos e somente IDs validation, valores 0/1/null (null curinga, ambos resultados admitidos com zero discrepância). Lista vazia é controle fechado, não guarda. Transcript schema 1, design_sha256 e lista cronológica observations de pares point/observed, observado inteiro 0/1. Pins SHA-256 de JSON canônico.

```bash
export PYTHONPATH=src
ex=examples/robust_validation
python -m athenas_zero plan-robust-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

Copiar arquivos para diretório operacional, registrar os pins de proposta/design antes das observações. Obter somente resposta ao ponto next_observation, nunca confundir previsão ou valor de referência com medição; acrescentar ao transcript e recalcular pin: `PYTHONPATH=src python -c 'import json,sys; from athenas_zero.portuguese import _digest; print(_digest(json.load(open(sys.argv[1]))))' caminho/transcript.json`. Reexecutar com novo transcript/pin. Mudança da estratégia/cota/padrões/custos/proposta inicia outro experimento, não permite reinterpretação confirmatória da trajetória. Reexecução rejeita ordem divergente, repetição, resposta de papel indevido, orçamento e passo pós-término, inclusive arquivos repinados que desrespeitem a política.

Status request_observation (0), validation_complete, budget_exhausted, no_compatible_alternative (4, exceto unicidade condicional completa 0); erro de entrada (2). Coverage known_only/outside_only/ambiguous/inconsistent representa envelope declarado, não classificação verdadeira do mundo. Conhecer known_discrepancies e outside_discrepancies de todos candidatos/padrões; next_observation contém contagem de cada ramo e custo. minimax_worst_terminal_score = [indicador de cobertura mista no pior ramo, número de internas naquele escore lexicográfico], null se fixed. singleton_under_envelope é residual, guarded_singleton_under_envelope exige lista externa não vazia; unique_supported_conditionally só quando também todos validation vistos. Continuar mesmo singleton ou outside_only se houver orçamento e pontos. Consenso reserved só quando internas concordam e nenhum externo vive. Nenhuma aquisição ou autenticação, flags sobre cota real, cobertura, hipótese verdadeira e promoção permanecem falsas.

Reproduzir (29 artefatos experimentais):

```bash
export PYTHONPATH=src
python data/robust_validation_v1/build_corpus.py
python experiments/evaluate_robust_validation.py
python -m unittest discover -s tests
```

A robustez depende de descoberta exata, família representável/padrão externo admissível e cota real não excedida. Teste com uma inversão preserva 64/64 representáveis, com duas perde 16/16 known_base; desconhecidos não modelados podem parecer conhecidos mesmo sob guarda. Este módulo não promove hipótese a fato. [Protocolo](../data/robust_validation_v1/PROTOCOL.md) e [relatório](../experiments/results/robust_validation_v1.json).

## 39. Descoberta e validação robustas (0.2.23, pesquisa consultiva)

E-043 possui dois comandos separados. Antes da descoberta definir discovery_policy schema 1, kind bounded_discovery, contract_sha256 e max_discovery_errors (inteiro 0–2). Registrar pin. Usar contrato E-040 e histórico discovery completo, sem incluir validation/reserved. Gerar proposta completa, sem escolher uma hipótese de menor distância. Saída contém proposal (kind robust_correction_proposal), proposal_sha256, grammar_candidate_count, candidate_count, excluded_by_discovery_count, discovery_discrepancy_histogram; cada candidata guarda discovery_discrepancies e previsões completas.

```bash
export PYTHONPATH=src
ex=examples/joint_induction
python -m athenas_zero propose-robust-correction \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --discovery-policy "$ex/discovery_policy.json" --discovery-policy-sha256 "$(cat "$ex/discovery_policy.sha256")"
```

Código 0 quando existe candidato, 4 quando nenhuma hipótese da família atende à cota; 2 entrada inválida. Para operação própria, salvar objeto proposal separado, não o wrapper, e pin correspondente, antes de obter validação. Preparar design E-042 robust_validation_design com proposal_sha256 da nova proposta, max_errors 0–2 exclusivamente de validation, custos/budget/strategy e outside_patterns (apenas pontos validation; 0/1/null) como seção anterior. Transcript schema 1, design_sha256 e observations inicialmente vazias. Registar pins antes das fases; não alterar cota depois de ver respostas.

```bash
python -m athenas_zero plan-joint-robust-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --discovery-policy "$ex/discovery_policy.json" --discovery-policy-sha256 "$(cat "$ex/discovery_policy.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

Após obter resposta real ao ponto next_observation acrescentar par point/observed ao fim de observations e repinar transcript (ver seção 38); reexecutar. O motor reconstitui tanto a proposta (incluindo d_D) quanto trajetória, rejeitando edição mesmo repinada. Cotas separadas: resposta de validação só altera validation_discrepancies; discovery_discrepancies permanece imutável, e joint_error_budget_pooled=false. E-042 e E-043 não aceitam propostas uma da outra. Externo ainda pode viver sem candidatas internas, solicitar observação sob orçamento. Código 0 para recomendação ou unicidade condicional completa; 4 para resultados terminais consultivos, 2 para erro. Cobertura e consenso têm semântica de E-042, não são verdade; flags de ambas cotas falsas (não verificadas), nenhum uso de reserved, aquisição, autenticação ou promoção.

Reproduzir 31 artefatos experimentais (6 corpus, 12 exemplos/pins, 13 relatórios):

```bash
export PYTHONPATH=src
python data/joint_induction_v1/build_corpus.py
python experiments/evaluate_joint_induction.py
python -m unittest discover -s tests
```

No teste 64/64 hipóteses representáveis preservadas sob um erro em cada fase, mas 0 singletons corretos/falsos na proteção conjunta. Não escolher uma das candidatas por conveniência. Dois erros concentrados em uma fase podem excluir a verdade, apesar de folga na outra. Ver [protocolo](../data/joint_induction_v1/PROTOCOL.md), [relatório](../experiments/results/joint_induction_v1.json).


## 40. Descoberta ativa antes da validação (0.2.24, pesquisa consultiva)

A fase discovery agora tem seu próprio `active_discovery_design`, ligado ao pin do contrato: strategy fixed/minimax, budget inteiro 0–40, costs (1–5 por ponto de discovery, até oito), max_errors 0–2. O transcript tem schema 1, design_sha256 e observations (pares point/observed, 0/1). Fixar o design antes da primeira observação. O exemplo inicial começa sem respostas; o segundo comando demonstra a validação de uma descoberta **simulada** e terminal, não dados obtidos no mundo.

```bash
export PYTHONPATH=src
ex=examples/active_discovery
python -m athenas_zero plan-active-discovery \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
python -m athenas_zero plan-active-discovery-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery-design "$ex/design.json" --discovery-design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/validation_design.json" --design-sha256 "$(cat "$ex/validation_design.sha256")" \
  --transcript "$ex/validation_transcript.json" --transcript-sha256 "$(cat "$ex/validation_transcript.sha256")"
```

Para operar com dados próprios, copiar exemplos para diretório de trabalho. Obter resposta somente à recomendação next_observation, acrescentar par ao transcript, recalcular pin (via `_digest`, seção 38), repetir. Não editar pontos, respostas anteriores, design ou cotas após compromisso. Em request_observation, proposal=null. Ao término, guardar o objeto proposal inteiro e seu proposal_sha256; o planejador gera proposal mesmo quando vazia, mas não antes de terminar. discovery_complete distingue trajetória que observou todos os pontos de discovery. budget_exhausted pode deixar pontos pendentes; não migrá-los para validation. no_compatible_hypothesis não implica mundo externo provado.

Construir robust_validation_design com pin da proposta, custos de todos os pontos validation (até oito), novo orçamento e nova tolerância, padrões externos explicitamente declarados. Começar validation_transcript vazio com design_sha256 do design de validação. O segundo comando refaz a descoberta inteira e rejeita propostas alteradas ou fases cruzadas mesmo repinadas. Cada cota e saldo é independente; ausência de alteração não comprova a verdade. Um padrão externo curinga total suprime consenso reservado e singleton. A guarda é aplicada à validação, não é modelo de discovery. Não há aquisição automática, autenticação, independência ou promoção. Código 0 na descoberta para recomendação ou ao menos uma candidata terminal, 4 para ausência de candidatas; na validação 0 para recomendação ou unicidade condicional completa, 4 para demais estados terminais; 2 para erro de entrada.

Reproduzir a pesquisa:

```bash
export PYTHONPATH=src
python data/active_discovery_v1/build_corpus.py
python data/active_discovery_v1/build_example.py
python experiments/evaluate_active_discovery.py
python -m unittest discover -s tests
```

O relatório testa 56 mundos/448 trajetórias, com preservação de todos representáveis sob as cotas. No teste, o pior resíduo agregado caiu de 2.306 para 2.059; não é prova de identificação. Nenhum singleton com curinga total. [Protocolo](../data/active_discovery_v1/PROTOCOL.md), [relatório](../experiments/results/active_discovery_v1.json).


## 41. Guarda externa prospectiva em ambas fases (0.2.25, pesquisa consultiva)

O novo design tem schema=1, kind=guarded_discovery_design, contract_sha256, dois objetos discovery/validation (strategy fixed/minimax, budget 0–40, costs 1–5 para todos pontos da respectiva partição, até 8 pontos, max_errors 0–2) e outside_patterns com 1–8 IDs únicos prefixados ext_. Cada predictions deve ter exatamente os pontos discovery e validation, com 0, 1 ou null, nunca reserved. Fixar o design inteiro e pin antes de observar. O exemplo abaixo começa com discovery vazio e utiliza um transcript de descoberta **simulado** no comando de validação.

```bash
export PYTHONPATH=src
ex=examples/guarded_discovery
python -m athenas_zero plan-guarded-discovery \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
python -m athenas_zero plan-guarded-discovery-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --transcript "$ex/validation_transcript.json" --transcript-sha256 "$(cat "$ex/validation_transcript.sha256")"
```

Para conduzir experiência própria, copiar exemplos, registrar somente resposta efetiva ao próximo ponto, recalcular pin do transcript com `_digest` e reexecutar. Não modificar design/cotas/padrões/histórico anterior. Quando next_observation é null, armazenar proposal e seu pin integralmente, além de validation_binding_sha256. A validação reutiliza **o mesmo design** e o histórico terminal da descoberta; não entrega um design alternativo. Criar transcript de validação com schema=1, design_sha256=validation_binding_sha256 e observations=[]; guardar em arquivo separado. O objeto validation_binding é derivado e pode ser inspecionado, mas nunca substitui o design comprometido. Reexecutar a validação a cada resposta e pin novo.

Ao final, outside_admitted_after_discovery e outside_excluded_in_discovery descrevem o transporte por identidade. outside_discrepancies de validação só cobre admitidos; outside_discovery_discrepancies preserva contagens de todos declarados. A ausência de outsiders em um resultado não significa que todos fenômenos externos reais foram testados. unique_supported_conditionally requer ambas partições completas, único interno e nenhum externo declarado compatível. Ainda é condicional ao envelope/cotas; outside_coverage_verified=false. Código 0 para recomendação ou alternativas terminais na descoberta; validação 0 para recomendação ou unicidade condicional completa, 4 nos demais terminais; 2 para entradas inválidas. Nenhum fato ou estado é promovido.

Reproduzir:

```bash
export PYTHONPATH=src
python data/guarded_discovery_v1/build_corpus.py
python data/guarded_discovery_v1/build_example.py
python experiments/evaluate_guarded_discovery.py
python -m unittest discover -s tests
```

O resultado negativo é essencial: com erros nas duas fases, 4/6 externos não modelados ficaram known_only na guarda parcial conjunta; no curinga total, 0/6. Usar somente para pesquisa. [Protocolo](../data/guarded_discovery_v1/PROTOCOL.md) · [Relatório](../experiments/results/guarded_discovery_v1.json).


## 42. Contestação residual e abstenção (0.2.26, pesquisa consultiva)

Usar o design conjunto E-045, transcript terminal de descoberta, proposta integral e transcript de validação vinculado. Antes de observar, fixar também política schema=1, kind=residual_abstention_policy, joint_design_sha256=pin do design, mode=residual_guarded (as alternativas envelope_only e complete_envelope são comparadores demonstrativos, não regras científicas aprovadas). O exemplo tem transcripts explicitamente simulados e retorna abstenção (código 4 previsto).

```bash
export PYTHONPATH=src
ex=examples/residual_abstention
python -m athenas_zero assess-residual-abstention \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --transcript "$ex/validation_transcript_simulated.json" --transcript-sha256 "$(cat "$ex/validation_transcript_simulated.sha256")" \
  --policy "$ex/policy.json" --policy-sha256 "$(cat "$ex/policy.sha256")"
```

O CLI reexecuta E-045 e audita todas as tabelas booleanas do universo finito (até 65.536). compatible_table_count é a soma das três contagens disjuntas: internal_compatible_count, declared_external_compatible_count (fora da família) e residual_compatible_count. residual_witness é uma construção sintética de tabela residual, não medição nem evidência externa; pin correspondente permite verificar o conteúdo. reserved_consensus_over_boolean_universe é previsão entre todas as compatíveis, não resultado de reserved.

Se o replay ainda recomenda next_observation, decision=await_observation e não há aceitação. Se a regra residual produz conditional_membership_supported, significa somente que toda tabela compatível do universo declarado pertence à família sob as cotas; pode haver mais de uma hipótese. Comparadores podem produzir baseline_envelope_accept incorreto. Se há contramodelo ou falta cobertura envelope, abstain. Nunca tratar scientific_acceptance, outside_coverage_verified ou hypothesis_truth_verified como verdadeiros — nenhuma promoção é realizada. Código 0 para aguardar ou aceitar condicional por regra, 4 para abstenção, 2 por entrada inválida. O exemplo known_only ainda contém 16.341 contramodelos residuais, portanto a regra se abstém. Não trocar a política retrospectivamente para obter aceitação.

Reproduzir:

```bash
export PYTHONPATH=src
python data/residual_abstention_v1/build_corpus.py
python data/residual_abstention_v1/build_example.py
python experiments/evaluate_residual_abstention.py
python -m unittest discover -s tests
```

No teste: envelope-only 12 falsos em 25 aceitos; residual 0 falsos em 3 aceitos, 105 abstenções. O modelo binário e as cotas são premissas não certificadas. Não há inferência de probabilidade real e risco sem aceites é indefinido. [Protocolo](../data/residual_abstention_v1/PROTOCOL.md) · [Relatório](../experiments/results/residual_abstention_v1.json).


## 43. Planejamento ativo contra contramodelos (E-047, 0.2.27)

Módulo de pesquisa consultiva. Não altera a formação da proposta E-045, não consulta dados futuros nem promove conclusões a fatos. A política fixa o modo de seleção do próximo ponto de validação: envelope_minimax (referência) ou countermodel_minimax (minimax lexicográfico sobre todas as tabelas compatíveis).

A partir da raiz athenas-zero, use o exemplo **simulado**, não como evidência de um fenômeno real:

~~~bash
ex=examples/countermodel_planning
PYTHONPATH=src python -m athenas_zero prepare-countermodel-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" \
  --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --policy "$ex/policy.json" --policy-sha256 "$(cat "$ex/policy.sha256")"

PYTHONPATH=src python -m athenas_zero plan-countermodel-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" \
  --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --policy "$ex/policy.json" --policy-sha256 "$(cat "$ex/policy.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
~~~

A preparação retorna a ligação derivada e seu hash. O transcript de validação liga-se a ela por design_sha256, não ao hash do desenho original. A política vincula o desenho e exige a validação minimax. Em await_observation, recolha somente a resposta do ponto recomendado; acrescente-a ao transcript mantendo o vínculo, recalcule o digest canônico e execute novamente o planejador. Não acrescente respostas reservadas ou pontos não recomendados. A guarda residual é aplicada em cada estado, e a aceitação de pertencimento exige encerramento sem contramodelos externos/residuais. Códigos de saída: 0 na preparação ou estado pendente/pertencimento condicional, 4 na abstenção e 2 na entrada inválida.

Reprodução local:

~~~bash
PYTHONPATH=src python data/countermodel_planning_v1/build_corpus.py
PYTHONPATH=src python data/countermodel_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_countermodel_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Leia o [protocolo experimental](../data/countermodel_planning_v1/PROTOCOL.md) e o [relatório](../experiments/results/countermodel_planning_v1.json). O escore minimax é uma tupla de contagens, não uma distribuição de probabilidade. A melhora da pior situação não garante redução do residual observado ou mais conclusões. Permanecem obrigatórias as abstenções quando a evidência não discrimina a família.


## 44. Identificabilidade estrutural (E-048, 0.2.28)

O diagnóstico é anterior à validação e exige a proposta terminal E-045 reproduzível. Não fornece resultado factual ou recomenda aquisição. O comando não recebe transcript V, policy E-047 ou respostas reservadas. Os custos são de problemas virtuais com parada antecipada: não alteram as regras operacionais.

Na raiz athenas-zero, escolha um dos exemplos simulados positive_possible ou structural_limit:

~~~bash
ex=examples/structural_identifiability/structural_limit
PYTHONPATH=src python -m athenas_zero assess-structural-identifiability \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" \
  --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")"
~~~

Códigos de saída: 0 para diagnóstico válido, inclusive impossibilidade; 2 para entrada inválida. Interprete status:

- no_internal_candidate: não há candidato interno admitido em D.
- structurally_unattainable: há candidato interno, mas nenhuma resposta V possível permite positivo guardado, mesmo sem limite orçamentário.
- additional_budget_required: existe resposta positiva guardada, mas seu menor custo supera o orçamento V.
- positive_possible_within_budget: existe ao menos uma resposta positiva guardada dentro do orçamento, sem garantia de que ocorra.

minimum_possible_guarded_positive registra custo, conjunto e resposta hipotética (ou null). minimum_fixed_class_discrimination calcula subconjunto que distingue toda resposta viável; minimum_adaptive_class_discrimination_cost admite escolha adaptativa. As variantes guarded mantêm a guarda para positivos. null significa impossível; 0 significa objetivo já satisfeito. candidate_fixed_robust_certificates registra por candidato o subconjunto de menor custo que garante positivo guardado sob todas as respostas compatíveis com ele. Não representa política que conhece o candidato verdadeiro.

full_validation_mixed_witness contém duas tabelas hipotéticas de classes diferentes e as mesmas respostas V possíveis; full_validation_guard_block_witness registra um caso interno puro bloqueado por padrões externos, se houver. Nenhuma testemunha é resposta obtida de reserved. O diagnóstico não autoriza aceitação e não substitui a validação de E-047.

Reproduzir:

~~~bash
PYTHONPATH=src python data/structural_identifiability_v1/build_corpus.py
PYTHONPATH=src python data/structural_identifiability_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_identifiability.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte o [protocolo](../data/structural_identifiability_v1/PROTOCOL.md) e o [relatório](../experiments/results/structural_identifiability_v1.json).


## 45. Desenho experimental discriminante (E-049, 0.2.29)

O módulo compara modelos de contratos para um novo experimento antes de qualquer coleta. Não é uma edição de contrato ativo. Insira somente o contrato e desenho E-045 com pins; o comando não aceita transcript ou resposta. Preserva tamanho D/V, todos os pontos R, gramática, custos por ponto, cotas, orçamento de cada fase e padrões externos. A agenda virtual é construída pela política fixa menor custo/ID (tanto baseline quanto recomendado). A execução real ainda exige um protocolo independente comprometido antes de D. Não usar o resultado para substituir um desenho com observações existentes.

Na raiz athenas-zero, execute um dos exemplos sem respostas, repartition_improved ou structural_limit:

~~~bash
ex=examples/discriminating_design/repartition_improved
PYTHONPATH=src python -m athenas_zero propose-discriminating-design \
  --contract "$ex/source_contract.json" --contract-sha256 "$(cat "$ex/source_contract.sha256")" \
  --design "$ex/source_design.json" --design-sha256 "$(cat "$ex/source_design.sha256")"
~~~

Códigos de saída: 0 para diagnóstico válido, inclusive sem melhora; 2 para entrada inválida.

- baseline e recommended: agendas e custos fixos de cada fase, número de pares internos-externos confundíveis, candidatas internas de classe pura sob todas as respostas e candidatas robustamente certificáveis com guarda.
- status: scientific_objective_improved indica melhora lexicográfica de certificáveis/pares; cost_reduced_only indica empate científico e redução de gasto; no_scientific_or_cost_improvement indica empate científico e de custo, podendo haver desempate por IDs.
- irreducible_same_observable_pairs e irreducibly_ambiguous_candidate_count: limites impostos pelas completudes R, mesmo quando todos os pontos visíveis são observáveis sem erro.
- mixed_witness: tabelas hipotéticas de classes diferentes e uma resposta comum em cada agenda; null quando não há par confundível. São possibilidades matemáticas, não respostas coletadas.
- baseline_fixed_template e recommended_new_template: contrato/desenho derivados e seus pins (estratégia fixed em ambas as fases). Os exemplos contêm os arquivos do recomendado já separados. Uma nova execução E-045 exige um novo histórico vazio ligado ao novo pin, e ausência de dados adquiridos. A saída não autoriza alterar ou recomeçar silenciosamente um contrato existente.

O módulo não garante cronologia física, verdade, aceitação, melhoria de cobertura ou superioridade sobre minimax; a otimalidade só abrange repartições sob agenda fixa. Uma alternativa de menor ambiguidade pode custar mais dentro dos mesmos orçamentos.

Reproduzir:

~~~bash
PYTHONPATH=src python data/discriminating_design_v1/build_corpus.py
PYTHONPATH=src python data/discriminating_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_discriminating_design.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte o [protocolo](../data/discriminating_design_v1/PROTOCOL.md) e o [relatório](../experiments/results/discriminating_design_v1.json).


## 46. Requisitos mínimos de observabilidade (E-050, 0.2.30)

Avaliação prospectiva de um **novo contrato independente**, não reclassificação de um experimento ativo. A entrada é o contrato e desenho E-045 como modelos, mais policy E-050 vinculada pelos hashes. A policy tem schema=1, kind=observability_requirements_policy, source_contract_sha256, source_design_sha256, minimum_reserved_points (>= reserva original, <= N-2), point_costs (todos os pontos, inteiros de 1 a 5; preços D/V anteriores invariantes). Preço de antigo R é premissa explícita. O comando não recebe transcript ou resultado.

Na raiz athenas-zero, escolha exemplo impossible_reserve, guarded_fresh_design ou guard_shadow:

~~~bash
ex=examples/observability_requirements/guarded_fresh_design
PYTHONPATH=src python -m athenas_zero assess-observability-requirements \
  --contract "$ex/source_contract.json" --contract-sha256 "$(cat "$ex/source_contract.sha256")" \
  --design "$ex/source_design.json" --design-sha256 "$(cat "$ex/source_design.sha256")" \
  --policy "$ex/policy.json" --policy-sha256 "$(cat "$ex/policy.sha256")"
~~~

Códigos de saída: 0 diagnóstico válido mesmo se impossível; 2 entrada inválida.

- essential_point_ids: coordenadas indispensáveis à decisão universal de pertencimento; essential_coordinate_witnesses traz tabela interna e externa hipotéticas adjacentes.
- maximum_structural_reserve_points: teto de reserva antes de cotejar orçamento/cotas; essential_points_in_source_reserve indica pontos cuja reserva antiga impediria distinção universal.
- minimum_class_schedule_without_budget / minimum_class_schedule_within_budget: agenda completa de menor custo sem/ com limites monetários, mantendo cotas, 1..8 observações por fase e reserva mínima. null é impossibilidade; mínimo lógico de coordenadas pode ser zero se família completa, mas requer-se uma observação em cada fase.
- guard_shadow_pattern_ids e testemunhas: padrões que admitem uma interna. minimum_guarded_schedule_* é null se sombra bloquear a garantia mesmo quando a classe é separável.
- status: reserve_constraint_impossible; error_or_phase_capacity_impossible; additional_budget_required; class_possible_guard_blocked; guarded_universal_possible. O status tem prioridade conforme a ordem acima; consultar campos separados para bloqueios coexistentes.
- affordable_class_template_for_fresh_experiment contém o novo contrato e desenho com pins se há agenda de classe no orçamento. template_guarded_recommendation distingue se é guardado. Um novo template de classe bloqueado pela guarda é somente diagnóstico. Padrões antigos são projetados, com null em novos observáveis antes reservados, sem inventar respostas; o tamanho mínimo da reserva é preservado.

Não ativar ou substituir experimento em andamento. Para novo protocolo, usar transcript vazio ligado ao novo pin antes de obter qualquer resposta, não reutilizar observações anteriores. A saída não autoriza aceitar fatos nem demonstra que limites de erro ou independência física valem no mundo.

Reprodução:

~~~bash
PYTHONPATH=src python data/observability_requirements_v1/build_corpus.py
PYTHONPATH=src python data/observability_requirements_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_observability_requirements.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Ver [protocolo](../data/observability_requirements_v1/PROTOCOL.md) e [relatório](../experiments/results/observability_requirements_v1.json).


## 47. Certificação de propriedades parciais (E-051, 0.2.31)

O módulo E-051 usa o próprio replay E-047 para validar o histórico. Não altera o planejamento, a decisão de pertencimento à família, os limites de erro ou as partições. A policy tem schema=1, kind=partial_property_policy, joint_design_sha256, validation_policy_sha256, properties (1..64). Os IDs são únicos; cada definição deve ser não tautológica no universo sem observações e não duplicada sintaticamente:

- point_is: id, kind, point, value (0 ou 1).
- count_in_range: id, kind, points (lista ordenada, distintos, 2..16), lower e upper (0..tamanho, lower<=upper, exceto intervalo total).
- parity_is: id, kind, points (mesmas restrições), value (0 ou 1).
- implies: id, kind, antecedent e consequent (IDs de pontos distintos).

Fixar a policy antes das respostas. O hash verifica integridade/vínculo, não comprova momento de inclusão. Pontos reserved podem constar como incógnitas, jamais como respostas observadas.

Na raiz athenas-zero, execute um dos exemplos simulados clean_partial ou aggregate_under_caps:

~~~bash
ex=examples/partial_property_certification/clean_partial
PYTHONPATH=src python -m athenas_zero assess-partial-properties \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" \
  --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --policy "$ex/validation_policy.json" --policy-sha256 "$(cat "$ex/validation_policy.sha256")" \
  --transcript "$ex/validation_transcript_simulated.json" \
  --transcript-sha256 "$(cat "$ex/validation_transcript_simulated.sha256")" \
  --property-policy "$ex/property_policy.json" --property-policy-sha256 "$(cat "$ex/property_policy.sha256")"
~~~

Saída 0 para diagnóstico válido (inclusive abstenção), 2 para entrada inválida. Cada propriedade tem invariant_value (1, 0 ou null) e true_table_count/false_table_count, class_counts e true_witness/false_witness. A decisão terminal conditional_property_supported indica unanimidade verdadeira; conditional_property_refuted indica unanimidade falsa; abstain indica ambas possíveis ou ausência de mundo. await_validation indica prefixo pendente, mesmo se invariância provisória. certificate_sha256 só existe para invariante terminal; reproduce o hash do certificado reexecutando a mesma entrada. internal_only_invariant_value é comparação diagnóstica, não autorização. membership_decision_unchanged preserva o resultado E-047. Nenhuma propriedade é promovida a fato.

A validade depende de a tabela verdadeira estar dentro das cotas e universo assumidos. As sondas de violação mostram falsidades condicionais quando a premissa falha. Nunca trate testemunha como observação real ou certificado como evidência empírica autônoma.

Reproduzir:

~~~bash
PYTHONPATH=src python data/partial_property_certification_v1/build_corpus.py
PYTHONPATH=src python data/partial_property_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_partial_property_certification.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte o [protocolo](../data/partial_property_certification_v1/PROTOCOL.md) e o [relatório](../experiments/results/partial_property_certification_v1.json).


## 48. Planejamento ativo orientado a propriedades (E-052, 0.2.32)

Prepare-property-validation vincula o desenho, proposta terminal de descoberta, policy E-047 countermodel_minimax, policy E-051 e nova policy com schema=1, kind=property_validation_planner_policy, joint_design_sha256, validation_policy_sha256, property_policy_sha256 e mode=property_minimax. O binding é diferente do E-047; mantenha todos os hashes e o transcript específico E-052. Plan-property-validation escolhe somente pontos de validação que cabem no saldo e respeita a parada do E-047. Escolha minimax das propriedades ambíguas, depois contramodelos, residuais, padrões externos e internas; desempate pior imediato, custo, ID. Não executar a experiência automaticamente, não consultar resultados reservados.

Exemplo já reproduzido (calibração simulada, não referência física), a partir da raiz athenas-zero:

~~~bash
ex=examples/property_validation_planning/single_observation_focus
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --discovery-transcript "$ex/discovery_transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")"
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")"
  --policy "$ex/validation_policy.json" --policy-sha256 "$(cat "$ex/validation_policy.sha256")"
  --property-policy "$ex/property_policy.json" --property-policy-sha256 "$(cat "$ex/property_policy.sha256")"
  --planner-policy "$ex/planner_policy.json" --planner-policy-sha256 "$(cat "$ex/planner_policy.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-property-validation "${common[@]}"
PYTHONPATH=src python -m athenas_zero plan-property-validation "${common[@]}" \
  --transcript "$ex/empty_transcript.json" --transcript-sha256 "$(cat "$ex/empty_transcript.sha256")"
PYTHONPATH=src python -m athenas_zero plan-property-validation "${common[@]}" \
  --transcript "$ex/validation_transcript_simulated.json" --transcript-sha256 "$(cat "$ex/validation_transcript_simulated.sha256")"
~~~

Saída 0 para diagnóstico válido (inclusive abstenção), 2 para entrada inválida. No resultado de plan-property-validation, planning contém next_observation (ou null), candidate_observations com os escores de ambos os ramos de cada candidato, minimax_worst_terminal_score e minimax_guaranteed_certified_count_under_model (piso de conclusões no modelo, não garantia física). O campo property_assessment usa a regra E-051, mas liga os certificados ao digest adicional planner_policy_sha256. Em prefixos pendentes há diagnóstico de invariância, nenhum certificado terminal. O campo membership_decision_unchanged copia a decisão do replay específico E-052, **não** garante igualdade com a trajetória E-047. A regra de aceitação é a mesma, embora as observações possam ser outras. No exemplo, a nova recomendação inicial é p03, distinta de p02 no E-047; com saldo um, piso de 16 e 17 conclusões terminais no histórico simulado, contra 12 do comparador.

Custo pode aumentar; piso melhor não garante ganho em cada realização. Se a cota de discrepâncias for violada, certificados e até aceitação de pertencimento podem estar errados. O hash verifica integridade, não comprova cronologia ou verdade física. Não promover hipóteses ou propriedades a fatos.

Reproduzir:

~~~bash
PYTHONPATH=src python data/property_validation_planning_v1/build_corpus.py
PYTHONPATH=src python data/property_validation_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_property_validation_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/property_validation_planning_v1/PROTOCOL.md) e [relatório](../experiments/results/property_validation_planning_v1.json).


## 49. Fronteira de custo do conhecimento (E-053, 0.2.33)

Prepare-property-cost recebe o mesmo conjunto de elementos da E-052 e uma nova policy com schema=1, kind=property_cost_policy, joint_design_sha256, planner_policy_sha256, mode e target_count. preserve_maximum_floor exige target_count=null e fixa o maior piso garantível no estado inicial de V; explicit_floor exige inteiro de 0 ao tamanho do catálogo e rejeita alvos inviáveis. Um novo binding vincula E-052, política E-053, alvo, desenho e proposta. Não reajuste a meta durante a coleta.

Exemplo de calibração simulado, na raiz athenas-zero:

~~~bash
ex=examples/property_cost_planning/early_stop_same_coverage
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --discovery-transcript "$ex/discovery_transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")"
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")"
  --policy "$ex/validation_policy.json" --policy-sha256 "$(cat "$ex/validation_policy.sha256")"
  --property-policy "$ex/property_policy.json" --property-policy-sha256 "$(cat "$ex/property_policy.sha256")"
  --planner-policy "$ex/planner_policy.json" --planner-policy-sha256 "$(cat "$ex/planner_policy.sha256")"
  --cost-policy "$ex/cost_policy.json" --cost-policy-sha256 "$(cat "$ex/cost_policy.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-property-cost "${common[@]}"
PYTHONPATH=src python -m athenas_zero plan-property-cost "${common[@]}" \
  --transcript "$ex/empty_transcript.json" --transcript-sha256 "$(cat "$ex/empty_transcript.sha256")"
PYTHONPATH=src python -m athenas_zero plan-property-cost "${common[@]}" \
  --transcript "$ex/validation_transcript_simulated.json" --transcript-sha256 "$(cat "$ex/validation_transcript_simulated.sha256")"
~~~

Saída 0 para diagnóstico válido (inclusive abstenção), 2 para entrada inválida (inclusive alvo inviável). root_frontier (também no prepare) e planning.remaining_cost_coverage_frontier são pares não dominados de worst_additional_cost e guaranteed_certified_count. O custo é adicional máximo em unidades do desenho; não é probabilidade, expectativa ou gasto já realizado. planning.minimum_worst_additional_cost refere-se ao alvo fixado; target_reached informa se a contagem de invariantes já atingiu o alvo. next_observation é a única recomendação. Se target_reached e houver opção anterior admissível, voluntary_stop=true, status=property_target_reached, decisão de pertencimento abstain. candidate_observations nesse caso são contrafactuais, não recomendação. Rejeite observação posterior ao encerramento. Em parada natural, guarda E-047; em prefixo pendente, nenhum certificado terminal. Os certificados E-051 incluem planner_policy_sha256 e cost_policy_sha256. A ausência de mais perguntas pode representar um piso zero, não certeza de ausência de informação.

No exemplo, custo E-052 oito e E-053 cinco, ambos quatro propriedades certificadas. No outro exemplo cheaper_worst_case, custo oito→sete com seis certificados em ambos. Não extrapolar as ilustrações: maior ganho realizado pode ser perdido ao atingir o piso; erros acima da cota continuam podendo gerar conclusão incorreta.

Reproduzir:

~~~bash
PYTHONPATH=src python data/property_cost_planning_v1/build_corpus.py
PYTHONPATH=src python data/property_cost_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_property_cost_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/property_cost_planning_v1/PROTOCOL.md) e [relatório](../experiments/results/property_cost_planning_v1.json).


## 50. Auditoria prospectiva de replicações e controles (E-054, 0.2.34)

Assess-replication-audit opera separadamente em novo contrato/desenho/transcript. O desenho tem schema=1, kind=replicated_evidence_audit_design, contract_sha256, primary_source, sources (2..4 IDs com max_errors inteiros 0..2 para discovery e validation), controls (2..4 por fase, expected 0/1, ambas polaridades e IDs distintos dos pontos), schedule (matriz completa por fonte/point ou control, id, source, phase, kind, target, cost 1..5) e budget suficiente <=480. Somente pontos D/V; não consultar ou registrar R. A agenda contém D antes de V, sem repetir fonte/alvo; nenhum resultado no desenho salvo referências declaradas. Transcript schema=1, design_sha256, observations com measurement_id e observed inteiro 0/1, prefixo estrito da agenda. Não substitua políticas ou contratos anteriores.

Exemplo simulado:

~~~bash
ex=examples/replication_audit/control_overflow
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
)
PYTHONPATH=src python -m athenas_zero assess-replication-audit "${common[@]}" \
  --transcript "$ex/discovery_prefix_simulated.json" --transcript-sha256 "$(cat "$ex/discovery_prefix_simulated.sha256")"
PYTHONPATH=src python -m athenas_zero assess-replication-audit "${common[@]}" \
  --transcript "$ex/transcript_simulated.json" --transcript-sha256 "$(cat "$ex/transcript_simulated.sha256")"
~~~

Saída 0 para auditoria válida (inclusive conflito), 2 para entrada inválida. status=await_measurements e next_observation em prefixo; no terminal, premises_contested_conditionally ou no_contradiction_detected. A flag conditional_conflict_detected pode ser verdadeira em prefixo, mas terminal_conflict_certificate_sha256 somente no terminal com conflito. As três views (primary_points_only, replicated_points, replicated_with_controls) diferem apenas pelo subconjunto de eventos. A vista completa é o parecer condicional do desenho. compatible_observable_assignment_count e compatible_full_table_count contam soluções sem utilizar respostas R. conflict_core é mínimo por deleção, não único ou necessariamente mínimo em cardinalidade. minimum_total_cap_excess e minimum_relaxation_witness são diagnóstico hipotético, não recomendação de relaxar cota. minimum_discrepancies_given_other_bounds=null quando as demais restrições não coexistem; mesmo valor acima da cota não comprova fonte culpada. phase_pooled_diagnostic/global_pooled_diagnostic são diagnósticos deliberadamente permissivos. Nenhuma atribuição de falha, verificação de verdade/independência, aquisição, alteração de decisão anterior nem promoção.

Experimente também primary_discovery_overflow (replicações detectam conflito), common_mode_point_bias (respostas coerentes com tabela errada, nenhum alerta), invalid_control_reference (referência errada pode produzir conflito sem erro de instrumento). Não trate exemplos simulados como evidência física. Ausência de contradição não verifica a cota, e controles/incertezas podem exigir investigação independente.

Reproduzir:

~~~bash
PYTHONPATH=src python data/replication_audit_v1/build_corpus.py
PYTHONPATH=src python data/replication_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_replication_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/replication_audit_v1/PROTOCOL.md) e [relatório](../experiments/results/replication_audit_v1.json).


## 51. Controles discriminantes de viés compartilhado (E-055, 0.2.35)

Prepare-shared-bias-controls recebe contrato, desenho e política pinados. Desenho schema=1, kind=shared_bias_control_design, contract_sha256, sources (2–4, id, max_errors com discovery/validation 0..2, point_cost 1..5), controls (2..16, id distinto de ponto, source, phase, expected 0/1, cost 1..5, role ordinary ou discriminant, ambos presentes), profiles (2..8, id, point_flips e control_flips como listas ordenadas sem duplicatas; no_bias sem inversões; não nulos com pontos observáveis invertidos; definições distintas), control_budget 0..80 que cubra ordinários. Política schema=1, kind=shared_bias_control_policy, design_sha256, mode ordinary_fixed ou discriminant_optimal. Seleção ótima prospectiva por separação garantida em faixas, sem resultados. Plan contém binding, binding_sha256, schedule fixo, selected_control_ids, control_cost e diagnósticos de pares incluindo testemunhas de sobreposição. Auditabilidade não comprova cronologia externa.

Exemplo simulado:

~~~bash
ex=examples/shared_bias_controls/bias_a_clean
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --policy "$ex/policy_discriminant.json" --policy-sha256 "$(cat "$ex/policy_discriminant.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-shared-bias-controls "${common[@]}"
PYTHONPATH=src python -m athenas_zero assess-shared-bias-controls "${common[@]}" \
  --transcript "$ex/discovery_prefix_simulated.json" --transcript-sha256 "$(cat "$ex/discovery_prefix_simulated.sha256")"
PYTHONPATH=src python -m athenas_zero assess-shared-bias-controls "${common[@]}" \
  --transcript "$ex/transcript_discriminant_simulated.json" --transcript-sha256 "$(cat "$ex/transcript_discriminant_simulated.sha256")"
~~~

Transcript schema=1, binding_sha256, observations (measurement_id, observed inteiro 0/1), prefixo exato do cronograma. Não reordenar nem inserir observações fora da agenda. Saída 0 para replay válido (inclusive ausência de perfil), 2 para entrada inválida. Status: await_measurements, no_declared_profile_compatible, declared_shared_bias_required_conditionally, only_no_bias_compatible_conditionally, bias_and_no_bias_both_compatible. conditional_bias_required e conditional_bias_requirement_sha256 só no terminal com algum viés necessário; provisional_null_excluded é diagnóstico inclusive quando todos os perfis falham. conditional_unique_profile só no terminal com sobrevivente único. conditional_observable_consensus é consenso condicional, não verdade verificada; null indica ausência de consenso ou de modelos. Nas linhas dos perfis, counts e observable_truth_witness explicitam admissibilidade; contagem de tabela completa inclui extensão livre de R sem respostas de R. Nenhuma atribuição de falha, verificação de referência ou independência, aquisição, aceitação e promoção.

Em bias_a_clean a política discriminante exclui o nulo, mas não separa bias_a de bias_alias. Em bias_unanchored_clean, viés permanece indistinguível; em outside_model ambas rejeitam toda a família. Em invalid_reference o instrumento não sofre viés real, mas as referências declaradas incorretas imitam a assinatura de bias_a e levam a necessidade condicional de viés. Compare a política e transcript ordinários usando os arquivos policy_ordinary e transcript_ordinary_simulated correspondentes. Exemplos são simulações.

Reproduzir:

~~~bash
PYTHONPATH=src python data/shared_bias_controls_v1/build_corpus.py
PYTHONPATH=src python data/shared_bias_controls_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_shared_bias_controls.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/shared_bias_controls_v1/PROTOCOL.md) e [relatório](../experiments/results/shared_bias_controls_v1.json).


## 52. Auditoria condicional de referências experimentais (E-056, 0.2.36)

Prepare-reference-audit aceita contrato, desenho e política pinados. Novo desenho schema=1, kind=reference_audit_design, contract_sha256, base_design/base_policy E-055 discriminante (objetos completos), reference_profiles (1–8, id e control_flips ordenadas sem duplicatas; valid_reference vazio e outros não vazios), mechanisms (2–4 IDs distintos das fontes, max_errors discovery/validation 0..2), checks (até 32; id distinto de controle/ponto, target controle selecionado pelo E-055, mechanism, bias_profiles ordenados sem nulo, role shared/diverse, cost 1..5), check_budget 0..80. Cada papel verifica cada controle selecionado uma vez, com custo total igual dentro do orçamento. Não alterar o modelo a posteriori. Política schema=1, kind=reference_audit_policy, design_sha256, mode trusted/joint/shared/diverse. A primeira limita a referência válida, a segunda não faz checagens, as duas últimas modelam exposições declaradas; o modo não comprova diferença física. Plan vincula cronograma, base_binding_sha256, custo, perfis e hashes. Nenhuma aquisição.

Exemplo simulado (referência incorreta):

~~~bash
ex=examples/reference_audit/reference_corruption
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --policy "$ex/policy_diverse.json" --policy-sha256 "$(cat "$ex/policy_diverse.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-reference-audit "${common[@]}"
PYTHONPATH=src python -m athenas_zero assess-reference-audit "${common[@]}"   --transcript "$ex/discovery_prefix_simulated.json" --transcript-sha256 "$(cat "$ex/discovery_prefix_simulated.sha256")"
PYTHONPATH=src python -m athenas_zero assess-reference-audit "${common[@]}"   --transcript "$ex/transcript_diverse_simulated.json" --transcript-sha256 "$(cat "$ex/transcript_diverse_simulated.sha256")"
~~~

Transcript schema=1, binding_sha256, observations com measurement_id e observed inteiro 0/1, prefixo estrito. Saída 0 para auditoria válida (inclusive conflito), 2 para entrada inválida. status await_measurements antes do terminal, no_declared_pair_compatible quando nenhum par declarado é possível, category_identified_conditionally se categoria única, cause_ambiguous caso contrário. As categorias são neither, bias_only, reference_only, both. A lista pairs informa admissibilidade, zero_local_errors_possible, contagem de tabelas e testemunha observável por par (não número de fatos nem probabilidades; contagens de pares não devem ser somadas como tabelas únicas). conditional_unique_pair mais forte que categoria única. conditional_bias_required, conditional_reference_corruption_required e conditional_local_measurement_error_required são implicações no conjunto não vazio de sobreviventes, só no terminal. Falso não significa causa ausente. conditional_audit_sha256 compromete pares e conclusões terminais, inclusive conflito; não autentica verdade, origem ou cronologia física. conditional_observable_consensus é condicional aos sobreviventes, não fatos promovidos.

Compare trusted/joint/shared/diverse usando política e transcript da mesma modalidade. Em reference_corruption, trusted requer viés; diverse requer corrupção mas preserva ambiguidade com ambas as causas. Em mixed_cancellation a diverse distingue ambas; em local_errors requer erro local sem atribuição física. Em hidden_dependency, diverse dá requisito incorreto de corrupção mesmo com referência correta (dependência real não declarada), e em outside_model não há par compatível. Exemplos são simulações de calibração, não teste independente. Não conserte automaticamente referências com base em um resultado consultivo.

Reproduzir:

~~~bash
PYTHONPATH=src python data/reference_audit_v1/build_corpus.py
PYTHONPATH=src python data/reference_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_reference_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/reference_audit_v1/PROTOCOL.md) e [relatório](../experiments/results/reference_audit_v1.json). Calibração/teste, respostas potenciais e referências do avaliador separadas; os seis arquivos de replay estratificados têm digest canônico no relatório.


## 53. Auditoria de dependências de verificação (E-057, 0.2.37)

Prepare-dependency-audit recebe contrato, desenho e política pinados. Desenho schema=1, kind=dependency_audit_design, contract_sha256, reference_design (objeto E-056 completo), topologies (2–8, id, verification_additions mapa de IDs de checks diversos para listas não vazias ordenadas de perfis de viés adicionais, sem no_bias ou exposição já presente; nominal sem adições e demais com adições; probe_predictions de 0/1 para todos os marcadores), probe_mechanisms (1–4 IDs distintos de fontes/mecanismos E-056, max_errors discovery/validation 0..2), probes (2–14 IDs distintos de pontos/controles/checks, mechanism, phase, role ordinary/discriminant, cost 1..5), probe_budget 0..70 que cubra ordinários. Topologias e assinaturas devem ser comprometidas prospectivamente. O desenho permite mesmo padrão de marcadores para topologias distintas, sem presumir que qualquer assinatura seja fisicamente verdadeira.

Política schema=1, kind=dependency_audit_policy, design_sha256, mode nominal_only/open_topologies/ordinary_fixed/discriminant_optimal. As duas primeiras não medem marcadores; ordinário seleciona todos ordinary, discriminante otimiza separação de pares dentro do orçamento. Plan contém selected_probe_ids, probe_cost, total_cost, pair_diagnostics, nominal_not_separable_even_with_all_probes e binding com reference_binding_sha256 e cronograma. overlap_response_witness indica resposta comum aos marcadores sob as cotas, não equivalência de mecanismos físicos.

Exemplo simulado (dependência compartilhada):

~~~bash
ex=examples/dependency_audit/shared_dependency
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --policy "$ex/policy_discriminant_optimal.json" --policy-sha256 "$(cat "$ex/policy_discriminant_optimal.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-dependency-audit "${common[@]}"
PYTHONPATH=src python -m athenas_zero assess-dependency-audit "${common[@]}"   --transcript "$ex/discovery_prefix_simulated.json" --transcript-sha256 "$(cat "$ex/discovery_prefix_simulated.sha256")"
PYTHONPATH=src python -m athenas_zero assess-dependency-audit "${common[@]}"   --transcript "$ex/transcript_discriminant_optimal_simulated.json" --transcript-sha256 "$(cat "$ex/transcript_discriminant_optimal_simulated.sha256")"
~~~

Transcript schema=1, binding_sha256, observations com measurement_id e observed inteiro 0/1, prefixo exato. Saída 0 em análise válida inclusive conflito, 2 em entrada inválida. Status await_measurements, no_declared_triple_compatible, topology_identified_conditionally, topology_ambiguous. Cada linha topologies informa probe_compatible e probe_lanes, pares B/R compatíveis com testemunhas e consenso observável sob a topologia; descartada por marcadores significa que sua assinatura excedeu cota, não prova de realidade física. conditional_hidden_dependency_required só no terminal com algum sobrevivente e nominal excluída; conditional_unique_topology não implica conditional_unique_category ou conditional_unique_triple. conditional_local_measurement_error_required inclui marcadores. False não significa ausência da causa. O digest terminal é compromisso do resultado, não autentica verdade/cronologia. Todos os guardas de aquisição, promoção, validação física e independência permanecem falsos. Não altere E-056 nem promova testemunhas a fatos.

Nos exemplos de calibração, shared_dependency requer dependência mas preserva as duas topologias compartilhadas e causas B/R alternativas; partial_dependency identifica a parcial; unanchored_dependency não distingue da nominal. masked_dependency e false_marker ilustram duas falhas quando os marcadores sistematicamente mentem: requisito de referência incorreto ou requisito de dependência falso. outside_model não admite tripla. Compare arquivos policy/transcript dos mesmos modos, sem misturar hashes. São simulações de calibração e não medições reais.

Reproduzir:

~~~bash
PYTHONPATH=src python data/dependency_audit_v1/build_corpus.py
PYTHONPATH=src python data/dependency_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_dependency_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Consulte [protocolo](../data/dependency_audit_v1/PROTOCOL.md) e [relatório](../experiments/results/dependency_audit_v1.json), que vincula 18 arquivos de replays estratificados por digest canônico.


## 54. Auditoria de integridade da proveniência (E-058, 0.2.38)

Prepare-provenance-integrity recebe contrato, desenho e política pinados. Desenho schema=1, kind=provenance_integrity_design, contract_sha256, dependency_design (E-057 completo), channel_profiles (2–6, id, marker_flips e contrast_flips ordenadas sem duplicatas; intact sem inversões, demais não vazios), contrast_mechanisms (1–4 IDs distintos das fontes e mecanismos anteriores, max_errors discovery/validation 0..2), contrasts (2–12 IDs exclusivos, target marcador selecionado pelo E-057 discriminante, kind replicate com expected=null ou challenge com expected inteiro 0/1, mechanism, phase igual ao alvo, role ordinary/discriminant, cost 1..5), contrast_budget 0..60 que cubra ordinários. Não alterar previsão depois das respostas. A presença de mecanismo distinto no JSON não é prova de independência. O plano seleciona contrastes sobre a agenda E-057 prefixada; zero alteração nas medições de base.

Política schema=1, kind=provenance_integrity_policy, design_sha256 e mode trusted_markers/open_channels/ordinary_fixed/contrast_optimal. A primeira fixa intact; as duas primeiras sem novos contrastes; ordinary_fixed realiza ordinários; contrast_optimal otimiza pares prioritários/total/custo/IDs. Plan.frontier registra mudanças estritas de escore lexicográfico por custo: contrast_cost, critical_pairs_separated, all_pairs_separated, contrast_ids. Prioritário difere quanto à presença de dependência ou comprometimento. unseparated_critical_pair_witnesses reporta pares e resposta comum sob cotas; não atribua probabilidades. Plan inclui custo total, binding e agenda D/V.

Exemplo simulado (dependência mascarada por canal comprometido):

~~~bash
ex=examples/provenance_integrity/masked_dependency
common=(
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")"
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")"
  --policy "$ex/policy_contrast_optimal.json" --policy-sha256 "$(cat "$ex/policy_contrast_optimal.sha256")"
)
PYTHONPATH=src python -m athenas_zero prepare-provenance-integrity "${common[@]}"
PYTHONPATH=src python -m athenas_zero assess-provenance-integrity "${common[@]}"   --transcript "$ex/discovery_prefix_simulated.json" --transcript-sha256 "$(cat "$ex/discovery_prefix_simulated.sha256")"
PYTHONPATH=src python -m athenas_zero assess-provenance-integrity "${common[@]}"   --transcript "$ex/transcript_contrast_optimal_simulated.json" --transcript-sha256 "$(cat "$ex/transcript_contrast_optimal_simulated.sha256")"
~~~

Transcript schema=1, binding_sha256, observations com measurement_id e observed inteiro 0/1, prefixo exato. Saída 0 em auditoria válida inclusive conflito, 2 em entrada inválida. Status await_measurements, no_declared_quadruple_compatible, joint_state_identified_conditionally, joint_state_ambiguous. states detalha cada combinação D/C, marker_contrast_compatible, discrepâncias/cotas por faixa, pares B/R compatíveis, testemunhas e consenso. conditional_channel_compromise_required equivale a incompatibilidade de intact havendo sobreviventes, só no terminal; conditional_unique_channel, conditional_unique_topology, conditional_unique_joint_state, conditional_unique_category e conditional_unique_quadruple diferem. Falso não significa ausência. A flag local inclui discrepâncias nas medições, marcadores e contrastes. Hash terminal compromete modelo e replay; não verifica física nem cronologia. Sem conclusão de causa quando todos os estados são inviáveis; nenhum guarda de integridade física, aquisição, promoção ou independência se torna verdadeiro.

Compare arquivos do mesmo modo. Exemplos de calibração: masked_dependency recupera requisito de C/D sem falsa corrupção R; false_dependency identifica C sem requerer D; covert_compromise fica ambíguo; forged_contrasts induz requisito falso de C/D, masked_contrasts oculta comprometimento; outside_model é incompatível. Simulação não equivale a auditoria de segurança real.

Reproduzir:

~~~bash
PYTHONPATH=src python data/provenance_integrity_v1/build_corpus.py
PYTHONPATH=src python data/provenance_integrity_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_provenance_integrity.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Relatório em [provenance_integrity_v1.json](../experiments/results/provenance_integrity_v1.json), 18 artefatos estratificados com digest canônico; para cada replay resumido, contagem/digest das quádruplas e sobrevivência da verdade simulada, reproduzíveis pelas entradas. [Protocolo](../data/provenance_integrity_v1/PROTOCOL.md).

## 55. Certificação adversarial de propriedades (E-059, 0.2.39)

Operação consultiva, sem mudança de cronograma E-058. Requer quatro arquivos com hashes canônicos independentes: contract, design E-058, policy contrast_optimal e envelope de falhas. O envelope é selado ao binding E-058. Ele declara schema=1, kind=adversarial_premise_envelope, integrity_binding_sha256, groups (id, targets de marcadores/contrastes selecionados, cost inteiro 1–4) e max_budget inteiro entre zero e a soma dos custos. De 1 a 8 grupos não vazios, alvos ordenados sem repetição; sobreposição permitida, pegadas idênticas rejeitadas. Não se admite apagar pontos, controles ou verificações. O orçamento pesa falhas das premissas e não modifica o custo experimental. Alvos sem cobertura são informados no plano.

Exemplo sintético de calibração (não adquirir observações automaticamente):

~~~bash
E=examples/adversarial_certification/forged_contrasts
PYTHONPATH=src python -m athenas_zero prepare-adversarial-certification \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")"
PYTHONPATH=src python -m athenas_zero assess-adversarial-certification \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")" \
  --transcript "$E/transcript_simulated.json" --transcript-sha256 "$(cat "$E/transcript_simulated.sha256")"
~~~

Transcrição schema=1, binding_sha256 novo (E-059) e observations como prefixo exato de measurement_id/observed binários inteiros. Alterar envelope invalida binding, mesmo que o cronograma permaneça igual. Hash não verifica cronologia, procedência nem verdade da referência.

- states: menor custo de grupos de falha para cada topologia/canal, residual e cotas; pares B/R de base condicionais. Null significa nenhum subconjunto do catálogo permite a assinatura. Pode haver estados assinaturalmente possíveis mas sem par B/R compatível.
- property_minimum_witnesses: menores custos de verdade/falsidade no catálogo inteiro, inclusive acima de max_budget, com quádrupla, grupos e tabela de pontos testemunha. São possibilidades, não certificações enquanto o prefixo estiver incompleto.
- budget_frontier: por limite inteiro, contagem de quádruplas/estados, consenso observável e decisão das quatro propriedades. certified_true / certified_false só se terminal com modelos não vazios e valor unânime. ambiguous exige abstenção; no_compatible_model é conflito, não ausência de falhas; await_measurements impede decisão.
- terminal_certification_sha256: digest de entrada selada, estados, margens e fronteira no terminal. Todos os guardas de confirmação física, promoção, aquisição e completude continuam falsos.

Reprodução:

~~~bash
PYTHONPATH=src python data/adversarial_certification_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_certification.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

[Protocolo](../data/adversarial_certification_v1/PROTOCOL.md) · [relatório](../experiments/results/adversarial_certification_v1.json). Resultado apenas condicional à cobertura dos grupos/cotas/base. Mesmo orçamento insuficiente pode liberar contramodelos incorretos: no stress fora do limite ainda ocorrem seis certificações falsas. Não ajuste o envelope retrospectivamente para declarar uma descoberta.

## 56. Planejamento experimental adversarialmente robusto (E-060, 0.2.40)

Operação consultiva. Fixar os arquivos contract, design E-058, policy contrast_optimal, envelope E-059, extension (adversarial_design_extension) e strategy (adversarial_design_strategy), com hashes canônicos. Extension vincula adversarial_binding_sha256 de E-059, groups novos (id e cost 1–4; até seis, total até 14), candidates (2–12) e acquisition_budget. Candidato tem id, target de proveniência já selecionado, kind replicate ou challenge, expected nulo ou inteiro 0/1 respectivamente, channel_flips de perfis declarados (não intact), group_ids de grupos antigos/novos ordenados, role ordinary/diverse, cost inteiro 1–5. Cada candidato é coberto por ao menos um grupo; ordinary_fixed deve caber no orçamento. Novos sinais são acrescentados após o cronograma original e têm cota local zero fora de grupos falhos. O limite de falha prefixado E-059 deve estar entre 0 e 3; não confundir com acquisition_budget. A estratégia escolhe base_only, ordinary_fixed, zero_failure_optimal ou robust_optimal e vincula extension_sha256.

Exemplo de calibração:

~~~bash
E=examples/adversarial_design/two_new_failures
M=robust_optimal
PYTHONPATH=src python -m athenas_zero prepare-adversarial-design \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")" \
  --extension "$E/extension.json" --extension-sha256 "$(cat "$E/extension.sha256")" \
  --strategy "$E/strategy_$M.json" --strategy-sha256 "$(cat "$E/strategy_$M.sha256")"
PYTHONPATH=src python -m athenas_zero assess-adversarial-design \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")" \
  --extension "$E/extension.json" --extension-sha256 "$(cat "$E/extension.sha256")" \
  --strategy "$E/strategy_$M.json" --strategy-sha256 "$(cat "$E/strategy_$M.sha256")" \
  --transcript "$E/transcript_${M}_simulated.json" --transcript-sha256 "$(cat "$E/transcript_${M}_simulated.sha256")"
~~~

Plano: binding com cronograma e selected_ids; robust_frontier e zero_failure_frontier; contagens de pares, custo realizado e testemunhas common_response e left/right_failed_groups para pares prioritários não separados. As duas falhas podem ser diferentes; a palavra testemunha respeita as cotas de ambos. Cota física não verificada. A estratégia nominalmente ótima não diminui o orçamento na avaliação.

Assess: transcript schema=1 com binding_sha256 novo e prefixo exato (measurement_id, observed inteiro 0/1). states expõe minimum_failure_within_budget, residual e pares B/R; nulo significa impossível dentro do orçamento, não fora dele. properties: certified_true/certified_false apenas terminal com unanimidade não vazia; ambiguous, no_compatible_model, await_measurements. conditional_observable_consensus usa tabelas sobreviventes. terminal_certification_sha256 liga estados e propriedades à entrada. Sem promoção, verificação de independência física ou aquisição real.

~~~bash
PYTHONPATH=src python data/adversarial_design_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_design.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

[Protocolo](../data/adversarial_design_v1/PROTOCOL.md) · [relatório](../experiments/results/adversarial_design_v1.json). Não presumir independência dos caminhos alternativos: na inversão comum não declarada houve 12 falsos certificados, e o ganho observado depende de grupos/assinaturas/cotas. Não interpretar mais conclusões como mais verdade fora do envelope.

## 57. Robustez perante estruturas rivais de falha (E-061, 0.2.41)

Operação consultiva. Requer contract, design E-058, policy contrast_optimal, envelope E-059, extension E-060, catalog e strategy, com hashes canônicos. Catalog schema=1, kind=shared_failure_catalog, extension_sha256, structures (2–5). Estrutura id e added_groups (0–2), separated obrigatório sem grupo extra; demais têm grupos de id, cost 1–4, targets ordenados de pelo menos dois candidatos diversos de grupos originalmente distintos. Não substituir ou apagar grupos originais, não admitir alvos de base ou ordinários extras nesses grupos. Pegadas duplicadas inválidas. Strategy schema=1, kind=structural_robustness_strategy, catalog_sha256, structure_ids (ordenados, incluem separated), mode fixed_e060 ou optimize. Cada estrutura mantém as cotas, limite de falha 0–3 e orçamento original.

Exemplo de calibração:

~~~bash
E=examples/structural_robustness/common_mode
M=full_optimal
PYTHONPATH=src python -m athenas_zero prepare-structural-robustness \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")" \
  --extension "$E/extension.json" --extension-sha256 "$(cat "$E/extension.sha256")" \
  --catalog "$E/catalog.json" --catalog-sha256 "$(cat "$E/catalog.sha256")" \
  --strategy "$E/strategy_$M.json" --strategy-sha256 "$(cat "$E/strategy_$M.sha256")"
PYTHONPATH=src python -m athenas_zero assess-structural-robustness \
  --contract "$E/contract.json" --contract-sha256 "$(cat "$E/contract.sha256")" \
  --design "$E/design.json" --design-sha256 "$(cat "$E/design.sha256")" \
  --policy "$E/policy.json" --policy-sha256 "$(cat "$E/policy.sha256")" \
  --envelope "$E/envelope.json" --envelope-sha256 "$(cat "$E/envelope.sha256")" \
  --extension "$E/extension.json" --extension-sha256 "$(cat "$E/extension.sha256")" \
  --catalog "$E/catalog.json" --catalog-sha256 "$(cat "$E/catalog.sha256")" \
  --strategy "$E/strategy_$M.json" --strategy-sha256 "$(cat "$E/strategy_$M.sha256")" \
  --transcript "$E/transcript_${M}_simulated.json" --transcript-sha256 "$(cat "$E/transcript_${M}_simulated.sha256")"
~~~

O plano fixa E-060 robusto ou redesenha por fronteira conjunta. per_structure_separation mostra contagens dentro de cada estrutura; union_critical_pairs_separated e union_all_pairs_separated incluem comparação entre elas. cross_structure_only_overlap_pairs conta pares que parecem separados em todas as estruturas quando examinadas isoladamente mas não na união. Testemunhas de pares críticos não separados contêm left/right_structure, grupos de ambos e common_response. Limite é o mesmo para cada lado e não limite somado de um mundo real.

Assess exige prefixo com binding_sha256 E-061, observações binárias e identificador de medição exato. states.minimum_failure_by_structure guarda custo mínimo admissível e residual por estrutura; pares B/R compatíveis compartilhados por D. per_structure_results contém certificados condicionais de cada estrutura, compatible_structure_ids apenas estruturas não refutadas dentro do modelo. properties e conditional_observable_consensus são da união (deduplicação das quádruplas). structure_contingent_properties marca ambiguidade conjunta com certificado isolado. Não escolher estrutura por conveniência nem contar várias estruturas como evidência independente. terminal_certification_sha256 somente no terminal, sem promoção factual. Guardas físicos falsos.

~~~bash
PYTHONPATH=src python data/structural_robustness_v1/build_corpus.py
PYTHONPATH=src python data/structural_robustness_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_robustness.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

[Protocolo](../data/structural_robustness_v1/PROTOCOL.md) · [relatório](../experiments/results/structural_robustness_v1.json). O catálogo pleno evita falsos certificados simulados no conjunto coberto, mas 36 certificações incorretas permanecem no redesenho em stresses fora do limite ou base. O limite e as estruturas não foram validados fisicamente. 

## 58. Sensibilidade ao orçamento adversarial (E-062, 0.2.42)

Operação consultiva, sem aquisição adicional. Exige todos os documentos E-061 e uma política sensitivity selada: schema=1, kind=failure_sensitivity_policy, structural_binding_sha256 (binding E-061), horizon (inteiro, até 6 e pelo menos o limite nominal), guard_budget (inteiro entre nominal e horizonte). A estratégia E-061 deve incluir todas as estruturas declaradas. O transcript mantém o binding E-061 original, não o binding E-062. O plano E-062 vincula os hashes da política e do cronograma E-061. O hash não comprova cronologia física.

Exemplo simulado, na raiz athenas-zero:

~~~bash
E=examples/failure_sensitivity/matched_history
ARGS=""
for N in contract design policy envelope extension catalog strategy sensitivity; do
  ARGS="$ARGS --$N $E/$N.json --$N-sha256 $(cat "$E/$N.sha256")"
done
PYTHONPATH=src python -m athenas_zero prepare-failure-sensitivity $ARGS
T=common_plus_old_overlimit_transcript
PYTHONPATH=src python -m athenas_zero assess-failure-sensitivity $ARGS \
  --transcript "$E/$T.json" --transcript-sha256 "$(cat "$E/$T.sha256")"
~~~

Leia budget_frontier para a fronteira diagnóstica por orçamento, baseline_properties para certificados nominais, property_margins para mínimo de contramodelo, margem e testemunha, guarded_properties para a decisão seletiva. right_censored significa ausência de oposição até o horizonte, não impossibilidade geral. abstain_fragile suspende um certificado nominal; abstain_no_nominal_model impede reativação sob relaxação. await_measurements em prefixos; terminal_sensitivity_sha256 nulo até o terminal. Todos os guardas físicos permanecem falsos. Não usar a união relaxada ou o certificado de uma estrutura isolada como substituto da guarda.

~~~bash
PYTHONPATH=src python data/failure_sensitivity_v1/build_corpus.py
PYTHONPATH=src python data/failure_sensitivity_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_failure_sensitivity.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

[Protocolo](../data/failure_sensitivity_v1/PROTOCOL.md) · [relatório](../experiments/results/failure_sensitivity_v1.json). Em 300 históricos de teste, guarda 3: 28 corretas, zero incorretas, 130 suspensas (86 corretas e 44 incorretas); guarda 4: 16 corretas, zero incorretas, 142 suspensas. Sem validação real do catálogo, cotas ou custos. Nos 84 históricos fora do limite nominal/base não houve certificado sob as guardas.
