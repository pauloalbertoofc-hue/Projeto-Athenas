# ATHENAS ZERO — Registro de pesquisa, objetivos e evolução

**Edição:** 1.5 · **Data de abertura:** 25/12/2026 · **Última atualização:** 25/12/2026  
**Natureza:** documento vivo de pesquisa e desenvolvimento · **Estado:** memória simbólica e inferência baseada em regras 0.0.5 validadas em grafos sintéticos  
**Documento complementar:** [Apostila de fundamentos e engenharia de IA](APOSTILA.md)

## 1. Visão e finalidade

Athenas Zero é uma investigação experimental destinada à construção de uma inteligência artificial própria, modular e progressivamente capaz de aprender, representar conhecimento, raciocinar e compreender e produzir linguagem. O projeto não parte de um modelo neural comercial ou pré-treinado, nem pressupõe que uma arquitetura modular, por si só, gere inteligência generalista.

O propósito é duplo: formar competência científica e profissional em engenharia de IA e produzir experimentos tecnicamente verificáveis. O valor de um resultado não depende de igualar plataformas comerciais. Uma hipótese refutada, quando bem registrada, também constitui resultado de pesquisa.

### Objetivos
- **O-01 — Independência:** criar e treinar os modelos do projeto a partir de parâmetros inicializados por nós, sem utilizar modelos existentes, pesos pré-treinados ou APIs de IA como componentes de execução.
- **O-02 — Matemática:** compreender e implementar os mecanismos que sustentam aprendizagem, inferência, atenção e representação.
- **O-03 — Linguagem:** investigar um modelo próprio, inicialmente pequeno e de domínio limitado, capaz de aprender regularidades textuais e produzir sequências.
- **O-04 — Raciocínio:** integrar mecanismos lógicos, probabilísticos e aprendidos, medindo quando cada abordagem resolve ou falha.
- **O-05 — Qualidade intelectual:** distinguir objetivos, restrições e liberdade criativa; desenvolver crítica que detecte falhas reais sem confundir rigor com obstinação.
- **O-06 — Engenharia:** manter módulos testáveis, interfaces explícitas, versões reproduzíveis, dados documentados e avaliação de custo computacional.
- **O-07 — Educação:** acompanhar cada implementação de fundamentação matemática, exemplos, explicação do código e avaliação de aprendizado.
- **O-08 — Futuro:** investigar capacidades mais amplas de conversação, criação e colaboração quando houver evidência de que o núcleo individual as sustenta.

## 2. Princípios e fronteiras

| ID | Princípio | Consequência verificável |
|---|---|---|
| P-01 | Sem modelos de terceiros | Nenhum checkpoint, embedding pronto, tokenizador treinado externamente ou serviço de inferência terceirizado integrado ao produto. |
| P-02 | Ferramentas não são modelos | Python, NumPy, PyTorch, bibliotecas de álgebra e drivers são admissíveis; seus componentes devem ser declarados. Pesos e artefatos aprendidos do produto devem nascer do treinamento próprio. |
| P-03 | A dificuldade é objeto de estudo | Não substituir um experimento fundamental por uma solução pronta sem registrar a decisão e compreender o mecanismo substituído. |
| P-04 | Unidade antes da multiplicidade | A Athenas Zero deve conseguir executar tarefas diretamente. SubIAs, administração e integração com VARYNTH ficam fora da fase inicial. |
| P-05 | Evidência antes do anúncio | Toda capacidade anunciada deve possuir protocolo, métricas, resultados e limitações. Uma demonstração selecionada não basta. |
| P-06 | Preservação do legado | Não sobrescrever nem confundir a implementação antiga com os novos experimentos. |
| P-07 | Segurança e responsabilidade | Ferramentas externas futuramente exigirão permissões explícitas, isolamento, limites de recursos e confirmação para ações sensíveis. Dados pessoais e segredos não entram no repositório público. |
| P-08 | Revisão crítica | Corrigir erros, responder a contraexemplos e retirar objeções refutadas. Julgar resultados por critérios anteriores à execução, não por preferência estética. |

Modelos externos podem ser consultados, fora da Athenas, como auxiliares de programação e discussão, mas não constituem a inteligência executada pelo sistema. Dados de treinamento precisam de origem, licença e separação entre treino, validação e teste; não se presume autorização de uso de textos disponíveis na internet. Arquiteturas publicadas podem ser estudadas e implementadas a partir dos fundamentos. A proibição de modelos existentes não significa proibição de conceitos matemáticos ou algoritmos conhecidos.

## 3. Hipóteses científicas

| ID | Hipótese | Experimento previsto | Critério inicial |
|---|---|---|---|
| H-01 | Um mecanismo próprio de diferenciação e atualização de parâmetros pode aprender funções simples. | Regressão linear em dados sintéticos e comparação com solução analítica. | Perda decrescente e erro dentro de tolerância predefinida. |
| H-02 | Uma camada não linear adicional torna possível aprender relações que um classificador linear não resolve. | Comparar perceptron e rede multicamadas no XOR. | Rede multicamadas classifica os quatro casos; baseline linear não o faz simultaneamente. |
| H-03 | Um modelo sequencial próprio aprende regularidades de um corpus além de frequências marginais. | Comparar unigramas, bigramas e pequeno modelo neural com mesma divisão de dados. | Melhoria na entropia cruzada de teste, não apenas no treino. |
| H-04 | Um módulo simbólico pode melhorar tarefas que exigem regras explícitas. | Avaliação de inferência com e sem o módulo lógico. | Aumento mensurável da exatidão em tarefas previamente definidas, com análise de custo. |
| H-05 | Uma etapa crítica explícita pode detectar omissões e contradições sem prejudicar excessivamente respostas corretas. | Testes pareados com e sem revisão em conjunto oculto ao desenvolvimento. | Redução de erros e registro da taxa de falsos alertas e latência. |
| H-06 | Separar continuidade estilística de reinvenção conceitual melhora o atendimento de instruções compostas. | Tarefas literárias e de projeto com duas entregas independentes e rubrica humana. | Cobertura das entregas, fidelidade às restrições e novidade avaliadas separadamente. |

**Estado das hipóteses (0.0.5):** H-01 obteve suporte em regressão sintética (E-003); H-02, no ajuste exploratório da tabela XOR (E-004), com falhas próximas à fronteira da extensão contínua; H-04 obteve suporte no componente simbólico isolado: a inferência baseada em regras superou a recuperação de fatos sem regras em grafos sintéticos (E-005). A hipótese de benefício da sua integração com um modelo neural permanece em aberto, assim como H-03, H-05 e H-06. Nenhuma conclusão sobre capacidade generalista pode ser inferida desses experimentos.

## 4. Arquitetura de investigação (proposta sujeita a evidências)

```mermaid
flowchart TD
    I[Entrada e requisitos] --> R[Representação da entrada]
    R --> C[Núcleo cognitivo experimental]
    C <--> M[Memória e conhecimento]
    C <--> L[Aprendizado por modelos próprios]
    C <--> S[Inferência simbólica e probabilística]
    C --> V[Verificação de requisitos, consistência e incerteza]
    V --> O[Saída]
    V -->|falha identificada| C
    E[Instrumentação e avaliação] -.-> C
    E -.-> V
```

O núcleo cognitivo integrado do diagrama ainda não está implementado; existem a fundação numérica, redes densas próprias com retropropagação e, em 0.0.5, uma memória de fatos e regras com inferência local, independente do módulo neural. O diagrama representa fronteiras investigáveis, não uma promessa de desempenho. Um módulo é um componente com contrato de entrada e saída, não necessariamente uma inteligência separada. A crítica inicialmente pode ser algorítmica (checagem de requisitos e regras) e mais tarde aprendida; ambas precisam ser avaliadas.

## 5. Plano de versões da fase Zero

| Marco | Entrega | Aceitação mínima | Situação |
|---|---|---|---|
| 0.0.0 | Carta científica e material didático | Documentos no Git; escopo, objetivos e critérios explícitos | Concluído (documental) |
| 0.0.1 | Núcleo numérico e testes | Vetores, matrizes, operações dimensionais, casos inválidos, tolerância de ponto flutuante; testes executados | Concluído: 44 testes aprovados |
| 0.0.2 | Neurônio artificial e ativações | Soma ponderada, derivadas, sigmoid estável, ReLU, testes em extremos e exemplos calculados à mão | Concluído: 81 testes e 67 verificações de derivada aprovados |
| 0.0.3 | Aprendizado por gradiente | Regressão, perda definida, gradiente analítico verificado por diferenças finitas, curvas de erro | Concluído: 116 testes, 24 verificações de gradiente da perda e H-01 apoiada no experimento delimitado |
| 0.0.4 | Rede multicamadas própria | Retropropagação, XOR, avaliação em exemplos distintos; pesos iniciados do zero | Concluído: 143 testes; 64 verificações de gradiente; XOR 4/4 em cinco sementes |
| 0.0.5 | Memória e inferência | Fatos com origem, regras, dedução, contradições, recuperação e abstenção quando faltar fundamento | Concluído: 180 testes, 756/756 consultas sintéticas, persistência JSON |
| 0.0.6 | Representação linguística | Corpus licenciado, divisão de dados, tokenizador próprio, baselines probabilísticos | Planejado |
| 0.0.7 | Modelo neural de linguagem | Treino do zero, causalidade na predição, perdas de validação e teste, amostras e falhas registradas | Planejado |
| 0.0.8 | Atenção e Transformer pequeno | Implementação e teste de máscara causal, atenção, dimensões, estabilidade e comparação com baseline | Planejado |
| 0.0.9 | Integração experimental | Tarefas delimitadas, interfaces entre módulos, comparação por ablação e revisão de riscos | Planejado |
| 0.1.0 | Protótipo de pesquisa | Conjunto de capacidades demonstradas, relatório reproduzível e limites explícitos; não equivale a uma IA generalista | Meta condicional |

Sequência proposta; marcos podem ser revistos sem apagar o histórico. O número não significa que a funcionalidade já exista.

### Trabalho realizado: 0.0.1

- [x] Criar o núcleo novo em diretório próprio, sem modificar o ZIP legado.
- [x] Registrar ambiente Python, versões e instruções de reprodução.
- [x] Implementar operações de vetores e matrizes primeiro sem framework de ML.
- [x] Testar dimensões, operandos vazios, casos normais e precisão aproximada.
- [x] Medir desempenho em CPU; a comparação com NumPy fica como extensão posterior.
- [x] Explicar a implementação na apostila (Laboratório 0.0.1).
- [x] Registrar comandos reais, resultados e limitações.

### Trabalho realizado: 0.0.2 — Neurônio e funções de ativação

- [x] Construir neurônio com as operações de vetor já implementadas.
- [x] Implementar identidade, sigmoid estável, tanh e ReLU com derivadas explícitas e documentar a convenção em zero.
- [x] Distinguir parâmetros fixos, entrada e saída; nenhuma atualização de parâmetros.
- [x] Validar cálculos manuais, valores extremos, precisão aproximada e derivadas por diferenças finitas nos pontos diferenciáveis.
- [x] Registrar resultados e adicionar o Laboratório 0.0.2 à apostila.

### Trabalho realizado: 0.0.3 — Aprendizado por gradiente

- [x] Implementar perdas quadráticas e derivadas da perda em relação à previsão.
- [x] Compor essas derivadas com as sensibilidades do neurônio pela regra da cadeia.
- [x] Implementar atualização simultânea de parâmetros com taxa de aprendizado explícita.
- [x] Demonstrar regressão em dados sintéticos exatos e ruidosos com referência analítica; medir perda e testar pontos não utilizados no treino.
- [x] Comparar com mínimos quadrados, verificar gradientes por diferenças finitas e observar divergência em taxa excessiva.
- [x] Atualizar os dois documentos com resultados e laboratório.

### Trabalho realizado: 0.0.4 — Rede multicamadas própria

- [x] Implementar camadas densas, composição de funções, dimensões e armazenamento de intermediários.
- [x] Derivar e implementar gradientes por camada e por lote manualmente.
- [x] Inicializar parâmetros próprios com semente explícita e quebra de simetria.
- [x] Verificar gradientes da rede por diferenças finitas.
- [x] Comparar um neurônio e uma pequena rede não linear no XOR (H-02); medir as cinco inicializações e sondar a extensão contínua explicitamente definida.
- [x] Documentar testes, limitações e critérios de aceitação.

### Trabalho realizado: 0.0.5 — Memória e inferência

- [x] Definir fatos, relações, procedência, regras e estado desconhecido.
- [x] Construir persistência JSON local e busca por padrões simbólicos, sem embeddings.
- [x] Implementar inferência por encadeamento progressivo, explicação das deduções e contradições explícitas.
- [x] Validar deduções, cadeias finitas, ciclos, conflitos, ausência de evidência, imutabilidade e limites.
- [x] Comparar recuperação isolada e dedução com referência de busca em grafo independente.
- [x] Atualizar apostila e registro de evolução.

### Próximo trabalho: 0.0.6 — Representação linguística

- [ ] Formalizar corpus próprio ou licenciado, com manifesto (origem, licença, versão e divisões).
- [ ] Estudar Unicode, segmentação, vocabulário, IDs, marcadores especiais e reversibilidade.
- [ ] Desenvolver tokenizador próprio, inicialmente por caracteres ou bytes, e investigar uma pequena alternativa de subpalavras aprendida exclusivamente no treino.
- [ ] Construir baselines probabilísticos de unigramas e bigramas, incluindo tratamento de tokens não vistos.
- [ ] Medir entropia cruzada/perplexidade em textos mantidos fora do treino e registrar limitações de comparação.
- [ ] Testar contratos, prevenção de vazamento de dados e persistência do vocabulário; atualizar documentos.

## 6. Protocolo de execução e aprendizado

Cada ciclo deverá obedecer a esta ordem:

1. **Definição:** problema, objetivos independentes, restrições inegociáveis, o que está livre para criação.
2. **Teoria:** conceitos, equações, hipóteses, exemplos manuais, pré-requisitos.
3. **Alternativas:** propor pelo menos uma alternativa relevante quando houver uma decisão arquitetônica; explicitar a razão da escolha.
4. **Implementação:** registrar caminho, interfaces e dependências. Desenvolver a solução e não apenas um esqueleto.
5. **Teste:** baseline, dados, semente, métricas, casos adversariais, execução e evidência.
6. **Revisão:** inconsistências, omissões, falhas de generalização, riscos, possíveis simplificações e melhorias. Distinguir falhas constatadas de hipóteses.
7. **Disseminação:** atualizar documentação e apostila; explicar o código e as decisões para o estudante. Incluir um desafio de compreensão que não dependa de copiar uma fórmula.
8. **Decisão:** concluir, refinar, interromper o experimento ou retornar à fundamentação. Não declarar sucesso a partir de testes não executados.

### Critério de conclusão (Definition of Done)

- Código versionado e executável; sem dependências proibidas.
- Instruções e ambiente suficientes para reprodução.
- Testes relevantes executados e resultados informados (incluindo erros).
- Métricas comparadas a um baseline adequado, quando aplicável.
- Explicação de teoria, código e limitações atualizada.
- Requisitos obrigatórios atendidos; pendências explicitadas.
- Nenhum segredo, dado pessoal ou corpus sem licença publicado.
- Versão e referência do commit ou experimento registradas.

## 7. Registros permanentes

### 7.1 Histórico de decisões

| ID | Data | Decisão | Razão | Estado |
|---|---|---|---|---|
| D-001 | 25/12/2026 | Iniciar Athenas Zero, independente da antiga versão | Formar núcleo científico sem herdar decisões de orquestração | Estabelecida |
| D-002 | 25/12/2026 | Não usar modelos existentes ou pré-treinados | Independência e aprendizado dos mecanismos | Estabelecida |
| D-003 | 25/12/2026 | Priorizar inteligência individual, não SubIAs | Coordenação não substitui capacidades próprias | Estabelecida |
| D-004 | 25/12/2026 | Adotar ciclos teórico-práticos com implementação assistida e explicações | Formação profissional e rigor científico | Estabelecida |
| D-005 | 25/12/2026 | Usar Python no laboratório inicial; introduzir bibliotecas de cálculo depois dos mecanismos fundamentais | Didática, testabilidade e eficiência progressiva | Proposta técnica inicial |
| D-006 | 25/12/2026 | Preservar arquivos existentes; criar documentação separada em `athenas-zero/docs/` | Evitar interferência na versão anterior | Adotada na organização inicial |
| D-007 | 25/12/2026 | Vetores e matrizes imutáveis, densos, não vazios, com valores reais finitos convertidos em float | Tornar contratos explícitos e impedir alterações acidentais | Implementada em 0.0.1 |
| D-008 | 25/12/2026 | Somatório com math.fsum e norma com math.hypot | Reduzir alguns erros por cancelamento e evitar quadrados intermediários extremos; ainda sujeitos à precisão finita | Implementada em 0.0.1 |
| D-009 | 25/12/2026 | Neurônio imutável, com API de avaliação intermediária e derivadas da saída explícitas | Separar inferência, sensibilidade e futura atualização dos parâmetros | Implementada em 0.0.2 |
| D-010 | 25/12/2026 | Ativações por enumeração e fórmulas de derivada sem cancelamento nas caudas | Contrato auditável, estabilidade numérica e transparência | Implementada em 0.0.2 |
| D-011 | 25/12/2026 | ReLU adota subgradiente zero no ponto não diferenciável | Convenção explícita; excluir esse ponto da comparação com derivada central | Implementada em 0.0.2 |
| D-012 | 25/12/2026 | Perdas quadrática e meia quadrática; objetivo é média das perdas individuais | Definir escala do gradiente, permitir comparação e interpretação manual | Implementada em 0.0.3 |
| D-013 | 25/12/2026 | Descida do gradiente em lote completo; estados imutáveis e atualização simultânea | Determinismo e rastreabilidade da regra de aprendizagem | Implementada em 0.0.3 |
| D-014 | 25/12/2026 | Regressão com referência fechada de mínimos quadrados, teste apartado e contraexemplo de taxa excessiva | Avaliar a aprendizagem e explicitar seu limite | Implementada em 0.0.3 |
| D-015 | 25/12/2026 | Camadas densas imutáveis, vetores-coluna e histórico intermediário de passagem direta | Compatibilidade com álgebra já implementada e retropropagação auditável | Implementada em 0.0.4 |
| D-016 | 25/12/2026 | Inicialização própria Glorot uniforme, He uniforme para ReLU; sementes explícitas | Quebrar simetria e controlar escala inicial | Implementada em 0.0.4 |
| D-017 | 25/12/2026 | Média de perdas sobre exemplos e coordenadas da saída; atualização simultânea | Definir sem ambiguidade a escala do gradiente multicamadas | Implementada em 0.0.4 |
| D-018 | 25/12/2026 | Protocolo exploratório XOR 2-4-1 contra 2-1, com extensão contínua explícita e resultados de fronteira | Distinguir ajuste da tabela booleana e generalização de uma regra adicional | Implementada em 0.0.4 |
| D-019 | 25/12/2026 | Literais assinados, constantes e variáveis explícitas, regras seguras sem símbolos funcionais | Garantir instâncias finitas e evitar inferência por ausência de evidência | Implementada em 0.0.5 |
| D-020 | 25/12/2026 | Encadeamento progressivo por rodadas síncronas, quatro estados de evidência e uma prova acíclica por consequência | Explicar deduções e preservar conflitos sem inferir conclusões arbitrárias | Implementada em 0.0.5 |
| D-021 | 25/12/2026 | Snapshots JSON versionados de fatos e regras; recomputar fecho; limites explícitos de rodadas, fatos e tentativas de casamento | Persistência auditável, privacidade por responsabilidade do chamador e abstenção diante de saturação incompleta | Implementada em 0.0.5 |

### 7.2 Diário de atualizações

| Data | Versão/etapa | Alteração | Evidência | Próximo passo |
|---|---|---|---|---|
| 25/12/2026 | 0.0.0 documental | Definição da visão, princípios, hipóteses, marcos, critérios e apostila inicial | Estes documentos no repositório | Iniciar experimento de operações vetoriais e testes |
| 25/12/2026 | 0.0.1 | Núcleo numérico em Python puro, testes, microbenchmark, README e atualização da apostila | 44 testes aprovados; benchmark executado (ver ficha E-001) | Neurônio artificial e ativações |
| 25/12/2026 | 0.0.2 | Neurônio, identidade/sigmoid/tanh/ReLU, derivadas da saída, testes e laboratório didático | 81 testes aprovados; 67/67 verificações analítico-numéricas (E-002) | Aprendizado por gradiente e regressão |
| 25/12/2026 | 0.0.3 | Perdas, gradiente médio, treinamento de neurônio, regressão exata e ruidosa | 116 testes aprovados, 24/24 verificações de gradiente da perda, critérios H-01 atingidos (E-003) | Rede multicamadas e retropropagação |
| 25/12/2026 | 0.0.4 | Camadas densas, inicialização própria, retropropagação e experimento repetido XOR | 143 testes aprovados; 64/64 verificações de gradiente; H-02 apoiada nos cinco casos exploratórios (E-004) | Memória e inferência |
| 25/12/2026 | 0.0.5 | Memória simbólica, fatos e regras assinados, prova, conflito, abstenção, persistência e limites | 180 testes aprovados; 756/756 consultas sintéticas; baseline 411/756; H-04 apoiada no módulo isolado (E-005) | Representação linguística |

**Observação histórica:** o marco 0.0.0 foi exclusivamente documental. Na versão 0.0.1 ainda não houve implementação neural, treinamento nem auditoria do ZIP legado.

### 7.2.1 Experimento E-001 — validação do núcleo numérico

- **Data e versão:** 25/12/2026, 0.0.1.
- **Pergunta:** conseguimos representar e operar sobre vetores e matrizes com contratos dimensionais, precisão finita e testes reproduzíveis sem um framework numérico?
- **Escopo:** [numerics.py](../src/athenas_zero/numerics.py), [test_numerics.py](../tests/test_numerics.py), [benchmark_numerics.py](../experiments/benchmark_numerics.py). A API é documentada no [README](../README.md).
- **Ambiente observado:** Python 3.12.16, Linux x86_64, 9 CPUs lógicas visíveis; execução local de referência, sem GPU nem dependências externas. Semente dos casos aleatórios e benchmark: 2026.
- **Baseline de correção:** resultados calculados à mão, identidades algébricas e casos determinísticos com inteiros pequenos; não é uma comparação de eficiência com NumPy.
- **Comandos executados**, a partir de `athenas-zero/`:

  ```bash
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/benchmark_numerics.py
  ```

- **Resultado observado:** 44 métodos de teste executados, 44 aprovados, 0 falhas e 0 erros (0,010 s na execução observada). Entre eles, 100 casos semeados de simetria/distributividade e 50 de composição matricial e transposição; esses casos integram os métodos de teste, não aumentam a contagem de 44.
- **Microbenchmark observado:** uma chamada de aquecimento antes de cada série; tempo de parede por operação com `time.perf_counter`, em milissegundos. Inclui criação e validação do objeto de saída quando aplicável.

| Operação | Repetições | Mediana (ms) | Mínimo (ms) | Máximo (ms) |
|---|---:|---:|---:|---:|
| Produto interno, n=100 | 15 | 0,006 | 0,006 | 0,073 |
| Produto interno, n=1.000 | 15 | 0,055 | 0,054 | 0,142 |
| Produto interno, n=10.000 | 15 | 0,638 | 0,562 | 0,841 |
| Produto matricial 8×8 | 7 | 0,065 | 0,063 | 0,068 |
| Produto matricial 16×16 | 7 | 0,390 | 0,371 | 0,572 |
| Produto matricial 32×32 | 7 | 2,674 | 2,438 | 3,203 |
| Produto matricial 64×64 | 7 | 18,428 | 17,801 | 18,854 |

**Interpretação:** o crescimento é coerente com o custo linear do produto interno e cúbico da multiplicação densa quadrada convencional, mas o microbenchmark não é prova da complexidade assintótica. Os tempos são deste ambiente, sujeitos a ruído de escalonamento. Não medimos memória nem comparamos com NumPy; não se conclui superioridade de desempenho. A validação de resultados finitos impede propagar alguns erros silenciosamente; não elimina arredondamento, subfluxo ou limitações de representação. O contrato rejeita matrizes vazias e operações com produtos intermediários não finitos, mesmo quando uma expressão em aritmética exata talvez tivesse um resultado finito.

**Decisão:** aceitar o marco de fundação 0.0.1; prosseguir para o neurônio. Nenhuma hipótese de capacidade de aprendizado ou linguagem foi validada nesta etapa. Os experimentos H-01 a H-06 permanecem pendentes.

**Matéria estudada:** [Capítulos 2–4 e Laboratório 0.0.1](APOSTILA.md#laboratório-001--a-fundação-numérica-da-athenas).

### 7.2.2 Experimento E-002 — neurônio e verificação de derivadas

- **Data e versão:** 25/12/2026, 0.0.2.
- **Pergunta:** o neurônio implementa corretamente a transformação afim, as ativações e as sensibilidades da saída, inclusive em situações de saturação e erro de dimensão?
- **Escopo:** [activations.py](../src/athenas_zero/activations.py), [neuron.py](../src/athenas_zero/neuron.py), [test_activations.py](../tests/test_activations.py), [test_neuron.py](../tests/test_neuron.py), [check_neuron_gradients.py](../experiments/check_neuron_gradients.py).
- **Ambiente observado:** Python 3.12.16, Linux x86_64, implementação CPU apenas com biblioteca padrão. Entradas do experimento determinísticas.
- **Procedimento:** exemplos manuais, teste de contratos, extremos de entrada, simetrias e monotonicidade; comparar as derivadas analíticas com diferenças finitas centrais de passo 0,00001 e tolerâncias relativa 1e-7 e absoluta 1e-9. Sete pontos para as funções suaves e seis para ReLU (zero excluído). Para o neurônio, duas configurações de viés, dois pesos, duas entradas e um viés por configuração, totalizando dez comparações por ativação.
- **Comandos executados a partir de `athenas-zero/`:**

  ```bash
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/check_neuron_gradients.py
  ```

- **Resultado observado:** 81 métodos de teste aprovados (44 anteriores e 37 novos), zero falhas, zero erros, 0,008 s na execução de referência. A tabela abaixo representa 67 comparações individuais executadas em um experimento separado, não 67 novos métodos unitários.

| Escopo | Comparações | Aprovadas | Maior erro absoluto |
|---|---:|---:|---:|
| Identidade, função | 7 | 7 | 3,786e-11 |
| Identidade, neurônio | 10 | 10 | 4,751e-12 |
| Sigmoid, função | 7 | 7 | 8,402e-12 |
| Sigmoid, neurônio | 10 | 10 | 6,541e-12 |
| Tanh, função | 7 | 7 | 3,333e-11 |
| Tanh, neurônio | 10 | 10 | 1,165e-11 |
| ReLU, função | 6 | 6 | 3,786e-11 |
| ReLU, neurônio | 10 | 10 | 4,751e-12 |
| **Total** | **67** | **67** | **3,786e-11** |

**Exemplo observado:** entradas (0,8; 0,4), pesos (0,6; −0,3), viés 0,1, sigmoid: pré-ativação 0,46000000; saída 0,613014176139; derivadas dos pesos (0,189782236793; 0,094891118397), do viés 0,237227795992 e das entradas (0,142336677595; −0,071168338797). As avaliações são puras: os parâmetros não são modificados.

**Interpretação e limites:** as verificações confirmam concordância numérica nos pontos e tolerâncias escolhidos; não substituem a demonstração analítica nem estabelecem generalização. As fórmulas estáveis preservam derivadas positivas na saturação representável: sigmoid'(40) ≈ 4,248354255292e-18 e tanh'(20) ≈ 1,699341702117e-17, embora as respectivas saídas arredondem para 1. Subfluxo ainda pode produzir 0 em magnitudes extremas. ReLU não possui derivada clássica na origem: o valor 0 escolhido é uma convenção subgradiente, enquanto a diferença central retorna 0,5; por isso não classificamos essa discrepância prevista como falha. O experimento não mediu perdas nem treinou pesos.

**Decisão:** aceitar o marco 0.0.2. Os mecanismos de aprendizado e H-01–H-06 ainda não foram validados; o próximo passo é combinar a derivada da saída com a derivada de uma perda e atualizar parâmetros.

**Matéria estudada:** [Laboratório 0.0.2 — O primeiro neurônio](APOSTILA.md#laboratório-002--o-primeiro-neurônio).

### 7.2.3 Experimento E-003 — primeiro aprendizado e hipótese H-01

- **Data e versão:** 25/12/2026, 0.0.3.
- **Hipótese:** um neurônio com ativação identidade, perdas próprias e gradientes analíticos explícitos pode ajustar parâmetros por descida do gradiente e recuperar uma relação linear sintética.
- **Escopo:** [losses.py](../src/athenas_zero/losses.py), [training.py](../src/athenas_zero/training.py), [test_losses.py](../tests/test_losses.py), [test_training.py](../tests/test_training.py), [train_regression.py](../experiments/train_regression.py).
- **Ambiente:** Python 3.12.16, Linux x86_64, CPU, sem dependências externas.
- **Dados:** sintéticos, construídos por y = 2x + 1. Caso exato: treino x inteiros de −3 a 3 (7 exemplos); teste −2,5, −0,75, 0,5, 2,5 e 4,5 (5 exemplos inéditos). Caso ruidoso: 25 pontos de −3 a 3 com espaçamento 1/4 no treino; 24 pontos deslocados em meio espaçamento no teste; ruídos gaussianos independentes de desvio padrão 0,3, sementes respectivas 2026 e 2027. Nenhuma amostra de teste é passada ao treinador.
- **Parâmetros do procedimento:** pesos e viés iniciados em zero; ativação identidade; perda média meia quadrática; 200 épocas, passo 0,1. Baseline fechado de mínimos quadrados ordinários (OLS), calculado apenas no treino, e preditor constante igual à média dos alvos de treino.
- **Critérios codificados antes da execução:** máximo erro absoluto dos parâmetros frente ao OLS < 1e-6; MSE de teste inferior ao do preditor constante; no caso exato, MSE de teste < 1e-12. Verificação de gradientes da perda em ambas as perdas e nas quatro ativações, passo central 1e-5, tolerâncias relativa 1e-7 e absoluta 1e-9. Contraprova: taxa 0,6 deve aumentar a perda após 12 épocas no caso exato.
- **Comandos executados a partir de `athenas-zero/`:**

  ```bash
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/train_regression.py
  ```

**Resultados observados:** 116 testes unitários aprovados (81 anteriores, 35 novos), nenhuma falha e nenhum erro, 0,061 s na execução de referência. 24/24 comparações individuais do gradiente da perda aprovadas, maior erro absoluto 1,494e-11; não são 24 métodos adicionais da suíte.

| Caso | Peso OLS | Viés OLS | Peso aprendido | Viés aprendido | Maior erro paramétrico |
|---|---:|---:|---:|---:|---:|
| Exato | 2 | 1 | 2,000000000000 | 0,999999999294 | 7,055e-10 |
| Ruidoso | 2,034386832588 | 0,984091826417 | 2,034386832588 | 0,984091825723 | 6,943e-10 |

| Época | Meia perda quadrática média, exato | Meia perda quadrática média, ruidoso |
|---|---:|---:|
| 0 | 8,5 | 7,26246602198 |
| 1 | 3,285 | 3,50930536525 |
| 10 | 0,0610808199705 | 0,114274369513 |
| 50 | 1,32806994438e-5 | 0,0528246220971 |
| 100 | 3,52753955431e-10 | 0,0528117609217 |
| 200 | 2,4887069157e-19 | 0,0528117605801 |

| MSE dos dados de teste | Aprendido | OLS | Constante (média dos alvos de treino) |
|---|---:|---:|---:|
| Exato | 4,97741517415e-19 | 0 | 26,85 |
| Ruidoso | 0,0732681030719 | 0,073268103024 | 11,7809189043 |

**Contraexemplo observado:** passo 0,6, caso exato, 12 épocas: perda inicial 8,5, final 25713,5976033. Todos os critérios programados passaram. O gradiente médio da perda foi verificado separadamente das derivadas da saída verificadas em E-002.

**Interpretação:** o otimizador manual recuperou numericamente a solução de mínimos quadrados, inclusive com ruído, e superou o preditor constante no teste sintético. No caso ruidoso, os parâmetros estimados não devem coincidir exatamente com a lei geradora, pois o OLS ajusta a amostra finita. Os conjuntos são pequenos, a função verdadeira é linear e a arquitetura está corretamente especificada para esse problema. Não houve teste em dados de produção, avaliação de robustez estatística ampla, GPU, autodiferenciação geral, memorizar linguagem ou inferência generalista. No treinador de referência, armazenamos contribuições de todos os exemplos para o gradiente médio (memória de ordem O(Nd)); a implementação ainda não é otimizada para grandes lotes. A taxa de aprendizado não é adaptativa e a convergência depende da tarefa. O crescimento da perda à taxa 0,6 é uma falha deliberadamente observada, não um erro omitido.

**Decisão:** aceitar o marco 0.0.3 e considerar H-01 sustentada apenas nos cenários testados. H-02 a H-06 continuam em aberto. Próxima etapa: composição de camadas e retropropagação própria.

**Matéria estudada:** [Laboratório 0.0.3 — O primeiro aprendizado](APOSTILA.md#laboratório-003--o-primeiro-aprendizado).

### 7.2.4 Experimento E-004 — rede multicamadas e hipótese H-02

- **Data e versão:** 25/12/2026, 0.0.4.
- **Hipótese:** camadas densas não lineares permitem aprender relações que um classificador de fronteira linear não pode representar, exemplificadas pelo XOR.
- **Escopo:** [network.py](../src/athenas_zero/network.py), [test_network.py](../tests/test_network.py), [train_xor.py](../experiments/train_xor.py).
- **Ambiente:** Python 3.12.16, Linux x86_64, CPU e biblioteca padrão. Inicialização própria uniformemente aleatória e determinística com as sementes.
- **Procedimento:** baseline 2→1 (sigmoid, 3 parâmetros); candidato 2→4→1 (tanh na camada oculta e sigmoid na saída, 17 parâmetros). Ambos treinados nos quatro vértices da tabela XOR, com meia perda quadrática média, 1.200 épocas, taxa 1,0, sementes 2026, 2027, 2028, 2029 e 2030. Usamos a mesma quantidade de épocas, não o mesmo custo computacional. A configuração teve uma execução piloto nessas sementes antes da medição registrada; trata-se de validação exploratória, não de ensaio independente pré-registrado.
- **Aceitação codificada para a execução registrada:** baseline não alcança 4/4, candidato alcança 4/4 com limiar 0,5 e perda final < 0,01 em cada semente; gradientes de todos os parâmetros dos dois modelos de auditoria concordam com diferenças finitas centrais (h=1e-5; tolerâncias relativa 1e-7 e absoluta 1e-9). Sondagens contínuas diagnósticas, não usadas no ajuste nem no critério principal: extensão por XOR dos limiares x≥0,5 e y≥0,5; 16 pontos afastados (produto cartesiano de 0,1; 0,2; 0,8; 0,9) e quatro pontos de fronteira (0,49; 0,51).
- **Comandos executados em `athenas-zero/`:**

  ```bash
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/train_xor.py
  ```

**Resultados observados:** 143 métodos de teste aprovados (116 anteriores, 27 novos), zero falhas, zero erros; 0,324 s na execução registrada. Auditoria de todos os parâmetros, para as duas perdas quadráticas: modelo suave 2→3→2→2, 46/46 comparações, máximo erro absoluto 7,667e-12; modelo ReLU 2→2→1 em pontos sem quinas, 18/18 comparações, máximo erro 2,473e-12. Total de 64/64 comparações individuais, distinto dos métodos de teste.

| Semente | Acertos do baseline /4 | Perda baseline | Acertos multicamadas /4 | Perda multicamadas | Sondagem afastada /16 | Sondagem de fronteira /4 |
|---|---:|---:|---:|---:|---:|---:|
| 2026 | 3 | 0,125000000 | 4 | 0,000851306 | 16 | 2 |
| 2027 | 3 | 0,125000000 | 4 | 0,000806507 | 16 | 2 |
| 2028 | 3 | 0,125000000 | 4 | 0,000806375 | 16 | 2 |
| 2029 | 1 | 0,125000000 | 4 | 0,000783700 | 16 | 2 |
| 2030 | 3 | 0,125000000 | 4 | 0,000617851 | 16 | 2 |

Critério principal: **5/5** sementes. Mediana da perda multicamadas: 0,000806375. Para semente 2026, a rede forneceu, na ordem (0,0), (0,1), (1,0), (1,1), as saídas 0,020355; 0,957567; 0,954729; 0,050458. As saídas do baseline ficaram próximas a 0,5; seus diferentes acertos refletem o limiar e pequenas diferenças numéricas, não uma medida robusta de capacidade.

| Época (semente 2026) | Perda baseline | Perda multicamadas |
|---:|---:|---:|
| 0 | 0,139990715 | 0,134796002 |
| 1 | 0,138600503 | 0,133094970 |
| 10 | 0,131699717 | 0,127691679 |
| 100 | 0,125468495 | 0,114286658 |
| 300 | 0,125004660 | 0,017097822 |
| 600 | 0,125000012 | 0,002699107 |
| 1200 | 0,125000000 | 0,000851306 |

**Interpretação e limites:** o XOR booleano possui quatro entradas possíveis; todos os quatro vértices foram usados no treino. Os 4/4 medem ajuste à tabela, não generalização booleana fora dos quatro casos. A impossibilidade de um único neurônio sigmoid com limiar 0,5 classificar perfeitamente a tabela resulta de sua fronteira afim; não depende da qualidade do otimizador. Os pontos adicionais só têm rótulos em virtude da extensão escolhida. Acertos de 16/16 longe da fronteira em todas as sementes contrastam com 2/4 na fronteira em cada semente, uma falha de generalização para a regra contínua escolhida. Não houve busca independente de hiperparâmetros ou avaliação em tarefas reais. O treinador conserva estados por camada e por amostra, por clareza; memória e tempo ainda não são otimizados, sem minibatches ou aceleração. A retropropagação está implementada para camadas densas e perdas/ativações suportadas, não como autodiferenciação geral.

**Decisão:** aceitar 0.0.4; H-02 é apoiada no escopo do XOR exploratório, sem afirmar generalização universal. Não ocultar a falha perto da fronteira; reutilizar esse diagnóstico em experimentos de generalização. H-03 a H-06 continuam não testadas. Prosseguir para memória e inferência.

**Matéria estudada:** [Laboratório 0.0.4 — A primeira rede multicamadas](APOSTILA.md#laboratório-004--a-primeira-rede-multicamadas).

### 7.2.5 Experimento E-005 — memória simbólica e inferência

- **Data e versão:** 25/12/2026, 0.0.5.
- **Pergunta:** um mecanismo de regras explícitas acrescenta respostas corretas à mera recuperação de fatos, mantendo procedência, conflito e desconhecimento? É um teste isolado de H-04, não avaliação de integração neuro-simbólica.
- **Escopo:** [knowledge.py](../src/athenas_zero/knowledge.py), [test_knowledge.py](../tests/test_knowledge.py), [infer_knowledge.py](../experiments/infer_knowledge.py).
- **Ambiente:** Python 3.12.16, Linux x86_64, CPU, biblioteca padrão. Dados sintéticos locais, sem pessoas ou fontes externas.
- **Procedimento:** grafo dirigido fixo, seis nós e cinco arestas, com ciclo b→c→d→b. Uma aresta possui duas fontes de origem sintéticas. Duas afirmações explícitas de não alcance: a→d e e→a. Regras: alcance direto por aresta e extensão de alcance por outra aresta. O alcance aqui requer ao menos uma aresta (não incluímos reflexividade irrestrita). Baseline sem regras, com as mesmas afirmações iniciais. Referência independente de busca em largura calcula alcance e combina-o com as negações explícitas, classificando os 36 pares ordenados.
- **Ampliação diagnóstica:** 20 grafos gerados com semente 2026; seis nós, 36 pares possíveis incluindo autoarestas; inclusão aleatória das arestas com probabilidade 0,25 e das afirmações negativas de alcance com probabilidade 0,10. A referência independente avalia cada par; 720 consultas.
- **Critérios programados:** 36/36 no grafo fixo, superior ao baseline; conflito detectado e consulta independente desconhecida; persistência local preserva fatos, regras e fecho; 720/720 nos grafos gerados, superior ao baseline. Não há ajuste aprendido, e os grafos gerados não são uma validação de linguagem ou dados reais.
- **Comandos executados em `athenas-zero/`:**

  ```bash
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/infer_knowledge.py
  ```

**Resultado observado:** 180 métodos de teste aprovados (143 anteriores, 37 novos), nenhuma falha, nenhum erro; duração da suíte 0,329 s. O grafo fixo contém 8 afirmações de origem, 7 literais distintos iniciais e 2 regras. O fecho completo possui 20 literais assinados, alcançado em 3 rodadas produtivas, com 182 tentativas de casamento de padrões (inclui a checagem final sem novidades).

| Consultas | Baseline sem regras | Motor de inferência |
|---|---:|---:|
| Grafo fixo, 36 pares | 23/36 | 36/36 |
| 20 grafos gerados, 720 pares | 388/720 | 720/720 |
| Total descritivo | 411/756 | 756/756 |

| Estado esperado | Grafo fixo | Grafos gerados |
|---|---:|---:|
| Sustentado | 12 | 308 |
| Refutado | 1 | 42 |
| Contraditório | 1 | 24 |
| Desconhecido | 22 | 346 |

As contagens são da referência independente e coincidiram com as respostas da inferência em todos os casos. Consultar reach(a,d) retornou conflito: prova positiva com 6 passos (arestas, regra direta e extensões; duas fontes preservadas para edge(a,b)) e refutação com 1 passo de afirmação direta. Consulta independente unrelated(a) retornou desconhecido. A gravação e leitura do JSON temporário preservaram fatos, regras e consequências. Os testes isolados verificaram limites de rodada, quantidade de fatos, tentativas de casamento, consistência de aridade, variáveis repetidas, ciclos, integridade do esquema e imutabilidade do snapshot.

**Interpretação:** a melhoria deriva de regras fornecidas explicitamente e corretas para o protocolo de alcance; não demonstra que o sistema descobriu regras ou verificou fontes no mundo. Conflitos são conservados sem permitir inferência arbitrária; regras explícitas ainda podem usar conjuntamente suporte e refutação (por exemplo, para gerar pedido de revisão). Uma resposta desconhecida é relativa ao fecho completo da base e não prova falsidade. Ao atingir um limite o motor lança InferenceLimitError, sem entregar uma falsa abstenção como se tivesse completado a inferência. O motor mantém uma prova acíclica por literal (primeira derivação determinística, com prioridade de afirmação direta), não todas as justificativas alternativas. O algoritmo de junção é elementar, pode ter custo combinatório e não é adequado a bases enormes sem otimização. O JSON versionado é snapshot local, não memória concorrente, banco de produção, histórico de edições ou validação de confiabilidade; não tem integração neural.

**Decisão:** aceitar 0.0.5; há suporte empírico de H-04 para inferência simbólica isolada e recuperação de fatos nos grafos estudados. O benefício de um sistema integrado permanece não testado. H-03, H-05 e H-06 continuam pendentes. Prosseguir para tokenização, representação linguística e baselines probabilísticos.

**Matéria estudada:** [Laboratório 0.0.5 — Memória e inferência fundamentada](APOSTILA.md#laboratório-005--memória-e-inferência-fundamentada).

### 7.3 Ficha para novas atualizações

Copiar e preencher a cada mudança relevante, preservando entradas anteriores.

```text
Data:
Versão / ID do experimento:
Objetivo e hipótese:
Requisitos e restrições:
Implementação (arquivos e commit):
Ambiente, dependências, sementes e dados:
Procedimento e comandos executados:
Baseline e métricas:
Resultados observados / testes (passou, falhou, não executado):
Análise crítica e limitações:
Decisões e seus motivos:
Matéria estudada / seção da apostila:
Próxima ação:
```

### 7.4 Registro de riscos

| Risco | Mitigação inicial |
|---|---|
| Escopo sem limite e consumo computacional | Experimentos pequenos, orçamento explícito de RAM/CPU/GPU/tempo e critérios de parada. |
| Sobretreinamento ou vazamento de teste | Separar treino/validação/teste antes de ajustar o modelo; evitar duplicatas entre divisões. |
| Dados inadequados, privacidade e licenças | Manifesto de origem e licença, dados sintéticos quando possível, nenhum dado pessoal não autorizado. |
| Supor inteligência a partir de saída convincente | Avaliar tarefas novas, baselines, análise de erros e testes de ablação. |
| Acoplamento excessivo dos módulos | Contratos, testes isolados e integração gradual. |
| Código pronto sem compreensão | Explicação matemática e computacional de cada componente; exercícios de verificação. |
| Crítica exagerada ou refinamento sem fim | Critérios objetivos de aceitação, orçamento de revisão e distinção entre bloqueador e oportunidade. |

## 8. Organização pretendida

Estrutura existente da versão 0.0.5; o manifesto de dados permanece planejado.

```text
athenas-zero/
  .gitignore
  README.md
  docs/
    EVOLUCAO.md
    APOSTILA.md
  src/
    athenas_zero/
      __init__.py
      numerics.py
      activations.py
      neuron.py
      losses.py
      training.py
      network.py
      knowledge.py
  tests/
    test_numerics.py
    test_activations.py
    test_neuron.py
    test_losses.py
    test_training.py
    test_network.py
    test_knowledge.py
  experiments/
    benchmark_numerics.py
    check_neuron_gradients.py
    train_regression.py
    train_xor.py
    infer_knowledge.py
  data/manifests/        # planejado, ainda não criado
```

**Governança:** o estudante/direção define princípios e valida o aprendizado; o assistente de desenvolvimento implementa, testa, explica e propõe alternativas, explicitando decisões não especificadas. Todas as alterações relevantes devem ser registradas neste documento. Este registro não é uma memória automática nem se atualizará sozinho: deverá ser revisitado em cada sessão de trabalho.
