# E-057 — Auditoria prospectiva de dependências de verificação

## Questão e hipótese prévia
E-056 errou sob uma dependência oculta: o verificador declarado diverso compartilhava a exposição instrumental. Abrir o catálogo de topologias deve impedir necessidade incorreta de corrupção quando a topologia verdadeira é representada; pode aumentar a abstenção. Marcadores prospectivos de proveniência (respostas binárias hipotéticas de intervenções/metadados auditáveis) que tenham assinaturas diferentes sob explicações concorrentes devem recuperar identificação de dependência e causas, em comparação com marcadores ordinários do mesmo custo. Não se presume validade física dos marcadores, nem independência de mecanismos por nome.

## Desenho
Contrato e desenho E-056 pinados; cronograma diverso E-056 fixado antes de respostas. Novo catálogo finito de 2–8 topologias: nominal sem exposição adicional, demais acrescentam exposição a perfis de viés em checks variados do mecanismo diverso. Cada topologia declara previsões binárias para todos os marcadores de proveniência (2–14 candidatos). Marcador: ID, mecanismo separado por faixa/fase, custo, papel ordinary/discriminant. Não é observação de ponto nem de reserva. Cotas 0–2 por mecanismo/fase. As topologias podem ter assinaturas idênticas mesmo com exposições diferentes, inclusive dependência indistinguível da nominal. Não deduzir topologia de ausência de contradição.

Políticas: nominal_only (fixa nominal, nenhuma verificação de proveniência, equivalência E-056 diverse); open_topologies (todas as topologias, sem marcadores); ordinary_fixed (todos ordinários); discriminant_optimal (busca exata de subconjuntos dentro de orçamento). Dois vetores de marcadores são garantidamente separados sob cotas quando, em alguma faixa, distância de Hamming > 2k. Se não, testemunha de resposta comum. Maximizar lexicograficamente (1) pares nominal/dependente separados, (2) todos os pares separados, (3) menor custo, (4) IDs. Não selecionar com respostas; comparar custos efetivos, projetados iguais no corpus. Cronograma D antes de V; marcadores por fase ao fim da agenda diversa original daquela fase. Pin de binding e prefixo estrito.

## Inferência
Para cada topologia compatível com respostas dos marcadores e cotas por grupo/fase, executar auditoria E-056 sob exposição adicional específica. Não propagar certificações de um único modelo se a topologia for incerta. União das triplas (topologia, viés, referência) e tabelas observáveis sobreviventes; os marcadores não informam T diretamente. A necessidade de dependência, viés, corrupção ou erro local (incluindo marcadores) só vale se todas as triplas não vazias a exigirem no terminal. Categoria B/R única não implica topologia única. Consenso observável sobre todos os sobreviventes; nenhuma consulta R reservado. Ausência de sobrevivente é conflito do modelo, não causa identificada. Prefixos nunca emitem certificado terminal. Hash terminal compromete premissas e resultado, não prova cronologia externa, verdade física, independência ou completude.

## Corpus e critérios
Novos 12 mundos de calibração (8572027) e 24 de teste (9572027), 2–4 características, sementes distintas. Mesmo contrato, perfis de referência/viés, respostas potenciais e ruído prefixado para as quatro políticas. Exercitar nominal limpo/limitado com e sem viés/referência; topologia compartilhada oculta, alias, parcial, não ancorada, causas mistas e topologia que permanece invisível. Marcadores agrupados por mecanismo/fase, três bits discriminantes em faixa de cota um e um marcador de faixa de cota zero. Referências separadas, abertas após replays. Stress fora do envelope: marcadores sistematicamente errados imitando outra topologia, e discrepâncias de ponto acima da cota. A primeira condição pode tornar convincente uma premissa falsa; nenhum compromisso de evitar conclusões errôneas fora do modelo. Cenários do mesmo mundo são correlacionados, sem extrapolação ao mundo real.

Oráculo independente: enumerar subconjuntos e respostas finitas por faixa, verificar testemunhas de sobreposição. Enumerar tabelas por fase para os pares B/R em cada topologia, computar consenso, erro local requerido e certificados; checar equivalência nominal_only com E-056 diverse. Medir detecção condicional de dependência, classificação correta de topologia e causas, falsos requisitos, abstenções/conflitos, custos e medições. Expor falhas em topologias não separáveis ou marcadores inválidos separadamente do conjunto coberto.

## Reproduzir
```sh
PYTHONPATH=src python data/dependency_audit_v1/build_corpus.py
PYTHONPATH=src python data/dependency_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_dependency_audit.py
PYTHONPATH=src python -m unittest discover -s tests
```
