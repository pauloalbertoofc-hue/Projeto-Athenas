# Corpus contrastivo E-015 — português brasileiro

236 frases sintéticas originais, elaboradas para estudar relação vigente e contrastes de estado/ordem temporal. Não foram extraídas de textos de terceiros. Não incluem fatos reais, dados pessoais ou exemplos de conversação geral. As entidades aparecem apenas como slots fornecidos externamente. Rótulo vazio denota relação fora do contrato, não prova negativa.

| Partição | Frases | Grupos | Pares | Suportadas | Fora do contrato |
|---|---:|---:|---:|---:|---:|
| Treino novo | 64 | 36 | 28 | 32 | 32 |
| Validação | 40 | 24 | 16 | 20 | 20 |
| Calibração | 56 | 32 | 24 | 28 | 28 |
| Teste retido | 76 | 44 | 32 | 38 | 38 |

Cada registro tem id, split, group, pair (null se avulso), arity, phrase e labels. Pares contrastivos têm a mesma aridade e grupo e uma expressão suportada, outra não. O teste inclui seis expressões multirrótulo e oito pares com colisão de features não ordenadas. Não há duplicatas normalizadas (frase + aridade) entre E-013, E-014 e E-015.

Somente as 168 linhas de treino históricas mais as 64 novas podem ajustar os pesos e construir o vocabulário. A validação seleciona épocas, sementes e ordem; a calibração decide limiares; o teste não define parâmetros. Uma vez publicado, este teste também deixa de ser cego para versões futuras. O proponente v2 é congelado; crítico e proponente compartilham parte dos dados e rótulos, portanto seus erros podem ser correlacionados. Esta amostra pequena e artificial não representa uma população de falantes ou textos reais. Não extrapolar métricas para português livre ou conhecimento factual.
