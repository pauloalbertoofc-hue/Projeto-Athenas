# E-061 — Robustez perante estruturas de falha concorrentes

## Hipótese
E-060 melhorou a certificação dentro de sua hipótese de caminhos separados, mas a inversão comum não catalogada gerou erros. Investigar se uma união de estruturas rivais preserva a verdade para falhas cobertas e se o planejamento prospectivo recupera parte da separação a custo igual. Não tratar estruturas como eventos exclusivos comprovados nem estimar probabilidades.

## Modelo
E-060 permanece fixado. Catálogo selado de 2–5 estruturas, uma separated sem grupos extras e alternativas que acrescentam até dois grupos compartilhados de custo 1–4, cobrindo pelo menos dois candidatos diversos de caminhos originalmente distintos. Grupos antigos e novas assinaturas E-060 mantidos, limite de falha 0–3 prefixado, cota local zero das leituras novas inalterada. Cada estratégia sela subconjunto de estruturas contendo separated e fixa os quatro sinais E-060 ou otimiza dentro do mesmo orçamento de aquisição. Uma estrutura permite sua falha compartilhada, não afirma que ocorreu. A estrutura verdadeira não é inferida a partir de compatibilidade.

Para cada hipótese D,C e estrutura S, enumerar conjuntos de falhas admissíveis. A união de palavras possíveis sobre todas as S ativas é o conjunto condicional. Para separar A de B, é necessário impedir interseção para todo S_A,S_B, não apenas comparar A e B sob a mesma S. Cada uma pode usar estrutura distinta e seu próprio conjunto de falhas dentro do limite. Aplicar condição E-060 às uniões de coberturas; fronteira exata maximiza pares discordantes D/C, depois todos os pares, menor custo e IDs. Reportar pares que seriam considerados separados ao verificar cada estrutura isoladamente mas sobrepõem na união, com testemunha (dois estados, duas estruturas, grupos, palavra). Ausência de ganho é resultado válido.

Replay: cronograma fixado; mínimo de falha por D,C,S dentro do limite, depois compatibilidade B/R e das tabelas E-056 por D. A união de quádruplas (sem duplicar a mesma quádrupla quando há várias S) fornece certificados universais terminais; resultado separado por estrutura e propriedades contingentes quando união ambígua apesar de pelo menos uma estrutura permitir certificado. Não usar verdade reservada, promover, adquirir medições ou atribuir estrutura física. Sem modelos, conflito, não certificação vacuosa.

## Experimento
18 mundos sintéticos novos na família E-055–060, sementes 10612027/20612027, 2/4 por tamanho 2–4. Estruturas: separated; paired_left (grupo custo 1 que cobre desafios alt_c0/1); paired_right (grupo custo 1 cobrindo alt_c2/3); common (grupo custo 2 cobrindo todos os oito sinais diversos). Não alterar limite de falhas 2 nem orçamento adicional 4. Cinco estratégias: separated_fixed, partial_fixed (separated+duas pares), partial_optimal (mesmas estruturas e novo planejamento), full_fixed (quatro estruturas), full_optimal. Potenciais observações E-060 com sementes novas, comum anteriormente não modelado agora coberto explicitamente; dois cenários de um grupo pareado e uma falha nova (custo 2), e comum + forja antiga (custo 4, fora), além dos stresses herdados. Rótulos separados. Garantias comparadas no mesmo conjunto coberto pelo catálogo pleno, com as diferenças de premissas explícitas. Verificar equivalência E-060 quando apenas separated, conjuntos de palavras admissíveis por enumeração de erros (inclusive cruzamentos), todas aquisições possíveis, testemunhas, contagens/tabelas por replay direto, monotonicidade de conjunto de modelos em cronograma fixo e prefixo. Não inferir causalidade física dos caminhos, nem que catálogo é completo.

## Reproduzir
```sh
PYTHONPATH=src python data/structural_robustness_v1/build_corpus.py
PYTHONPATH=src python data/structural_robustness_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_robustness.py
PYTHONPATH=src python -m unittest discover -s tests
```
