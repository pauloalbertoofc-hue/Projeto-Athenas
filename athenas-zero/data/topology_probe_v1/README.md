# E-037 — incerteza de topologia das fontes

Corpus sintético, determinístico, sem treino ou dados reais. [Protocolo prefixado](PROTOCOL.md). Sementes 1732050 (calibração) e 2236067 (teste), seis famílias, 48 contratos, 24 por divisão. Cada configuração declara grupos de restrição (podem sobrepor) e cota global; as configurações são alternativas completas, não fatos de proveniência.

O gerador mantém dois primeiros grupos como partição, seguidos por possíveis restrições sobrepostas. Esse arranjo é uma convenção exclusiva do corpus, para comparação com E-036 e ablação; a API aceita qualquer cobertura válida. Para cada hipótese verdadeira são enumeradas todas as máscaras de inversão compatíveis com alguma configuração, sem duplicar máscaras. 1.258 episódios de calibração e 1.256 de teste por política; 12.570 trajetórias simuladas nas cinco políticas, além de contraprovas. Casos contrafactuais dependentes.

## Reprodução

Da pasta athenas-zero:

~~~bash
export PYTHONPATH=src
python data/topology_probe_v1/build_corpus.py
python experiments/evaluate_topology_probe.py
python -m unittest discover -s tests
~~~

Sem flag o avaliador verifica 11 relatórios byte a byte; --write-report regenera apenas E-037. [Relatório principal](../../experiments/results/topology_probe_v1.json), dez arquivos de episódios por divisão/política. Teste: E-036 fixo 377 corretas/114 erradas, relaxamento global 174/0, ablação de restrições extras 284/0, guloso 362/0, ótimo 406/0. Ótimo preserva verdade 1.256/1.256, 200/200 garantidos dentro do orçamento, 24/24 contratos e 1.072 históricos distintos iguais ao oráculo; ablação 1.058 históricos. Calibração: 426/0 ótimo, 24/24 contratos, 1.010 históricos completos, 1.058 de ablação, 200/200 garantidos. Em oito contratos por divisão as restrições sobrepostas reduziram as máscaras admissíveis; melhoraram pior resíduo em 5/24 teste e 4/24 calibração frente à ablação. Nos 12 contrafactuais por divisão fora do envelope, dez produziram identificação falsa e dois inconclusão. Não há verificação de origem, independência ou verdade.
