# E-017 — famílias de eventos e composição de teste

Corpus sintético original em português brasileiro. Cada segmento descreve um evento para slots de uma aridade fixa ou uma expressão sem efeito de evento afirmado. Classes são conjuntas: aridade, predicado e efeito (active, inactive, unknown), com uma classe unsupported por aridade (predicate e effect nulos). Unknown é perda de evidência/estado informacional declarada, não ausência de evento; unsupported é fora da tarefa. Não são fatos reais. Gabaritos são anotações didáticas, não análise humana independente da língua livre; expressões isoladas podem ter ambiguidade pragmática.

## Partições

| Split | Casos | Grupos | Eventos suportados | Fora do contrato | Aliases históricos |
|---|---:|---:|---:|---:|---:|
| Treino | 232 | 144 | 200 | 32 | 56 |
| Validação | 64 | 32 | 48 | 16 | 0 |
| Calibração | 64 | 32 | 48 | 16 | 0 |
| Teste | 96 | 48 | 72 | 24 | 0 |

400 expressões novas + 56 aliases fixos do contrato E-016, somente no treino como âncoras históricas. Os novos positivos vêm de bases manualmente redigidas por classe: seis famílias de treino, duas de validação, duas de calibração, três de teste (base e variante infinitiva no mesmo grupo; formas regulares/irregulares de primeira palavra são declaradas no gerador). As negativas/fora do contrato são planos, pedidos, especulação etc., com uma variante próxima prefixada por apenas. Famílias de paráfrases não se atravessam entre splits, mas palavras e conceitos podem se sobrepor. A tarefa é testar novas combinações lexicais e morfológicas, não vocabulário completamente disjunto.

Nenhuma expressão nova normalizada e aridade repete frase de E-013/E-014/E-015 ou E-016. As âncoras fixas são exceção deliberada, nunca entram em validação, calibração ou teste; as 96 entradas de teste não são aliases declarados. Vocabulário aprendido somente no treino. Formatos:

- `events.json`: id, split, group, text, target (arity/predicate/effect), anchor.
- `sequences.json`: 144 cenários (72 grupos de pares, 120 válidos, 24 com evento fora do contrato). Componentes são expressões do teste de eventos e, em algumas cadeias, uma âncora declarada. Cada entrada tem aridade, texto, estado inicial, IDs dos segmentos, ordem cronológica anotada, posições negadas, estado terminal e trilha esperados (null na sequência inválida).
- `build_corpus.py`: gera os dois arquivos a partir das classes anotadas e combinações explícitas, sem importar o interpretador ou consultar um modelo. A computação do gabarito usa efeitos, estado inicial e ordem informados na autoria; o oráculo de eventos usado no experimento recebe essas classes, não o estado final.

Os cenários de composição reutilizam os mesmos segmentos de teste, portanto não constituem 144 amostras independentes nem outra população de linguagem. Avaliam propagação de erro e a correção do compositor quando recebe eventos corretos. O teste passa a histórico após publicação. Não calibrar thresholds ou escolher sementes a partir dos resultados E-017.

Reproduza com `python data/event_pt_v1/build_corpus.py` (sobrescreve somente os dois corpora v1). As duas saídas geradas tiveram os mesmos SHA-256 que os artefatos usados no experimento.
