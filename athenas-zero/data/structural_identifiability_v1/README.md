# E-048: identificabilidade e custos de evidência (0.2.28)

[Protocolo](PROTOCOL.md). Este corpus tem 12 mundos de calibração e 24 de teste; os diagnósticos utilizam somente D observada. Os arquivos de resultados V/reservados e referências de verdade não entram no diagnóstico. Os arquivos `outcomes_*.json` contêm D e V simuladas, mas o avaliador restringe os dados à D antes da reprodução; `references_*.json` não são lidos. As palavras V e tabelas completas retornadas são possibilidades matemáticas, não medições.

Na raiz athenas-zero:

```bash
PYTHONPATH=src python data/structural_identifiability_v1/build_corpus.py
PYTHONPATH=src python data/structural_identifiability_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_identifiability.py
PYTHONPATH=src python -m unittest discover -s tests
```

Veja [relatório](../../experiments/results/structural_identifiability_v1.json) e [exemplos](../../examples/structural_identifiability/). O custo mínimo existencial não é garantia de obter uma resposta positiva. Custos uniformes podem ser nulos (objetivo já satisfeito) ou null (impossibilidade estrutural). Certificados individuais de subconjunto fixo não são políticas que sabem qual hipótese é verdadeira. A guarda E-046/E-047 permanece intacta. A parada antecipada é virtual e diagnóstica. Nenhuma aquisição ou promoção.
