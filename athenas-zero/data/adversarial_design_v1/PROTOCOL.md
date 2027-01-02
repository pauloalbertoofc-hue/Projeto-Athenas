# E-060 — Desenho experimental adversarialmente robusto

## Hipótese
E-059 elimina erros cobertos ao custo de grande abstenção. Investigar se sinais prospectivos que seguem caminhos declarados diferentes recuperam certificações com o mesmo custo adicional das repetições. Não diminuir o limite de falhas, não alterar medições anteriores, não supor uma validação física da independência.

## Modelo
Fixar E-059 (contrato, política E-058 contrast_optimal, envelope) e extensão/política seladas antes da observação. Catálogo de até 12 leituras binárias adicionais (réplica de assinatura topológica ou desafio com bit esperado, perfil de exposição por C explicitamente declarado). Grupos extras até seis, 14 grupos ao todo; cada candidato tem pelo menos um grupo, antigo ou novo; grupos podem compartilhar alvos. Cota local dos novos sinais fora de alvos cobertos é zero (hipótese explícita e forte); cotas de E-059 preservadas. Limite de falha prefixado de 0–3 unidades de custo. Pontos, controles e verificações de base não mudam. Extensão pode declarar novas alternativas de falha, jamais apagar anteriores.

Cada hipótese D,C tem palavra prevista. Dois mundos podem postular conjuntos diferentes de falhas Fa,Fb, cada um dentro do limite. Para sinais selecionados, existe palavra comum se, após remover a união das duas coberturas, diferenças nas faixas antigas não excedem 2k e não há nenhuma diferença nas novas leituras. Prova: as diferenças não cobertas em cada faixa podem ser distribuídas entre os dois orçamentos locais; nas cobertas basta escolher bit conforme o lado não apagado. A condição é necessária por desigualdade triangular. Enumerar todos os subconjuntos de aquisição até orçamento, maximizar pares D/C que discordam na presença de dependência/comprometimento, depois todos os pares separados, menor custo e ordem de IDs. Fronteira lexicográfica de custo; pares não separados têm testemunhas concretas de palavra comum e duas falhas admissíveis. Comparadores: base_only, ordinary_fixed, zero_failure_optimal (seleciona ignorando falhas de premissas, avalia com falhas), robust_optimal. Não é otimização direta de B/R ou de taxa de acerto.

Replay com cronograma prefixado; as leituras novas são de validação após E-059. Para D,C buscar falha mínima dentro do limite com discrepâncias residuais admissíveis e replay de B/R/tabelas E-056. Quatro propriedades certificadas só no terminal não vazio com universalidade; conflito e ambiguidade explícitos. Não usar reserva, aquisição real, promoção nem inferir causa física. Base_only deve reproduzir o orçamento fixado E-059.

## Experimento
18 mundos da mesma família sintética, sementes 10602027/20602027, 2 e 4 mundos por tamanho 2–4. Quatro réplicas ordinárias (duas por fase de alvo) expostas a grupos antigos. Oito alternativas em quatro grupos adicionais, duas por grupo: réplica com exposição C vazia e desafio com exposição prefixada a flip_primary/flip_both. Custo 1 por leitura, limite adicional 4, falhas 2 (não reduzido). Caminhos adicionais podem falhar sob os grupos novos, não são fisicamente validados. Candidatos têm palavras potenciais compartilhadas entre estratégias. Regimes E-059 com sementes novas, mais duas falhas em caminhos novos, uma mista acima do limite, uma nova falha e inversão comum não modelada de todos os caminhos diversos. Rótulos separados. Verificar independentemente por enumeração de palavras de erro e interseção de conjuntos de respostas, fronteira de todos os subconjuntos e testemunhas, replays por tabela de B/R e subconjuntos diretos, equivalência E-059 sem aquisições. Comparar custo, separação, certificações, abstenção e conflitos dentro/fora da cobertura de falha; não generalizar frequência sintética para o mundo.

## Reproduzir
```sh
PYTHONPATH=src python data/adversarial_design_v1/build_corpus.py
PYTHONPATH=src python data/adversarial_design_v1/build_example.py
PYTHONPATH=src python experiments/evaluate_adversarial_design.py
PYTHONPATH=src python -m unittest discover -s tests
```
