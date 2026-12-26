# E-018 — contrastes fatorados e calibração de sequências

720 expressões originais sintéticas, 80 famílias nominais de eventos. Nenhum fato real, dado pessoal ou texto externo. O gerador independente `build_corpus.py` declara predicado, efeito, formas finita/infinitiva, objeto nominal e marcador modal por construção; não importa o interpretador ou o modelo. Cada família de nove linhas compartilha o mesmo objeto nominal: três efeitos diferentes (active, inactive, unknown), cada um com forma finita, infinitiva e contraparte modal/relatada sem evento afirmado (unsupported). Uma forma infinitiva isolada denota evento no contrato de composição, não asserção factual no português livre. Os marcadores e os verbos se repetem parcialmente entre grupos; alguns marcadores ficam reservados para outras partições. Trata-se de contraste controlado, não teste de vocabulário inteiro disjunto.

| Split novo | Expressões | Famílias | Eventos suportados | OOD |
|---|---:|---:|---:|---:|
| Treino | 216 | 24 | 144 | 72 |
| Validação | 108 | 12 | 72 | 36 |
| Calibração de evento | 108 | 12 | 72 | 36 |
| Calibração de sequência (componentes) | 108 | 12 | 72 | 36 |
| Teste | 180 | 20 | 120 | 60 |

O treino efetivo agrega somente as 232 entradas de treino E-017 (56 âncoras históricas e 176 expressões), totalizando 448. Não se usa validação/calibração/teste anteriores no ajuste. Vocabulário pelos exemplos de treino. Não há frases novas normalizadas repetidas na mesma aridade em E-013 a E-017, nem entrada completa, família ou objeto nominal idêntico por predicado cruzando os splits atuais. O contrato de aliases E-016 permanece congelado.

`events.json`: id, split, group, text, target (arity/predicate/effect; nulos para unsupported), family_effect, variant (finite, infinitive, modal).

`sequences.json`: cenários compostos usados na validação (192; 144 válidos, 48 OOD), calibração de sequência (192; 144 válidos, 48 OOD) e teste (320; 240 válidos, 80 OOD). Cada cenário usa componentes novos do split correspondente e possivelmente uma âncora histórica de treino declarada. A calibração de evento usa outro conjunto de famílias, não contém componentes das sequências de calibração. Nenhuma sequência de teste é usada para ajustar pesos, decidir arquitetura, limiares de evento ou limiar de sequência.

Os pares incluem reversão, retrospectiva, negador de ocorrência, perda de evidência, múltiplas relações, segmento modal em final de sequência e OOD seguido de evento válido. Gabaritos de trilha e estado são derivados das classes e ordem explícitas, sem consultar a rede. Os componentes são reutilizados dentro de grupos de cenários: não são observações IID. O oráculo de eventos recebe as classes anotadas de componentes para diagnosticar composição, não existe como solução operacional. As versões são benchmarks de engenharia dentro de uma gramática conhecida; não medem eficácia populacional em linguagem livre, nem factualidade.

Reprodução: `python data/event_pt_v2/build_corpus.py` sobrescreve apenas os dois arquivos v2, reproduzindo seus hashes. Depois `PYTHONPATH=src python experiments/train_factored_events.py` reproduz pesos e relatórios. E-018 é histórico e não pode ser apresentado como teste cego de futuras versões.
