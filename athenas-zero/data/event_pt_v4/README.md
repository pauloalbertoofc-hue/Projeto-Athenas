# E-020 — Modalidade ao longo do segmento

Corpus sintético original, com 1.296 eventos principais: 48 famílias nominais × 27 entradas (3 efeitos × 9 variantes). Cada efeito possui descrição finita, infinitiva, intenção prefixal, atribuição em três posições e incerteza em três posições. A mesma ressalva é deslocada para início, depois do primeiro verbo ou final do segmento. As formas parentéticas usam a convenção sem pontuação do contrato; não são representativas de português livre. O infinitivo nu continua elegível só por convenção operacional.

| Partição | Famílias | Eventos | Suportados | Sequências (suportadas) |
|---|---:|---:|---:|---:|
| Treino | 12 | 324 | 72 | — |
| Validação | 8 | 216 | 48 | 144 (88) |
| Calibração do evento | 8 | 216 | 48 | — |
| Calibração da sequência | 8 | 216 | 48 | 144 (88) |
| Teste | 12 | 324 | 72 | 216 (132) |

Também: 24 casos diagnósticos com ressalvas simultâneas prefixais e sufixais, todos não suportados, sem gabarito obrigatório de uma única classe modal. Total de 504 sequências principais. São descrições hipotéticas em slots fixos; a composição é definida pelo contrato anterior, não pelo gerador de pesos.

## Controles de distribuição

- O gerador reutiliza construções de verbo/efeito E-018, jamais consulta modelo ou parser para criar gabarito. Expressões completas normalizadas por aridade não se repetem no histórico E-011–019, aliases ou novas partições; grupos nominais e formas exatas de marcador também são exclusivos por partição principal.
- Famílias de raiz são declaradas por construção, não por algoritmo linguístico. No evento-calibração há raízes inéditas de treino (cogitar, pelos, presumir). No teste, quatro grupos nominais (um por predicado) usam famílias de raiz ausentes de todo o desenvolvimento E-020: almejar, consoante, hipótese. Os demais grupos têm raízes vistas em treino com novas formas. A classificação de novidade diz respeito ao gate E-020; não garante ausência de fragmentos no backbone histórico.
- Teste: 108 OOD prefixais, 72 internos, 72 sufixais; 84 nas famílias inéditas, 168 nas vistas. O grupo de colisão lexical (24 afirmados de quatro famílias) usa substantivos associados a relatos/hipóteses, não necessariamente os marcadores exatos, para verificar perda de cobertura. O estrato é diagnóstico.
- Sequências têm 132 suportadas e 84 OOD no teste, com 36 prefixais, 24 internas, 24 sufixais. Os componentes vêm do mesmo split ou de âncoras declaradas no treino histórico. As trilhas se constroem por efeito explícito, ordem e negação.
- O stress empilhado reaproveita as 12 famílias de teste, não entra em treino, validação ou calibração e não representa escopo aninhado geral. Tem duas ressalvas, uma no início e uma no fim de cada forma finita ativa. Anotar como mixed é deliberado: este diagnóstico mede recusa, não argmax de uma modalidade.
- Corpus sintético dependente por grupo, templates conhecidos e gramática curta. Não contém perguntas, sujeitos diferentes, discurso indireto livre, ironia, verdade factual, escopo aninhado arbitrário nem operações externas. Zero erro amostral não é garantia universal.

## Reprodução

Na raiz athenas-zero com PYTHONPATH=src:
```sh
python data/event_pt_v4/build_corpus.py
python experiments/train_scope.py
```
O segundo comando reexecuta 12 treinos, calibra com limites globais e por estrato, e compara quatro checkpoints e três relatórios byte a byte. --write-report regenera somente E-020. Backbone E-018 e revisor E-019 permanecem congelados. O relatório contém matrizes de confusão, grades resumidas, métricas de posição/raiz, massa de atenção e hashes; os casos armazenam decisões, scores modais por modelo e pesos de atenção do diagnóstico.
