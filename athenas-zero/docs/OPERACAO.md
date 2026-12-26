# Athenas Zero 0.1.0 — Manual de operação local

O protótipo oferece uma **interface de linha de comando** (CLI) e um protocolo JSON versionado, sem servidor, login, acesso à rede ou dependência externa em tempo de execução. Ele recebe fatos, regras e consultas estruturadas, verifica evidências e apresenta uma resposta auditável. Não interpreta perguntas livres em português e não verifica a verdade das fontes no mundo.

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

O JSON é versionado por `schema: 1` e `version: "0.1.0"`. Contém:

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
| 0 | Resposta verificada ou certificado válido |
| 2 | Sintaxe/entrada inválida, arquivo não acessível ou checkpoint incompatível; diagnóstico em stderr |
| 3 | Abstenção (query/demo) ou certificado inválido (verify-proof) |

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
# Regenerar o relatório E-010
python experiments/evaluate_prototype.py --write-report
~~~

[Relatório por caso](../experiments/results/prototype_v1.json). A suíte histórica E-009 preserva explicitamente o modo canônico, para reproduzir o resultado negativo de 0.0.9; o protótipo 0.1.0 usa validação geral por padrão.

## 7. Capacidade e fronteiras

- Entrada estruturada e raciocínio finito, com prova/fonte e tratamento de conflitos.
- Verificação de certificados de regras assinadas, substituições e dependências, inclusive derivações alternativas.
- Sem interpretação de perguntas livres ou verificação de fatos externos; não usa modelos existentes, serviços de IA ou retrieval na internet.
- Não há aplicação web, servidor público, autenticação, conversação livre, processo autônomo ou execução de comandos fornecidos em textos. A interface desta edição é CLI local.
- Não é recomendável usar este protótipo como única autoridade em decisões reais críticas. A lógica é relativa à base, que pode estar incorreta ou incompleta.

Consulte a [apostila](APOSTILA.md) e o [registro de evolução](EVOLUCAO.md) para fundamentos, limitações e próximos experimentos.
