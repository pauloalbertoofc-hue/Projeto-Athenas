# Athenas Zero

Laboratório independente de inteligência artificial própria, sem modelos pré-treinados, APIs de IA integradas ou dependências externas nesta etapa.

**Versão 0.2.42 — sensibilidade ao orçamento adversarial e abstenção seletiva (pesquisa consultiva).** E-062 mede o custo mínimo de contramodelos em estruturas rivais mantendo a aquisição de E-061. Em 300 históricos de teste novos (1.200 propriedades), o limite nominal 2 produz 114 certificações corretas e 44 incorretas; guarda prefixada 3 retém 28 corretas e zero incorretas, guarda 4 retém 16 e zero. Custo experimental 15.800 idêntico, 130 certificados nominais suspensos pela guarda 3. A verdade sobrevive em 288/300 históricos no horizonte 4, não nos 12 com violação da base. Sem inferência física, sem promoção.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Manual de operação local](docs/OPERACAO.md)
- [Sensibilidade E-062 (pesquisa)](src/athenas_zero/failure_sensitivity.py) · [protocolo](data/failure_sensitivity_v1/PROTOCOL.md) · [relatório](experiments/results/failure_sensitivity_v1.json)
- [Robustez estrutural E-061 (pesquisa)](src/athenas_zero/structural_robustness.py) · [protocolo](data/structural_robustness_v1/PROTOCOL.md) · [relatório](experiments/results/structural_robustness_v1.json)
- [Desenho adversarial E-060 (pesquisa)](src/athenas_zero/adversarial_design.py) · [protocolo](data/adversarial_design_v1/PROTOCOL.md) · [relatório](experiments/results/adversarial_design_v1.json)
- [Certificação adversarial E-059 (pesquisa)](src/athenas_zero/adversarial_certification.py) · [protocolo](data/adversarial_certification_v1/PROTOCOL.md) · [relatório](experiments/results/adversarial_certification_v1.json)
- [Integridade da proveniência E-058 (pesquisa)](src/athenas_zero/provenance_integrity.py) · [protocolo](data/provenance_integrity_v1/PROTOCOL.md) · [relatório](experiments/results/provenance_integrity_v1.json)
- [Auditoria de dependências E-057 (pesquisa)](src/athenas_zero/dependency_audit.py) · [protocolo](data/dependency_audit_v1/PROTOCOL.md) · [relatório](experiments/results/dependency_audit_v1.json)
- [Auditoria de referências E-056 (pesquisa)](src/athenas_zero/reference_audit.py) · [protocolo](data/reference_audit_v1/PROTOCOL.md) · [relatório](experiments/results/reference_audit_v1.json)
- [Controles discriminantes E-055 (pesquisa)](src/athenas_zero/shared_bias_controls.py) · [protocolo](data/shared_bias_controls_v1/PROTOCOL.md) · [relatório](experiments/results/shared_bias_controls_v1.json)
- [Auditoria prospectiva de replicações e controles E-054 (pesquisa)](src/athenas_zero/replication_audit.py) · [protocolo](data/replication_audit_v1/PROTOCOL.md) · [relatório](experiments/results/replication_audit_v1.json)
- [Fronteira de custo do conhecimento E-053 (pesquisa)](src/athenas_zero/property_cost_planning.py) · [protocolo](data/property_cost_planning_v1/PROTOCOL.md) · [relatório](experiments/results/property_cost_planning_v1.json)
- [Planejamento ativo orientado a propriedades E-052 (pesquisa)](src/athenas_zero/property_validation_planning.py) · [protocolo](data/property_validation_planning_v1/PROTOCOL.md) · [relatório](experiments/results/property_validation_planning_v1.json)
- [Certificação de propriedades parciais E-051 (pesquisa)](src/athenas_zero/partial_property_certification.py) · [protocolo](data/partial_property_certification_v1/PROTOCOL.md) · [relatório](experiments/results/partial_property_certification_v1.json)
- [Requisitos mínimos de observabilidade E-050 (pesquisa)](src/athenas_zero/observability_requirements.py) · [protocolo](data/observability_requirements_v1/PROTOCOL.md) · [relatório](experiments/results/observability_requirements_v1.json)
- [Desenho experimental discriminante E-049 (pesquisa)](src/athenas_zero/discriminating_design.py) · [protocolo](data/discriminating_design_v1/PROTOCOL.md) · [relatório](experiments/results/discriminating_design_v1.json)
- [Identificabilidade estrutural E-048 (pesquisa)](src/athenas_zero/structural_identifiability.py) · [protocolo](data/structural_identifiability_v1/PROTOCOL.md) · [relatório](experiments/results/structural_identifiability_v1.json)
- [Planejamento ativo contra contramodelos E-047 (pesquisa)](src/athenas_zero/countermodel_planning.py) · [protocolo](data/countermodel_planning_v1/PROTOCOL.md) · [relatório](experiments/results/countermodel_planning_v1.json)
- [Contestação residual E-046 (pesquisa)](src/athenas_zero/residual_abstention.py) · [protocolo](data/residual_abstention_v1/PROTOCOL.md) · [relatório](experiments/results/residual_abstention_v1.json)
- [Guarda prospectiva E-045 (pesquisa)](src/athenas_zero/guarded_discovery.py) · [protocolo](data/guarded_discovery_v1/PROTOCOL.md) · [relatório](experiments/results/guarded_discovery_v1.json)
- [Descoberta ativa E-044 (pesquisa)](src/athenas_zero/active_discovery.py) · [protocolo e corpus](data/active_discovery_v1/README.md) · [relatório](experiments/results/active_discovery_v1.json)
- [Descoberta e validação robustas E-043 (pesquisa)](src/athenas_zero/joint_induction.py) · [protocolo e corpus](data/joint_induction_v1/README.md) · [relatório](experiments/results/joint_induction_v1.json) · [casos de teste](experiments/results/joint_induction_test_interaction_v1.json)
- [Validação robusta E-042 (pesquisa)](src/athenas_zero/robust_validation.py) · [protocolo e corpus](data/robust_validation_v1/README.md) · [relatório](experiments/results/robust_validation_v1.json) · [exemplo de caso](experiments/results/robust_validation_test_declared_outside_v1.json)
- [Seleção prospectiva E-041 (pesquisa)](src/athenas_zero/validation_design.py) · [protocolo e corpus](data/validation_design_v1/README.md) · [relatório](experiments/results/validation_design_v1.json) · [casos de teste](experiments/results/validation_design_cases_test_v1.json)
- [Expansão controlada E-040 (pesquisa)](src/athenas_zero/induction.py) · [protocolo e corpus](data/induction_v1/README.md) · [relatório](experiments/results/induction_v1.json) · [casos de teste](experiments/results/induction_cases_test_v1.json)
- [Contestação de cobertura E-039 (pesquisa)](src/athenas_zero/open_probe.py) · [protocolo e corpus](data/open_probe_v1/README.md) · [relatório](experiments/results/open_probe_v1.json) · [casos de teste](experiments/results/open_probe_cases_test_optimal_v1.json)
- [Auditoria ativa E-038 (pesquisa)](src/athenas_zero/audit_probe.py) · [protocolo e corpus](data/audit_probe_v1/README.md) · [relatório](experiments/results/audit_probe_v1.json) · [casos de teste](experiments/results/audit_probe_cases_test_optimal_v1.json)
- [Planejamento de topologias E-037 (pesquisa)](src/athenas_zero/topology_probe.py) · [protocolo e corpus](data/topology_probe_v1/README.md) · [relatório](experiments/results/topology_probe_v1.json) · [casos de teste](experiments/results/topology_probe_cases_test_optimal_v1.json)
- [Planejamento por origem E-036 (pesquisa)](src/athenas_zero/grouped_probe.py) · [protocolo e corpus](data/grouped_probe_v1/README.md) · [relatório](experiments/results/grouped_probe_v1.json) · [casos de teste](experiments/results/grouped_probe_cases_test_optimal_v1.json)
- [Planejamento com erros E-035 (pesquisa)](src/athenas_zero/noisy_probe.py) · [protocolo e corpus](data/noisy_probe_v1/README.md) · [relatório](experiments/results/noisy_probe_v1.json) · [casos de teste](experiments/results/noisy_probe_cases_test_optimal_v1.json)
- [Planejamento E-034 (pesquisa)](src/athenas_zero/active_probe.py) · [protocolo e corpus](data/active_probe_v1/README.md) · [relatório](experiments/results/active_probe_v1.json) · [casos de teste](experiments/results/active_probe_cases_test_v1.json)
- [Replay E-033 (pesquisa)](src/athenas_zero/replay.py) · [protocolo e corpus](data/replay_pt_v1/README.md) · [relatório](experiments/results/replay_v1.json) · [casos](experiments/results/replay_cases_v1.json)
- [Contestação E-032 (pesquisa)](src/athenas_zero/formal_challenge.py) · [protocolo e corpus](data/formal_challenge_pt_v1/README.md) · [relatório](experiments/results/formal_challenge_v1.json) · [casos](experiments/results/formal_challenge_cases_v1.json)
- [Proveniência E-031 (pesquisa)](src/athenas_zero/provenance.py) · [protocolo e corpus](data/provenance_pt_v1/README.md) · [relatório](experiments/results/provenance_v1.json) · [casos](experiments/results/provenance_cases_v1.json)
- [Transferência contextual E-030 (pesquisa)](src/athenas_zero/contextual_function.py) · [corpus](data/contextual_function_pt_v1/README.md) · [checkpoint](models/contextual_function_pt_v1/contextual_function_v1.json) · [relatório](experiments/results/contextual_function_v1.json)
- [Função lexical E-029 (pesquisa)](src/athenas_zero/functional_scope.py) · [corpus](data/functional_scope_pt_v1/README.md) · [checkpoint](models/functional_scope_pt_v1/functional_scope_v1.json) · [relatório](experiments/results/functional_scope_v1.json)
- [Constituintes E-028 (pesquisa)](src/athenas_zero/constituent_scope.py) · [corpus](data/constituent_scope_pt_v1/README.md) · [checkpoint](models/constituent_scope_pt_v1/constituent_scope_v1.json) · [relatório](experiments/results/constituent_scope_v1.json)
- [Fatoração E-027 (pesquisa)](src/athenas_zero/factor_scope.py) · [corpus](data/factor_scope_pt_v1/README.md) · [checkpoint](models/factor_scope_pt_v1/factor_scope_v1.json) · [relatório](experiments/results/factor_scope_v1.json)
- [Recuperação E-026](src/athenas_zero/recovery.py) · [corpus](data/recovery_pt_v1/README.md) · [checkpoint](models/recovery_pt_v1/recovery_v1.json) · [relatório](experiments/results/recovery_v1.json)
- [Guardião E-025](src/athenas_zero/completeness.py) · [corpus](data/completeness_pt_v1/README.md) · [pesos competitivos](models/completeness_pt_v1/competitive_guard_v1.json) · [relatório](experiments/results/completeness_v1.json)
- [Revisão estruturada E-024](src/athenas_zero/structured_scope.py) · [corpus](data/structured_scope_pt_v1/README.md) · [pesos aditivos](models/structured_scope_pt_v1/additive_review_v1.json) · [relatório](experiments/results/structured_scope_v1.json)
- [Lattice contextual E-023](src/athenas_zero/context_scope.py) · [corpus](data/context_scope_pt_v1/README.md) · [checkpoint contextual multi](models/context_scope_pt_v1/context_multi_v1.json) · [relatório](experiments/results/context_scope_v1.json)
- [Escopo plano E-022](src/athenas_zero/implicit_scope.py) · [corpus](data/implicit_pt_v1/README.md) · [pesos subword](models/implicit_pt_v1/subword_spans_v1.json) · [relatório](experiments/results/implicit_scope_v1.json)
- [Árvore de operadores E-021](src/athenas_zero/operator_scope.py) · [gramática](examples/operators/grammar.json) · [corpus](data/operator_pt_v1/README.md) · [pesos subword](models/operator_pt_v1/subword_operators_v1.json) · [relatório](experiments/results/operator_scope_v1.json)
- [Escopo E-020](src/athenas_zero/scope_modality.py) · [corpus](data/event_pt_v4/README.md) · [pesos relativos](models/event_pt_v4/relative_scope_v1.json) · [relatório](experiments/results/scope_v1.json)
- [Modalidade E-019](src/athenas_zero/modality.py) · [corpus](data/event_pt_v3/README.md) · [pesos subword](models/event_pt_v3/subword_modality_v1.json) · [pesos word](models/event_pt_v3/word_modality_v1.json) · [relatório](experiments/results/modality_v1.json)
- [Fatoração E-018](src/athenas_zero/factored_events.py) · [corpus](data/event_pt_v2/README.md) · [pesos](models/event_pt_v2/factored_events_v1.json) · [relatório](experiments/results/factored_events_v1.json)
- [Reconhecimento de eventos E-017](src/athenas_zero/event_learning.py) · [corpus](data/event_pt_v1/README.md) · [checkpoint](models/event_pt_v1/learned_events_v1.json) · [relatório](experiments/results/event_learning_v1.json)
- [Composição temporal E-016](src/athenas_zero/temporal.py) · [contrato](examples/temporal/contract.json) · [corpus e metodologia](data/temporal_pt_v1/README.md) · [relatório](experiments/results/temporal_v1.json)
- [Crítico recorrente E-015](src/athenas_zero/semantic_critic.py) · [corpus v3](data/semantic_pt_v3/README.md) · [checkpoint](models/semantic_pt_v3/recurrent_critic_v3.json) · [relatório](experiments/results/semantic_critic_v3.json)
- [Política seletiva E-014](src/athenas_zero/robust_semantic.py) · [corpus contrastivo](data/semantic_pt_v2/README.md) · [checkpoint experimental](models/semantic_pt_v2/selective_relation_v2.json) · [relatório](experiments/results/robust_semantic_v2.json)
- [Proponente semântico](src/athenas_zero/semantic.py) · [corpus E-013](data/semantic_pt_v1/README.md) · [checkpoint](models/semantic_pt_v1/relation_mlp_v1.json) · [relatório](experiments/results/semantic_v1.json)
- [Composição e contexto explícito](src/athenas_zero/composition.py) · [Relatório E-012](experiments/results/composition_v1.json)
- [Interpretador de português controlado](src/athenas_zero/portuguese.py) · [Relatório E-011](experiments/results/portuguese_v1.json)
- [Certificados de prova](src/athenas_zero/certificate.py) · [Relatório E-010](experiments/results/prototype_v1.json)
- [Núcleo de aprendizado](src/athenas_zero/network.py)
- [Memória e inferência](src/athenas_zero/knowledge.py)
- [Tokenização](src/athenas_zero/tokenization.py)
- [Corpus e manifesto](data/synthetic_pt_v1/manifest.json)
- [Baselines de linguagem](src/athenas_zero/ngram.py)
- [Modelo neural de linguagem](src/athenas_zero/language_model.py)
- [Atenção causal](src/athenas_zero/attention.py) e [Transformer](src/athenas_zero/transformer.py)
- [Orquestrador e revisão](src/athenas_zero/integration.py) · [Relatório E-009](experiments/results/integration_v1.json)
- [Relatório E-008](models/synthetic_pt_v1/transformer_evaluation_v1.json) · [pesos da atenção aprendida](models/synthetic_pt_v1/transformer_attention_v1.json) · [pesos da ablação uniforme](models/synthetic_pt_v1/transformer_uniform_v1.json)
- [Checkpoint treinado](models/synthetic_pt_v1/causal_mlp_v1.json) e [relatório E-007](models/synthetic_pt_v1/evaluation_v1.json)
- [Testes](tests/)
- [Experimentos](experiments/)

## Executar o protótipo

Na pasta `athenas-zero`, Linux/macOS:

```bash
export PYTHONPATH=src
python -m athenas_zero --version
python -m athenas_zero demo
python -m athenas_zero demo --alternative --no-repair
python -m athenas_zero query --base examples/diamond/base.json --request examples/diamond/request.json
python -m athenas_zero verify-proof --base examples/diamond/base.json --certificate examples/diamond/certificate.json
python -m athenas_zero interpret --lexicon examples/diamond/lexicon.json --text 'A não alcança nó central?'
python -m athenas_zero ask --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --text 'A alcança D?'
python -m athenas_zero interpret-many --lexicon examples/diamond/lexicon.json --context examples/diamond/context.json --text '@origem alcança @destino?; @origem não alcança nó central?'
```

No Windows PowerShell, use `$env:PYTHONPATH = "src"` em vez de `export`. Nenhuma biblioteca externa é necessária para execução. O comando demo não acessa a rede. A opção `--checkpoint models/synthetic_pt_v1/causal_mlp_v1.json` ativa o ranker neural restrito. Consulte o [manual de operação](docs/OPERACAO.md) para o formato de entrada, opções, saídas e limites.

A prévia de `ask` não executa inferência (código 4). Repita o comando com `--confirm` e o identificador completo de uma opção exibida.

Para planos compostos, repita a prévia com `ask-many`, os mesmos argumentos, `--base examples/diamond/base.json` e `--confirm ID`. Cada cláusula é uma pergunta independente; repetições são deduplicadas somente na execução, preservando o mapa cláusula→consulta.

**Experimento 0.2.4:** 869 testes, 10/10 CLI, 716 sentenças. Teste 231 (183 válidos, 85 ambíguos, 48 OOD). E-023 diagnóstico congelado 126/183, 12/85 falsas unicidades; envelope bruto 86/183 e inclui 155/183 golds, oráculo de seleção 155/183. Revisor aditivo 152/183, 3/155 risco, 0/85 falsa unicidade, 0/48 OOD; estruturado 146/183, 12/158 risco, 0/85 falsa unicidade. Conjuntos ausentes da lista não podem ser recuperados pelo revisor, e rejeição competitiva não foi observada no treino.

**Experimento 0.2.5:** 894 testes, 10/10 CLI; 660 sentenças. Teste natural 125/146 válidos, 2/127 risco, 0/60 OOD, 0/73 falsa unicidade. Contrastes: 186/186 positivos aceitos, 2/387 negativos aceitos (ambos entre 3 casos sem gold representável no envelope original). Removeu 46 erros de E-024 sem perder propostas exatas nesta amostra; não demonstra generalização a linguagem livre.

**Experimento 0.2.6:** 922 testes, 5/5 CLI; 1.512 sentenças, oito partições. Teste 265 (205 válidos). União aumenta teto de 157 para 190 (33 adicionais); 3 recuperados apenas por combinação de papéis, não aceitos pelo revisor. Pipeline 187/205, 2/189 risco, 2/60 OOD, 0/84 falsa unicidade. Stress sem referência intacta: 277/289 positivos e 14/510 negativos aceitos pelo guarda isolado; 12/154 negativos com gold removido ainda aceitos. Revisor sem guarda tem as mesmas métricas naturais nessa amostra. Não confundir união com garantia de completude ou independência estatística.

**Experimento 0.2.15:** 1288 testes, 7/7 CLI; 56 contratos, 2128 episódios por política (8.512 trajetórias). Teste 1064: E-034 628 corretas/420 erradas; robusto fixo 397/0, guloso 442/0, ótimo 433/0. Ótimo igual ao oráculo 28/28, 240/240 garantidos, 1064/1064 verdade preservada; 6/6 erros fora do limite, sem promoção factual.

**Experimento 0.2.16:** 1.340 testes (52 novos, incluídos 7 CLI); 48 contratos, 2.980 episódios por política, 11.920 trajetórias. Teste: global 236/0, primeiro perfil 574/312, guloso 333/0, ótimo 417/0; 24/24 oráculo, 200/200 garantidos. Contraprovas fora do envelope: 8/12 erradas. Sem promoção factual.

**Experimento 0.2.17:** 1.397 testes (57 novos, 7 CLI); 48 contratos, 2.514 episódios por política, 12.570 trajetórias. Teste: E-036 fixo 377/114, global 174/0, ablação 284/0, guloso 362/0, ótimo 406/0; 24/24 oráculo, 200/200 garantidos. 10/12 contraprovas fora do envelope erradas. Sem promoção factual.

**Experimento 0.2.18:** 1.458 testes (61 novos, 8 CLI); 48 contratos, 4.580 episódios por política, 18.320 trajetórias. Teste E-037 só conteúdo 231 hipóteses/7 pares corretos, auditoria primeiro 640/514, guloso 736/546, ótimo 744/546; todos sem erro sob premissas, 24/24 oráculo, 384/384 garantidos. Contraprovas fora do envelope: 9/12 falsas hipóteses, e 6/8 falsas configurações sob auditoria adulterada. Sem promoção factual.

**Experimento 0.2.19:** 1.512 testes (54 novos, 8 CLI); 48 contratos, 2.658 episódios por política, 10.632 trajetórias. Teste: 748 internos/494 externos; guarda ótima 110 internos corretos, 248 externos contestados, zero falsos sobre externos declarados (E-038 333); 24/24 oráculo, 336/336 cobertura e 60/60 par garantidos. 5/9 desconhecidos coerentes não representados falsamente aceitos. Sem promoção factual.

**Experimento 0.2.23:** 1.668 testes (35 novos, 7 CLI); 192 mundos, 3.168 trajetórias e 14.022 verificações de decisão; 192/192 oráculo. Teste 1 erro discovery + 1 validation: preservação 0/64 nas três políticas de proteção incompleta, 64/64 na conjunta; 0 singletons corretos/falsos, 82 coberturas mistas e 3/16 externos não modelados known_only. 16/16 perdas com dois erros concentrados em qualquer fase. Sem promoção.

**Experimento 0.2.22:** 1.633 testes (32 novos, 6 CLI); 192 mundos, oráculo em 192/192; teste com 1 erro: E-041 0/64 verdade retida, 0 singletons corretos/42 falsos; robusto fechado 64/64, 5/4; guarda fixa 64/64, 3/0; guarda minimax 64/64, 3/0. 65/96 pior escore melhor que guarda fixa; 3/16 externos não modelados known_only sob ruído; 16/16 verdade perdida com dois erros; sem promoção.

**Experimento 0.2.21:** 1.601 testes (30 novos, 6 CLI); 192 mundos, políticas fixa/gulosa/minimax, oráculo em 192/192; teste pior resíduo agregado 343/275/265, resíduo real 258/217/214, singletons corretos/falsos 13/10, 19/7, 15/8. Todas preservam 64/64 representáveis; 0 falsos dentro da família exata. Nenhuma validação completa dentro do orçamento; sem promoção factual.

**Experimento 0.2.20:** 1.571 testes (59 novos, 8 CLI); 192 mundos, 96 por divisão; 96/96 por divisão iguais ao oráculo inverso. Teste completo preserva 64/64 representáveis e zero falsa unicidade dentro da família; fora da família 10 falsas unicidades, 11 refutadas, 11 ambíguas. Validação prospectiva: 7 corretas/10 falsas no total, consenso reservado representável 243/243. Mínimo esparso 35/9, perde 21 verdades representáveis. Sem promoção factual.

**Experimento 0.2.14:** 1241 testes, 7/7 CLI; 108 contratos, 1098 episódios por política (3.294 trajetórias ideais). Teste 549: fixo 158, guloso 170, ótimo 174 identificações corretas; ótimo igual ao oráculo em 54/54, 155/155 casos garantidos, zero erros ideais; 12/12 falsos coerentes induzem erro, sem promoção factual.

**Experimento 0.2.13:** 1190 testes, 24/24 CLI; 720 episódios, 360 por divisão. Teste 96 válidos/264 recusas; sem apoio 16/96, 0/264; E-032 40/96, 104/264; verificar declaração 40, 16; replay isolado 96, 56; reconciliação 96, 16. Risco 14,29%, 16/16 falsidades indistinguíveis por entrada, não promovido.

**Experimento 0.2.12:** 1142 testes, 19/19 CLI; 576 episódios pareados, 288 por divisão. Teste 40 válidos/248 recusas; E-030 sem apoio 16/40, 0/248; E-031 40/40, 208/248 aceites indevidos; não refutação 40, 104; identificação única 40, 56; exaustiva 40, 16. Risco 28,57%, referência falsa íntegra 16/16, não promovido.

**Experimento 0.2.11:** 1104 testes, 10/10 CLI; 496 episódios pareados, 248 por divisão. Teste 56 positivos/192 recusas; E-030 sem apoio 16/56, 0/192; conteúdo 56/56, 136/192 aceites indevidos; integridade 56, 88; confiança 56, 48; independência 56, 8. Risco 12,5%, 8/8 falsos independentes, não promovido.

**Experimento 0.2.10:** 1061 testes, 5/5 CLI, 1.454 frases-alvo, 96 descrições rotuladas. Teste 305: 185 válidos/120 recusas; E-028 81/185 e 64/120 aceites indevidos, E-029 e E-030 sem apoio 137/185 e 0/120, contexto ou pares isolados 185/185 e 24/120, consenso 185/185 e 8/120. Inéditos apoiados 48/48, novel 40/40; corrupção conjunta 8/8, não promovido.

**Experimento 0.2.9:** 1019 testes, 5/5 CLI, 2.010 frases. Teste 385 (253 válidas, 132 OOD); E-028 congelado 121/253, 48/132 OOD; função exata 205, prefixo 229, crítico literal 205, consenso 205; 0/132 OOD para E-029, 36/36 topologias novas e 48/48 ambíguos. Consenso 0/48 superfície inédita, contra 24/48 na sondagem isolada. Meta inédita falhou, não promovido.

**Experimento 0.2.8:** 981 testes, 4/4 CLI; 2.178 frases. Teste 409: 253 válidas e 156 OOD; exatos E-027 congelado 36, literal 81, invariante 253, só núcleo 253, consenso 253. Risco 24/277, 0/84 falsa unicidade, 36/36 novel, 24/156 OOD, 24/24 postura epistêmica. Corpus e relatórios reproduzidos, metas OOD falharam; não promovido.

**Experimento 0.2.7:** 951 testes, 5/5 CLI; 2132 sentenças, oito partições. Teste 373, 265 válidos, 108 OOD. Teto congelado 172, contextual 181, local 193, local + escore quadro 193, local + escore e suporte 193; OOD com envelope 84/21/36/0/0. Pipeline 181/265, risco 0/181, 0/108 OOD, falsa unicidade 0/96, porém 12/36 topologias inéditas. Revisor sem guarda 193; guarda recusa 12 corretamente representáveis. Contrastes cegos 180/192 positivos e 0/240 negativos aceitos, incluindo 0/120 remoções gold. Metas inéditas falharam; preserva-se como experimento, não promoção.

**Experimento 0.2.3:** 819 testes, 12/12 CLI, 768 sentenças. Teste 255 casos: 207 válidos (98 únicos, 109 ambíguos), 48 OOD; 36 topologias reservadas ao teste. Oráculo 207/207, E-022 congelado 11/207, quatro políticas calibradas somente declarado 3/207. Não confundir zero falsas unicidades por recusa com capacidade aprendida. Diagnóstico de maior cobertura é separado e não publicado como política.

**Experimento 0.2.2:** 777 testes, 10/10 CLI, 992 sentenças agrupadas em quatro partições. Teste: 290 linhas (126 únicas, 84 ambíguas, 80 OOD); oráculo 210/210 conjuntos válidos, declarado 10/210, word 109/210 (17/126 risco), subword 128/210 (10/138 risco, 1/84 falsa unicidade, 0/80 OOD). Subword recuperou 50/84 conjuntos ambíguos completos. Métricas são sintéticas e dependentes por grupo.

**Experimento 0.2.1:** 733 testes, 28/28 CLI, 135 marcadores em cinco partições, 576 árvores. Teste de 25 marcadores: subword 18/20 válidos, 0/5 OOD; word recusa aprendizado. Teste de 320 árvores: subword 200/240 válidas exatas e 0/80 OOD, 80/100 pares completos; baseline declarado 40/240. Oráculos: estrutura 240/240 e 80/80 recusas; semântica 220/220 e 100/100 recusas. Diagnóstico estruturado subword + folhas congeladas 173/220, não modo publicado de estados. 100 pares com mesmo saco de palavras, 60 com mesma ordem sem delimitadores, 40 com terminal distinto. Não alegar aprendizagem da anexação implícita.

**Experimento 0.2.0:** 688 testes, 33/33 cenários CLI, quatro modelos × três sementes; 1.296 eventos, 504 sequências e 24 casos empilhados. Teste novo: E-019 72/72 válidos mas 89/252 OOD (70/72 sufixos), prefixo retreinado 36/72 e 0/252 OOD, global 64/72 e 0/252, relativo 65/72 e 0/252, atenção 54/72 com risco 7/61 (11,48%). Global e relativo: 107/132 trilhas exatas, 0/107 risco, 0/84 OOD, 0/24 empilhados. Atenção/prefixo recaíram em recusa de sequência aprendida. Nenhum risco zero amostral é garantia nem prova de escopo discursivo.

**Experimento 0.1.9:** 660 testes, 10/10 cenários CLI, dois gates × três sementes; 780 eventos prefixais, 448 sequências e 72 diagnósticos sufixais. Teste prefixal: ambos gates 69/72 eventos exatos, 1/70 risco, 0/108 OOD; sequência calibrada 98/132, 0/98 risco, 0/60 OOD; oráculo 132/132 e 60/60 recusas. Controle recalibrado sem gate recusou todo fallback aprendido. Subword melhora classificação de modalidade (150/180 contra 144/180), não a decisão integrada. Os dois aceitam 34/72 sufixos indevidos: **não promover para linguagem livre**.

**Experimento 0.1.8:** 631 testes, 12/12 cenários CLI, duas arquiteturas × três sementes; 720 novas expressões, 448 exemplos no treino efetivo. Teste de 180 eventos: MLP plana calibrada 73/120 suportados, risco 3/76, OOD 3/60 (metas de evento atingidas); fatorada 100/120, risco 7/107, OOD 7/60 (11,67%, acima de 10%). Teste de 320 sequências: oráculo 240/240 válidas e 80/80 recusas; plana calibrada 93/240 e 3/80 OOD, cobertura insuficiente; fatorada com apenas política de evento 146/240 e 6/80 OOD, mas a calibração separada de sequência não aprovou política útil e escolheu fallback sem aceites aprendidos. **Não promover nenhuma à interpretação irrestrita.**

**Experimento histórico 0.1.7:** 598 testes, 11/11 cenários CLI, reprodução de pesos, relatório e corpora. 456 segmentos (56 aliases históricos só no treino); 144 sequências de teste. Rede escolhida pela entropia cruzada categórica de validação (CE softmax): 42/72 eventos suportados exatos com decisão fixa não calibrada, risco 31/73, 11/24 falsos aceites OOD. Calibração sem aceites úteis: fallback explícito de recusa, risco indefinido e 0/72 suportados aceitos. Composição com gabarito de eventos: 120/120 trilhas e estados, 24/24 recusas; composição neural fixa: 36/120 trilhas e estados exatos, 58/120 estados, 21/24 falsos aceites, risco de trilha 85/121. **Metas de transferência e utilidade não atingidas.**

**Experimento histórico 0.1.6:** 560 testes, 12/12 cenários CLI, reprodução exata de E-016. Teste de 136 descrições: 88/88 estados terminais e ordens cronológicas dentro do contrato, 48/48 recusas gramaticais; semântica positiva 48/64 (75%), incluindo 16 paráfrases válidas não reconhecidas; 0/48 risco e 0/32 falso aceite fora do contrato sem alvo positivo. A revisão de v2 por composição preservou 13/23 propostas corretas e rejeitou 30/30 erradas; permanece só diagnóstico. Critérios empíricos atingidos pelo interpretador controlado, não pela revisão neural nem pela generalização irrestrita.

**Experimento histórico 0.1.5:** 516 testes e 9/9 cenários CLI; reprodução integral de E-015. Treino com 232 frases, seis redes de 10.654 parâmetros cada. Teste de 76 expressões: proponente v2 22/38 suportadas exatas, 15/38 falsos aceites fora do contrato, 19/41 risco; revisão 0/38 suportadas exatas, 0/38 falsos aceites, 1/1 risco. Rejeitou 18/19 propostas erradas e 22/22 corretas; zero novos rótulos. **Hipótese de transferência falhou.** Não ativar revisão como filtro obrigatório.

**Experimento histórico 0.1.4:** 494 testes e 8/8 cenários CLI. Novo teste sintético de 64 frases: checkpoint v1 33/64 conjuntos corretos, 21/32 falsos aceites OOD, 22/32 suportados exatos; v2 escolhido pela validação 37/64, 13/32 falsos aceites, 18/32 suportados exatos. O risco entre aceitos foi 16/34 (47,06%), contra 1/19 (5,26%) na validação. **Falhou a transferência das metas de 10%.** Não trocar pelo modelo com melhor teste retrospectivamente; nenhum checkpoint é ativado automaticamente.

**Experimento histórico 0.1.3:** 461 testes aprovados. E-013 (54 frases de teste por famílias): alias exato 22/54, vizinho de Jaccard 33/54, MLP escolhido por validação 43/54 (79,63%). Sementes 17/29/43: 41/44/43 acertos. O modelo selecionado aceitou indevidamente 9/22 casos fora do domínio e preservou 6/8 ambiguidades completas. **Não está apto a decidir consultas sozinho.** A proposta neural não acessa a base e não emite IDs de confirmação; o experimento é investigação, não liberação de interpretação irrestrita.

**Aceitação histórica 0.1.2:** 432 testes aprovados; E-012: 90/90 conjuntos de planos exatos (36 únicos, 18 ambíguos, 36 recusados), 120/120 planos confirmados corretos, 270/270 posições de cláusula corretamente associadas às 216 consultas deduplicadas somadas ao longo dos planos, 17/17 cenários CLI. Não houve treino neural novo e os dados são sintéticos.

**Aceitação histórica 0.1.1:** 392 testes aprovados; E-011: 108/108 conjuntos de interpretações exatos (39 únicos, 21 ambíguos, 48 recusados), 111/111 candidatos confirmados com estado de evidência correto, 15/15 cenários CLI. São frases sintéticas elaboradas para o contrato, não evidência de generalização para português livre. Nenhum novo modelo treinado nesta versão.

**Aceitação histórica 0.1.0:** 354 testes aprovados; 240/240 estados em três famílias inéditas de regras sintéticas; 174/174 certificados produzidos aprovados; 6/6 provas alternativas previamente rejeitadas pelo modo canônico aceitas sem reparo, 48/48 candidatos adulterados rejeitados/reparados; 10/10 cenários CLI reais. Não se trata de benchmark de compreensão de linguagem natural.

## Executar experimentos

Requisito: Python 3.10 ou superior; somente biblioteca padrão.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/evaluate_language.py
PYTHONPATH=src python experiments/train_language.py
PYTHONPATH=src python experiments/train_transformer.py
PYTHONPATH=src python experiments/evaluate_integration.py
PYTHONPATH=src python experiments/evaluate_prototype.py
PYTHONPATH=src python experiments/evaluate_portuguese.py
PYTHONPATH=src python experiments/evaluate_composition.py
PYTHONPATH=src python experiments/train_semantic.py
PYTHONPATH=src python experiments/train_robust_semantic.py
PYTHONPATH=src python experiments/train_semantic_critic.py
PYTHONPATH=src python experiments/evaluate_temporal.py
PYTHONPATH=src python experiments/train_event_learning.py
PYTHONPATH=src python experiments/train_factored_events.py
PYTHONPATH=src python experiments/infer_knowledge.py
PYTHONPATH=src python experiments/train_xor.py
PYTHONPATH=src python experiments/train_regression.py
PYTHONPATH=src python experiments/check_neuron_gradients.py
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell: defina `$env:PYTHONPATH = "src"` e execute os mesmos scripts com `python`, sem o prefixo `PYTHONPATH=src`.

Regenerar os dados determinísticos (sobrescreve apenas os artefatos sintéticos de versão 1) e o vocabulário:

```bash
python experiments/build_synthetic_corpus.py
PYTHONPATH=src python experiments/evaluate_language.py --write-tokenizer
```

## Primeiro proponente semântico neural (0.1.3)

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v1/relation_mlp_v1.json --subject 'Ana Lúcia' --phrase 'tem credencial de acesso a' --object 'Sala Azul'
~~~

O checkpoint sugere access(ana,room_a), apesar de a expressão não ser alias exato da relação no léxico. Essa sugestão tem escopo unverified_neural_suggestions_only. O modelo não lê uma base, não verifica evidência e não emite ID aceito por ask ou ask-many. Nenhuma passagem automática da saída neural à inferência foi implementada. O comando query estruturado permanece independente.

O corpus reúne 184 frases de 36 grupos (98 treino, 32 validação, 54 teste). O vocabulário de 612 features binárias é ajustado no treino; a MLP usa 12 unidades tanh, quatro logits sigmoid, BCE e SGD próprios. O script treina três sementes do zero e escolhe época, limiar e semente por validação. Para regenerar checkpoint e relatório, use python experiments/train_semantic.py --write-report com PYTHONPATH=src. Consulte o manual para limites e falhas observadas.

## Robustez de propostas (0.1.4)

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v2/selective_relation_v2.json --subject 'Ana Lúcia' --phrase 'tem acesso a' --object 'Sala Azul'
~~~

A versão v2 acrescenta bigramas de palavras e marcadores de primeira/última palavra ao vocabulário de indicadores. A comparação controlada usa os mesmos 168 exemplos de treino (98 de v1 e 70 novos), 46 de validação e 64 de teste novo, 3 sementes por modo. O checkpoint experimental publicado foi escolhido por validação (modo ordered, semente 43, 16.036 parâmetros, época 27, limiar 0,50 sem faixa intermediária). O mecanismo também permite recusar o conjunto inteiro se uma etiqueta elegível tiver score na faixa de incerteza. A faixa é comparada, mas não foi a política selecionada. As metas empíricas falharam no teste. Não é um modelo aprovado de produção.

O comando propose permanece isolado de ask e query; saída JSON de sugestões não contém provas ou IDs de confirmação. Para reproduzir, execute experiments/train_robust_semantic.py; --write-report regenera somente os artefatos experimentais v2. O relatório guarda todas as sementes e grades de validação, resultados de teste e a falha explícita transfer_limits_passed=false.

## Primeiro modelo de linguagem probabilístico

```python
from athenas_zero import NGramModel, Tokenizer, load_corpus

corpus = load_corpus("data/synthetic_pt_v1")
training = tuple(d.text for d in corpus.train)
test = tuple(d.text for d in corpus.test)
tokenizer = Tokenizer.fit_bpe(training, max_merges=64)
ids = tokenizer.encode("Uma questão nova: ação!", boundaries=True)
assert tokenizer.decode(ids, boundaries=True) == "Uma questão nova: ação!"
model = NGramModel.fit(tokenizer, training, order=2, alpha=0.1)
print(model.evaluate(test))
```

O tokenizador possui IDs de bytes 0–255, BOS 256, EOS 257 e, no vocabulário atual, 64 novos IDs de fusões treinadas a partir dos documentos de treino. Os modelos probabilísticos estimam a distribuição do próximo token, não uma compreensão semântica. A perplexidade deve ser comparada diretamente apenas com a mesma tokenização; também relatamos bits por byte a partir do total de perda, incluindo EOS previsto. Os documentos usam modelos sintéticos de frases compartilhadas; não são um benchmark representativo do português em geral.

## Primeiro modelo neural de linguagem (0.0.7)

Janela causal de quatro tokens, embeddings de dimensão 8, camada tanh de largura 16 e softmax completo sobre 321 classes, sem prever BOS. A loss e a retropropagação são implementadas explicitamente em Python; Adam mantém os momentos e selecionamos a época com menor perda de validação. O modelo aprende os pesos, não usa modelos de terceiros.

| Modelo (BPE64) | CE de teste | PPL de teste |
|---|---:|---:|
| Unigrama | 4,307768 | 74,274505 |
| Bigrama | 1,704568 | 5,499012 |
| MLP causal | 1,028011 | 2,795500 |

O experimento incluiu 248 testes aprovados; o ganho de CE frente ao bigrama foi de 39,69%. A geração ainda produz texto deformado e pode resultar em bytes inválidos, explicitamente sinalizados. Os splits compartilham moldes sintéticos e o teste já foi observado no experimento anterior: não constitui prova de generalização para textos naturais.

Executar o checkpoint treinado sem treinar de novo:

```python
from pathlib import Path
from athenas_zero import NeuralLanguageModel

model = NeuralLanguageModel.from_json(
    Path("models/synthetic_pt_v1/causal_mlp_v1.json").read_text(encoding="utf-8"))
result = model.complete("A equipe ", max_tokens=80, temperature=0.0)
print(result.text, result.stopped_by_eos, result.valid_utf8)
```

Para regenerar pesos e relatório: `PYTHONPATH=src python experiments/train_language.py --write-artifacts`. O checkpoint contém os pesos e vocabulário, não o estado do otimizador.

## Primeiro Transformer (0.0.8)

Janela de quatro tokens, largura 12 e feed-forward de largura 24, uma cabeça causal e LayerNorm pré-normalizada e final. Comparamos duas redes treinadas do zero com a mesma arquitetura, inicialização e orçamento de 22 épocas; a variante uniforme fixa a atenção em 1/(i+1) sobre as posições permitidas.

| Modelo | CE teste (nats/token) | PPL teste |
|---|---:|---:|
| Bigrama | 1,704568 | 5,499012 |
| MLP (0.0.7) | 1,028011 | 2,795500 |
| Transformer — aprendida | 1,558418 | 4,751297 |
| Transformer — uniforme | 1,003771 | 2,728552 |

O resultado central **não demonstra benefício da atenção aprendida** neste orçamento e corpus: ela ficou atrás do MLP e da ablação uniforme. A variante uniforme apresentou redução pequena de CE frente ao MLP; ambos os resultados são exploratórios e não demonstram generalização. As amostras ainda têm palavras deformadas e casos de UTF-8 inválido. Preservamos todos os checkpoints, sem substituir o MLP por uma arquitetura supostamente superior.

```python
from pathlib import Path
from athenas_zero import CausalTransformer
model = CausalTransformer.from_json(
    Path("models/synthetic_pt_v1/transformer_attention_v1.json").read_text(encoding="utf-8"))
print(model.complete("A equipe ", max_tokens=80))
```

Para regenerar ambos os checkpoints e o relatório E-008: `PYTHONPATH=src python experiments/train_transformer.py --write-artifacts`. Não sobrescreve o MLP.

## Integração experimental e crítica (0.0.9)

Entrada estruturada por literais assinados; recuperação direta fornece o rascunho, fecho lógico estabelece suporte/refutação, crítico verifica cobertura, estado, fontes e provas. Se a resposta falhar, o orquestrador pode reconstruí-la pelo fecho e revisar de novo. Orçamento de inferência excedido causa abstenção sem respostas parciais. O ranker MLP só seleciona frases fixas aprovadas para cada estado, com fallback determinístico.

```python
from pathlib import Path
from athenas_zero import (
    AthenasEngine, Fact, KnowledgeBase, Literal, NeuralLanguageModel,
    NeuralPhraseRanker, QueryRequest, Rule, Variable
)

x = Variable("x")
kb = KnowledgeBase(
    [Fact(Literal("inscrito", ("ana",)), "registro-exemplo")],
    [Rule("regra_exemplo", (Literal("inscrito", (x,)),),
          Literal("pode_consultar", (x,)))]
)
model = NeuralLanguageModel.from_json(
    Path("models/synthetic_pt_v1/causal_mlp_v1.json").read_text(encoding="utf-8"))
engine = AthenasEngine(kb, ranker=NeuralPhraseRanker(model))
result = engine.solve(QueryRequest((Literal("pode_consultar", ("ana",)),)))
print(result.render())
```

| Condição (240 consultas sintéticas de teste) | Estados corretos |
|---|---:|
| Recuperação sem regras | 144/240 |
| Inferência | 240/240 |
| Integração com revisão | 240/240 |

Foram aprovados **311 testes**. Em 432 rascunhos pareados, detectamos/reparamos 384/384 defeitos e não houve alerta nos 48 canônicos corretos; um teste adicional com prova alternativa válida gerou falso alerta, pois a revisão atual certifica apenas provas canônicas. A suíte também reproduz as tarefas sem seleção neural, confirmando invariância factual. Esses números não se aplicam a conversação livre nem provam a veracidade externa das fontes.

Para reproduzir os resultados: `PYTHONPATH=src python experiments/evaluate_integration.py`. Para regenerar o relatório E-009, acrescente `--write-report`.

## Próxima etapa

Proposta para 0.1.5: investigar um verificador semântico independente e representações de sequência para distinguir estado atual, mudança e reversão; separar validação de arquitetura e calibração de limiares em novos grupos, medir incerteza e transferência antes de ampliar o parsing de frases inteiras. Em paralelo, investigar atenção e crítica aprendida, sem tratar texto gerado como prova. O resultado de E-009 e os checkpoints anteriores são preservados; E-009 reproduz o modo de prova canônica histórico, enquanto o CLI desde 0.1.0 usa revisão geral por padrão.

## Revisão recorrente de propostas (0.1.5)

~~~bash
python -m athenas_zero review-proposal --lexicon examples/semantic/lexicon.json --proposer models/semantic_pt_v2/selective_relation_v2.json --critic models/semantic_pt_v3/recurrent_critic_v3.json --subject 'Ana Lúcia' --phrase 'tem acesso a' --object 'Sala Azul'
~~~

A saída conserva o escopo de sugestões não verificadas, acrescentando scores, política, impressão SHA-256 do proponente e motivo da recusa. Não aceita base, não autoriza inferência, nem produz ID de confirmação. O comando retorna 0 quando há acordo integral e grounding, 4 na abstenção e 2 na entrada inválida. O acordo não é prova. Checkpoints anteriores continuam operacionais; a revisão é explicitamente optativa, experimental. O script de reprodução sem argumento compara pesos e relatório existentes; `--write-report` regenera apenas os artefatos v3.

## Composição temporal (0.1.6)

~~~bash
python -m athenas_zero interpret-state --contract examples/temporal/contract.json --arity 2 --text 'liberou o acesso depois de bloquear o acesso'
python -m athenas_zero interpret-state --contract examples/temporal/contract.json --arity 2 --initial examples/temporal/initial.json --text 'não bloqueou o acesso'
~~~

O primeiro exemplo ordena o bloqueio antes da liberação; o estado terminal hipotético de access é active. O segundo conserva o estado inicial explicitamente fornecido. O contrato possui quatro relações e 56 aliases de eventos; as saídas distinguem unknown de inactive, lista somente predicados ativos e inclui índices de superfície e cronológicos, efeitos declarados e estados anterior/posterior. Não se trata de execução, certificado, fatos reais ou interpretação de linguagem irrestrita. Sem `--initial`, todos os estados começam unknown. Código 0 significa interpretação completa (mesmo com zero ativos), 4 significa recusa integral, 2 entrada inválida. A entrada supõe os mesmos slots em todos os eventos. A regra de ordem e a semântica são declaradas, não aprendidas. Veja [manual](docs/OPERACAO.md) e [apostila](docs/APOSTILA.md).

## Reconhecimento aprendido de eventos (0.1.7)

~~~bash
python -m athenas_zero interpret-learned-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v1/learned_events_v1.json --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
python -m athenas_zero interpret-learned-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v1/learned_events_v1.json --arity 2 --text 'renovou a licença de ingresso'
~~~

O primeiro exemplo continua dentro do contrato (prioridade de aliases, efeito calculado deterministicamente). O segundo é uma expressão de teste nova sem alias: a política publicada recusa (exit 4). O modo requer o hash canônico do contrato e o conjunto exato de classes. Traz o mesmo escopo hipotético, marca fonte declared/learned por passo interpretado e informa política/rejeição aprendida. Não aceita base ou confirmação, nem executa eventos. O comando anterior `interpret-state` permanece determinístico e inalterado. A comparação de limiar fixo do relatório é diagnóstico, não política publicada. Para reproduzir, use `python experiments/train_event_learning.py`; `--write-report` regenera somente pesos e relatório E-017.

## Cabeças fatoradas e recusa de sequência (0.1.8)

~~~bash
python -m athenas_zero interpret-factored-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v2/factored_events_v1.json --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
python -m athenas_zero interpret-factored-state --contract examples/temporal/contract.json --checkpoint models/event_pt_v2/factored_events_v1.json --arity 2 --text 'concedeu a autorização do laboratório'
~~~

O modo novo aceita também o checkpoint de comparação `models/event_pt_v2/flat_comparison_v1.json`, sem fatoração interna. Aliases declarados continuam intactos; o checkpoint fatorado publicado bloqueia todo fallback aprendido na política de sequência, porque não houve política admissível com aceites úteis na calibração de sequência. Mantém a política de evento calibrada no artefato para pesquisa. O produto de scores de eventos aceitos é uma heurística de seleção, não probabilidade de correção conjunta nem prova. Comandos anteriores continuam inalterados. Para reprodução, use `python experiments/train_factored_events.py`; `--write-report` regenera apenas os dois checkpoints e os três relatórios E-018. Os detalhes de casos são [eventos](experiments/results/factored_events_cases_v1.json) e [sequências](experiments/results/factored_sequences_cases_v1.json).

## Revisão independente de modalidade (0.1.9)

~~~bash
python -m athenas_zero interpret-modal-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v3/subword_modality_v1.json --arity 2 --text 'conferiu a credencial da cantina'
python -m athenas_zero interpret-modal-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v3/subword_modality_v1.json --arity 2 --text 'planejavam conferir a credencial da cantina'
~~~

O modo explícito exige o backbone exato pelo hash canônico do checkpoint E-018 e o contrato correspondente. O gate supervisionado usa até três palavras iniciais, quatro modalidades, softmax e SGD próprios. A aprovação exige score asserted mínimo 0,95 e vencedor único; o evento ainda precisa vencer sua própria política e a sequência ser aprovada. Aliases declarados têm precedência. Hipóteses iniciais opcionais, os códigos 0/4/2 e o caráter hipotético permanecem. Não aceita base de conhecimento ou confirmação. Uma frase com ressalva ao final pode passar indevidamente: o gate não modela escopo global e esta versão não autoriza respostas factuais. Use `python experiments/train_modality.py` para reprodução; `--write-report` regenera exclusivamente os dois checkpoints e três relatórios E-019. Veja [casos de evento](experiments/results/modality_cases_v1.json) e [casos de sequência](experiments/results/modality_sequences_cases_v1.json).

## Revisão de segmento completo (0.2.0)

~~~bash
python -m athenas_zero interpret-scope-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v4/relative_scope_v1.json --arity 2 --text 'liberou o acesso'
~~~

Modo experimental distinto. Os checkpoints prefix_scope_v1.json, global_scope_v1.json, relative_scope_v1.json e attention_scope_v1.json compartilham o backbone congelado e dados, mas possuem próprias representações, contagens de parâmetros e políticas calibradas. Global e relativo foram úteis no teste novo; atenção pooling (não self-attention) e prefixo têm fallback de sequência sem aceites aprendidos. Nenhum deles habilita consulta à base, confirmação automática ou execução. Os comandos anteriores permanecem compatíveis. O risco é verificado também por posição e família de raiz vista/inédita; os 24 casos empilhados são diagnóstico separado, não teste de aninhamento arbitrário. Reproduza com `python experiments/train_scope.py`; `--write-report` regenera quatro checkpoints e três relatórios E-020. Veja [casos](experiments/results/scope_cases_v1.json) e [sequências](experiments/results/scope_sequences_cases_v1.json).

## Árvores explícitas de operadores (0.2.1)

~~~bash
python -m athenas_zero interpret-operator-state --contract examples/temporal/contract.json --grammar examples/operators/grammar.json --arity 2 --text 'relatou que ( ( [ liberou o acesso ] ) depois ( [ bloqueou o acesso ] ) )'
python -m athenas_zero interpret-operator-state --contract examples/temporal/contract.json --grammar examples/operators/grammar.json --arity 2 --text '( relatou que ( [ liberou o acesso ] ) ) depois ( [ bloqueou o acesso ] )'
python -m athenas_zero propose-operator-tree --grammar examples/operators/grammar.json --checkpoint models/operator_pt_v1/subword_operators_v1.json --text 'informavam que ( [ liberou o acesso ] )'
~~~

A primeira árvore retém ambos os eventos por relato; a segunda retém somente o primeiro e produz access inactive hipotético pelo irmão fora do escopo. Não avalia verdade de condição nem simplifica dupla negação. A interpretação exige aliases de marcador/evento declarados e vincula todas as folhas antes de compor; falha em qualquer folha retorna tree=null, terminal=null, trace vazio. A terceira chamada retorna apenas proposta de árvore e diagnóstico de marcadores aprendidos, sem estado. Aprendizado classifica marcadores delimitados, não infere os parênteses. Códigos 0/4/2 preservados. Reproduza com `python experiments/train_operator_scope.py`; `--write-report` regenera dois checkpoints e dois relatórios E-021; [casos](experiments/results/operator_scope_cases_v1.json). Não usa LLM ou modelo externo.


## Proposta de escopo plano (0.2.2)

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-implicit-tree --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/implicit_pt_v1/subword_spans_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

Retorna `ambiguous`, duas árvores completas e exit 4. A gramática plana usa átomo lexical, prefixo unário, sequência `depois` e condicional `se ... então ...`. O chart calcula todos os parses das fronteiras aceitas, sem priorizar associações. Um único parse tem status `proposed` (exit 0), não interpretação confirmada. Zero ou limite excedido dá `abstained` (exit 4); erro de entrada dá 2. A proposta nunca inclui estado, trilha, efeitos ou execução. Para interpretação hipotética mantenha E-021 com delimitadores e aliases explícitos.

Reproduzir: `python data/implicit_pt_v1/build_corpus.py`, `python experiments/train_implicit_scope.py`, `python -m unittest discover -s tests` com PYTHONPATH=src. O treinador compara exatamente os pesos e relatórios E-022 com os publicados; `--write-report` os regenera. Consulte o capítulo de laboratório 0.2.2 da apostila e o registro E-022 para entender a calibração e a falsa unicidade.


## Lattice contextual (0.2.3)

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-context-tree --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/context_scope_pt_v1/context_multi_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

A saída lista as árvores completas e `multi_role_spans`, os spans com mais de um papel aceito; `lexical_spans` e `lexical_roles` são diagnósticos da lattice. O estado de resposta segue o modo plano: uma proposta (0), ambiguidade ou recusa (4), erro (2). Neste experimento todos os checkpoints selecionados estão em declared_only porque as políticas aprendidas não passaram a calibração; isso é a decisão deliberada de não promover, não evidência de aprendizado operacional. O exemplo com palavras declaradas tem duas árvores de anexação. Nem a classificação nem o contexto verificam fatos. Treinamento e comparação: `python data/context_scope_pt_v1/build_corpus.py`, `python experiments/train_context_scope.py`, `python -m unittest discover -s tests`. O treinador reproduz quatro checkpoints e dois relatórios; `--write-report` regenera apenas E-023.


## Revisão de conjuntos fechados (0.2.4)

~~~bash
export PYTHONPATH=src
python -m athenas_zero review-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/structured_scope_pt_v1/additive_review_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

O comando preserva rota declarada se houver parse completo com aliases conhecidos. Caso contrário, gera o envelope, enumera todos os subconjuntos de grupos sintáticos e a alternativa rejeição; retorna um conjunto somente se a política da revisão aprovar. Os grupos mantêm todas as anexações com os mesmos spans e papéis. A saída expõe envelope_trees, lexical_groups, review_confidence e source. O score é condicional às hipóteses enumeradas, não probabilidade de verdade ou garantia de unicidade. Limites: 40 palavras, 24 árvores/célula, 60.000 adições, sete grupos, 128 opções incluindo rejeição; estouro recusa integralmente.

Pesos E-023 permanecem congelados e sua própria política não muda. O modo E-024 vincula hash ao gerador, gramática e contrato. Não aceita aridade, estado, confirmação ou base. 0 = proposta unitária, 4 = ambiguidade/recusa, 2 = erro. Aditivo é a referência experimental de menor risco observado; ambos passaram apenas as metas do corpus sintético. Reproduzir: `python data/structured_scope_pt_v1/build_corpus.py`, `python experiments/train_structured_scope.py`, `python -m unittest discover -s tests` com PYTHONPATH=src. O treinador verifica dois checkpoints e dois relatórios; `--write-report` regenera só E-024.


## Guardião de completude (0.2.5)

```bash
export PYTHONPATH=src
python -m athenas_zero guard-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --reviewer models/structured_scope_pt_v1/additive_review_v1.json --checkpoint models/completeness_pt_v1/competitive_guard_v1.json --text 'simulou a passagem no portão'
python data/completeness_pt_v1/build_corpus.py
python experiments/train_completeness.py
python -m unittest discover -s tests
```

O modo E-025 mantém aliases declarados prioritários e recusas anteriores. O modelo logístico avalia somente uma proposta não vazia aprovada por E-024. Sua política calibrada pode conservar o conjunto inteiro ou recusá-lo; não há correção parcial, execução, aridade ou estado. Os hashes vinculam gramática, gerador e revisor. `guard_score` não é certeza de verdade. Os contrastes de treinamento incluem remoção/adição/substituição de grupos e OOD com envelope competitivo. Intervenções são somente offline; no uso normal referência e envelope apresentado são idênticos. O modelo natural permanece desativado para hipóteses aprendidas. A execução do treinador sem flag verifica os artefatos byte a byte; `--write-report` regenera apenas E-025.


## Gerador independente e união de hipóteses (0.2.6)

```bash
export PYTHONPATH=src
python -m athenas_zero recover-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/recovery_pt_v1/recovery_v1.json --text 'declararia categoricamente que autorizou a passagem no balneário depois cancelou o cadastro no balneário'
python data/recovery_pt_v1/build_corpus.py
python experiments/train_recovery.py
python -m unittest discover -s tests
```

E-026 treina cinco cabeças sigmoid por span; não é probabilisticamente exclusivo como softmax. A união ocorre sobre pares (intervalo, papel) antes de executar chart, não apenas sobre conjuntos de árvores. Pode produzir análises cruzadas; preserva aliases declarados e recusa integral por limites. Revisor listwise com características de proveniência both/old/independent/cross; guarda competitiva não recebe referência intacta ou gold. O checkpoint combina pesos e políticas novos, vincula hash do gerador congelado e da gramática. Não retreina E-023, E-024 ou E-025. O teste usa distribuição artificial, não texto livre. A execução normal verifica checkpoint e relatórios; --write-report regenera apenas E-026.


## Fatoração local de quadro lexical (0.2.7, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero factor-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/factor_scope_pt_v1/factor_scope_v1.json --text 'se declarara enfaticamente que confirmara a remessa no cercado então desmentira expressivamente que cancelara o cadastro no cercado'
python data/factor_scope_pt_v1/build_corpus.py
python experiments/train_factor_scope.py
python -m unittest discover -s tests
```

Uma cabeça local não depende das palavras exteriores ao span. O evento aprendido exige limiar de papel, escore de quadro e suporte da chave núcleo exterior/interior + artigo/objeto/relação observado em positivos de ajuste. É hipótese lexical fechada; um novo objeto válido sem suporte será recusado. Revisor e guarda aprovam apenas conjuntos completos de grupos; aliases declarados e limites mantidos. A CLI usa checkpoint explicitamente escolhido e não substitui a rota E-026. Na avaliação, score e suporte tiveram métricas de envelope idênticas: não há evidência de benefício adicional do suporte duro neste corpus. Metas globais de risco, cobertura e stress passaram, mas o requisito de topologias inéditas falhou. A execução normal verifica checkpoint e dois relatórios; --write-report regenera só E-027.


## Licenças por constituintes (0.2.8, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero constituent-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/constituent_scope_pt_v1/constituent_scope_v1.json --text 'registrara atentamente que autorizara a passagem no jardim'
python data/constituent_scope_pt_v1/build_corpus.py
python experiments/train_constituent_scope.py
python -m unittest discover -s tests
```

Duas tabelas aprendidas em famílias separadas licenciam quadros e papéis; o crítico rederiva as árvores completas sem referência gold e exige igualdade. A ablação literal conserva advérbios; a só núcleo elimina vínculo objeto–relação. A invariância morfológica é apenas hipótese de superfície, e erra adverbiais epistêmicos (24/24 aceitos). Não usar para texto livre ou executar estado. Sem flag, o treinador verifica checkpoint e dois relatórios; `--write-report` regenera somente E-028.


## Função lexical e crítica literal (0.2.9, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero functional-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/functional_scope_pt_v1/functional_scope_v1.json --text 'supostamente autorizara a passagem no jardim'
python data/functional_scope_pt_v1/build_corpus.py
python experiments/train_functional_scope.py
python -m unittest discover -s tests
```

O checkpoint aprende função lexical por apoio familiar; só neutral reconhecido habilita abstração, explicitando possíveis/negativos prefixais. Sondagem de prefixo requer duas superfícies com classe unânime e suporte, não garante significado. O crítico independente aprende chaves de papel literais; rejeita desacordo, inclusive análises novas corretas. Nenhuma ação ou estado. Reproduzir sem flag verifica checkpoint e relatórios; `--write-report` apenas E-029.


## Transferência contextual por evidências locais (0.2.10, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero contextual-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --evidence examples/contextual_function/evidence.json --text 'autorizara suavemente a passagem no jardim'
python data/contextual_function_pt_v1/build_corpus.py
python experiments/train_contextual_function.py
python -m unittest discover -s tests
```

Aprendizagem condicionada por dois testemunhos de contexto e dois pares com âncoras distintas; não há atualização persistente nem estado. Contexto aprende função via pista mascarada, crítica deriva outra floresta com evidência alinhada. A concordância não garante verdade das fontes; todos os oito foils conjuntamente corrompidos foram aceitos. `--write-report` regenera somente E-030.


## Proveniência de evidências (0.2.11, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero provenance-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara gentilmente a passagem no pântanoprateado' --evidence examples/provenance/evidence.json --registry examples/provenance/registry.json --registry-sha256 "$(cat examples/provenance/registry.sha256)"
python data/provenance_pt_v1/build_corpus.py
python experiments/evaluate_provenance.py
```

Exemplo sintético; em operação controle o pin por canal separado. A correspondência do hash e a independência formal não certificam verdade. Consulte o manual.


## Contestação formal (0.2.12, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero formal-challenge-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara amavelmente a passagem no colinacobre' --evidence examples/formal_challenge/evidence.json --registry examples/formal_challenge/registry.json --registry-sha256 "$(cat examples/formal_challenge/registry.sha256)" --reference examples/formal_challenge/reference.json --reference-sha256 "$(cat examples/formal_challenge/reference.sha256)"
python data/formal_challenge_pt_v1/build_corpus.py
python experiments/evaluate_formal_challenge.py
```

Verificação exaustiva relativa à tabela fornecida. Pins dos exemplos são didáticos; em operação devem vir de referência controlada separadamente. Referências íntegras podem ser falsas. Consulte a seção 28 do manual.


## Reprodução e reconciliação (0.2.13, pesquisa não promovida)

```bash
export PYTHONPATH=src
python -m athenas_zero replay-function-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/contextual_function_pt_v1/contextual_function_v1.json --text 'autorizara habilmente a passagem no riachorubi' --evidence examples/replay/evidence.json --registry examples/replay/registry.json --registry-sha256 "$(cat examples/replay/registry.sha256)" --reference examples/replay/reference.json --reference-sha256 "$(cat examples/replay/reference.sha256)" --program examples/replay/program.json --program-sha256 "$(cat examples/replay/program.sha256)"
python data/replay_pt_v1/build_corpus.py
python experiments/evaluate_replay.py
```

O exemplo declara zero observações; o circuito pinado gera quatro. Somente consistência relativa ao circuito; o operador deve controlar os pins separadamente e a validade do modelo não é certificada. Consulte a seção 29 do manual.


## Planejamento de observação (0.2.14, pesquisa consultiva)

```bash
export PYTHONPATH=src
python -m athenas_zero plan-active-probe --probe-contract examples/active_probe/contract.json --probe-contract-sha256 "$(cat examples/active_probe/contract.sha256)" --transcript examples/active_probe/transcript.json --transcript-sha256 "$(cat examples/active_probe/transcript.sha256)"
python data/active_probe_v1/build_corpus.py
python experiments/evaluate_active_probe.py
```

Recomenda a próxima observação e prevê hipóteses sobreviventes para cada resposta; não executa o teste. O segundo histórico de exemplo é explicitamente simulado, não informação adquirida. Consulte a seção 30 do manual.


## Planejamento sob observações falíveis (0.2.15, pesquisa consultiva)

```bash
export PYTHONPATH=src
python -m athenas_zero plan-noisy-probe --probe-contract examples/noisy_probe/contract.json --probe-contract-sha256 "$(cat examples/noisy_probe/contract.sha256)" --transcript examples/noisy_probe/transcript.json --transcript-sha256 "$(cat examples/noisy_probe/transcript.sha256)"
python data/noisy_probe_v1/build_corpus.py
python experiments/evaluate_noisy_probe.py
```

Limite e=1 no exemplo; a resposta simulada no segundo histórico diverge de h00, mas h00 permanece. Não executar observações nem certificar limite ou verdade. Consulte seção 31 do manual.


## Planejamento por origem e pressupostos (0.2.16, pesquisa consultiva)

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-grouped-probe \
  --probe-contract examples/grouped_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/grouped_probe/contract.sha256)" \
  --transcript examples/grouped_probe/transcript.json \
  --transcript-sha256 "$(cat examples/grouped_probe/transcript.sha256)"
~~~

Cada perfil limita erros totais e locais por origem. O planejador usa união por hipótese, não votação entre perfis; requer que um mesmo perfil explique o histórico inteiro. Retorna sobreviventes por perfil, união, interseção, sensibilidade, mínimo custo garantido, pior resíduo e próxima sonda condicional. Não adquire observações nem valida as premissas. Compare os arquivos simulados de histórico e leia o [manual](docs/OPERACAO.md).

## Planejamento por configurações de dependência (0.2.17, pesquisa consultiva)

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-topology-probe \
  --probe-contract examples/topology_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/topology_probe/contract.sha256)" \
  --transcript examples/topology_probe/transcript.json \
  --transcript-sha256 "$(cat examples/topology_probe/transcript.sha256)"
~~~

Cada configuração declara grupos de restrição sobre sondas (podem se sobrepor) e cotas locais/globais. A união mantém hipóteses compatíveis com uma configuração inteira. A coassociação em grupo é diagnóstico de premissa, não prova de linhagem nem independência. O módulo não adquire dados. Veja [manual](docs/OPERACAO.md).

## Auditoria ativa e investigação conjunta (0.2.18, pesquisa consultiva)

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-audit-probe \
  --probe-contract examples/audit_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/audit_probe/contract.sha256)" \
  --transcript examples/audit_probe/transcript.json \
  --transcript-sha256 "$(cat examples/audit_probe/transcript.sha256)"
~~~

O CLI planeja consultas sintéticas de conteúdo ou de auditoria priorizando o pior resíduo de hipóteses e, em empate, pares hipótese–configuração. Garantias de conteúdo, configuração e par são separadas, condicionadas aos limites declarados. Não executa auditoria nem verifica autenticidade. Veja [manual](docs/OPERACAO.md).

## Contestação de cobertura e alternativas externas (0.2.19, pesquisa consultiva)

~~~bash
export PYTHONPATH=src
python -m athenas_zero plan-open-probe \
  --probe-contract examples/open_probe/contract.json \
  --probe-contract-sha256 "$(cat examples/open_probe/contract.sha256)" \
  --transcript examples/open_probe/transcript.json \
  --transcript-sha256 "$(cat examples/open_probe/transcript.sha256)"
~~~

Pares internos E-038 preservados; padrões externos explicitamente declaram respostas observáveis parciais (null é curinga). Decisão só aceita par interno único com externos excluídos. Se somente externos sobrevivem, contestação da cobertura interna sob premissas, sem identificar realidade externa. Um desconhecido não representado pode imitar palavra interna: não há proteção universal. Consulte o [manual](docs/OPERACAO.md).

## Expansão controlada de hipóteses (0.2.20, pesquisa consultiva)

~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-correction \
  --contract examples/induction/contract.json \
  --contract-sha256 "$(cat examples/induction/contract.sha256)" \
  --discovery examples/induction/discovery.json \
  --discovery-sha256 "$(cat examples/induction/discovery.sha256)"
~~~

A proposta traz previsões completas como candidatas, não observações. A validação usa apenas os pontos validation, recompila proposta por descoberta e nunca promove a hipótese. Veja [manual, seção 36](docs/OPERACAO.md) para validação com os quatro artefatos pinados. A separação de papéis não autentica as medições, e unicidade na gramática não garante verdade fora dela.


## Seleção prospectiva de validação (0.2.21, pesquisa consultiva)

```bash
export PYTHONPATH=src
ex=examples/validation_design
python -m athenas_zero plan-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

O resultado recomenda somente next_observation; adicione exclusivamente a resposta realmente obtida ao transcript, recalcule seu pin e reexecute. Mesmo que repinado, um histórico que desvia da política é rejeitado. Não modificar o design comprometido. Singleton parcial não atende à unicidade condicional E-040. Sem verificação de cronologia/verdade/independência, nenhuma integração factual. [Manual](docs/OPERACAO.md), [protocolo](data/validation_design_v1/PROTOCOL.md). Reproduzir com `python data/validation_design_v1/build_corpus.py`, `python experiments/evaluate_validation_design.py` e `python -m unittest discover -s tests`.

## Validação robusta de hipóteses (0.2.22, pesquisa consultiva)

```bash
export PYTHONPATH=src
ex=examples/robust_validation
python -m athenas_zero plan-robust-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

Cota de discrepâncias da validação (não descoberta) 0–2 e padrões externos explicitamente declarados (0/1/null). Obter resposta ao ponto next_observation, acrescentar ao transcript, repinar, reexecutar. Rejeitar escolhas fora da política, mesmo se repinadas; não alterar a proposta ou design comprometido. singleton_under_envelope é diagnóstico, guarded_singleton_under_envelope exige declaração externa não vazia; unique_supported_conditionally exige todos validation observados. Padrão externo sobrevivente suprime consenso reservado. Pins não verificam cota real, cronologia, independência ou cobertura da família. Nenhuma promoção. [Manual](docs/OPERACAO.md), [protocolo](data/robust_validation_v1/PROTOCOL.md). Reproduzir com `python data/robust_validation_v1/build_corpus.py`, `python experiments/evaluate_robust_validation.py` e `python -m unittest discover -s tests`.

## Descoberta e validação robustas (0.2.23, pesquisa consultiva)

```bash
export PYTHONPATH=src
ex=examples/joint_induction
python -m athenas_zero propose-robust-correction \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --discovery-policy "$ex/discovery_policy.json" --discovery-policy-sha256 "$(cat "$ex/discovery_policy.sha256")"
python -m athenas_zero plan-joint-robust-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery "$ex/discovery.json" --discovery-sha256 "$(cat "$ex/discovery.sha256")" \
  --discovery-policy "$ex/discovery_policy.json" --discovery-policy-sha256 "$(cat "$ex/discovery_policy.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
```

Política bounded_discovery fixa max_discovery_errors (0–2); design robust_validation_design define max_errors de validação (0–2), não combinado com descoberta. A proposta completa contém candidatos e discrepâncias originais; é regenerada antes de cada replay. Não editar candidatos, observações anteriores ou cotas; registrar pins antes de fases. Padrões externos em validation permanecem conservadores, nenhum dado reserved usado na escolha. Nenhum fato verificado. [Manual](docs/OPERACAO.md), [protocolo](data/joint_induction_v1/PROTOCOL.md). Reproduzir com `python data/joint_induction_v1/build_corpus.py`, `python experiments/evaluate_joint_induction.py` e `python -m unittest discover -s tests`.


## Descoberta ativa (0.2.24, pesquisa consultiva)


```bash
export PYTHONPATH=src
ex=examples/active_discovery
python -m athenas_zero plan-active-discovery \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
python -m athenas_zero plan-active-discovery-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --discovery-design "$ex/design.json" --discovery-design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --design "$ex/validation_design.json" --design-sha256 "$(cat "$ex/validation_design.sha256")" \
  --transcript "$ex/validation_transcript.json" --transcript-sha256 "$(cat "$ex/validation_transcript.sha256")"
```


O primeiro histórico é vazio; o segundo é sintético e terminal. Não confundir previsão com observação adquirida. O operador registra respostas e recalcula pins, sem mudar retrospectivamente contrato/design. Proposta terminal pode conter discovery pendente, que não é convertido em validation. Nova fase tem tolerância e saldo próprios. [Manual, seção 40](docs/OPERACAO.md) · [Protocolo E-044](data/active_discovery_v1/PROTOCOL.md).

**Experimento 0.2.24:** 1.690 testes, 56 mundos, 448 trajetórias, 3.995 verificações contra oráculo. Pior resíduo minimax menor em 23/32 casos de teste, mas maior resíduo observado em 7/32 sob erro em ambas fases; todos 24 representáveis retidos. Guarda curinga total mantém todos episódios mistos, sem singleton. Reproduzir com `python data/active_discovery_v1/build_corpus.py`, `python data/active_discovery_v1/build_example.py`, `python experiments/evaluate_active_discovery.py` e `python -m unittest discover -s tests`, após exportar PYTHONPATH=src.


## Guarda externa prospectiva em ambas fases (0.2.25, pesquisa consultiva)


```bash
export PYTHONPATH=src
ex=examples/guarded_discovery
python -m athenas_zero plan-guarded-discovery \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --transcript "$ex/transcript.json" --transcript-sha256 "$(cat "$ex/transcript.sha256")"
python -m athenas_zero plan-guarded-discovery-validation \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --transcript "$ex/validation_transcript.json" --transcript-sha256 "$(cat "$ex/validation_transcript.sha256")"
```


O segundo histórico é simulado. A mesma guarda e o mesmo design são comprometidos antes de discovery; a validação refaz discovery, preserva somente IDs admitidos e inicia novos contadores. O transcript de validação usa como design_sha256 o pin derivado validation_binding_sha256. Não usar known_only como prova de verdade. [Manual, seção 41](docs/OPERACAO.md).

**Experimento 0.2.25:** 1.712 testes; 40 mundos, 480 trajetórias, 4.096 verificações contra oráculo. Guarda conjunta reduz cobertura mista sob erro em ambas fases (18/24 vs 24/24 no curinga), mas aumenta falsa cobertura interna para não modelados (4/6 vs 0/6). Resultado negativo registrado; módulo não promovido. Reproduzir com `python data/guarded_discovery_v1/build_corpus.py`, `python data/guarded_discovery_v1/build_example.py`, `python experiments/evaluate_guarded_discovery.py` e `python -m unittest discover -s tests`, usando PYTHONPATH=src.


## Contestação residual e abstenção (0.2.26, pesquisa consultiva)


```bash
export PYTHONPATH=src
ex=examples/residual_abstention
python -m athenas_zero assess-residual-abstention \
  --contract "$ex/contract.json" --contract-sha256 "$(cat "$ex/contract.sha256")" \
  --design "$ex/design.json" --design-sha256 "$(cat "$ex/design.sha256")" \
  --discovery-transcript "$ex/discovery_transcript_simulated.json" --discovery-transcript-sha256 "$(cat "$ex/discovery_transcript_simulated.sha256")" \
  --proposal "$ex/proposal.json" --proposal-sha256 "$(cat "$ex/proposal.sha256")" \
  --transcript "$ex/validation_transcript_simulated.json" --transcript-sha256 "$(cat "$ex/validation_transcript_simulated.sha256")" \
  --policy "$ex/policy.json" --policy-sha256 "$(cat "$ex/policy.sha256")"
```


Exemplo simulado; abstenção esperada. E-046 reexecuta E-045, enumera tabelas de universo finito e reporta residual_witness sintético. Não mede reserved, não verifica completude do mundo ou cotas, não promove fatos. [Manual, seção 42](docs/OPERACAO.md).

**Experimento 0.2.26:** 1.731 testes; 60 mundos, 180 trajetórias, 540 avaliações contra oráculo. No teste, 25 aceitos/12 falsos no envelope-only; 7/2 no completo; 3/0 na guarda residual, com 105 abstenções. Não houve aceitações nos estratos maiores. Reproduzir com `python data/residual_abstention_v1/build_corpus.py`, `python data/residual_abstention_v1/build_example.py`, `python experiments/evaluate_residual_abstention.py` e `python -m unittest discover -s tests`, após exportar PYTHONPATH=src.


### Reproduzir E-047

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/countermodel_planning_v1/build_corpus.py
PYTHONPATH=src python data/countermodel_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_countermodel_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual descreve prepare-countermodel-validation e plan-countermodel-validation, incluindo os digests fixados e o exemplo simulado. O próximo objetivo E-048 é testar identificabilidade estrutural e custo mínimo da evidência, sem diminuir a exigência de abstenção.


### Reproduzir E-048

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/structural_identifiability_v1/build_corpus.py
PYTHONPATH=src python data/structural_identifiability_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_identifiability.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta assess-structural-identifiability. Os exemplos são simulados e não contêm observações V. Próximo objetivo E-049: desenho prospectivo de novos experimentos discriminantes sem usar respostas futuras nem reclassificar um contrato já comprometido.


### Reproduzir E-049

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/discriminating_design_v1/build_corpus.py
PYTHONPATH=src python data/discriminating_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_discriminating_design.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta propose-discriminating-design e os modelos novos com pins. Próximo objetivo E-050: requisitos mínimos de observabilidade e reserva em novos contratos independentes, sem alterar experiências já comprometidas.


### Reproduzir E-050

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/observability_requirements_v1/build_corpus.py
PYTHONPATH=src python data/observability_requirements_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_observability_requirements.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta assess-observability-requirements. Próximo E-051: certificação de propriedades parciais invariantes sem confundir conclusão parcial com pertencimento integral.


### Reproduzir E-051

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/partial_property_certification_v1/build_corpus.py
PYTHONPATH=src python data/partial_property_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_partial_property_certification.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta assess-partial-properties, com exemplos simulados e hashes. Próximo E-052: planejamento de validação orientado a propriedades, mantendo a guarda de pertencimento.


### Reproduzir E-052

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/property_validation_planning_v1/build_corpus.py
PYTHONPATH=src python data/property_validation_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_property_validation_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-property-validation e plan-property-validation. Exemplos de calibração simulados, não evidência independente de teste. Próximo E-053: fronteira prospectiva de custo, cobertura de propriedades e guarda, inclusive alternativas de parada prefixadas sem aceitação prematura.


### Reproduzir E-053

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/property_cost_planning_v1/build_corpus.py
PYTHONPATH=src python data/property_cost_planning_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_property_cost_planning.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-property-cost e plan-property-cost, incluindo alvo prefixado e opções hipotéticas da fronteira. Próximo E-054: controles e replicações independentes para investigar adequação das premissas de erro sem inferir confiabilidade física por mera coerência.


### Reproduzir E-054

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/replication_audit_v1/build_corpus.py
PYTHONPATH=src python data/replication_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_replication_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta assess-replication-audit, com novos desenhos, agendas completas, comparadores e certificado condicional de conflito. Próximo E-055: desenho de controles discriminantes para contestar alternativas de viés compartilhado, sem presumir independência física.

### Reproduzir E-055

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/shared_bias_controls_v1/build_corpus.py
PYTHONPATH=src python data/shared_bias_controls_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_shared_bias_controls.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-shared-bias-controls e assess-shared-bias-controls. Consulte [protocolo](data/shared_bias_controls_v1/PROTOCOL.md) e [relatório](experiments/results/shared_bias_controls_v1.json). Próximo E-056 / 0.2.36: auditoria de validade de referências de controle, modelando alternativas de corrupção de referências e dependência de mecanismos, sem confundir evidência condicional com verdade física.


### Reproduzir E-056

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/reference_audit_v1/build_corpus.py
PYTHONPATH=src python data/reference_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_reference_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-reference-audit e assess-reference-audit. O relatório referencia seis artefatos de replays por divisão/tamanho com digest canônico. Próximo E-057 / 0.2.37: investigar dependências de mecanismo não conhecidas, com perfis de exposição alternativos e desenho prospectivo de verificações redundantes por proveniência; medir custo e ambiguidade sem presumir independência.


### Reproduzir E-057

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/dependency_audit_v1/build_corpus.py
PYTHONPATH=src python data/dependency_audit_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_dependency_audit.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-dependency-audit e assess-dependency-audit. O relatório vincula 18 shards de replay por digest. Próximo E-058 / 0.2.38: planejamento prospectivo de auditorias de validade dos próprios marcadores de proveniência, com alternativas de comprometimento de canais, intervenções de contraste e análise da fronteira entre custo e identificabilidade; não pressupor cadeia infinita de referências confiáveis.


### Reproduzir E-058

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/provenance_integrity_v1/build_corpus.py
PYTHONPATH=src python data/provenance_integrity_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_provenance_integrity.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

O manual documenta prepare-provenance-integrity e assess-provenance-integrity, e o relatório vincula 18 arquivos de replay com digest. Próximo E-059 / 0.2.39: estudar identificabilidade sob falhas de premissas de contraste simultâneas e, em vez de acrescentar verificadores indefinidamente, explicitar limites adversariais e planejar conclusões parciais invariantes com orçamento de incerteza.

### Reproduzir E-059

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/adversarial_certification_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_certification_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_certification.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

A interface prepare-adversarial-certification/assess-adversarial-certification requer envelope selado e vinculado ao cronograma E-058. Cada propriedade tem testemunhas de menor custo para os dois valores e fronteira 0..limite. Custo de falha não é custo de aquisição; empate e conflito são distintos de certificação. Próximo E-060 / 0.2.40: planejar prospectivamente experimentos que maximizem a separação de propriedades sob orçamento adversarial e comparar, a custo limitado, a cobertura robusta com E-059. Manter o envelope explícito e incluir impossibilidade de ganho.

### Reproduzir E-060

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/adversarial_design_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_design.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Prepare/assess-adversarial-design vinculam uma extensão prospectiva de E-059 e estratégia de aquisição. Fronteiras para o desenho robusto e sem falhas de premissas, pares não separados com palavras comuns e dois conjuntos de falhas. Limite de falha fixado e aquisição adicional comparável; sinais novos têm cota local zero fora dos grupos declarados. Próximo E-061 / 0.2.41: avaliar a estabilidade do desenho e da certificação diante de envelopes rivais de dependência/falha comum dos novos caminhos, mantendo custo e expondo impossibilidades.

### Reproduzir E-061

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/structural_robustness_v1/build_corpus.py
PYTHONPATH=src python data/structural_robustness_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_structural_robustness.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Prepare/assess-structural-robustness vinculam catálogo de estruturas e estratégia antes de observar. Testam a união de modelos e distinguem a certificação contingente de uma propriedade da certificação sobre todas as estruturas ativas. Próximo E-062 / 0.2.42: medir a margem de refutação sob limites de falha mais severos em todas as estruturas rivais e estudar uma guarda prospectiva de abstenção seletiva, sem transformar um limite assumido em fato físico.

### Reproduzir E-062

Na raiz athenas-zero:

~~~bash
PYTHONPATH=src python data/failure_sensitivity_v1/build_corpus.py
PYTHONPATH=src python data/failure_sensitivity_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_failure_sensitivity.py
PYTHONPATH=src python -m unittest discover -s tests
~~~

Prepare/assess-failure-sensitivity selam uma política vinculada ao cronograma E-061 e analisam o mesmo prefixo de observações binárias. O horizonte de falha (máximo 6) não muda a aquisição, grupos, cotas ou base. Cada certificado recebe contramodelo de custo mínimo no horizonte, ou margem inferior censurada. A guarda só retém certificados nominais, jamais libera novos certificados sob relaxação. Ausência de erro simulada não autoriza promoção. Próximo E-063 / 0.2.43: redesenho prospectivo de aquisição voltado à margem sob guarda mais severa, comparando cobertura a custo igual sem reduzir a guarda.
