# E-049: desenho experimental discriminante (0.2.29)

[Protocolo](PROTOCOL.md). Corpus de 12/24 modelos de contratos (calibração/teste). O gerador congelado E-046 cria dados simulados internamente, mas o wrapper descarta respostas e referências e persiste apenas os modelos. O diagnóstico não recebe nem lê resultados D/V/R. Todos os pontos reserved permanecem iguais, custos por ponto, cotas e orçamentos permanecem idênticos. As duas fases usam agenda fixa virtual menor custo/ID, evitando confundir redesign com método adaptativo de aquisição.

Reprodução na raiz athenas-zero:

```bash
PYTHONPATH=src python data/discriminating_design_v1/build_corpus.py
PYTHONPATH=src python data/discriminating_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_discriminating_design.py
PYTHONPATH=src python -m unittest discover -s tests
```

[Relatório](../../experiments/results/discriminating_design_v1.json) e [exemplos](../../examples/discriminating_design/). Pares confundíveis são contagens de tabelas, não probabilidades. Diminuir o total de pares não garante distinguir toda alternativa ou certificar mais candidatas. Otimalidade limitada à política fixa e tamanho de partições definido. A saída propõe um novo contrato; não altera um experimento existente ou autoriza aceitação factual.
