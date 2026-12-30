# E-042 — corpus sintético de validação robusta

[Protocolo prefixado](PROTOCOL.md). 192 mundos novos, 96 por divisão (6337941/7521967), 16 por família: known_base, linear, interaction, two_terms, declared_outside, unmodeled_outside. Quatro primeiras famílias representáveis; duas externas de paridade ímpar fora da gramática. Quatro discovery, sete validation, cinco reserved. Três alternativas externas geradas a partir de bases e domínio sem consultar a verdade escolhida: uma inversão por tabela, projeção validation, um curinga em uma das três; o mundo declarado externo é depois sorteado de uma dessas tabelas. Mundo não modelado pode coincidir na projeção (observar 16/16 declarados e 2/16 não modelados no teste). Custos 1–5, orçamento 8, descoberta exata. Cota de validação 1 para estratégias robustas; cenários clean e primeira resposta obtida invertida, podendo variar ponto entre estratégias.

- cases_{calibration,test}.json: design, contrato, descoberta, padrões externos; sem respostas validation/reserved.
- outcomes_{calibration,test}.json: simulador de valores validation (consulta pontual depois de recomendação).
- references_{calibration,test}.json: verdade completa, lida somente depois de todas as trajetórias.
- [Resumo de resultados](../../experiments/results/robust_validation_v1.json), detalhes por divisão e família em `experiments/results/robust_validation_{split}_{family}_v1.json`.

Todos dados sintéticos, sem estimação populacional. A alternativa externa é uma declaração de respostas possíveis, não uma nova hipótese factual. A guarda avalia cobertura do envelope dado, não verifica sua completude. Testes adversariais: duas inversões em known_base, curinga irrestrito, mudança apenas de um reservado sem mudar a trajetória. 

```bash
export PYTHONPATH=src
python data/robust_validation_v1/build_corpus.py
python experiments/evaluate_robust_validation.py
```

O avaliador compara todos os relatórios e exemplo publicados; `--write-report` regenera explicitamente. Não use relatório/ref como entrada do planejador. E-040/E-041 e dados anteriores permanecem congelados.
