# ATHENAS ZERO — Registro de pesquisa, objetivos e evolução

**Edição:** 1.0 · **Data de abertura:** 25/12/2026  
**Natureza:** documento vivo de pesquisa e desenvolvimento · **Estado:** fundação documental  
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

Todas as hipóteses estão **não testadas**. Seus critérios deverão ser detalhados antes da coleta definitiva; nenhuma conclusão sobre capacidade geral pode ser inferida apenas desses experimentos.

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

O núcleo não está implementado nesta edição. O diagrama representa fronteiras investigáveis, não uma promessa de desempenho. Um módulo é um componente com contrato de entrada e saída, não necessariamente uma inteligência separada. A crítica inicialmente pode ser algorítmica (checagem de requisitos e regras) e mais tarde aprendida; ambas precisam ser avaliadas.

## 5. Plano de versões da fase Zero

| Marco | Entrega | Aceitação mínima | Situação |
|---|---|---|---|
| 0.0.0 | Carta científica e material didático | Documentos no Git; escopo, objetivos e critérios explícitos | Fundação documental |
| 0.0.1 | Núcleo numérico e testes | Vetores, matrizes, operações dimensionais, casos inválidos, tolerância de ponto flutuante; testes executados | Planejado |
| 0.0.2 | Neurônio artificial e ativações | Soma ponderada, derivadas, sigmoid estável, ReLU, testes em extremos e exemplos calculados à mão | Planejado |
| 0.0.3 | Aprendizado por gradiente | Regressão, perda definida, gradiente analítico verificado por diferenças finitas, curvas de erro | Planejado |
| 0.0.4 | Rede multicamadas própria | Retropropagação, XOR, avaliação em exemplos distintos; pesos iniciados do zero | Planejado |
| 0.0.5 | Memória e inferência | Fatos com origem, regras, dedução, contradições, recuperação e abstenção quando faltar fundamento | Planejado |
| 0.0.6 | Representação linguística | Corpus licenciado, divisão de dados, tokenizador próprio, baselines probabilísticos | Planejado |
| 0.0.7 | Modelo neural de linguagem | Treino do zero, causalidade na predição, perdas de validação e teste, amostras e falhas registradas | Planejado |
| 0.0.8 | Atenção e Transformer pequeno | Implementação e teste de máscara causal, atenção, dimensões, estabilidade e comparação com baseline | Planejado |
| 0.0.9 | Integração experimental | Tarefas delimitadas, interfaces entre módulos, comparação por ablação e revisão de riscos | Planejado |
| 0.1.0 | Protótipo de pesquisa | Conjunto de capacidades demonstradas, relatório reproduzível e limites explícitos; não equivale a uma IA generalista | Meta condicional |

Sequência proposta; marcos podem ser revistos sem apagar o histórico. O número não significa que a funcionalidade já exista.

### Próximo trabalho: 0.0.1

- [ ] Criar o núcleo novo em diretório próprio, sem modificar o ZIP legado.
- [ ] Registrar ambiente Python, versões e instruções de reprodução.
- [ ] Implementar operações de vetores e matrizes primeiro sem framework de ML.
- [ ] Testar dimensões, operandos vazios, casos normais e precisão aproximada.
- [ ] Medir desempenho e comparar posteriormente com NumPy.
- [ ] Explicar a implementação com referência às seções da apostila.
- [ ] Registrar comandos reais, resultados e limitações.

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

### 7.2 Diário de atualizações

| Data | Versão/etapa | Alteração | Evidência | Próximo passo |
|---|---|---|---|---|
| 25/12/2026 | 0.0.0 documental | Definição da visão, princípios, hipóteses, marcos, critérios e apostila inicial | Estes documentos no repositório | Iniciar experimento de operações vetoriais e testes |

**O que não foi realizado nesta entrada:** não houve auditoria do conteúdo integral do ZIP, implementação neural, treinamento, benchmark nem testes executados do sistema. O marco 0.0.0 é documental.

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

Os dois documentos estão efetivamente nesta pasta; os demais caminhos abaixo são **propostas**, ainda não criados nesta etapa.

```text
athenas-zero/
  docs/
    EVOLUCAO.md
    APOSTILA.md
  src/                 # núcleo próprio (futuro)
  tests/               # unitários e integração (futuro)
  experiments/         # protocolos e relatórios (futuro)
  data/manifests/       # origem, licenças e splits (futuro)
```

**Governança:** o estudante/direção define princípios e valida o aprendizado; o assistente de desenvolvimento implementa, testa, explica e propõe alternativas, explicitando decisões não especificadas. Todas as alterações relevantes devem ser registradas neste documento. Este registro não é uma memória automática nem se atualizará sozinho: deverá ser revisitado em cada sessão de trabalho.
