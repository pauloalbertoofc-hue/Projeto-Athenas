# E-059 — Certificação sob falhas simultâneas de premissas

## Questão prospectiva
E-058 admite perfis de canal, mas uma referência de contraste forjada pode produzir uma conclusão falsa. Testar se a união de hipóteses após permitir falhas simultâneas de grupos declarados reduz falsas certificações, quantificando a perda de cobertura. Não alterar o cronograma de E-058, nem acrescentar verificadores indefinidamente.

## Modelo e algoritmo
Vincular o contrato, desenho e política contrast_optimal de E-058 e, antes de observar, um envelope de até oito grupos de alvos de proveniência/contraste selecionados. Cada grupo tem custo inteiro de falha 1–4, distinto de custo experimental. Grupos podem sobrepor alvos; uma falha torna arbitrária a palavra observada sobre toda a união dos grupos que falharam, não obriga inversão, nem altera os demais sinais. Cotas ordinárias locais por mecanismo/fase continuam fora dessa união. Não se presume independência estatística ou física. Não se admite apagar pontos, controles ou verificações de E-056; eles mantêm as premissas anteriores.

Enumerar todos os subconjuntos, ordenar por custo e IDs. Para cada (D,C), achar custo mínimo de cobertura das discrepâncias excedentes por faixa, com testemunha de grupos e discrepâncias residuais. Associar os pares B,R e tabelas compatíveis por replay independente de E-056 sob D. Quando a soma mínima cabe no orçamento, a quádrupla é possível. Para cada propriedade booleana (dependência, comprometimento de canal, viés e corrupção de referência), achar menor custo para verdade e falsidade em todo o catálogo, incluindo acima do limite declarado. Em cada orçamento inteiro de zero ao limite prefixado, certificar somente o valor comum a todos os modelos sobreviventes e somente no terminal não vazio; se ambos sobrevivem, abster; se nenhum sobrevive, conflito, nunca verdade vacuosa. Consenso de pontos observáveis usa todas as tabelas sobreviventes. Zero deve equivaler a E-058 na política contrast_optimal. Prefixo estrito, hash canônico, sem reserva, aquisição, promoção ou atribuição factual. Um custo mínimo não estima probabilidade, causalidade física nem quantidade real de falhas.

## Desenho experimental
Mundos sintéticos novos (sementes 10592027 e 20592027; tamanhos 2–4, respectivamente 3 e 6 mundos por tamanho), gerados pela família de simuladores E-055–058, não dados empíricos independentes. Envelope de quatro grupos unitários (marcadores/contrastes em descoberta/validação), mais um grupo de custo 2 que sobrepõe o primeiro alvo dos dois grupos de descoberta. Orçamento pré-fixado 2. Cenários comuns intactos ou comprometidos, com e sem ruído local, contrastes forjados ou mascarados, quatro intervenções duplas com inversões explícitas sobre união de grupos (uma sobreposta de custo 3, fora do orçamento), uma intervenção de quatro grupos fora do orçamento e excesso local nos pontos. Rótulos de injeção não fornecidos ao algoritmo. Comparar orçamentos 0/1/2 nos mesmos históricos e custo experimental; medir certificados corretos/incorretos, abstenções, conflitos, sobrevivência da verdade, unicidade e margem de contraexemplo. Separar falhas cobertas de stresses fora do limite. Verificar por enumeração independente de todos os subconjuntos, contagem direta de erros por faixa, tabelas booleanas por fase e comparação de orçamento zero com E-058. Testes de prefixo, monotonicidade de sobreviventes, testemunhas, selos e não promoção. Sem inferir taxas reais de ataque; grupos, rótulos e falhas são sintéticos.

## Reproduzir
```sh
PYTHONPATH=src python data/adversarial_certification_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_certification.py
PYTHONPATH=src python -m unittest discover -s tests
```
