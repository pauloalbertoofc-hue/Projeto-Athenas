# E-041 — corpus sintético de planejamento de validação

[Protocolo prefixado](PROTOCOL.md). 192 mundos sintéticos novos; 96 calibração (4222221), 96 teste (5518943), 16 por família: known_base, linear, interaction, two_terms, lookup_patch, outside_grammar. O gerador E-040 permanece congelado; sorteiam-se quatro pontos adicionais de validação sem consultar seus valores. Quatro pontos discovery, sete validation, cinco reserved; 64 mundos representáveis/32 externos em cada divisão. Custos independentes inteiros 1–5 e orçamento 6 para as três políticas. Não são dados reais nem treino de modelo.

- cases_{calibration,test}.json: contratos, descoberta, custos e orçamento; nenhum valor de validação ou reservado.
- outcomes_{calibration,test}.json: simulador de respostas de validação; apenas o ponto solicitado é fornecido ao planejador.
- references_{calibration,test}.json: tabelas verdadeiras completas para pontuação final offline.

A referência completa é lida somente depois de todas as trajetórias das duas divisões. A política não recebe arquivo de resultados do simulador; cada resposta solicitada entra no transcript. Esse isolamento de interfaces não certifica independência/cronologia externas; tudo é sintético e reproduzível.

```bash
export PYTHONPATH=src
python data/validation_design_v1/build_corpus.py
python experiments/evaluate_validation_design.py
```

O avaliador verifica relatórios e exemplo publicados sem sobrescrevê-los. Use `--write-report` explicitamente apenas para regeneração experimental. Relatórios [resumo](../../experiments/results/validation_design_v1.json), [calibração](../../experiments/results/validation_design_cases_calibration_v1.json), [teste](../../experiments/results/validation_design_cases_test_v1.json). O controle de validação integral consome mais que o orçamento comum: diagnóstico de identificabilidade, não comparação justa de custo. O pior resíduo agregado é soma de máximos condicionais por mundo, não resíduo observado.
