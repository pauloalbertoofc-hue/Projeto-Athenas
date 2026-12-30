# E-038 — auditoria ativa de proveniência

Corpus sintético determinístico, sem modelos treinados ou dados reais. [Protocolo prefixado](PROTOCOL.md). Sementes 1414213 e 2449489, seis famílias, 48 contratos (24 por divisão). Cada hipótese prediz conteúdo; cada configuração prediz auditoria e limita erros locais de conteúdo, totais de conteúdo/auditoria e combinados. A auditoria tem previsão declarada, não autentica origem.

Enumera-se cada par verdadeiro e todas as máscaras admissíveis na configuração verdadeira. Episódios com vetor igual, mas par verdadeiro diferente, não são amostras independentes. 2.290 episódios por divisão/política, 18.320 trajetórias das quatro políticas, além de contraprovas.

## Reprodução

Da pasta athenas-zero:

~~~bash
export PYTHONPATH=src
python data/audit_probe_v1/build_corpus.py
python experiments/evaluate_audit_probe.py
python -m unittest discover -s tests
~~~

Sem flag, verificar nove relatórios byte a byte. --write-report regenera somente E-038. Os oito arquivos de detalhe de episódios usam formato compacto sem perda: `columns` fornece nomes de campos na ordem de cada vetor em `cases[].rows`; `surviving_pairs` codifica cada par como [hipótese, configuração] segundo `pair_encoding`. Reconstrução por zip das colunas e valores foi verificada contra os registros completos originais. O [relatório principal](../../experiments/results/audit_probe_v1.json) contém métricas e contraprovas em formato legível.

No teste, E-037 apenas conteúdo: 231 hipóteses, 152 configurações e 7 pares corretos; auditoria primeiro: 640, 1267, 514; guloso: 736, 959, 546; ótimo: 744, 903, 546. Zero identificação falsa/perda do par verdadeiro dentro dos pressupostos; 384/384 episódios com garantia de hipótese e par no orçamento. 24/24 contratos e 2.277 históricos diferentes iguais ao oráculo. Calibração: ótimo 697 hipóteses, 774 configurações, 533 pares corretos; 24/24 contratos, 2.406 históricos, 384/384 garantidos. O ótimo prioriza conteúdo, não maximização de configurações identificadas ou custo médio.

Fora das premissas: 9/12 contraprovas coerentes com hipótese distinta induziram identificação errada de conteúdo, 5/12 par errado, nas duas divisões. Ao falsificar apenas auditorias além das cotas, 6/8 identificaram configuração errada e 5/8 par errado, zero conteúdo falsamente identificado nessa amostra. O módulo não verifica autenticidade de auditorias, configuração, confiabilidade nem verdade.
