# Corpus contrastivo de relações v2 — E-014

Frases sintéticas originais redigidas para Athenas Zero, sem dados externos, pessoais ou modelos pré-treinados. Não se atribui licença adicional. O objetivo é investigar confusões entre autorização e revogação, reserva e cancelamento, preparo e incompletude, formação válida e interrupção/invalidação. Os predicados permanecem access/reserve (binários), ready/trained (unários); o rótulo vazio significa que a frase não satisfaz a definição contextual da relação neste laboratório, não que um fato negativo foi provado. O gabarito é uma convenção do projeto (inclusive para formação/certificação atual), não anotação independente de toda a língua.

Cada exemplo inclui id, split, group, pair (ou null), arity, phrase, labels. Em cada par rotulado, uma frase é positiva e a outra é um contraste sem relação-alvo. Todo o par pertence ao mesmo grupo e split. Há também entradas ambíguas e distratores não pareados. Alguns pares contêm as mesmas palavras e trigramas internos de palavras, mas expressam ordem temporal inversa. A distinção não é possível com os indicadores binários sem ordem.

| Split novo | Frases | Grupos | Pares |
|---|---:|---:|---:|
| Treino | 70 | 38 | 32 |
| Validação | 46 | 26 | 20 |
| Teste | 64 | 36 | 28 |

Apenas os 98 exemplos do treino de v1 são adicionados a essas 70 frases para treinar os novos modelos (168). Os splits antigos de validação e teste não entram no novo ajuste/seleção e são tratados como conjuntos já observados. Nenhum registro normalizado coincide com registros v1 ou outros registros v2. A validação nova seleciona época, política, semente e representação; o teste novo mede transferência. O corpus foi definido antes da execução. Ainda há vocabulário e estruturas semelhantes entre grupos, e autoria única; isso não é amostra populacional, validação externa ou transferência para predicados inéditos.

A regra seletiva visa, *na validação*, no máximo 10% de falso aceite OOD e 10% de risco condicional à aceitação. Se nenhum limiar não trivial satisfizer os limites, pode recusar tudo. Esses limites não são garantias estatísticas. Em E-014 a política selecionada não os transferiu para o teste; a falha é registrada no relatório e impede promoção para execução automática. Não usar esses casos observados novamente como teste cego.
