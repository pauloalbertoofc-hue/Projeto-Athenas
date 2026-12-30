# E-043 — corpus sintético de robustez em duas fases

[Protocolo prefixado](PROTOCOL.md). 192 novos mundos, 96 na calibração e 96 no teste (sementes 8341201/9534103), 64 representáveis, 16 externos declarados, 16 externos não modelados por divisão. Gerador de E-042 preservado por desenho, novos sorteios; 4 discovery, 7 validation, 5 reserved, três padrões externos (um com curinga parcial), custos 1–5, orçamento 8. O gerador salva discovery limpa; avaliador inverte o primeiro ID discovery ou os dois primeiros em contraprovas antes de gerar a proposta. As respostas validation de estresse são invertidas causalmente após a recomendação, nunca usadas na geração. 

Quatro cenários (limpo, um erro discovery, um erro validation, ambos) e quatro políticas fatoriais (cotas 0/0, 0/1, 1/0, 1/1), todas minimax com a mesma guarda. Comparar E-040/E-042 congelados e E-043. Adicionalmente, 16 known_base por divisão com dois erros numa única fase e curinga total no cenário ambos. 3.168 trajetórias principais/adversariais. Cada proposta e design preparados antes de abrir outcomes; verdade completa lida após todas trajetórias.

- `cases_{calibration,test}.json`: contrato, discovery limpa, padrões/custos/orçamento.
- `outcomes_{calibration,test}.json`: simulador de validation, apenas resposta solicitada utilizada.
- `references_{calibration,test}.json`: tabelas verdadeiras completas, exclusivamente pontuação offline.
- [Relatório](../../experiments/results/joint_induction_v1.json), detalhes por família em `experiments/results/joint_induction_{split}_{family}_v1.json`.

```bash
export PYTHONPATH=src
python data/joint_induction_v1/build_corpus.py
python experiments/evaluate_joint_induction.py
```

O avaliador verifica relatórios/artefatos por igualdade; use `--write-report` apenas para regeneração explícita. Dados inteiramente sintéticos, não estimativa de realidade. A guarda externa representa somente projeções validation, não resolve cobertura discovery. Não promover hipótese a fato; observar perda de verdade quando uma cota é excedida, grande ambiguidade com cotas conjuntas e falta de singleton correto no orçamento estudado.
