# E-016 — Corpus temporal sintético (v1)

200 descrições sintéticas originais, sem pessoas reais, fatos externos ou dados pessoais. A gramática e o contrato de eventos foram definidos antes da elaboração e execução das combinações. O gerador de cenários `build_corpus.py` não importa o interpretador nem consulta o contrato para obter gabaritos: utiliza estados e ordem cronológica especificados na autoria dos exemplos e combinações de eventos. Reproduzir com `python data/temporal_pt_v1/build_corpus.py` a partir de qualquer diretório (sobrescreve este corpus). O relatório E-016 registra seu SHA-256.

| Partição | Cenários | Grupos | Dentro do contrato | Fora do contrato | Positivos semânticos |
|---|---:|---:|---:|---:|---:|
| Desenvolvimento | 64 | 32 | 56 | 8 | 32 |
| Teste | 136 | 80 | 88 | 48 | 64 |

O teste contém 56 grupos de pares e 24 pares contrastivos com as mesmas palavras (incluindo multiplicidades), mesmo estado inicial e alvos positivos distintos. Os 48 fora do contrato incluem 16 paráfrases de intenção positiva anotada que o contrato não reconhece; são lacunas lexicais, não acertos semânticos. Os outros 32 não sustentam um conjunto positivo na tarefa. Os 72 conjuntos sem alvo positivo incluem também casos interpretáveis com estado inativo ou desconhecido. Não confundir essas categorias.

**Campos:** id, split, group, family, arity, text, initial (hipótese inicial ou objeto vazio), expected_terminal (mapa completo de estados, ou null para texto fora da gramática), expected_order (índices da ordem cronológica no texto ou null), semantic_labels (conjunto positivo esperado pela autoria, independentemente da cobertura gramatical). A mesma frase com estados iniciais distintos é uma condição experimental diferente dentro do mesmo split/grupo. Não há duplicatas de entrada completa, grupos ou textos normalizados cruzando partições, nem frases normalizadas reutilizadas dos corpora E-013/014/015 na mesma aridade.

O teste é retido para a avaliação desta implementação, não representa amostra de língua portuguesa livre; foi escrito para o domínio e a gramática proposta, com famílias de construções compartilhadas e aliases já declarados. Os resultados verificam composição dentro de um contrato conhecido; não medem aprendizagem de linguagem. Não houve treino, seleção de pesos ou calibração em E-016. Uma vez publicado, nenhum split é teste cego para futuras versões. Parâmetros anteriores permanecem congelados.
