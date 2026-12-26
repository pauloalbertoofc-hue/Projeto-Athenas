# E-023 — Contexto local, ambiguidade lexical e lattice

`sentences.json` contém 768 sentenças artificiais em português controlado, com ID, grupo, partição, texto, spans anotados, conjunto ordenado de assinaturas, indicador de controle declarado e família de topologia. O gerador usa somente o renderizador de especificações E-022, não o parser ou o modelo. O teste inclui grupos de novas estruturas, sem seleção a partir do modelo.

| Partição | Únicas | Ambíguas | OOD | Total |
|---|---:|---:|---:|---:|
| Treino | 86 | 85 | 48 | 219 |
| Validação | 58 | 57 | 32 | 147 |
| Calibração | 58 | 57 | 32 | 147 |
| Teste | 98 | 109 | 48 | 255 |

As famílias usam novos nomes de locais, descrições de eventos e variantes de marcadores construídas por partição. O gerador e o treinador verificam integridade de grupos, textos e formas anotadas não declaradas entre partições. Formas não declaradas não aparecem como spans positivos do corpus E-022; morfemas e padrões se repetem, não se afirma ineditismo em todos os experimentos históricos. Há três controles declarados por partição. O teste contém 12 famílias lexicais + controle; 36 casos de topologia `novel` (condição aninhada, prefixo sobre condição/sequência, prefixo no antecedente sequencial) não presentes em treino, validação ou calibração. Frases de uma família são correlacionadas.

Contrastes:
- operador de intenção antes de evento versus o mesmo verbo inicial de descrição atômica de atividade;
- registro de relato como átomo ou relato aplicado a uma proposição, licenciado artificialmente em duas superfícies por família;
- variante de “conjecturar que” com dois papéis operacionais (relato e possibilidade) no mesmo intervalo; não se afirma equivalência semântica em português livre;
- ambiguidade estrutural de associação;
- OOD de folha artificial, separador ausente, conector final e marcador inválido.

Os spans [i,j) são intervalos de palavras, não offsets de caracteres. A anotação é a união de spans de todas as árvores admissíveis e permite mais de um papel por intervalo. O oráculo de spans/papéis deve reproduzir exatamente as assinaturas em todas as partições. O gold é **operacional**, não intenção humana real. Algumas descrições e nomes artificiais não são português natural. O reconhecedor não prediz aridade, efeito, verdade ou predicado.

Cada ocorrência de candidato de até oito palavras sem conector tem alvo: distribuição uniforme entre papéis positivos daquele intervalo, ou rejeição se nenhum. Treino preserva 502 ocorrências positivas (24 multi-rótulo) e amostra deterministicamente 1.004 de 6.669 rejeições; validação 338 positivas e 4.647 rejeições, sem amostragem. Duas arquiteturas compartilham features locais subword e quota lexical; uma inclui até duas palavras externas por lado. A lattice pode manter mais de um rótulo por span; não força ranking de árvore, e limites do chart descartam a floresta.

**Resultado de calibração:** nenhuma configuração aprendida respeitou simultaneamente os tetos de 10% em risco de conjunto, falsa unicidade e OOD. Os quatro checkpoints publicados ativam somente aliases declarados. Os diagnósticos pós-análise escolhem maior cobertura exata apenas na calibração, sem restrições de risco, e são explicitamente **não promovidos**. Não contornem a recusa ou interpretem tais propostas como estados.

Reprodução (na raiz athenas-zero, `PYTHONPATH=src`):
~~~sh
python data/context_scope_pt_v1/build_corpus.py
python experiments/train_context_scope.py
python -m unittest discover -s tests
~~~
