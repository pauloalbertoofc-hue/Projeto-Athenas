# E-036 — perfis de erro por origem

Corpus sintético finito e determinístico, sem treino nem aquisição de dados reais. Leia o [protocolo prefixado](PROTOCOL.md). Sementes 3141592 (calibração) e 2718281 (teste), seis famílias, duas matrizes por família e dois orçamentos: 48 contratos, 24 por divisão. Os IDs variam entre contratos; os perfis são pressupostos, não medições de confiabilidade.

`contracts.json` contém casos com contrato pinado, divisão, base e família. Cada sonda tem exatamente uma origem; cada perfil limita discrepâncias por origem e no total. O avaliador enumera todos os subconjuntos de inversões admissíveis por pelo menos um perfil, sem duplicá-los. 1.490 episódios por divisão/política, 11.920 trajetórias simuladas nas quatro políticas, excluindo estresse. As trajetórias da mesma base dependem entre si.

## Reprodução

Da pasta athenas-zero:

~~~bash
export PYTHONPATH=src
python data/grouped_probe_v1/build_corpus.py
python experiments/evaluate_grouped_probe.py
python -m unittest discover -s tests
~~~

O avaliador sem flag verifica nove relatórios byte a byte. A flag `--write-report` regenera apenas os relatórios E-036. Os oito arquivos `grouped_probe_cases_*_v1.json` registram todos os episódios por divisão e política, e [grouped_probe_v1.json](../../experiments/results/grouped_probe_v1.json) resume valores do oráculo, métricas e contraprovas.

Teste: E-035 global 236 corretas/0 erradas; primeiro perfil 574/312 (406 perdas da verdade); guloso da união 333/0; ótimo da união 417/0 (1.073 inconclusivos). Ótimo preservou hipótese verdadeira 1.490/1.490 e identificou 200/200 episódios com garantia dentro do orçamento. 24/24 contratos e 1.087 históricos distintos verificados contra oráculo; melhora estrita no pior resíduo em 12/24 contra relaxamento E-035 e 5/24 contra guloso. Calibração: 24/24 contratos e 1.060 históricos; ótimo 384/0, global 218/0, primeiro perfil 532/385, guloso 296/0. Todas as metas condicionais satisfeitas. Em 12 contraprovas por divisão fora de todos os perfis, 8/12 (teste) e 10/12 (calibração) induziram identificação errada, restante inconclusivo. Os resultados não autenticam as origens ou os limites declarados.
