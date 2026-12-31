# E-050: requisitos mínimos de observabilidade (0.2.30)

[Protocolo](PROTOCOL.md). Corpus de modelos nativos (12/24 calibração/teste) e sondas construídas (8/16; oito tipos). Nenhuma resposta ou referência verdadeira persistida. A análise calcula coordenadas indispensáveis à distinção universal de classe, testemunhas de adjacência, reserva máxima e custo mínimo de agendas completas em contratos novos, com/sem orçamento. Os custos de pontos originalmente reservados estão prefixados na policy. Cotas e orçamentos não mudam. Uma guarda externa que admite tabela interna impede certificação universal, mesmo se a classe for separável.

Reproduzir na raiz athenas-zero:

```bash
PYTHONPATH=src python data/observability_requirements_v1/build_corpus.py
PYTHONPATH=src python data/observability_requirements_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_observability_requirements.py
PYTHONPATH=src python -m unittest discover -s tests
```

[Relatório](../../experiments/results/observability_requirements_v1.json) e [exemplos](../../examples/observability_requirements/). Cada modelo novo preserva o tamanho mínimo da reserva; os pontos podem ter outros papéis somente em novo protocolo, antes de qualquer aquisição. Não reclassificar pontos de um experimento em curso nem transferir respostas. O exemplo guard_shadow fornece um modelo separável de classe, **não** uma recomendação guardada. Contagens de sondas não estimam prevalência. Impossibilidade universal não exclui resultados parciais ou ramos favoráveis, não é conclusão factual.
