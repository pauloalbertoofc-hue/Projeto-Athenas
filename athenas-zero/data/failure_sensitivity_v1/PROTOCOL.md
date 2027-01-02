# E-062 — Sensibilidade ao orçamento adversarial e abstenção seletiva

## Hipótese prospectiva
E-061 preserva a verdade sob o catálogo pleno **dentro** do limite 2, mas ainda erra sob falhas simultâneas acima desse limite. Manter exatamente a aquisição full_optimal e o catálogo pleno de E-061. Avaliar se uma guarda que conserva somente certificados terminais do orçamento nominal que sobrevivem ao aumento prefixado do limite reduz falsos certificados a custo experimental igual. Perda de cobertura é um resultado, não um defeito a esconder.

## Método
A política selada vincula o binding E-061, horizonte inteiro 4 e guarda 3 (análise adicional fixa em 4). A API admite horizonte até 6, pelo menos o nominal, e guarda entre nominal e horizonte. Não redefinir grupos, cotas, hipóteses, custo de aquisição nem observações. Exigir catálogo completo declarado, não verificado fisicamente. Enumerar subconjuntos por estrutura até o horizonte, obter menor custo de falha por D,C,S, mantendo intacta a compatibilidade B/R de E-056. Para cada orçamento inteiro, unir as quádruplas compatíveis entre estruturas; não deduzir probabilidade nem ocorrência de uma falha. A união cresce monotonamente. Separar relaxação diagnóstica da guarda: esta só mantém um certificado nominal se nenhum estado da polaridade oposta couber no orçamento de guarda. Nunca recuperar um certificado quando não havia modelo nominal. Para cada certificado nominal, registrar menor custo de contramodelo, testemunha (quádrupla, estrutura, grupos) e margem = custo - nominal; se não houver oposição até o horizonte, reportar limite inferior inteiro horizonte - nominal + 1, nunca infinito. Prefixos e conflito não certificam. Guardas físicas e promoção permanecem falsas. Hashes não demonstram cronologia física.

## Experimento
18 mundos sintéticos novos (sementes 10622027 e 20622027; 2/4 por tamanho 2–4), regimes E-061 e dois stresses adicionais prefixados: falha comum + alt0 (custo 3), falha comum + marcador original + alt1 (custo 4); inversão por união dos alvos. Separar rótulos das entradas. A mesma aquisição para guarda nominal 2, guarda 3 e guarda 4. Reportar cenários dentro do nominal, excedentes de custo 3 e 4 (cobertos até o horizonte) e violações da base não cobertas; valores corretos, incorretos, retidos, abstidos, sem modelo nominal, cobertura, custo e contagem de verdades compatíveis por orçamento. Verificar mínimos com enumeração binária independente, tabelas B/R diretas, igualdade nominal E-061, monotonicidade, testemunhas e ausência de reativação. Não ajustar limiar após olhar resultados; não inferir superioridade fora das hipóteses.

## Reproduzir
```sh
PYTHONPATH=src python data/failure_sensitivity_v1/build_corpus.py
PYTHONPATH=src python data/failure_sensitivity_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_failure_sensitivity.py
PYTHONPATH=src python -m unittest discover -s tests
```
