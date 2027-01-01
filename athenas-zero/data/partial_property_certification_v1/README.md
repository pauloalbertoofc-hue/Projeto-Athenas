# E-051: certificação de propriedades parciais (0.2.31)

[Protocolo](PROTOCOL.md). 12/24 mundos de calibração/teste; catálogo prefixado de propriedades (IDs e papéis), política E-047 countermodel_minimax. Propriedade é sustentada/refutada condicionalmente somente quando todas as tabelas compatíveis, incluindo externas/residuais, concordam; não substitui a regra de pertencimento E-046/E-047. Se ambos valores possíveis, duas testemunhas explícitas; se prefixo não terminal, não emite certificado. As referências completas são lidas somente no avaliador, depois das trajetórias; exemplos e módulo nunca usam respostas reserved. Os modelos assumem cotas; as sondas acima da cota medem falhas e são separadas.

Reprodução na raiz athenas-zero:

```bash
PYTHONPATH=src python data/partial_property_certification_v1/build_corpus.py
PYTHONPATH=src python data/partial_property_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_partial_property_certification.py
PYTHONPATH=src python -m unittest discover -s tests
```

[Relatório](../../experiments/results/partial_property_certification_v1.json) e [exemplos](../../examples/partial_property_certification/). O comparador de unanimidade apenas interna é diagnóstico, não política operacional. Contagens de predicados e trajetórias não independentes não são estimativas de prevalência. Sem promoção a fatos ou verificação física das cotas/cronologia.
