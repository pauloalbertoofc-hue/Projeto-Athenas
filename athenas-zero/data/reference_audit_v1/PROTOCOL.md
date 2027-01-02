# E-056 — Auditoria condicional das referências experimentais

## Hipótese prospectiva
E-055 exclui viés nulo quando os controles divergem das referências assumidas. A hipótese alternativa é que a referência esteja incorreta, não o instrumento. Modelar conjuntamente viés instrumental e corrupção de referência evitará atribuição indevida nos mundos cobertos. Verificações com exposição declarada distinta devem distinguir mais categorias que verificações que compartilham o mecanismo, a igual custo. Não é teste de independência física ou verdade absoluta.

## Desenho e inferência
Novo desenho pinado contém desenho/política E-055 (discriminante), catálogo de 1–8 perfis de referência (inclui valid_reference sem inversão), duas ou mais origens de verificação, cotas locais 0–2 por origem/fase e verificações prospectivas de controles selecionados, com exposição declarada a perfis de viés, custo e papel shared/diverse. Cada papel tem os mesmos alvos e custos totais, uma verificação por alvo. Nenhum ponto R é medido. O cronograma vinculado intercala ao fim de cada fase verificações escolhidas pela política pinada. IDs distintos; prefixos exatos; não alterar contrato, referências, exposição ou política depois de observar. Quatro políticas: trusted (só valid_reference, sem verificações, como E-055); joint (todos os perfis, sem verificações); shared e diverse (todos os perfis, verificações de igual custo). Não há seleção por respostas.

Para tabela booleana latente T, perfil instrumental B e perfil de referência R, a predição para ponto é T(p) XOR B(p), para controle ref(c) XOR R(c) XOR B(c), e para verificação ref(c) XOR R(c) XOR exposição(B,verificação). Discrepâncias de pontos/controles consomem a mesma cota por fonte/fase; verificações consomem cotas separadas por mecanismo/fase. Não há independência probabilística presumida. Cada par (B,R) é compatível se admite uma tabela dentro das cotas. Contamos tabelas observáveis; R reservado fica livre, sem resultados. Um par admite zero erros locais se suas verificações e controles coincidem e existe tabela que coincide com todos os pontos. União das testemunhas indica possibilidade; certificar uma causa somente quando todos os pares sobreviventes a exigem, no terminal. Nenhum par viável significa conflito com o conjunto de premissas, não identificação. A classe é única somente quando todos os sobreviventes têm mesma categoria (nenhum, viés, referência, ambos); perfis individuais podem continuar ambíguos. Erro local requerido somente quando nenhum par viável admite zero erros. Ausência de necessidade não é ausência de erro. O digest terminal compromete as entradas e resultados, não prova sua validade empírica.

## Avaliação prevista
Novos 12 mundos de calibração (semente 8562027) e 24 de teste (9562027), 2–4 características; mesmos contratos e resultados potenciais em todas as políticas. Perfis de corrupção incluem assinatura de bias_a, bias_b, referência global e variação fraca; cenários limpos, erros dentro de cotas, viés, referência, ambos (inclusive cancelamento) e erro local isolado. Stress fora do envelope por dependência de uma verificação declarada distinta que na realidade compartilha o mecanismo e por discrepâncias de ponto acima das cotas. Rótulos/verdade observável separados do arquivo de entradas/observações; lidos só após auditorias. Sem resultados reservados.

Oráculo independente por enumeração de tabelas booleanas por fase e pares (sem reutilizar motor de bitsets); verifica todos os pares, contagens, possibilidade de zero erro, testemunhas, consenso e guarda terminal. Medir classes únicas corretas, necessidade de cada causa, atribuições incorretas, omissões, conflitos, custo e número de medições por estrato. Comparar shared/diverse com as mesmas quantidades de verificações, e explicitar o custo adicional vs joint/trusted. Não tratar trajetórias do mesmo mundo como amostras independentes. A cobertura de hipóteses é sintética, não garantia de detectar corrupção fora do catálogo ou dependências ocultas.

## Reproduzir
```sh
PYTHONPATH=src python data/reference_audit_v1/build_corpus.py
PYTHONPATH=src python data/reference_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_reference_audit.py
PYTHONPATH=src python -m unittest discover -s tests
```
