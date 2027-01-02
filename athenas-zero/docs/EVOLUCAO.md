# ATHENAS ZERO — Registro de pesquisa, objetivos e evolução

**Edição:** 2.52 · **Data de abertura:** 25/12/2026 · **Última atualização:** 02/01/2027  
**Natureza:** documento vivo de pesquisa e desenvolvimento · **Estado:** protótipo de pesquisa 0.2.42; sensibilidade condicional, 44→0 erros em 300 históricos simulados, guarda 3 retém 28/114 certificações corretas sem custo adicional, horizonte 4 preserva 288/300 verdades; E-062/E-061/E-060/E-059/E-058/E-057/E-056/E-055/E-054/E-053/E-052/E-051/E-050/E-049/E-048/E-047/E-046/E-045/E-044/E-043/E-042/E-041/E-040/E-039/E-038/E-037/E-036/E-035/E-034 consultivos isolados, E-033/E-032/E-031/E-030/E-029/E-028/E-027 não promovidos como substitutos de E-026; sem promoção factual, a estado ou língua livre.  
**Documentos complementares:** [Apostila de fundamentos e engenharia de IA](APOSTILA.md) · [Manual de operação](OPERACAO.md)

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

**Estado das hipóteses (0.1.4):** H-01 obteve suporte em regressão sintética (E-003); H-02, no XOR exploratório (E-004), com falhas próximas à fronteira contínua; H-03 obteve suporte preliminar por um modelo probabilístico sequencial: bigramas superaram unigramas nos documentos de teste sintéticos para cada tokenização (E-006). Em E-007, o MLP causal próprio com janela de quatro tokens superou o bigrama no mesmo corpus e tokenização (CE de teste 1,028011 vs. 1,704568 nats/token). Isso apoia H-03 no laboratório sintético e não demonstra compreensão semântica; o conjunto de teste já foi usado na etapa 0.0.6, e os textos compartilham moldes. A comparação neural versus bigrama altera tanto contexto quanto parametrização, não isolando a causa da melhora. Em E-008, com janela 4 e uma semente, o Transformer com atenção aprendida (CE teste 1,558418) ficou atrás do MLP (1,028011) e da variante uniforme retreinada (1,003771). A extensão de H-03 que supõe vantagem incremental da atenção aprendida não recebeu suporte nesse orçamento; a hipótese de regularidades sequenciais continua apoiada no laboratório. H-04 obteve suporte no módulo simbólico isolado (E-005) e na integração delimitada de E-009: 144/240 estados corretos por recuperação direta versus 240/240 por inferência e fluxo integrado, em grafos sintéticos inéditos. H-05 recebe suporte exploratório: 384/384 rascunhos corrompidos detectados e reparados, 0/48 alertas em rascunhos canônicos corretos; um teste adicional com prova alternativa válida revelou falso alerta da exigência canônica. E-010 estendeu H-04/H-05 a três famílias inéditas de regras sintéticas: 240/240 estados, 48/48 candidatos adulterados rejeitados e reparados, e 6/6 provas alternativas válidas aceitas sem reparo (6/6 falsos alertas no modo canônico anterior). A aceitação de 174 certificados mediu conformidade por verificador de regras separado do encadeamento. A seleção neural de frases não melhora nem decide a exatidão factual, verificada por regras; H-06 permanece não testada. E-011 acrescenta uma investigação de interface semântica simbólica: 108/108 conjuntos de interpretações corretos em três léxicos sintéticos, incluindo 21 ambiguidades, e 111/111 estados corretos após confirmação de cada candidato. Apoia a integração H-04 sob uma gramática explicitamente definida; não constitui evidência adicional de generalização neural H-03, nem testa H-06. E-012 estende H-04 à composição delimitada: 90/90 conjuntos ordenados exatos; 120/120 planos confirmados corretos e 270/270 posições associadas à consulta correta. A composição não equivale a criatividade ou compreensão de instruções livres; H-06 permanece não testada, assim como a interpretação semântica aprendida. E-013 amplia a investigação linguística de H-03 com uma tarefa supervisionada diferente da predição do próximo token: 43/54 conjuntos de rótulos de relação corretos no teste sintético por famílias, versus 33/54 por Jaccard e 22/54 por aliases exatos. Há ganho delimitado de cobertura de paráfrases, mas 9/22 falsos aceites fora do domínio e 2/8 ambiguidades incompletas; não é compreensão livre nem validação de H-06. As sugestões não integram automaticamente a inferência de H-04. E-014 testou a robustez da proposta semântica de H-03 em 64 exemplos novos: checkpoint congelado v1 21/32 falsos aceites fora do domínio, v2 selecionado 13/32, mas cobertura exata dos suportados caiu de 22/32 para 18/32. A meta empírica de risco e falso aceite de 10% foi cumprida na validação e não transferiu ao teste (16/34 e 13/32). O modelo com features ordenadas selecionado não resolveu integralmente nenhum dos 4 pares de mesma representação sem ordem no teste. A hipótese de robustez suficiente para acoplamento autônomo não recebeu suporte. Não há nova evidência de H-04 sobre inferência neural nem de H-06. Nenhuma conclusão generalista decorre desses experimentos.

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

O diagrama é uma arquitetura de investigação, não uma promessa de desempenho. Existem fundação numérica, redes densas próprias, memória simbólica, tokenização, baselines, MLP causal e Transformer de um bloco. Em 0.0.9 implementamos um primeiro fluxo integrado delimitado: consultas estruturadas → recuperação direta → fecho lógico → revisão e reparo → nova revisão → seleção neural restrita de formulações → apresentação com provas. Em 0.1.0 o fluxo é acessível por CLI local e protocolo JSON; o revisor verifica qualquer certificado válido na linguagem de regras suportada, preservando a checagem de ambos os lados no fecho. A integração não inclui compreensão de entrada livre, planejamento aberto, aprendizagem autônoma ou geração livre fundamentada. Um módulo é um componente com contrato de entrada e saída, não necessariamente uma inteligência separada. A crítica inicialmente pode ser algorítmica (checagem de requisitos e regras) e mais tarde aprendida; ambas precisam ser avaliadas.

## 5. Plano de versões da fase Zero

| Marco | Entrega | Aceitação mínima | Situação |
|---|---|---|---|
| 0.0.0 | Carta científica e material didático | Documentos no Git; escopo, objetivos e critérios explícitos | Concluído (documental) |
| 0.0.1 | Núcleo numérico e testes | Vetores, matrizes, operações dimensionais, casos inválidos, tolerância de ponto flutuante; testes executados | Concluído: 44 testes aprovados |
| 0.0.2 | Neurônio artificial e ativações | Soma ponderada, derivadas, sigmoid estável, ReLU, testes em extremos e exemplos calculados à mão | Concluído: 81 testes e 67 verificações de derivada aprovados |
| 0.0.3 | Aprendizado por gradiente | Regressão, perda definida, gradiente analítico verificado por diferenças finitas, curvas de erro | Concluído: 116 testes, 24 verificações de gradiente da perda e H-01 apoiada no experimento delimitado |
| 0.0.4 | Rede multicamadas própria | Retropropagação, XOR, avaliação em exemplos distintos; pesos iniciados do zero | Concluído: 143 testes; 64 verificações de gradiente; XOR 4/4 em cinco sementes |
| 0.0.5 | Memória e inferência | Fatos com origem, regras, dedução, contradições, recuperação e abstenção quando faltar fundamento | Concluído: 180 testes, 756/756 consultas sintéticas, persistência JSON |
| 0.0.6 | Representação linguística | Corpus próprio/licenciado, separação de dados, tokenizador próprio, baselines probabilísticos | Concluído: 320 documentos sintéticos próprios, 215 testes, 646 reconstruções, bigramas avaliados |
| 0.0.7 | Modelo neural de linguagem | Treino do zero, causalidade na predição, perdas de validação e teste, amostras e falhas registradas | Concluído: 8.561 parâmetros, 248 testes, CE de teste 1,028011, checkpoint e relatório |
| 0.0.8 | Atenção e Transformer pequeno | Implementação e teste de máscara causal, atenção, dimensões, estabilidade e comparação com baseline | Concluído: dois modelos próprios de 9.345 parâmetros, 274 testes, resultado negativo da atenção aprendida frente aos controles |
| 0.0.9 | Integração experimental | Tarefas delimitadas, interfaces entre módulos, comparação por ablação e revisão de riscos | Concluído: 311 testes; 240 consultas de teste, 384 defeitos injetados e revisados; limitação de provas alternativas registrada |
| 0.1.0 | Protótipo de pesquisa | Conjunto de capacidades demonstradas, relatório reproduzível e limites explícitos; não equivale a uma IA generalista | Concluído: CLI e protocolo JSON, verificador de certificados, 354 testes, aceitação E-010 |
| 0.1.1 | Interpretação de português controlado | Conjuntos completos de consultas assinadas, resolução explícita e confirmação antes da inferência | Concluído: 392 testes, E-011 108/108 casos e 15/15 cenários CLI |
| 0.1.2 | Composição de consultas e contexto explícito | Definir semântica de composição, detectar ambiguidades, avaliar falhas e fronteiras | Concluído: 432 testes, E-012 90/90 conjuntos, 120/120 planos, 17/17 CLI |
| 0.1.3 | Primeiro proponente semântico aprendido do zero | Corpus próprio, grupos separados, comparação de baselines e múltiplas sementes, sem execução automática | Concluído como experimento: 461 testes, 43/54 casos, 9/22 falsos aceites; insuficiente para execução autônoma |
| 0.1.4 | Robustez semântica e política de recusa | Contrastes difíceis, novos grupos e limiares avaliados sem seleção pelo teste, análise de risco/cobertura | Concluído como investigação: 494 testes; metas de transferência falharam, sem execução automática |
| 0.1.5 | Verificação semântica independente e sequência | Crítica recorrente, seleção/calibração/teste separados | Concluído como investigação, sem promoção |
| 0.1.6 | Composição temporal explícita | Ordem, negação e estados hipotéticos sob contrato | Concluído |
| 0.1.7 | Reconhecimento neural de eventos | Separar reconhecimento da composição; calibrar risco | Concluído como investigação; metas falharam |
| 0.1.8 | Fatoração condicional | Comparação plana e fatorada, calibração separada de sequência | Concluído como investigação; limitação OOD/sequência |
| 0.1.9 | Revisão independente de modalidade | Comparar gates, congelar backbone e testar famílias novas | Concluído: 660 testes, metas prefixais cumpridas, stress sufixal falhou |
| 0.2.0 | Escopo global e revisão composicional de modalidade | Teste novo de prefixos, sufixos, modalidade interna e escopo; ablação de posição e calibração independente | Concluído como investigação: 688 testes; global e relativo passam metas por estrato; atenção/prefixo não |
| 0.2.1 | Escopo lógico e vínculo entre operadores e eventos | Contrastes de anexação, negação, relato, múltiplos eventos; árvore explícita versus baselines aprendidos | Concluído: 733 testes; proposta subword aprovada no domínio delimitado; interpretação permanece declarada |
| 0.2.2 | Proposta de fronteiras e anexação sem delimitadores completos | Aprender spans e conjuntos de árvores; comparar oráculo e baseline | Concluído: 777 testes; subword 128/210 conjuntos; falsa unicidade 1/84; contexto exterior e novas topologias ainda não testados |
| 0.2.3 | Lattice lexical contextual e ambiguidade sob incerteza | Contexto, alvos distribuídos e múltiplos papéis; oráculos de fronteiras e tipos | Engenharia concluída: 819 testes; calibração aprendida falhou; diagnóstico contextual multi 154/207, 11/109 falsas unicidades |
| 0.2.4 | Revisão estruturada e cobertura de hipóteses lexicais | Envelope expandido, grupos de anexação inseparáveis, softmax listwise sobre conjuntos e rejeição | Concluído: 869 testes; aditivo 152/183 válidos, 3/155 risco e 0/85 falsa unicidade; rejeição competitiva ausente no treino |
| 0.2.5 | Crítica sob envelope incompleto e adversarial | Guarda binária, negativos competitivos e intervenções por grupo | Concluído: 894 testes, 125/146 exatos, 2/127 risco, 0/60 OOD, 2/387 negativos de contraste aceitos |
| 0.2.6 | Recuperação independente de papéis ausentes | Cabeças sigmoid, união de lattices, revisão e guarda cegos a referência intacta, famílias por componente | Concluído: 922 testes, teto 190/205 em união versus 157/205 antigo, 187/205 exatos, 2/189 risco |
| 0.2.7 | Generalização composicional e léxico fatorado | Cabeças locais/contextuais pareadas, escore e suporte de quadro, métricas estratificadas | Executado: 951 testes; 181/265 exatos, 0/108 OOD; nova topologia 12/36 abaixo de 50%, não promovido |
| 0.2.8 | Invariância a modificadores e crítica composicional por constituintes | Cruzar comprimentos; licenças supervisionadas e consenso de floresta | Concluído como investigação; 253/253 válidos, 24/156 OOD; não promovido |
| 0.2.9 | Modificadores funcionais e evidência de modalidade | Classe supervisionada, escopo explícito, crítica literal | Concluído: 205/253 válidos, 0/132 OOD, 0/48 superfícies inéditas; não promovido |
| 0.2.10 | Evidência contextual e crítica de função | Classificador mascarado, evidência alinhada e consenso | Concluído: 185/185 válidos, 48/48 inéditos apoiados, 8/8 corrupções conjuntas aceitas; não promovido |
| 0.2.11 | Proveniência, confiança e independência | Grafo de raízes e registros fixados | Concluído: 56/56 válidos, 8/192 aceites indevidos, risco 12,5%; não promovido |
| 0.2.12 | Contestação e verificabilidade | Proposição, referência formal, identificação e verificação exaustiva | Concluído: 40/40 válidos, 16/248 aceites indevidos, risco 28,57%; não promovido |
| 0.2.13 | Observações formalmente reproduzíveis | Circuitos limitados, cálculo exaustivo e reconciliação | Concluído: 96/96 válidos, 16/264 aceites indevidos, risco 14,29%; não promovido |
| 0.2.14 | Aquisição ativa de evidência | Planejamento adaptativo minimax sob orçamento | Concluído: 54/54 igualdade ao oráculo teste, 174/549 identificações corretas, 12/12 falsos coerentes induzem erro; consultivo |
| 0.2.15 | Inferência sob observações falíveis | Folga de erro, distância de Hamming e minimax robusto | Concluído: 28/28 oráculo, 433/1064 corretas, 0 erros dentro do limite; 6/6 fora do limite erradas; consultivo |
| 0.2.16 | Fontes heterogêneas e pressupostos de erro | Limites por origem, global e união de perfis | Concluído: 24/24 oráculo, 417/1490 corretas, 0 erradas sob união; 8/12 fora dos perfis erradas; consultivo |
| 0.2.17 | Incerteza de proveniência | Configurações alternativas e restrições sobrepostas | Concluído: 24/24 oráculo, 406/1256 corretas, 0 erradas sob união, 10/12 fora das configurações erradas; consultivo |
| 0.2.18 | Auditoria ativa de proveniência | Pares hipótese–configuração e investigação conjunta | Concluído: 24/24 oráculo, 744/2290 hipóteses e 546/2290 pares corretos, zero falsos sob cotas, 6/8 auditorias adulteradas fora do limite erradas; consultivo |
| 0.2.19 | Contestação de cobertura do contrato | Padrões externos de resposta, minimax e guarda de aceitação | Concluído: 24/24 oráculo, 110/748 internos corretos, 248/494 externos contestados, zero falso aceite declarado; 5/9 desconhecidos não representados errados |
| 0.2.20 | Expansão controlada de hipóteses | Correções booleanas esparsas e validação disjunta | Concluído como pesquisa: 96/96 oráculo, 64/64 verdade representável, 7 unicidades corretas/10 falsas fora da gramática, sem promoção |
| 0.2.21 | Seleção prospectiva de validação | Consultas discriminantes sob orçamento sem alterar proposta | Concluído como pesquisa: 96/96 oráculo teste, 64/64 verdade representável, minimax 15 corretos/8 falsos; sem promoção |
| 0.2.22 | Validação robusta de hipóteses | Cotas explícitas de discrepância e alternativas externas | Concluído como pesquisa: 64/64 preservados sob um erro, 3/0 singletons da guarda minimax, 3 externos não modelados known_only |
| 0.2.23 | Descoberta robusta de hipóteses | Cotas separadas de descoberta e validação, propostas comprometidas | Concluído como pesquisa: 64/64 preservados com um erro em cada fase; zero singleton correto/falso no teste conjunto; forte ambiguidade |
| 0.2.24 | Desenho ativo da descoberta | Seleção fixa/minimax sob orçamento, proposta terminal pinada e validação independente | Concluído como pesquisa: melhora do pior resíduo em 23/32 mundos de teste, preservação 24/24; guarda curinga mantém ambiguidade |
| 0.2.25 | Guarda externa prospectiva | Padrões parciais fixados em ambas fases, continuidade pelo mesmo ID | Conservação condicional confirmada; discriminação negativa para não modelados (4/6 conhecidos exclusivos sob dois erros); não promover |
| 0.2.26 | Contestação residual e abstenção | Exaurir universo booleano compatível, confrontar contraexemplos e separar conclusão condicional de aceitação factual | Pesquisa: 0/3 aceitações falsas vs 12/25 envelope-only no teste, apenas 3/108 aceitos; não promover |
| 0.2.27 | Planejamento ativo contra contramodelos | Selecionar validação por minimax residual, preservar descoberta e guarda | Pesquisa: 26/72 melhorias lexicográficas, 24/72 no componente externo, 3/72 aceites corretos em ambos; não promover |
| 0.2.28 | Identificabilidade estrutural | Diagnosticar possibilidade positiva, distinção universal e custos fixos/adaptativos antes de V | Pesquisa: 32/40 sem positivo possível, 8/40 possíveis, 40/40 com ambiguidades estruturais; não promover |
| 0.2.29 | Desenho experimental discriminante | Repartições D/V prospectivas, reserva íntegra, cotas e custos invariantes | Pesquisa: 14/24 melhoras de pares, 64/1590 certificados em ambos, limite estrutural 1526 candidatas; não promover |
| 0.2.30 | Requisitos mínimos de observabilidade e reserva | Testemunhas adjacentes, separação necessária/suficiente, mínimos de novo desenho com/sem orçamento e guarda | Pesquisa: 24/24 nativos impossíveis com R; 4/16 sondas guardadas viáveis; não promover |
| 0.2.31 | Certificação de conhecimento parcial | Unanimidade sobre todo universo compatível, contagens por classe, testemunhas e certificados vinculados | Pesquisa: 778/3344 decisões, 0 falsas dentro das cotas; 41/300 falsas acima; não promover |
| 0.2.32 | Planejamento ativo orientado a propriedades | Minimizar ambiguidade terminal sob ambos ramos, guarda E-047 e certificados E-051 | Pesquisa: 471 vs 421 decisões dentro das cotas, custo 481 vs 470; 46/225 falsas acima; não promover |
| 0.2.33 | Fronteira do custo do conhecimento | Minimizar custo robusto por alvo, compromisso de parada, guarda mais conservadora na parada voluntária | Pesquisa: piso 352, custo 455→388, cobertura 415→411; 40/202 divergências acima; não promover |
| 0.2.34 | Auditoria prospectiva de premissas | Matriz de replicação, controles, cotas independentes, núcleo de conflito e relaxação mínima | Pesquisa: 104/144 violações sinalizadas, 0/48 válidos; 40 omissões, custo maior; sem promoção |
| 0.2.35 | Controles discriminantes de viés compartilhado | Seleção prospectiva por distância de Hamming, replay de perfis, testemunhas | Pesquisa: 208/288 vs 47/288, custo igual, 0/48 alertas válidos; referência inválida imita viés, sem promoção |
| 0.2.36 | Auditoria de referências | Pares de viés/corrupção, cotas de verificação por mecanismo, erro local requerido | Pesquisa: 96/480 categorias corretas vs 16/480, custo igual entre checagens; 24/24 dependências ocultas induzem erro |
| 0.2.37 | Auditoria de dependências | Topologias alternativas, marcadores por faixa, seleção de contraste e replay de triplas | Pesquisa: 384/480 dependências vs 0/480, 144 topologias únicas; marcadores falsos induzem erro |
| 0.2.38 | Integridade da proveniência | Perfis de canal, contrastes, fronteira de separabilidade e quádruplas | Pesquisa: 288/384 comprometimentos vs 0/384, custo adicional −20%, contrastes forjados enganam |
| 0.2.39 | Certificação adversarial de propriedades | Envelope selado de grupos de falhas, custo mínimo dos contramodelos e fronteira com abstenção | Pesquisa: 78→0 erros, 180→24 acertos, 90 ataques cobertos totalmente ambíguos |
| 0.2.40 | Desenho experimental adversarial | Seleção prospectiva por separação entre palavras sob falhas rivais; quatro estratégias; testemunhas de sobreposição | Pesquisa: 82/168 pares robustos vs 0, 88 vs 16 certificados corretos, custo igual; falhas comuns não cobertas |
| 0.2.41 | Robustez perante estruturas rivais | União de conjuntos de resposta entre estruturas, desenho exato e replay por estrutura, testemunhas de sobreposição cruzada | Pesquisa: 44→0 erros e 70→105 corretas sob redesenho pleno, custo igual; 36 fora da cobertura |
| 0.2.42 | Sensibilidade ao orçamento adversarial | Margem mínima de contramodelos, fronteira de orçamento e guarda seletiva sem alterar E-061 | Pesquisa: 44→0 erros, 114→28 corretas, 130 suspensas, custo igual |
| 0.2.24 | Desenho ativo da descoberta | Escolha prospectiva de medições discovery sob cota própria | Concluído E-044 |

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

### Trabalho realizado: 0.0.6 — Representação linguística

- [x] Formalizar corpus sintético original, com manifesto, origem, versão, indicação de uso e splits verificados por SHA-256.
- [x] Estudar Unicode, vocabulário, IDs, marcadores e reversibilidade.
- [x] Desenvolver tokenizador de bytes e BPE próprio treinado exclusivamente nos documentos de treino.
- [x] Construir unigramas e bigramas com suavização aditiva.
- [x] Medir entropia cruzada, perplexidade e bits por byte por split; registrar as limitações do corpus.
- [x] Testar contratos, detecção de duplicatas exatas e normalizadas e persistência do vocabulário; atualizar documentos.

### Trabalho realizado: 0.0.7 — Primeiro modelo neural de linguagem

- [x] Construir representação vetorial de tokens a partir de pesos próprios inicializados por semente, e preditor neural de contexto curto.
- [x] Implementar softmax e entropia cruzada numericamente estáveis; derivar gradientes, incluindo a tabela de embeddings.
- [x] Formar sequências causais de entrada e alvo exclusivamente do treino, sem cruzar documentos.
- [x] Verificar gradientes por diferenças finitas e treinar um modelo pequeno, com orçamento explícito de memória e tempo.
- [x] Comparar perdas no mesmo corpus e tokenização com unigramas e bigramas; registrar validação e teste, inclusive se o modelo não superar os baselines.
- [x] Implementar geração autorregressiva limitada, tratar possíveis sequências UTF-8 inválidas explicitamente, registrar exemplos, falhas e limites.
- [x] Atualizar os dois documentos com teoria e resultados reais.

### Trabalho realizado: 0.0.8 — Atenção e primeiro Transformer

- [x] Derivar atenção escalada, projeções Q/K/V, máscara causal, softmax por linha e gradientes.
- [x] Implementar atenção causal própria e testes de invariância a sufixos (um token futuro não pode alterar a saída anterior).
- [x] Construir bloco Transformer mínimo com posições e conexão residual, contratos de formas e teste de gradientes.
- [x] Treinar do zero com orçamento explícito; comparar com MLP 0.0.7, n-gramas e controle de contexto quando viável.
- [x] Avaliar geração, métricas e falhas; preservar o checkpoint anterior e documentar a complexidade.
- [x] Atualizar os dois documentos.

### Trabalho realizado: 0.0.9 — Integração experimental e crítica

- [x] Definir contratos de entrada/saída de módulos, origem da evidência e política explícita de abstenção.
- [x] Integrar memória simbólica, recuperação de fatos e verificação de requisitos sem fingir compreensão livre pelo modelo neural.
- [x] Elaborar tarefas delimitadas inéditas, respostas de referência e ablação pareada de memória/inferência/revisão, incluindo falsos alertas e custo.
- [x] Manter MLP e Transformer como modelos de pesquisa independentes; não promover a atenção aprendida com o resultado negativo de E-008. A investigação adicional com múltiplas sementes, taxas, janela e novo teste independente permanece pendente.
- [x] Documentar resultados e atualizar a apostila, sem transformar a integração em promessa de IA generalista.

### Trabalho realizado: 0.1.0 — Primeiro protótipo de pesquisa

- [x] Preparar interface de linha de comando ou API estruturada local, com entrada de base e consultas, respostas auditáveis e explicação da abstenção.
- [x] Incorporar verificação de provas alternativas válidas (generalizar o verificador de regras e premissas, sem sacrificar procedência).
- [x] Consolidar execução e documentação de instalação, formato de dados, relatórios e testes de regressão.
- [x] Definir suíte de aceitação inédita com tarefas além dos grafos; relatar cobertura, falhas e custo.
- [x] Preservar a fronteira entre protótipo de pesquisa e assistente generalista; elaborar plano posterior para compreensão de linguagem, crítica aprendida e corpus autorizado mais amplo.

### Trabalho realizado: 0.1.1 — Interpretação controlada de linguagem

- [x] Implementar léxico explícito versionado e gramática de português controlado para literais ground assinados, unários ou binários, sem pressupor fatos.
- [x] Enumerar as interpretações completas dentro dos limites, deduplicar semanticamente e preservar ambiguidades entre entidades, relações e segmentações.
- [x] Exigir confirmação explícita de um identificador vinculado ao texto normalizado, léxico e literal antes de abrir a base ou carregar o ranker; preservar a interface estruturada de referência.
- [x] Avaliar três famílias sintéticas: 108 casos com conjuntos esperados declarados, 111 candidatos confirmados e 15 subprocessos CLI. Executar regressão integral: 392 testes.
- [x] Documentar a diferença entre falha de interpretação, ausência de evidência, conflito e falha operacional.

### Trabalho realizado: 0.1.2 — Composição de consultas e contexto explícito

- [x] Especificar composição como lista ordenada de perguntas independentes com até oito cláusulas, não avaliação de uma conjunção lógica. Manter sinais e mapeamento após deduplicação.
- [x] Introduzir contexto referencial explícito e imutável por execução, com referências @nome para constantes declaradas e checagem de tipos. Sem resolver pronomes ou gravar memória de diálogo.
- [x] Enumerar produto cartesiano de interpretações completas, limitar cardinalidade a 16 planos e rejeitar toda composição incompleta ou excedente.
- [x] Vincular confirmação ao contexto inteiro, gramática, léxico, entrada normalizada e sequência ordenada de literais; preservar IDs e protocolo da consulta individual.
- [x] Verificar a execução integral sem respostas parciais, inclusive abstenção por limite e revisão sem reparo; E-012 com 90 casos rotulados, 120 planos, 270 posições e 17 cenários CLI; 432 testes integrais.

### Trabalho realizado: 0.1.3 — Primeiro proponente neural de relações

- [x] Corpus sintético original documentado, 184 frases, 36 grupos separados por split; nenhum material, peso ou tokenizador externo. A autoria/origem é declarada, sem criar licença adicional. O teste por entidades de outros domínios preserva os quatro predicados, não mede transferência para conceitos inéditos.
- [x] MLP esparsa de 7.408 parâmetros: 612 features binárias, 12 unidades tanh, quatro logits com BCE e SGD próprio. Inicialização aleatória Glorot, três sementes, seleção de época, limiar e modelo somente por validação.
- [x] Comparar baseline de aliases exatos e Jaccard com modelo aprendido; medir conjuntos exatos, microprecisão/recall, ambiguidades e falsos aceites. Publicar checkpoint próprio e resultados individuais.
- [x] Implementar CLI propose com slots explícitos, restrições de aridade/tipo e limite de candidatos. Sem acesso à base, sem IDs de execução e sem integração automática à inferência.
- [x] Verificar derivadas numericamente, reprodutibilidade, limites e protocolo. 461 testes, 8/8 cenários CLI; 86/108 propostas concretas exatas e 0 candidatos estruturalmente inválidos nas famílias de entidades inéditas.
- [ ] Compreensão de frases inteiras, entidades e polaridade aprendidas, calibração confiável e interpretação de instruções livres: continuam pendentes. O resultado de 9/22 falsos aceites impede uma decisão autônoma por este modelo.

### Trabalho realizado: 0.1.4 — Robustez da proposta semântica

- [x] Corpus contrastivo original de 180 frases e 100 grupos, com pares difíceis (autorização/revogação, reserva/cancelamento, preparo/incompletude, formação/invalidação) e ambiguidades. Separar novos grupos antes de treino; usar apenas 98 frases do treino antigo mais 70 novas. E-013 é histórico observado.
- [x] Implementar modo ordered (bigramas de palavras, primeira/última palavra) além das features sem ordem. Treinar ambas representações com a mesma largura, dados, orçamento e três sementes; número de parâmetros varia com o vocabulário. Comparar v1 congelado e seis modelos novos.
- [x] Implementar política RejectBand, comparar limiar simples e faixa de recusa, selecionar por validação nova sob metas empíricas de 10% de falso aceite e 10% de risco seletivo, sem escolha pelo teste. Preservar compatibilidade do checkpoint v1.
- [x] Publicar resultado por caso e grades de validação, modelo, corpus e regressão de 494 testes; reprodução do checkpoint e resultados. Resultado negativo: 13/32 falsos aceites e 16/34 propostas incorretas no teste do modelo selecionado. Não promover à execução autônoma.
- [ ] Confiabilidade de interpretação livre, correferência e calibração probabilística permanecem pendentes. A interpretação simbólica e o motor de verificação continuam separadamente operacionais.

### Trabalho realizado: 0.1.5 — Crítico recorrente e teste de transferência

- [x] Segundo componente próprio de crítica de compatibilidade frase–predicado: RNN tanh, BPTT, entropia cruzada binária multirrótulo com máscara de aridade, clipping global, seis treinamentos do zero (sem modelos externos).
- [x] Comparação com v2 congelado e ablação de entrada ordenada alfabeticamente versus ordem original, mesma arquitetura, parâmetros, vocabulário, dados, sementes e orçamento.
- [x] Corpus original de 236 frases, quatro partições por grupos e sem duplicatas normalizadas em relação às anteriores; teste novo com reversões e estado atual. Calibração separada da validação e bootstrap por grupos.
- [x] Revisão optativa de conjunto integral, vinculada ao hash do proponente, sem gerar novas etiquetas, executar, confirmar ou consultar base.
- [x] 516 testes, 9/9 CLI, reprodução de pesos e relatório. Metas de transferência **refutadas no teste**: 18/19 propostas erradas rejeitadas, mas também 22/22 corretas; a única aceitação é errada. Não promover o checkpoint a filtro obrigatório.
- [ ] H-05 semântica não recebe suporte de benefício líquido; H-06 (crítica de produção criativa) ainda não testada. A ordem neural disponível não equivale a compreensão de sequência temporal.

### Trabalho realizado: 0.1.6 — Composição explícita de eventos e estados

- [x] Contrato versionado de quatro relações e 56 aliases de eventos, três estados (active, inactive, unknown), transições locais, negação de ocorrência como identidade, trajetória de estados e ordem cronológica.
- [x] Gramática delimitada de cadeias e pares temporais (antes de/depois de), escopo binário exclusivo, limite de palavras e eventos, recusa atômica em caso de sintaxe desconhecida; mesmos slots em todas as cláusulas.
- [x] Corpus sintético E-016 de 200 descrições; desenvolvimento 64 e teste 136, separados por grupos sem duplicação de entrada completa. Gabaritos independentes do parser, definidos na autoria dos cenários; 16 paráfrases positivas não reconhecidas, contabilizadas como erros de cobertura semântica.
- [x] Ablação de ordem superficial e redes semânticas congeladas; medição também no subconjunto compatível com as interfaces anteriores, sem truncar expressões ou inferir estados iniciais.
- [x] Teste: 88/88 estados e ordens, 48/48 recusas gramaticais, 48/64 suportados semânticos exatos, risco observado 0/48, 0/32 falsos aceites OOD sem alvo positivo. 560 testes, 12/12 CLI, reprodução do corpus e relatório.
- [x] Revisão composicional de proposta neural v2 rejeitou 30/30 erradas e preservou 13/23 corretas; ainda baixa cobertura suportada (13/64), não promovida a filtro obrigatório.
- [ ] Não demonstrado entendimento temporal geral: a gramática e as transições são hand-coded; não houve treino novo. Nenhuma leitura de base, grounding de entidades ou execução de eventos neste modo. H-06 permanece pendente.

### Trabalho realizado: 0.1.7 — Aprender a reconhecer o evento, preservar a composição

- [x] Corpus original de 400 segmentos novos + 56 aliases históricos de treino, famílias separadas em treino, validação, calibração e teste; 144 cenários compostos retidos construídos com expressões de teste e âncoras fixas.
- [x] MLP própria de classes conjuntas de predicado/efeito, incluindo classe unsupported por aridade, softmax mascarada, CE e gradientes manuais, treino com três sementes (21.200 parâmetros). Vocabulário apenas de treino.
- [x] Alias exato e Jaccard de treino como baselines, decisão fixa, política confiança/margem selecionada em calibração separada, oráculo de eventos e comparação do sistema híbrido por trilha e estado terminal.
- [x] Resolução aprendida somente para segmento não declarado; interpretação explícita da ordem/negação, rejeição de toda a sequência no primeiro evento não resolvido, fingerprint do contrato. CLI separado, sem execução de eventos, inferência ou confirmação.
- [x] Teste: decisão fixa 42/72 suportados exatos, 31/73 risco, 11/24 falsos aceites fora do contrato; calibração sem aceites úteis (fallback always_abstain). Composição com eventos anotados 120/120 trilhas e estados exatos, 24/24 recusas; composição fixa 36/120 trilhas exatas e 58/120 estados, 21/24 falsos aceites OOD. As metas de evento e sequência **não foram atingidas**.
- [x] 598 testes, 11/11 CLI, reprodução de pesos, relatório e corpora. Não mudar semente ou limiar depois da observação do teste. Correção explícita de desempate em política sem aceites: preferir recusa total ao limiar baseado em zero observações; nenhuma mudança em pesos, aceites ou métricas.
- [ ] Aprender a distinguir evento afirmado, efeito e relação em novos exemplos; erro acumulado em sequências impede promover a rede. H-06 continua pendente.

### Trabalho realizado: 0.1.8 — Fatoração da semântica de eventos e contraste difícil

- [x] 720 expressões novas por famílias nominais e contraste modal/efeito; cinco partições, 232 exemplos históricos exclusivamente de treino (448 treino efetivo). Componentes de calibração de sequência disjuntos dos de calibração de evento.
- [x] Rede de cabeças condicionais ocorrência → predicado → efeito condicionado ao predicado. CE conjunta, derivadas manuais e máscara de perdas (OOD só ocorrência). Comparação com rede plana retreinada no mesmo corpus, vocabulário, largura, sementes e orçamento; 20 vs. 14 logits, portanto pequena diferença de parâmetros.
- [x] Três sementes por arquitetura escolhidas por validação; calibração separada em dois níveis, confiança/margem de evento e produto heurístico de scores de eventos aprendidos em sequência completa. Alias exato prioritário, recusa atômica, CLI isolado, nenhum acesso a base ou execução.
- [x] Teste novo de 180 eventos: plana calibrada 73/120 suportados, risco 3/76, OOD 3/60 (critérios atingidos); fatorada 100/120 suportados, risco 7/107, OOD 7/60 (11,67%; meta de 10% falhou).
- [x] Teste composto 320: oráculo 240/240 trilhas válidas e 80/80 recusas; plana calibrada 93/240 válidas e 3/80 OOD, cobertura abaixo de 50%; fatorada somente com política local de evento 146/240 e 6/80 OOD no teste, mas falhou calibração de sequência (8/48 OOD na calibração antes da porta; nenhum limiar admissível não trivial). Selecionou fallback de recusa aprendida. Não retirar essa porta depois de observar o teste.
- [x] 631 testes, 12/12 CLI, reprodução integral de pesos e relatórios, ambos os corpora reproduzidos byte a byte. Preservar métricas, checkpoints e limites dos experimentos anteriores.
- [ ] Reconhecimento de modalização inédita continua gargalo; não se demonstrou superioridade global da fatoração. H-06 permanece pendente.

### Trabalho realizado: 0.1.9 — Elegibilidade de ocorrência e modalidade

- [x] Rede própria de quatro modalidades (afirmado, intenção, atribuído, incerto) com regressão softmax esparsa e SGD, em duas representações posicionais: palavras e palavras + n-gramas de caracteres. Sem regra de marcadores no runtime. O backbone E-018 fica congelado e vinculado por hash.
- [x] 780 novas expressões prefixais em 52 famílias nominais, 448 sequências e 72 casos sufixais diagnósticos; marcadores exatos segregados por partição prefixal. Formas verbais, raízes e construções podem reaparecer; não alegar que famílias semânticas inteiras foram todas inéditas.
- [x] Seleção de época/semente por CE de validação, calibração conjunta do gate/evento em partição própria, porta de sequência em outra partição. Mantidos os limites target de ≥50% dos suportados exatos e ≤10% risco e OOD, no teste prefixal.
- [x] Resultado: ambos gates 69/72 eventos válidos, 1/70 risco, 0/108 falsos aceites; 98/132 sequências completas, 0/98 risco, 0/60 OOD. Sem gate, recusa total após recalibração. Subword 150/180 classes modais exatas contra 144/180 word, mas sem ganho integrado.
- [x] Diagnóstico de escopo: ambos aceitam 34/72 ressalvas sufixais indevidamente. Sem promoção para língua livre; preservação da gramática explícita, dos checkpoints e dos relatórios antigos. 660/660 testes e 10/10 cenários CLI, reexecução idêntica.

### Trabalho realizado: 0.2.0 — Escopo de modalidade no segmento inteiro

- [x] Quatro representações comparadas em dados e orçamento de treino comuns: prefixo de três palavras, indicadores globais, posição relativa, pooling de atenção aprendido de zero. Redes lineares esparsas e gradientes de atenção próprios; sem transformer pronto ou modelos externos. Atenção readout não é self-attention e parâmetros não são iguais.
- [x] 1.296 expressões, 48 famílias, 504 sequências; 24 diagnósticos de ressalvas empilhadas. Retenção de formas exatas e três famílias de raiz inteiras no teste, em relação a todo desenvolvimento E-020. Estratos de posição prefixal/interna/sufixal, raiz vista/inédita e cobertura afirmativa de grupo com substantivos de colisão lexical.
- [x] Seleção por CE de validação; calibração local conjunta e de sequência separada, limites de 10% risco/OOD global e OOD por posição e por raiz no evento; 50% cobertura válida mínima no teste. Estoque histórico congelado.
- [x] Teste: global 64/72, relativo 65/72 eventos exatos; ambos 0/252 OOD (108 prefixais, 72 internos, 72 sufixais, 84 de raiz inédita). 107/132 trilhas exatas e 0/84 OOD. Prefixo 36/72, sequência fallback; atenção 54/72, risco 7/61 e sequência fallback. Diagnóstico empilhado 0/24 em todos, inclusive controles, logo não prova aninhamento.
- [x] 688 testes e 33/33 CLI; quatro checkpoints e três relatórios reproduzidos, corpora idênticos. Mantidos os comandos históricos; revisão compartilhada não muda a saída E-019. Atenção é evidência de distribuição de pesos, não explicação causal. Sem promoção à linguagem livre.

### Trabalho realizado: 0.2.1 — Anexação explícita de operadores e proposta aprendida de árvore

- [x] Árvore tipada com evento, negação, relato, intenção, possibilidade, condição e sequência. Gramática de colchetes/parênteses e spans normalizados; separa operador e conteúdo lexical. Recusa entradas sem estrutura suficiente, limites de tamanho/profundidade/nós e hashes do contrato.
- [x] Interpretador declarativo de estado hipotético, com vínculo integral das folhas antes de compor, bloqueadores ancestrais separados por ramo e trilha auditável. Condição e dupla negação conservadoras, não inferência booleana; ramos válidos retidos são distintos de erros não resolvidos. Não executa nada.
- [x] Dois classificadores softmax próprios (palavras/subwords), cinco classes incluindo não suportado, propõem tipo de marcador em span explicitamente delimitado. Seleção validação CE, calibração marcador e árvore disjuntas. O modo de proposta nunca retorna estado. E-020 e E-018 congelados, baseline argmax E-020 inadequado documentado.
- [x] 135 marcadores, 576 árvores; 320 árvores teste, 100 pares de palavras idênticas (60 mesma ordem sem delimitadores, 40 terminal diferente), topologias condicionais novas. Oráculo estrutural 240/240 + 80/80 recusas; oráculo semântico 220/220 + 100/100 recusas.
- [x] Subword 18/20 marcadores válidos, 0/5 OOD; 200/240 árvores propostas exatamente, 0/80 OOD. Word fallback de marcador, apenas 40/240 controles declarados. Diagnóstico offline árvore subword + folhas congeladas 173/220 semânticas, sem autorização para estados aprendidos via CLI. 733 testes e 28/28 CLI, reprodução byte a byte.
- [ ] Não se aprendeu a anexação em texto sem delimitadores: os delimitadores dão a topologia. Preservar essa limitação para a próxima investigação.

### Trabalho realizado: 0.2.2 — Fronteiras lexicais e floresta de escopo plana

- [x] Construir corpus com spans e conjuntos de árvores, incluindo alternância de anexação e ambiguidades de associação.
- [x] Implementar classificador de spans sem contexto exterior, chart exaustivo limitado e oráculo de fronteiras/rótulos.
- [x] Calibrar conjuntos e medir risco, OOD, falsa unicidade, recuperação de spans e cobertura; preservar E-021.
- [x] Propostas sem efeito ou seleção arbitrária de leitura; manter interpretação declarada autoritativa.
- [ ] Contextualização de fronteiras e extrapolação para topologias inéditas: não concluídas neste marco, transferidas à pesquisa seguinte.

### Trabalho realizado: 0.2.3 — Contexto lexical e lattice de múltiplos papéis

- [x] Corpus independente de 768 superfícies com ambiguidade de fronteira, papel e anexação; 36 casos de topologia inédita no teste.
- [x] Modelo próprio de spans com janela local exterior, alvos uniformes multi-rótulo, chart E-022 preservado, comparação local/contextual e single/multi.
- [x] Calibração com três tetos de risco, oráculos de spans/papéis, diagnóstico de cobertura sem restrição. Resultado negativo de promoção: as quatro políticas selecionadas são somente declarado.
- [x] Propostas sem estado, hash de artefatos, recusa atômica. Clarificação automática não implementada; ambiguidade é listada sem executar.

### Trabalho realizado: 0.2.4 — Revisão listwise de conjuntos fechados

- [x] Envelope lexical expandido do modelo E-023 congelado, fusão única report + event como candidato a átomo, sem estado e sem alterar E-023.
- [x] Grupos de árvores por assinatura lexical; hipóteses de conjuntos são uniões de grupos completos, não subconjuntos arbitrários de anexações.
- [x] Softmax listwise sobre até 127 conjuntos e opção rejeição, dois modelos, seeds e calibração; corpus novo e topologias reservadas.
- [x] Comparar gerador, envelope, oráculos, risco de conjunto, falsa unicidade e OOD. Ambos revisores passaram metas sintéticas; aditivo menor risco observado.
- [ ] Avaliar recusa quando há envelope competitivo mas gold ausente: não houve alvos de rejeição com conjuntos não vazios em treino/validação. Transferido prioritariamente.

### Trabalho realizado: 0.2.5 — Crítica sob envelope incompleto e adversarial

- Construir famílias independentes de E-024, com envelopes que contenham candidatos plausíveis, mas nenhum conjunto gold representável ou todos fora do domínio. Em treino/calibração, criar intervenções controladas que removam o grupo correto, adicionem grupos espúrios, ou alterem papéis mantendo cobertura superficial. Separar treino/validação/calibração/teste por texto e família; não contaminar teste histórico.
- Treinar revisor de completude/recusa com negativos competitivos, comparar E-024 congelado e oráculo de seleção; isolar recusa por inexistência de candidato, por lista incompleta e por política de confiança.
- Medir falsa aceitação com envelope não vazio, falsa unicidade, cobertura válida, risco e custo; avaliar mudanças de distribuição e topologias. Quando não há leitura completa confiável, recusar ou solicitar clarificação, não inventar gold.
- Não promover propostas a estados. Não alterar E-024 retroativamente; aprovar nova fase somente por critérios pré-definidos.

### Trabalho realizado: 0.2.6 — Recuperação independente de papéis ausentes

- Separar geração de hipóteses de decisão de aceite. Investigar pares de operadores confundidos (report/negate), ampliar geração com um segundo modelo próprio treinado em novas famílias, medir inclusão representável e desacordo.
- Testar perdas do gerador que afetam tanto envelope de referência quanto apresentado, sem depender da disponibilidade do grupo removido. Incluir negativos lexicais de outras superfícies, outras topologias e desconhecidos difíceis, sem calibrar nos testes históricos.
- Comparar gerador congelado, alternativo e união, guardião congelado e novo guardião calibrado; medir teto oracular, risco, OOD, falsa unicidade, cobertura e custo. Não tratar um envelope expandido como conjunto de verdades.
- Considerar recusa explícita ou pedido de esclarecimento se o desacordo não for resolvido. Preservar todos os checkpoints publicados. Não executar ações ou estados derivados de proposta aprendida.


### Trabalho realizado: 0.2.7 — Generalização composicional e léxico fatorado

- Investigar o efeito de posição e contexto em spans dentro de estruturas inéditas: em E-026 todos os 15 golds irrepresentáveis são de topologias condicionais inéditas, e três conjuntos recuperáveis por combinação cruzada foram recusados pelo revisor.
- Construir corpus de novas famílias estruturais com combinações separadas de raízes, objetos, posição e conectores; balancear condição inicial/final, profundidade, marcador isolado e encadeamento. Teste com topologias combinadas não vistas e foils cuja raiz é conhecida, mas objeto muda. Não usar os casos históricos para escolher pesos ou limiares.
- Comparar fatoração de evidência de núcleo verbal, objeto e limite de span, invariância a contexto irrelevante, e modelo atual congelado. Medir tanto recuperação lexical e oráculo de conjunto quanto decisão de emissão. Definir metas para estratos difíceis separadas da média; recusa total não conta como resolução.
- Preservar limites computacionais e todos os checkpoints; testar formas de esclarecimento sem executar estados. Nenhum modelo externo.

### Plano histórico da fase 0.2.8 — Invariância a modificadores e crítica composicional por constituintes

- Construir novo corpus cruzando quantidade de modificadores (zero, um, dois), raízes e posição com papéis de intenção; separar objeto de marcador, comprimento de rótulo e contexto exterior. Reservar recombinações efetivamente inéditas no teste e evitar que um comprimento identifique uma partição.
- Comparar features de núcleo e frame invariantes a modificadores, classificação local E-027 congelada e modelos fatorados por constituintes. Medir recall de spans intent/event por comprimento e combinação, teto do chart e custo. Preservar gate e ablação de suporte; não presumir que uma chave licenciada certifica sentido.
- Treinar guarda composicional que avalie subárvores ou grupos (não somente características globais de texto) para reduzir recusa de estruturas nested_right completas. Separar stress sem gold, falsos aceites por objetos incompatíveis e falsos negativos em estruturas completas.
- Manter meta de >=50% em topologias inéditas (além de metas agregadas e por estratos) e avaliar em corpus novo. Não alterar limiares do experimento histórico. E-026 e E-027 continuam disponíveis para pesquisa; não executar estado.

### Plano histórico da fase 0.2.9 — Modificadores funcionais e crítica diversa

- Modelar a diferença entre modificador neutro e operador de postura no domínio controlado; comparar recusa por ausência de evidência, licenças supervisionadas e representação modal explícita.
- Reservar novas famílias e superfícies, reportar risco e aceitação OOD por classe e preservar cobertura de intenções e topologias inéditas. Não retocar o teste E-028.
- Usar evidência alternativa para o crítico, explicitando dependência dos erros; sem ações ou estados.

### Plano histórico da fase 0.2.10 — Evidência contextual e crítica de função

- Aprender função de modificadores por contrastes e paráfrases supervisionados, com contexto e separação de famílias lexicais novas.
- Investigar um crítico de função/posição que não dependa unicamente da superfície literal, sem tratar confiança de prefixo como verdade; avaliar erros correlacionados.
- Fixar critérios por estrato, manter comparações congeladas E-028/E-029, explicitar incerteza ou pedir esclarecimento quando não houver evidência. Sem execução de estados.

### Plano histórico da fase 0.2.11 — Proveniência e confiabilidade de evidências

- Representar fontes, linhagens e dependência dos testemunhos; separar afirmação, origem verificável e confiança em conteúdo.
- Testar novo corpus com evidências confiáveis e conjuntamente enganosas; comparar recusa/hipóteses, duplicação e contrapontos. Não supor que autenticação de origem prove veracidade.
- Manter metas por estrato, evidência externa adicional ou incerteza explícita; congelar E-030 e rotas anteriores. Nenhuma ação/estado.

### Plano histórico da fase 0.2.12 — Contestação e verificabilidade

Investigar evidência adicional que possa ser confrontada com um domínio formal verificável, separar hipótese de validação, registrar contraprovas e recusar conclusão quando a fonte do gold não é observável. Congelar E-031. Sem confundir verdade no domínio formal com verdade de língua livre.

### Plano histórico da fase 0.2.13 — Observações reproduzíveis

Investigar a reprodução de observações por mecanismos formais separados do proponente e da tabela alegada. Testar divergência entre resultados declarados e reproduzidos, entrada errada, incompletude e dependência da referência de execução; não confundir modelo de referência controlado com observação empírica do mundo. Congelar E-032, manter ausência de execução de estado.

### Plano histórico da fase 0.2.14 — Aquisição ativa de evidência

Investigar seleção de experimentos por redução de ambiguidade e custo: dado conjunto de hipóteses, escolher observação que possa distingui-las, explicitar quando não há acesso a observação discriminante e registrar a informação que falta. Não tentar resolver contraprova com os mesmos dados indistinguíveis, nem executar ações externas. Congelar E-033.

### Plano histórico da fase 0.2.15 — Observações falíveis

Investigar contrato explícito de ruído ou número limitado de respostas erradas, conjuntos de hipóteses compatíveis com esse limite, seleção de observações discriminantes robustas e recusa quando a separação não basta. Comparar com E-034 ideal congelado. A garantia depende da hipótese verdadeira pertencer à família e do limite de erros, não vale contra falsidade coordenada sem limite. Não executar ações externas.

### Plano histórico da fase 0.2.16 — Fontes heterogêneas e limites de erro

Investigar contratos com grupos de origem, limites locais e global de erros, dependências declaradas, conjuntos de hipóteses sob premissas alternativas e análise de sensibilidade a limites. Testar fontes ruidosas e coordenadas sem estimar confiabilidade real a partir de concordância apenas. Comparar com E-035 congelado e manter a distinção entre garantia condicionada e veracidade. Sem ação externa.

### Plano histórico da fase 0.2.17 — Incerteza de proveniência

Investigar hipóteses alternativas sobre atribuição de origem, grupos de dependência sobrepostos e análise de sensibilidade à topologia de fontes. Comparar com a partição fixa de E-036, mantendo o modelo finito e oráculo independente. Não confundir linhagem declarada, proveniência verificada e independência causal. Manter E-036 congelado.

### Plano histórico da fase 0.2.18 — Auditoria ativa de proveniência

Investigar sondas de conteúdo e sondas de auditoria de configuração com previsões distintas, preservar pares (hipótese, configuração) e escolher consultas adaptativas sob orçamento comum. Comparar com aquisição somente de conteúdo E-037 e separar identificação da hipótese de identificação da configuração. Resultados de auditoria também são condicionados ao modelo de erro e não autenticação real. Manter E-037 congelado.

### Plano histórico da fase 0.2.19 — Contestação de cobertura do contrato

Investigar a inclusão de classes explícitas de desconhecido (hipóteses/configurações ausentes), observações de falsificação do conjunto declarado e trade-off entre cobertura e recusa. Comparar com E-038 congelado em cenários dentro e fora de contrato. Não reconstruir hipóteses ausentes como fatos; quando vetores de resposta de mundos distintos são idênticos, caracterizar impossibilidade de separação.

### Plano histórico da fase 0.2.20 — Expansão controlada de hipóteses

Investigar geração de candidatos parciais por discrepâncias em família finita e testar previsões em sondas não usadas para propor. Comparar guarda congelada E-039, propostas por memorização e generalização estruturada; distinguir hipótese proposta, evidência disponível e confirmação; manter desconhecidos quando não houver discriminação. Não preencher observações ausentes como fatos ou promover automaticamente novos candidatos.

### Plano histórico da fase 0.2.21 — Seleção prospectiva de validação

Investigar seleção de sondas que discriminem candidatos comprometidos por descoberta sob orçamento, mantendo conjunto fixo e observações de auditoria cega. Comparar seleção fixa, gulosa e minimax; medir redução de ambiguidade sem eliminar verdade representável, contraprovas fora da família e custo. Não confundir validação eficiente com cobertura da gramática. Congelar E-040 e evitar ajuste após ver respostas.

### Plano histórico da fase 0.2.22 — Validação robusta de hipóteses

Combinar o conjunto comprometido de E-040/E-041 com limites de erro explícitos e uma alternativa externa declarada. Medir preservação de verdade sob ruído admissível, ambiguidade, custos e abstinência frente a mundos não representados; comparar com E-041 exato congelado. Não presumir limite de erro verdadeiro ou descobrir proveniência por concordância.

### Plano histórico da fase 0.2.23 — Descoberta robusta de hipóteses

A cota de E-042 não protege a geração de hipóteses contra descoberta falível. Investigar enumeração da família esparsa sob cotas explícitas e separadas de descoberta e validação, manter candidatos e discrepâncias comprometidos antes da validação, comparar com E-040/E-042 congelados. Avaliar ruído em uma ou ambas as fases, custo de ambiguidade, alternativas externas e contraexemplos fora do envelope, sem promover fatos nem estimar cota a partir do teste.

### Próxima fase proposta: 0.2.24 — Desenho ativo da descoberta

Investigar escolha prospectiva de pontos discovery da família integral sob orçamento e cota de erro, antes de comprometer a proposta e sem observar validation/reserved. Comparar ordem fixa com minimax; testar se reduzir previamente o pior resíduo diminui a ambiguidade conjunta observada em E-043. Preservar partições, orçamento/cotas independentes, trilha reexecutável e referências cegas. Não ampliar tolerância retrospectivamente para obter a resposta desejada.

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
| D-022 | 25/12/2026 | Corpus original sintético de 320 documentos, splits determinísticos e manifesto com hashes | Evitar corpus externo não autorizado; laboratório controlado, sem pressupor generalização do português | Implementada em 0.0.6 |
| D-023 | 25/12/2026 | UTF-8 byte IDs, BOS/EOS, 64 fusões BPE aprendidas só no treino; sem normalização do texto de entrada | Reversibilidade, independência e tratamento de caracteres inéditos | Implementada em 0.0.6 |
| D-024 | 25/12/2026 | Unigramas e bigramas com suavização aditiva e avaliação incluindo EOS; bits por byte para comparar tokenizações | Baseline auditável sem modelos externos e métrica adicional em escala comparável | Implementada em 0.0.6 |

| D-025 | 25/12/2026 | MLP causal com janela 4, embeddings 8, tanh 16, softmax completo (BOS excluído) | Primeiro modelo neural auditável sem depender de framework; comparar em BPE64 | Implementada em 0.0.7 |
| D-026 | 25/12/2026 | Agrupar contextos idênticos e ponderar pelo número de transições; minibatches de 32 grupos, Adam próprio, 22 épocas, seleção pela validação | Reduzir custo computacional sem alterar a perda do lote agrupado; não tocar no teste durante seleção | Implementada em 0.0.7 |
| D-027 | 25/12/2026 | Checkpoint JSON com vocabulário embutido, relatório com hashes, decodificação limitada gulosa ou por temperatura, indicação explícita de UTF-8 inválido | Persistência exata, reprodução e diagnóstico de falhas de geração | Implementada em 0.0.7 |

| D-028 | 25/12/2026 | Transformer decoder-only de um bloco, uma cabeça, posições treináveis, três LayerNorm, feed-forward tanh e conexões residuais | Implementação inicial auditável e diferenciável inteiramente própria | Implementada em 0.0.8 |
| D-029 | 25/12/2026 | Controle uniforme causal retreinado com pesos iniciais idênticos, janela 4, Adam e mesmo orçamento do MLP; pesos Q/K inativos no controle | Isolar a aprendizagem de pesos de atenção nesta arquitetura, deixando registrada a diferença de parâmetros efetivamente ativos | Implementada em 0.0.8 |
| D-030 | 25/12/2026 | Preservar checkpoints MLP, Transformer aprendido e uniforme; registrar resultado negativo e concentração de pesos em validação | Não confundir sofisticação arquitetônica com melhoria empiricamente demonstrada | Implementada em 0.0.8 |

| D-031 | 25/12/2026 | Consultas estruturadas assinadas, rascunho de recuperação direta, fecho completo como autoridade relativa à base, crítica de cobertura/estado/provas | Integrar módulos auditáveis sem tratar probabilidade textual como evidência | Implementada em 0.0.9 |
| D-032 | 25/12/2026 | Reparar rascunho pelo fecho confiável e revisar novamente; abster globalmente se orçamento de fecho for excedido ou revisão não passar | Evitar liberação de rascunho não verificado, não confundir desconhecido com computação incompleta | Implementada em 0.0.9 |
| D-033 | 25/12/2026 | MLP 0.0.7 seleciona frases fixas semanticamente aprovadas pelo menor custo logarítmico por byte; fallback determinístico e snapshot de pesos | Integrar o modelo neural sem delegar decisões de verdade, mantendo Transformer em pesquisa | Implementada em 0.0.9 |
| D-034 | 25/12/2026 | Avaliação nova por grafos, oráculo BFS/DFS e verificação de provas específicos independentes do motor, 8 defeitos pareados e estresse de prova alternativa | Medir H-04/H-05 e expor falso alerta da revisão canônica | Implementada em 0.0.9 |

| D-035 | 25/12/2026 | Certificado genérico: fontes reais por literal assinado, substituição consistente, regra e premissas declaradas, ranks acíclicos e relevância ao alvo | Aceitar provas alternativas sem exigir coincidência com o caminho canônico; manter checagem do estado completo pelo fecho | Implementada em 0.1.0 |
| D-036 | 25/12/2026 | Modo geral por padrão no orquestrador; modo canônico explicitamente reservado ao replay de E-009 | Corrigir falso alerta sem reescrever os resultados históricos | Implementada em 0.1.0 |
| D-037 | 25/12/2026 | CLI local via módulo Python, JSON schema 1 estrito, códigos de saída 0/2/3, limites e manual | Protótipo reproduzível sem dependências de execução, servidor ou APIs externas | Implementada em 0.1.0 |
| D-038 | 25/12/2026 | Aceitação em três famílias de regras, oráculo booleano independente, provas alternativas e subprocessos CLI | Testar generalidade além dos grafos e a interface efetivamente executada | Implementada em 0.1.0 |
| D-039 | 25/12/2026 | Gramática finita, léxico e restrições de tipos declarados; preservar acentos e negação | Separar interpretação de inferência e evitar invenção de entidades | Implementada em 0.1.1 |
| D-040 | 25/12/2026 | Enumerar todos os candidatos sem escolha implícita; recusar se exceder orçamento | Evitar transformar lista parcial em certeza | Implementada em 0.1.1 |
| D-041 | 25/12/2026 | ID de confirmação SHA-256 vinculado a gramática, léxico, entrada normalizada e literal, antes de leitura da base | Impedir seleção acidental incompatível, sem alegar autenticação | Implementada em 0.1.1 |
| D-042 | 25/12/2026 | Avaliar conjuntos exatos e estados por candidato confirmado, além de cenário CLI sem base disponível | Medir interpretação e execução separadamente; comparar com escolha forçada | Implementada em 0.1.1 |
| D-043 | 26/12/2026 | Semântica de lista ordenada, sem conjunção nem ação, cláusulas separadas por ponto e vírgula | Preservar escopo e sinal de cada pedido | Implementada em 0.1.2 |
| D-044 | 26/12/2026 | Contexto JSON com vínculo direto @nome → constante e checagem de tipos | Resolver referências sem expansão textual ou memória implícita | Implementada em 0.1.2 |
| D-045 | 26/12/2026 | Deduplicação de consultas só na execução e mapa explícito cláusula→consulta | Evitar perder a associação entre intenções, incluindo posições repetidas | Implementada em 0.1.2 |
| D-046 | 26/12/2026 | Produto de conjuntos com pré-checagem de cardinalidade e confirmação do plano integral vinculada ao contexto | Evitar escolha parcial, execução antes da confirmação e reaproveitamento incompatível | Implementada em 0.1.2 |
| D-047 | 26/12/2026 | Corpus fechado de paráfrases por grupos; slots e sinais explícitos; quatro relações multirrótulo | Isolar aprendizado semântico da resolução de entidades e da prova | Implementada em 0.1.3 |
| D-048 | 26/12/2026 | Features binárias de palavras e trigramas internos, MLP tanh/sigmoid com BCE e SGD próprio, três sementes | Investigar aprendizado com derivadas verificáveis e baixo custo computacional | Implementada em 0.1.3 |
| D-049 | 26/12/2026 | Selecionar época e limiar pela validação, comparar aliases e Jaccard; publicar resultados de todas as sementes | Evitar selecionar pelo teste e ocultar resultados negativos | Implementada em 0.1.3 |
| D-050 | 26/12/2026 | CLI propose isolada, sem base/IDs de confirmação; preservar erros fora de domínio | O aprendizado propõe, não prova ou executa; 9/22 falsos aceites são limite crítico | Implementada em 0.1.3 |
| D-051 | 26/12/2026 | Novos pares contrastivos por grupos; treino anterior + novos grupos de treino apenas | Isolar erros semânticos difíceis sem reciclar teste antigo como verificação nova | Implementada em 0.1.4 |
| D-052 | 26/12/2026 | Ablação de features ordenadas (bigramas e bordas), mesmas sementes/dados/largura/orçamento e vocabulário por treino | Investigar a perda de ordem sem alegar controle de contagem de parâmetros | Implementada em 0.1.4 |
| D-053 | 26/12/2026 | Faixa de recusa, limiar simples, política de recusa integral e seleção restrita por risco/cobertura em validação | Medir custo de propostas incompletas e não forçar escolha | Implementada em 0.1.4 |
| D-054 | 26/12/2026 | Preservar escolha validada e marcar transfer_limits_passed=false; manter isolamento da inferência | Não confundir o sucesso de execução do experimento com aprovação da hipótese | Implementada em 0.1.4 |
| D-055 | 26/12/2026 | RNN própria tanh, pooling final + média, BCE mascarada e BPTT; proponente v2 congelado | Separar pesos, investigar dependência de ordem, manter arquitetura pequena | Implementada em 0.1.5 |
| D-056 | 26/12/2026 | Seis redes com mesma contagem de parâmetros, ordem original vs. lexical; quatro partições, bootstrap por grupos | Medir ordem sem confundir dimensão e separar seleção de calibração | Implementada em 0.1.5 |
| D-057 | 26/12/2026 | Acordo integral condicionado a fingerprint e grounding completo, sem propostas novas ou inferência | Criticar sem inventar nem transformar concordância em prova | Implementada em 0.1.5 |
| D-058 | 26/12/2026 | Preservar checkpoint de pesquisa mesmo com resultado negativo, não ativá-lo por padrão | Risco 1/1 e perda de todas as propostas corretas inviabilizam promoção | Implementada em 0.1.5 |
| D-059 | 26/12/2026 | Estado trivalente por predicado (ativo/inativo/desconhecido), efeitos declarados, não ocorrência como identidade | Separar conhecimento do estado de afirmação de negação; testar composição antes de aprendizado livre | Implementada em 0.1.6 |
| D-060 | 26/12/2026 | Gramática finita de ordem cronológica/retrospectiva, escopo binário exclusivo, trilha e recusa atômica | Não adivinhar escopo temporal nem aproveitar prefixo incompleto | Implementada em 0.1.6 |
| D-061 | 26/12/2026 | Gabaritos de estado e de suporte semântico separados, incluindo lacunas de aliases; ablação de ordem superficial e subconjunto compatível com redes anteriores | Evitar declarar acerto por recusar paráfrase positiva; medir utilidade e efeito da ordem | Implementada em 0.1.6 |
| D-062 | 26/12/2026 | Exigir cobertura suportada >= 50%, risco, OOD e falso aceite sem alvo <= 10%; revisão composicional de v2 somente diagnóstica | Boa rejeição isolada não basta e contrato conhecido não é aprendizagem | Implementada em 0.1.6 |
| D-063 | 26/12/2026 | Classes conjuntas por aridade (predicado, efeito) mais unsupported, CE softmax e MLP própria | Separar reconhecimento de evento da composição e tratar competição exclusiva entre classes | Implementada em 0.1.7 |
| D-064 | 26/12/2026 | 400 novos segmentos por famílias e 56 aliases de treino; quatro partições, composição retida com IDs de segmentos e gabarito independente | Medir transferência lexical e propagação de erro sem misturar treino e teste | Implementada em 0.1.7 |
| D-065 | 26/12/2026 | Alias exato primeiro, fallback neural optativo, contrato SHA-256, rejeição atômica e trilha com fonte | Preservar semântica controlada e impedir interpretação parcial/executável | Implementada em 0.1.7 |
| D-066 | 26/12/2026 | Recusa total explícita quando toda política admissível tem zero aceites; preservar semente escolhida pela validação | Zero aceitações não estima risco nem cumpre objetivo; diagnóstico fixo não vira rotina operacional | Implementada em 0.1.7 |
| D-067 | 26/12/2026 | Cabeças condicionais de ocorrência, predicado, efeito por predicado; perda conjunta mascarada | Investigar transferência composicional e elegibilidade distinta do efeito | Implementada em 0.1.8 |
| D-068 | 26/12/2026 | Retreinar rede plana no mesmo corpus, largura, sementes e orçamento; cinco partições por famílias, incluindo sequência-calibração disjunta | Comparar arquiteturas sem confundir ganho de corpus com ganho de fatoração e evitar selecionar sequência pelo teste | Implementada em 0.1.8 |
| D-069 | 26/12/2026 | Porta de sequência por produto heurístico dos scores locais, fallback explícito de recusa aprendida e prioridade de aliases | Medir propagação de erro e evitar resultado parcial; não assumir independência nem probabilidade factual | Implementada em 0.1.8 |
| D-070 | 26/12/2026 | Preservar plana e fatorada e publicar resultados completos, sem trocar regra de sequência após teste | Ganho de cobertura da fatorada não atingiu OOD; plana passou evento mas não sequência | Implementada em 0.1.8 |
| D-071 | 26/12/2026 | Congelar o backbone E-018 e aprender revisão de quatro modalidades por softmax esparso; hash integral | Isolar benefício da revisão sem alterar reconhecimento de predicado/efeito | Implementada em 0.1.9 |
| D-072 | 26/12/2026 | Comparar palavras e subwords posicionais com mesmos dados e orçamento; formas exatas retidas, três sementes | Medir transferência lexical e evitar tratar marcadores como compreensão geral | Implementada em 0.1.9 |
| D-073 | 26/12/2026 | Seleção CE, calibração conjunta gate/evento e depois sequência separada; controle congelado sem gate recalibrado | Controlar risco seletivo, cobertura e composição | Implementada em 0.1.9 |
| D-074 | 26/12/2026 | Publicar stress sufixal separado e não alterar limiares após resultados | Metas prefixais cumpridas, mas escopo global insuficiente; manter pesquisa optativa | Implementada em 0.1.9 |
| D-075 | 26/12/2026 | Comparar prefixo/global/relativo e pooling de atenção aprendido; mesma divisão e orçamento, dimensões explícitas | Medir acesso à posição de modalidade e efeito de capacidade sem alegar igualdade de parâmetros | Implementada em 0.2.0 |
| D-076 | 26/12/2026 | Retenção de famílias de raiz inteiras e falsos aceites estratificados por posição e novidade; calibração do evento/sequência separadas | Evitar ocultar erros de modalidade numa média | Implementada em 0.2.0 |
| D-077 | 26/12/2026 | Compartilhar resolução fail-closed com E-019; novo esquema e comando preservam hash, prioridade de alias e política de recusa | Manter compatibilidade histórica e impedir combinação acidental dos pesos | Implementada em 0.2.0 |
| D-078 | 26/12/2026 | Publicar quatro modelos, inclusive atenção reprovada e prefixo com fallback; manter stress empilhado diagnóstico | Complexidade não é prova de qualidade; avaliar escopo aninhado à parte | Implementada em 0.2.0 |
| D-079 | 26/12/2026 | Gramática de operadores explícitos com árvore, spans e associação a contrato temporal | Isolar representação de escopo e anexação sem presumir leitura livre | Implementada em 0.2.1 |
| D-080 | 26/12/2026 | Vínculo integral das folhas; retenção conservadora em negação/modalidade/condição, trilha por ancestral | Distinguir ramo conhecido não afirmado de erro; sem verdade, efeito real, dupla negação simplificada | Implementada em 0.2.1 |
| D-081 | 26/12/2026 | Classificar tipo do marcador delimitado por palavras/subwords; calibrar marcador e árvore em splits próprios | Medir generalização lexical e composição sem confundir com aprendizagem de parênteses | Implementada em 0.2.1 |
| D-082 | 26/12/2026 | CLI de proposta sem estado; diagnósticos de oráculos e folhas congeladas exclusivamente offline | Evitar promoção de árvore proposta para interpretação/execução, registrar cobertura e ambiguidade | Implementada em 0.2.1 |
| D-083 | 26/12/2026 | Chart por intervalos com gramática plana ambígua e alternativas completas | Não impor precedência arbitrária; oráculo permite separar representação e aprendizado | Implementada em 0.2.2 |
| D-084 | 26/12/2026 | Classificador esparso de seis papéis lexicais por span; word/subword; prioridade declarada | Isolar aprendizado de fronteira antes da contextualização; medir falsas unicidades | Implementada em 0.2.2 |
| D-085 | 26/12/2026 | Calibrar conjunto exato, risco, OOD e falsa unicidade; recusar integralmente ao exceder limites | Não emitir conjunto truncado nem tratar saída única como prova | Implementada em 0.2.2 |
| D-086 | 26/12/2026 | Lattice contextual multi-rótulo como etapa futura, não promover propostas a estados | Falsa unicidade observada por absorção de marcador numa folha | Implementada em 0.2.3 |
| D-087 | 26/12/2026 | Contexto de até dois tokens por lado, mesma quota lexical; alvos uniformes sobre papéis positivos | Isolar contexto e evitar forçar um único rótulo em caso anotado como dual | Implementada em 0.2.3 |
| D-088 | 26/12/2026 | Comparar single/multi com calibração de risco e falsa unicidade; mesmo chart E-022 | Não confundir aumento de cobertura com aprovação operacional | Implementada em 0.2.3 |
| D-089 | 26/12/2026 | Preservar fallback somente declarado nos quatro checkpoints; diagnóstico de maior cobertura separado | Nenhuma política aprendida passou simultaneamente as metas na calibração | Implementada em 0.2.3 |
| D-090 | 26/12/2026 | Próxima revisão baseada em conjunto de hipóteses e limites de fronteira, mantendo recusa | Fronteiras de átomo/relato e papéis espúrios persistem apesar do contexto | Implementada em 0.2.4 |
| D-091 | 26/12/2026 | Usar modelo E-023 congelado somente como gerador interno; expansão e fusão não recursiva | Recuperar fronteiras ausentes sem retreinar histórico ou promover política E-023 | Implementada em 0.2.4 |
| D-092 | 26/12/2026 | Grupos por assinatura de intervalos/papéis; enumerar todas as uniões até 7 grupos e rejeição | Preservar anexação sintática fechada, sem escolher uma árvore do mesmo grupo | Implementada em 0.2.4 |
| D-093 | 26/12/2026 | Softmax listwise sobre conjuntos por sentença, comparar aditivo e interações | Aprender critério de conjunto, não somente papéis locais | Implementada em 0.2.4 |
| D-094 | 26/12/2026 | Aprovar os dois revisores apenas como propostas sintéticas; destacar ausência de negativos competitivos | Zero OOD/falsa unicidade na amostra não prova rejeição sob candidatos espúrios | Implementada em 0.2.4 |
| D-095 | 26/12/2026 | Avaliar envelope incorreto não vazio e treinar recusa com negativos competitivos | Três conjuntos errados cujo gold não estava no envelope; 28 válidos não representáveis | Implementada em 0.2.5 |
| D-096 | 26/12/2026 | Congelar E-023 e E-024; treinar guarda binária de igualdade exata | Isolar efeito da recusa sem alterar seleção ou geração | Implementada em 0.2.5 |
| D-097 | 26/12/2026 | Intervir sobre grupos completos, comparar treino natural versus competitivo; peso total unitário por sentença | Expor falsos positivos por falta/excesso de hipóteses sem contar derivados como sentenças independentes | Implementada em 0.2.5 |
| D-098 | 26/12/2026 | Selecionar política por calibração de risco natural e aceites negativos; desativar ablação natural | Evitar falsa segurança por recusa vazia ou confiança condicional | Implementada em 0.2.5 |
| D-099 | 26/12/2026 | Investigar geração alternativa e referência também incompleta | Dois falsos aceites com gold ausente, report confundido com negate | Implementada em 0.2.6 |
| D-100 | 26/12/2026 | Segundo gerador com BCE multi-rótulo ponderada e características próprias | Não depender do softmax exclusivo nem dos escores E-023 | Implementada em 0.2.6 |
| D-101 | 26/12/2026 | Unir lattices antes do chart, revisor e guarda próprios com proveniência | Permitir análises cruzadas; preservar grupos completos e limites | Implementada em 0.2.6 |
| D-102 | 26/12/2026 | Separar treino/validação de cada componente e stress sem referência intacta | Evitar avaliação do revisor apenas em texto memorizado pelo gerador e eliminar observação direta da árvore removida | Implementada em 0.2.6 |
| D-103 | 26/12/2026 | Priorizar topologias inéditas e discriminação objeto/raiz; métricas estratificadas | 15 golds irrepresentáveis condicionais, três cruzados recusados e dois OOD de verbo conhecido aceitos | Implementada em 0.2.7 |
| D-104 | 26/12/2026 | Comparar classificação contextual e local pareadas, fatorar escore e suporte de quadro | Isolar contexto externo e avaliar objeto incompatível sem decorar localidade | Implementada em 0.2.7 |
| D-105 | 26/12/2026 | Não promover E-027 apesar dos ganhos agregados | 12/36 estruturas novas corretas, meta 50%; 12 golds completos recusados | Decisão de pesquisa 0.2.7 |
| D-106 | 26/12/2026 | Cruzar comprimentos/modificadores e avaliar guarda por constituintes | 72 golds perdidos em moldes com intenção e 12 nested_right recusados; comprimento confunde partição | Implementada em 0.2.8 |
| D-107 | 28/12/2026 | Tabelas supervisionadas por família e crítica por nova derivação | Recuperar estrutura sem outro classificador global; ablar vínculo objeto | Implementada em 0.2.8 |
| D-108 | 28/12/2026 | Não promover E-028 | 24/24 foils epistêmicos aceitos; OOD 15,38% >10% | Decisão de pesquisa 0.2.8 |
| D-109 | 28/12/2026 | Distinguir função do modificador e diversificar crítica | Erro comum das duas tabelas normalizadas | Implementada em 0.2.9 |
| D-110 | 28/12/2026 | Tabela funcional supervisionada, sondagem de prefixo e guarda literal | Separar neutralização e possível/negação explícita | Implementada em 0.2.9 |
| D-111 | 28/12/2026 | Não promover E-029 | 0/132 OOD, porém 0/48 válidos com superfícies novas | Decisão de pesquisa 0.2.9 |
| D-112 | 28/12/2026 | Usar evidência contextual distinta da superfície | Crítico conservador recusou 24 acertos do gerador em superfícies inéditas | Implementada em 0.2.10 |
| D-113 | 28/12/2026 | Contexto mascarado e pares alinhados em canais separados | Transferir função sem exigir superfície literal | Implementada em 0.2.10 |
| D-114 | 28/12/2026 | Não promover E-030 | 8/8 fontes conjuntamente corrompidas aceitas | Decisão de pesquisa 0.2.10 |
| D-115 | 28/12/2026 | Fixar registro de fonte por digest fora do pacote | Distinguir integridade de confiança | Implementada em 0.2.11 |
| D-116 | 28/12/2026 | Exigir raízes disjuntas por palavra e autorização de todas | Evitar cópia e origem comum declaradas | Implementada em 0.2.11 |
| D-117 | 28/12/2026 | Não promover E-031 | 8/8 falsos autorizados e formalmente independentes e risco 12,5% | Decisão de pesquisa 0.2.11 |
| D-118 | 28/12/2026 | Usar quatro funções abstratas e observações sem classe gold | Contrastar hipótese com comportamento finito | Implementada em 0.2.12 |
| D-119 | 28/12/2026 | Exigir todas as quatro entradas e classe compatível única | Identificação parcial pode ocultar exceção | Implementada em 0.2.12 |
| D-120 | 28/12/2026 | Não promover E-032 | 16/16 referências completas falsas aceitas e risco 28,57% | Decisão de pesquisa 0.2.12 |
| D-121 | 29/12/2026 | Usar circuito de portas limitadas com pin próprio | Reproduzir observações sem executar código arbitrário | Implementada em 0.2.13 |
| D-122 | 29/12/2026 | Completar observações por cálculo e recusar divergências | Separar ausência de declaração de declaração contraditória | Implementada em 0.2.13 |
| D-123 | 29/12/2026 | Não promover E-033 | 16/16 pares indistinguíveis e risco 14,29% | Decisão de pesquisa 0.2.13 |
| D-124 | 29/12/2026 | Definir experimentos binários limitados com custo e contrato/histórico pinados | Planejar busca de informação sem executar observações | Implementada em 0.2.14 |
| D-125 | 29/12/2026 | Otimizar pior resíduo por programação dinâmica e calcular garantia separada | Evitar adivinhação e distinguir orçamento de equivalência | Implementada em 0.2.14 |
| D-126 | 29/12/2026 | Aceitar metas de planejamento finito, manter isolamento consultivo | 108/108 contratos igualam oráculo, mas 24/24 falsos coerentes induzem erro | Decisão de pesquisa 0.2.14 |
| D-127 | 29/12/2026 | Manter folga de erro por hipótese sob limite global e explícito | Evitar eliminação prematura por resposta errada | Implementada em 0.2.15 |
| D-128 | 29/12/2026 | Planejar minimax de ramos sobrepostos e calcular separação por distância | Verificar possibilidade de identificação sob erro limitado | Implementada em 0.2.15 |
| D-129 | 29/12/2026 | Aprovar metas finitas condicionais, não promover a verdade | 56/56 contratos iguais ao oráculo, 0 falsas identificações dentro do limite, 12/12 fora do limite erradas | Decisão de pesquisa 0.2.15 |
| D-130 | 30/12/2026 | Modelar limites por grupo e global em perfis alternativos fixos no episódio | Evitar alternância indevida de pressuposto e voto por consenso | Implementada em 0.2.16 |
| D-131 | 30/12/2026 | Minimizar pior resíduo da união de conjuntos completos, expor interseção apenas como diagnóstico | Preservar verdade sob qualquer perfil admissível | Implementada em 0.2.16 |
| D-132 | 30/12/2026 | Aprovar metas finitas condicionais, não promover a fatos | 48/48 oráculo, 0 erradas na união; 18/24 contraprovas fora dos perfis erradas | Decisão de pesquisa 0.2.16 |
| D-133 | 30/12/2026 | Representar configurações completas com grupos sobrepostos, sem alternar configuração por resposta | Evitar perda da verdade sob atribuição de origem incerta | Implementada em 0.2.17 |
| D-134 | 30/12/2026 | Reutilizar recorrência E-036 congelada e expor coassociação condicional, sem inferir independência | Separar modelo de restrições e prova factual | Implementada em 0.2.17 |
| D-135 | 30/12/2026 | Aprovar metas finitas condicionais, sem promoção | 48/48 oráculo, zero erro sob união; 20/24 contraprovas fora das configurações erradas | Decisão de pesquisa 0.2.17 |
| D-136 | 30/12/2026 | Manter pares hipótese–configuração e cotas de erro por canal/combinadas | Evitar recombinar pares impossíveis e assumir auditoria infalível | Implementada em 0.2.18 |
| D-137 | 30/12/2026 | Priorizar pior resíduo de hipótese, desempatar por pares e calcular três garantias separadas | Distinguir identificação de conteúdo, configuração e par | Implementada em 0.2.18 |
| D-138 | 30/12/2026 | Aprovar metas finitas condicionais, sem promover autenticidade | 48/48 oráculo, zero erros sob contrato; 18/24 contraprovas de conteúdo e 12/16 de configuração sob adulteração de auditoria fora do limite erradas | Decisão de pesquisa 0.2.18 |
| D-139 | 30/12/2026 | Declarar padrões externos de respostas e manter a união com pares internos | Contestar cobertura sem transformar desconhecido em fato | Implementada em 0.2.19 |
| D-140 | 30/12/2026 | Aceitar par interno apenas se único sem externo; priorizar resolução de cobertura | Proteger contra aceitação fechada sob envelope explícito | Implementada em 0.2.19 |
| D-141 | 30/12/2026 | Aprovar metas finitas condicionais, não cobertura universal | 48/48 oráculo, zero falsos sob guarda, 10/18 desconhecidos coerentes não representados falsamente aceitos | Decisão de pesquisa 0.2.19 |
| D-142 | 30/12/2026 | Enumerar correções de grau/esparsidade finitos e deduplicar tabelas completas | Preservar explicações representáveis sob descoberta exata | Implementada em 0.2.20 |
| D-143 | 30/12/2026 | Fixar proposta inteira antes de validação disjunta e manter pontos cegos | Evitar memorização/cherry-picking e imputação de observação | Implementada em 0.2.20 |
| D-144 | 30/12/2026 | Aprovar enumeração condicional, não promover hipótese a fato | 192/192 oráculo, 128/128 representáveis preservados; 19 falsas unicidades fora da gramática, sensibilidade a ruído | Decisão de pesquisa 0.2.20 |
| D-145 | 30/12/2026 | Comprometer política, custos, orçamento e proposta integral | Reexecutar trajetória e rejeitar escolha posterior incompatível | Implementada em 0.2.21 |
| D-146 | 30/12/2026 | Otimizar máximo residual de tabelas distintas, testar singleton até término | Separar garantia condicional de média, custo ou verdade | Implementada em 0.2.21 |
| D-147 | 30/12/2026 | Aprovar seleção consultiva, não promoção | 192/192 oráculo; 128/128 verdades representáveis e falsos externos/ruído | Decisão de pesquisa 0.2.21 |
| D-148 | 30/12/2026 | Preservar candidatos por limite de discrepâncias validation e padrões externos explícitos | Evitar eliminação por um erro e distinguir hipótese de cobertura | Implementada em 0.2.22 |
| D-149 | 30/12/2026 | Priorizar cobertura ambígua e depois contagem interna, sem pesar padrões externos | Otimizar garantia condicional sob orçamento; suprimir consenso com externo vivo | Implementada em 0.2.22 |
| D-150 | 30/12/2026 | Aprovar robustez consultiva sob cota, não verdade ou cobertura universal | 128/128 verdade representável preservada sob erro, falsos known_only externos e perda sob dois erros | Decisão de pesquisa 0.2.22 |
| D-151 | 30/12/2026 | Enumerar gramática inteira e filtrar por discrepância discovery, sem mínimo esparso | Conservar todas hipóteses representáveis sob cota; compromisso integral | Implementada em 0.2.23 |
| D-152 | 30/12/2026 | Resetar contador apenas na fronteira de fase, cotas não transferíveis | Separar descoberta de validação e rejeitar uso de folga de uma fase na outra | Implementada em 0.2.23 |
| D-153 | 30/12/2026 | Aprovar preservação condicional, não identificação | 128/128 preservados com um erro por fase; nenhuma unicidade correta e nenhuma falsa no conjunto robusto | Decisão de pesquisa 0.2.23 |
| D-115 | 28/12/2026 | Investigar procedência, dependência e confiabilidade | Concordância interna não garante verdade | Proposta 0.2.11 |

### 7.2 Diário de atualizações

| Data | Versão/etapa | Alteração | Evidência | Próximo passo |
|---|---|---|---|---|
| 25/12/2026 | 0.0.0 documental | Definição da visão, princípios, hipóteses, marcos, critérios e apostila inicial | Estes documentos no repositório | Iniciar experimento de operações vetoriais e testes |
| 25/12/2026 | 0.0.1 | Núcleo numérico em Python puro, testes, microbenchmark, README e atualização da apostila | 44 testes aprovados; benchmark executado (ver ficha E-001) | Neurônio artificial e ativações |
| 25/12/2026 | 0.0.2 | Neurônio, identidade/sigmoid/tanh/ReLU, derivadas da saída, testes e laboratório didático | 81 testes aprovados; 67/67 verificações analítico-numéricas (E-002) | Aprendizado por gradiente e regressão |
| 25/12/2026 | 0.0.3 | Perdas, gradiente médio, treinamento de neurônio, regressão exata e ruidosa | 116 testes aprovados, 24/24 verificações de gradiente da perda, critérios H-01 atingidos (E-003) | Rede multicamadas e retropropagação |
| 25/12/2026 | 0.0.4 | Camadas densas, inicialização própria, retropropagação e experimento repetido XOR | 143 testes aprovados; 64/64 verificações de gradiente; H-02 apoiada nos cinco casos exploratórios (E-004) | Memória e inferência |
| 25/12/2026 | 0.0.5 | Memória simbólica, fatos e regras assinados, prova, conflito, abstenção, persistência e limites | 180 testes aprovados; 756/756 consultas sintéticas; baseline 411/756; H-04 apoiada no módulo isolado (E-005) | Representação linguística |
| 25/12/2026 | 0.0.6 | Corpus próprio, tokenização bytes/BPE, unigramas e bigramas, avaliação de texto reservado | 215 testes aprovados; 646/646 reconstruções; menor CE do bigrama em ambas as tokenizações (E-006) | Modelo neural de linguagem |
| 25/12/2026 | 0.0.7 | MLP causal, embeddings, retropropagação, Adam, geração limitada, checkpoint próprio | 248 testes aprovados; 41 coordenadas verificadas; CE de teste 1,028011 vs. 1,704568 do bigrama; amostras imperfeitas (E-007) | Atenção causal e Transformer |
| 25/12/2026 | 0.0.8 | Transformer causal próprio, atenção uniforme retreinada, gradientes analíticos, normalização e diagnósticos | 274 testes; 304 verificações de gradiente; 240 comparações de prefixo do checkpoint; atenção aprendida CE teste 1,558418 vs. uniforme 1,003771 e MLP 1,028011 | Integração experimental, crítica e pesquisa complementar de atenção |
| 25/12/2026 | 0.0.9 | Orquestrador, consultas estruturadas, revisão, reparo, abstenção, ranker neural de formulações | 311 testes; 240/240 estados de teste, 384/384 defeitos detectados e reparados; uma prova alternativa válida reprovada (E-009) | Protótipo 0.1.0 |
| 25/12/2026 | 0.1.0 | Verificador genérico, CLI e protocolo JSON, manual e aceitação além dos grafos | 354 testes, 240/240 estados, 174/174 certificados, 6/6 alternativas aceitas sem reparo, 10/10 cenários CLI (E-010) | Interpretação controlada 0.1.1 |
| 25/12/2026 | 0.1.1 | Português controlado, léxico tipado, conjuntos de interpretações, confirmação antes da consulta | 392 testes, E-011: 108/108 conjuntos exatos, 111/111 estados confirmados, 15/15 cenários CLI | Composição e contexto explícito 0.1.2 (proposta) |
| 26/12/2026 | 0.1.2 | Composição ordenada, contexto explícito, confirmação integral, diagnóstico por cláusula e associação de respostas | 432 testes, E-012: 90/90 conjuntos, 120/120 planos, 270/270 posições, 17/17 CLI | Proposta de interpretação semântica aprendida em 0.1.3 |
| 26/12/2026 | 0.1.3 | MLP semântica do zero, corpus original por grupos, proposta isolada, comparação e regressão | 461 testes, E-013: 43/54 vs. 33/54 Jaccard, 9/22 falsos aceites, 8/8 CLI | Robustez semântica/recusa 0.1.4 |
| 26/12/2026 | 0.1.4 | Seis treinos, corpus contrastivo v2, política seletiva e comparação com v1 congelado | 494 testes, E-014: 37/64 conjuntos exatos, 13/32 falsos aceites, risco 16/34; metas não transferiram | Verificador semântico e sequência 0.1.5 |
| 26/12/2026 | 0.1.5 | Crítico neural recorrente, sequência vs. ordem lexical, validação/calibração/teste separados, abstenção integral | 516 testes, 9/9 CLI; E-015: 18/19 erradas rejeitadas, 22/22 corretas rejeitadas, risco 1/1; falha de generalização | Composição de eventos e estados 0.1.6 |
| 26/12/2026 | 0.1.6 | Contrato de eventos, estado terminal, escopo, recusa atômica e E-016 com lacunas lexicais explícitas | 560 testes, 12/12 CLI; 88/88 estados, 48/64 positivos, 0/48 risco, 0/32 OOD; revisão de v2 13/23 corretas e 30/30 erros rejeitados | Proponente de eventos aprendido 0.1.7 |
| 26/12/2026 | 0.1.7 | MLP softmax de eventos, calibração confiança/margem, composição híbrida optativa | 598 testes, 11/11 CLI; fixo 42/72 eventos, 36/120 trilhas; calibrado 0 aceites; oráculo 120/120; metas não atingidas | Fatoração das classes e contraste difícil 0.1.8 |
| 26/12/2026 | 0.1.8 | Fatoração condicional, contraste nominal/modal, comparação plana e calibração de sequência separada | 631 testes, 12/12 CLI; eventos: plana 73/120, OOD 3/60; fatorada 100/120, OOD 7/60; sequências: plana 93/240, fatorada fallback zero; oráculo 240/240 | Elegibilidade de ocorrência e incerteza OOD 0.1.9 |
| 26/12/2026 | 0.1.9 | Revisão modal independente, palavras/subwords e backbone congelado; contraste prefixal e stress sufixal | 660 testes, 10/10 CLI; ambos gates 69/72 eventos, 0/108 OOD; 98/132 sequências, 0/60 OOD; stress 34/72 falso aceite | Escopo global de modalidade 0.2.0 |
| 26/12/2026 | 0.2.0 | Escopo do segmento, quatro arquiteturas, retenção de raiz e calibração estratificada | 688 testes, 33/33 CLI; global 64/72 e relativo 65/72, 0/252 OOD, 107/132 trilhas, 0/84 OOD; atenção 7/61 risco e fallback | Anexação de operadores e escopo lógico 0.2.1 |
| 26/12/2026 | 0.2.1 | AST delimitada, avaliação hipotética conservadora e classificador de marcador independente, dois comandos separados | 733 testes, 28/28 CLI; subword 18/20 marcadores, 200/240 árvores, 0/80 OOD; oráculos 240/240 estruturas e 220/220 semânticas; diagnóstico combinado 173/220 | Proposta de fronteiras/anexação 0.2.2 |
| 26/12/2026 | 0.2.2 | Chart plano, classificador de spans e conjunto exato de alternativas | 777 testes, 10/10 CLI; oráculo 210/210; subword 128/210, 50/84 ambíguas, 0/80 OOD, risco 10/138, falsa unicidade 1/84; word falha risco | Lattice contextual 0.2.3 |
| 26/12/2026 | 0.2.3 | Contexto exterior, soft targets e lattice multirótulo; análise de risco | 819 testes, 12/12 CLI; oráculo 207/207; quatro políticas só declarado 3/207; diagnóstico contextual multi 154/207 e 24/24 dual, 29/183 risco e 11/109 falsa unicidade | Revisão estruturada 0.2.4 |
| 26/12/2026 | 0.2.4 | Envelope expandido, fechamento por grupos lexicais, revisor listwise | 869 testes, 10/10 CLI; aditivo 152/183 (3/155 risco), estruturado 146/183 (12/158), 0/85 falsas unicidades e 0/48 OOD ambos; oráculo limitado 155/183 | Crítica de envelope incompleto 0.2.5 |
| 26/12/2026 | 0.2.5 | Guarda de exatidão e negativos competitivos por grupo | 894 testes, 10/10 CLI; 125/146 exatos, risco 2/127 versus 48/173 E-024; 0/60 OOD versus 45/60; 186/186 positivos e 2/387 negativos stress aceitos | Recuperação independente 0.2.6 |
| 26/12/2026 | 0.2.6 | Gerador multi-rótulo independente, união antes do chart e guarda sem referência intacta | 922 testes, 5/5 CLI; 190/205 oráculo união versus 157/205 antigo, 187/205 exatos, 2/189 risco, 2/60 OOD; stress 14/510 negativos aceitos | Generalização composicional e lexical 0.2.7 |
| 26/12/2026 | 0.2.7 | Invariância local, gate de quadro e teste por topologia/objeto | 951 testes, 5/5 CLI; 181/265 exatos, 0/181 risco, 0/108 OOD, mas 12/36 novos <50%; E-027 não promovido | Modificadores e guarda composicional 0.2.8 |
| 28/12/2026 | 0.2.8 | Licenças por constituintes, ablações e consenso de floresta | 981 testes, 4/4 CLI; 253/253 válidos e 36/36 inéditos, 24/156 OOD e 24/24 foils epistêmicos; E-028 não promovido | Modificadores funcionais 0.2.9 |
| 28/12/2026 | 0.2.9 | Funções lexicais, escopo e consenso literal | 1019 testes, 5/5 CLI; 205/253 válidos, 36/36 novel, 0/132 OOD, 0/48 superfícies inéditas; não promovido | Evidência contextual 0.2.10 |
| 28/12/2026 | 0.2.10 | Transferência lexical condicionada a evidências e crítica alinhada | 1061 testes, 5/5 CLI; 185/185 válidos, 48/48 inéditos apoiados, 40/40 novel; 8/120 recusas indevidas (8/8 corrupção conjunta); não promovido | Proveniência 0.2.11 |
| 28/12/2026 | 0.2.11 | Registro de evidências, raízes autorizadas e independência declarada | 1104 testes, 10/10 CLI; 56/56 válidos, 8/192 aceites indevidos, 8/64 risco; não promovido | Contestação e verificabilidade 0.2.12 |
| 28/12/2026 | 0.2.12 | Contestação em tabela booleana, pin e alvo, verificação exaustiva | 1142 testes, 19/19 CLI; 40/40 válidos, 16/248 aceites indevidos, 16/56 risco; não promovido | Observações reproduzíveis 0.2.13 |
| 29/12/2026 | 0.2.13 | Circuitos booleanos limitados, reprodução e reconciliação | 1190 testes, 24/24 CLI; 96/96 válidos, 16/264 aceites indevidos, 16/112 risco; não promovido | Aquisição ativa 0.2.14 |
| 29/12/2026 | 0.2.14 | Planejamento minimax adaptativo sob orçamento, equivalência e consulta | 1241 testes, 7/7 CLI; 54/54 oráculo no teste, 174/549 identificações ideais; 12/12 falsos coerentes induzem erro; consultivo finito | Observações falíveis 0.2.15 |
| 29/12/2026 | 0.2.15 | Inferência por discrepâncias, separação de Hamming e minimax robusto | 1288 testes, 7/7 CLI; 28/28 oráculo, 433/1064 corretas e 0 erradas dentro do limite; 6/6 fora do limite erradas | Fontes heterogêneas 0.2.16 |
| 30/12/2026 | 0.2.16 | Inferência por origem, perfis alternativos e minimax da união | 1340 testes, 7/7 CLI; 24/24 oráculo, 417/1490 corretas e zero erradas sob união; 8/12 contraprovas fora dos perfis erradas | Incerteza de proveniência 0.2.17 |
| 30/12/2026 | 0.2.17 | Configurações alternativas, restrições sobrepostas e minimax da união | 1397 testes, 7/7 CLI; 24/24 oráculo, 406/1256 corretas e zero erradas sob união; 10/12 contraprovas fora do envelope erradas | Auditoria ativa 0.2.18 |
| 30/12/2026 | 0.2.18 | Investigação conjunta por pares hipótese–configuração e sondas de auditoria | 1458 testes, 8/8 CLI; 24/24 oráculo, 744/2290 hipóteses e 546/2290 pares corretos, zero falsos sob cotas; 6/8 auditorias adulteradas induzem configuração errada | Contestação de cobertura 0.2.19 |
| 30/12/2026 | 0.2.19 | Padrões externos, guarda de cobertura e minimax | 1512 testes, 8/8 CLI; 24/24 oráculo; teste 110/748 internos corretos, 248/494 externos contestados, zero falsos aceites declarados; 5/9 desconhecidos não representados errados | Expansão controlada 0.2.20 |
| 30/12/2026 | 0.2.20 | Expansão de hipóteses por correção esparsa e validação prospectiva | 1571 testes, 8/8 CLI; 96/96 oráculo, 64/64 verdade representável, 7 corretas/10 falsas fora da gramática; não promovido | Seleção prospectiva de validação 0.2.21 |
| 30/12/2026 | 0.2.21 | Seleção adaptativa de validação sob orçamento | 1601 testes, 6/6 CLI; 96/96 oráculo; 64/64 verdade representável; pior resíduo 265 vs 275 guloso; 15 singletons corretos/8 falsos externos; não promovido | Validação robusta 0.2.22 |
| 30/12/2026 | 0.2.22 | Validação robusta sob cota e guarda externa | 1633 testes, 6/6 CLI; 96/96 oráculo por divisão; 64/64 retidos sob um erro vs 0/64 exato; guarda minimax 3/0 singletons, 3 externos não modelados known_only | Descoberta robusta 0.2.23 |
| 30/12/2026 | 0.2.23 | Descoberta e validação robustas com cotas separadas | 1668 testes, 7/7 CLI; 96/96 oráculo teste; 64/64 sob erro em cada fase vs 0/64 proteção incompleta; 82 mistos e nenhum singleton correto; não promovido | Desenho ativo da descoberta 0.2.24 |
| 31/12/2026 | 0.2.24 | Descoberta ativa sob orçamento e cota | 1690 testes; 56 mundos, 448 trajetórias, 3995 verificações; pior resíduo 2059 vs 2306 no teste, 24/24 verdades preservadas em cada cenário; não promovido | Guarda prospectiva de descoberta 0.2.25 |
| 31/12/2026 | 0.2.25 | Guarda externa prospectiva em duas fases | 1712 testes; 40 mundos, 480 trajetórias, 4096 verificações; 12/12 internos e 6/6 declarados preservados, 4/6 não modelados falsamente known_only no teste com erros | Contestação de cobertura residual 0.2.26 |
| 31/12/2026 | 0.2.26 | Contestação residual e abstenção | 1731 testes; 60 mundos, 180 trajetórias, 540 avaliações por oráculo; 12 falsos aceites envelope-only vs 0 residual, 105/108 abstenções teste | Planejamento ativo contra contramodelos 0.2.27 |
| 31/12/2026 | 0.2.27 | Planejamento ativo contra contramodelos | 1751 testes; 36 mundos, 216 trajetórias, 858 avaliações de estados; 15,60% redução agregada do pior componente externo, sem ganho de cobertura | Identificabilidade estrutural e custo mínimo de evidência 0.2.28 |
| 31/12/2026 | 0.2.28 | Identificabilidade estrutural e custo de evidência | 1773 testes; 36 mundos, 60 diagnósticos, 18.252 estados hipotéticos enumerados por métodos independentes; 32/40 limites positivos estruturais | Desenho prospectivo de experimentos discriminantes 0.2.29 |
| 31/12/2026 | 0.2.29 | Desenho experimental discriminante | 1795 testes; 36 contratos, 11364 atribuições, 5458 palavras compatíveis checadas; 18,17% menos pares confundíveis, sem ganho de certificados | Requisitos mínimos de observabilidade e reserva 0.2.30 |
| 31/12/2026 | 0.2.30 | Requisitos mínimos de observabilidade e reserva | 1817 testes; 60 modelos, 444 testemunhas essenciais, 17820 atribuições verificadas, 96 agendas mínimas; 24/24 nativos de teste sem separação universal com reserva | Certificação de propriedades parciais invariantes 0.2.31 |
| 01/01/2027 | 0.2.31 | Certificação de propriedades parciais invariantes | 1840 testes; 36 mundos, 144 trajetórias, 6556 verificações; 63/69 abstenções de pertencimento com conclusão parcial | Planejamento ativo orientado a propriedades 0.2.32 |
| 01/01/2027 | 0.2.32 | Planejamento ativo orientado a propriedades | 1861 testes; 144 pares, 1016 prefixos de planejamento, 30443 consultas verificadas; 471 vs 421 conclusões no teste dentro das cotas | Fronteira prospectiva custo-cobertura 0.2.33 |
| 01/01/2027 | 0.2.33 | Fronteira prospectiva custo-cobertura | 1884 testes; 144 pares, 584 fronteiras, 918 estados e 43294 propriedades verificadas; custo realizado −14,7% | Controles prospectivos de premissas 0.2.34 |
| 01/01/2027 | 0.2.34 | Auditoria de replicações e controles | 1906 testes; 36 mundos, 288 históricos terminais, 96 prefixos, 1152 vistas, 104/144 violações sinalizadas no teste | Controles discriminantes contra viés comum 0.2.35 |
| 02/01/2027 | 0.2.35 | Controles discriminantes de viés compartilhado | 1928 testes; 36 mundos, 1512 pares, 1152 terminais, 48 prefixos; 208/288 vs 47/288 | Auditoria de validade de referências 0.2.36 |
| 02/01/2027 | 0.2.36 | Auditoria de referências e causas concorrentes | 1955 testes; 36 mundos, 3168 terminais, 96 prefixos, 91392 pares conferidos; 96/480 categorias corretas vs 16/480 | Exposição de mecanismos incerta 0.2.37 |
| 02/01/2027 | 0.2.37 | Auditoria de dependências de verificação | 1983 testes; 36 mundos, 4464 terminais, 96 prefixos, 199500 pares diretos; 384/480 dependências vs 0/480 | Validade dos marcadores de proveniência 0.2.38 |
| 02/01/2027 | 0.2.38 | Integridade dos canais de proveniência | 2013 testes; 36 mundos, 4752 terminais, 96 prefixos, 212100 pares diretos; 288/384 comprometimentos vs 0/384 | Robustez sob falhas simultâneas 0.2.39 |
| 02/01/2027 | 0.2.39 | Certificação sob falhas simultâneas | 2041 testes; 27 mundos, 432 históricos, 24 prefixos, 364800 verificações de subconjuntos/estados e 79800 pares B/R; 78→0 erros nos cenários cobertos | Planejamento de experimentos adversarialmente robustos 0.2.40 |
| 02/01/2027 | 0.2.40 | Desenho experimental adversarial | 2071 testes; 18 mundos, 360 históricos, 1440 terminais, 48 prefixos; 88 vs 16 certificações corretas a custo igual | Robustez a envelopes rivais 0.2.41 |
| 02/01/2027 | 0.2.41 | Estruturas rivais de falha compartilhada | 2103 testes; 18 mundos, 414 históricos, 2070 terminais, 60 prefixos; 44→0 erros cobertos, 70→105 corretas | Sensibilidade a orçamento adversarial e abstenção seletiva 0.2.42 |
| 02/01/2027 | 0.2.42 | Sensibilidade e guarda seletiva | 2129 testes; 18 mundos, 450 históricos, 450 terminais, 12 prefixos; 44→0 erros, 114→28 corretas | Redesenho orientado à margem sob guarda 0.2.43 |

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

### 7.2.6 Experimento E-006 — representação linguística e primeiros baselines

- **Data e versão:** 25/12/2026, 0.0.6.
- **Hipótese:** condicionar a previsão de um token ao token anterior pode melhorar a previsão em relação a frequências marginais (etapa probabilística de H-03; teste do modelo neural ainda pendente).
- **Escopo:** [tokenization.py](../src/athenas_zero/tokenization.py), [corpus.py](../src/athenas_zero/corpus.py), [ngram.py](../src/athenas_zero/ngram.py), [test_language.py](../tests/test_language.py), [build_synthetic_corpus.py](../experiments/build_synthetic_corpus.py), [evaluate_language.py](../experiments/evaluate_language.py).
- **Ambiente:** Python 3.12.16, Linux x86_64, CPU, biblioteca padrão.
- **Dados:** [synthetic_pt_v1](../data/synthetic_pt_v1/manifest.json), 320 textos originais sintéticos de frases em português: produto de 8 locais, 10 ações e 4 complementos, com duas ordens sintáticas. Embaralhamento de semente 20261225 anterior ao ajuste de tokenizador/modelo, 200 documentos de treino, 60 de validação, 60 de teste. Nenhum corpus externo; material sintético de pesquisa do projeto, sem nova licença de redistribuição atribuída. IDs e textos normalizados (NFC, casefold, espaços) não se repetem entre ou dentro dos splits; o texto efetivamente aprendido não é normalizado. Moldes e vocabulário se repetem; os splits não são independentes por famílias de moldes.
- **Protocolo:** baseline bytes com 258 IDs (256 bytes, BOS e EOS), BPE aprendido nos 200 documentos de treino, 64 fusões, frequência mínima 2, desempate lexicográfico por IDs. Vocabulário BPE salvo e verificado por reconstrução. SHA-256 do JSON de vocabulário: `431fcbfb65e801044a8866f8d9fcd4b3cdf38712b30efbf1973ed1f0fb5114f3`. Modelos unigram/bigram ajustados apenas no treino, suavização aditiva α=0,1. EOS é alvo de previsão; BOS é contexto, nunca alvo. Sem transições entre documentos. Validação e teste são somente avaliação nesta versão; o primeiro ensaio exploratório já usou os mesmos splits antes da execução registrada, sem alteração dos parâmetros 64/0,1. Não é uma avaliação confirmatória independente de decisões futuras.
- **Critério registrado:** reconstrução exata de todos os textos mais três cadeias Unicode/extremas por tokenizador; entropia cruzada de teste do bigrama menor que a do unigrama dentro de cada tokenização. Relatar perplexidade dentro da mesma tokenização e bits por byte sob o mesmo procedimento e textos para comparar escalas distintas.
- **Comandos executados a partir de `athenas-zero/`:**

  ```bash
  python experiments/build_synthetic_corpus.py
  PYTHONPATH=src python -m unittest discover -s tests -v
  PYTHONPATH=src python experiments/evaluate_language.py --write-tokenizer
  PYTHONPATH=src python experiments/evaluate_language.py
  ```

**Resultados observados:** 215 métodos de teste aprovados (180 anteriores e 35 novos), nenhuma falha, nenhum erro; 0,346 s na suíte registrada. Reconstrução lossless 646/646 (323 textos por tokenizador); vocabulário BPE com 322 IDs, reconstruído do treino e idêntico ao salvo. Os arquivos JSONL são verificados por SHA-256 e contagem do manifesto.

| Tokenização | Ordem | Split | Tokens previstos | Bytes UTF-8 | CE (nats/token) | Perplexidade | Bits/byte |
|---|---:|---|---:|---:|---:|---:|---:|
| Bytes | 1 | Validação | 5887 | 5827 | 3,073717 | 21,622128 | 4,480098 |
| Bytes | 1 | Teste | 5926 | 5866 | 3,074817 | 21,645928 | 4,481397 |
| Bytes | 2 | Validação | 5887 | 5827 | 1,962540 | 7,117380 | 2,860500 |
| Bytes | 2 | Teste | 5926 | 5866 | 1,964333 | 7,130156 | 2,862920 |
| BPE64 | 1 | Validação | 3267 | 5827 | 4,299092 | 73,632892 | 3,477406 |
| BPE64 | 1 | Teste | 3266 | 5866 | 4,307768 | 74,274505 | 3,460198 |
| BPE64 | 2 | Validação | 3267 | 5827 | 1,718982 | 5,578847 | 1,390433 |
| BPE64 | 2 | Teste | 3266 | 5866 | 1,704568 | 5,499012 | 1,369188 |

**Interpretação e limites:** ambos os bigramas reduziram a CE de teste perante o unigrama correspondente. O BPE reduziu os tokens previstos no mesmo teste de 5.926 para 3.266 (incluindo EOS), cerca de 44,9%. Valores de perplexidade entre tokenizações não representam diretamente uma comparação justa: cada tokenização define unidade de previsão diferente. Calculamos bits por byte a partir da perda total (inclui custo de EOS e exclui BOS) sobre os mesmos bytes de texto, uma normalização útil neste protocolo, não um arquivo efetivamente comprimido. O BPE bigrama obteve o menor valor de bits por byte no teste sintético. As frases e expressões modeladas compartilham moldes e não representam a variedade do português. Dados reservados e detecção de duplicatas não eliminam sobreposição semântica e de moldes. Os modelos são contadores probabilísticos locais sem geração, sem rede neural linguística ou interpretação semântica; a ordem 2 só condiciona ao token anterior. A eficiência de BPE e contadores não foi demonstrada em grandes corpora. O vocabulário aprendido e o manifesto são versionados; os contadores são recomputados do treino, não checkpoints neuronais.

**Decisão:** aceitar 0.0.6; H-03 recebe suporte preliminar para contexto local nos baselines. O experimento deverá ser ampliado a um modelo neural de linguagem próprio e a corpora mais variados sem contaminação, antes de conclusões abrangentes.

**Matéria estudada:** [Laboratório 0.0.6 — Representação linguística](APOSTILA.md#laboratório-006--representação-linguística).

### 7.2.7 Experimento E-007 — Primeiro modelo neural de linguagem

- **Data e versão:** 25/12/2026, 0.0.7.
- **Pergunta:** um modelo neural causal com representação aprendida e contexto curto pode reduzir a perda de predição frente às contagens condicionadas do experimento E-006?
- **Hipótese:** H-03, restrita ao corpus sintético v1 e à tokenização BPE64. Critério de êxito científico: CE de teste inferior ao bigrama; critério de engenharia: derivadas verificadas, treinamento, checkpoint reproduzível e geração inspecionável, mesmo que a hipótese falhe.
- **Protocolo:** Python 3.12.16, Linux x86_64, somente biblioteca padrão. Mesmos 200/60/60 documentos, manifesto verificado, vocabulário com 322 IDs (321 classes de saída), BPE aprendido só no treino. A divisão de teste já havia sido observada em E-006; não é um novo teste cego. O script reconstrói o vocabulário a partir do treino e rejeita divergência. 10.954 transições de treino (EOS incluído), agrupadas em 675 contextos distintos; 3.267 e 3.266 alvos em validação e teste.
- **Modelo:** janela causal fixa de quatro tokens, preenchida à esquerda por BOS e reiniciada em cada documento; embeddings aprendidos (8 dimensões), camada tanh (16 dimensões) e logits para todas as 321 classes. 8.561 parâmetros; BOS jamais é alvo. Inicialização aleatória uniforme com escalas dependentes das dimensões e semente 20261225; não há pesos importados. Adam com momentos zerados, taxa 0,01, beta1=0,9, beta2=0,999, epsilon=1e-8; 22 épocas, até 32 grupos por lote, 484 atualizações. Cada grupo contém contagem de alvos; o gradiente é a média ponderada exata do lote. Grupos embaralhados não equivalem a amostragem uniforme de transições individuais.
- **Seleção:** menor CE de validação entre épocas 0–22, desempate pela primeira época. A avaliação no teste e as quatro amostras são realizadas apenas depois dessa seleção. Não são escolhidos pesos com base nas amostras.
- **Reprodução:** executar na pasta `athenas-zero`:

```bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/train_language.py
# Para regenerar o checkpoint e relatório (sobrescreve os artefatos desta versão):
PYTHONPATH=src python experiments/train_language.py --write-artifacts
```

**Resultados observados:** 248 testes aprovados (33 novos), incluindo diferenças finitas centrais em 41 coordenadas dos cinco blocos de parâmetros (tolerância absoluta 2e-8), equivalência de perda/gradiente agrupado versus exemplos repetidos, isolamento de fronteiras, normalização de probabilidades, seleção por validação inclusive época zero, serialização sem perda e verificação das métricas e amostras do checkpoint. Treino/avaliação/serialização: 17,94 s na execução que produziu os artefatos, tempo não garantido em outra CPU. Segunda execução completa, sem sobrescrever artefatos: 18,17 s, mesmas linhas de perda, métricas, seleção e amostras (comparação textual excluiu a linha de tempo).

| Época | CE treino | CE validação |
|---:|---:|---:|
| 0 | 5,780092 | 5,778431 |
| 5 | 3,427807 | 3,438817 |
| 10 | 2,214020 | 2,246623 |
| 15 | 1,520537 | 1,570425 |
| 20 | 1,121961 | 1,172161 |
| 22 (selecionada) | 1,017360 | 1,066269 |

| Modelo | Split | CE (nats/token) | PPL | Bits/byte |
|---|---|---:|---:|---:|
| Unigrama | Validação | 4,299092 | 73,632892 | 3,477406 |
| Unigrama | Teste | 4,307768 | 74,274505 | 3,460198 |
| Bigrama | Validação | 1,718982 | 5,578847 | 1,390433 |
| Bigrama | Teste | 1,704568 | 5,499012 | 1,369188 |
| MLP causal | Validação | 1,066269 | 2,904523 | 0,862473 |
| MLP causal | Teste | 1,028011 | 2,795500 | 0,825746 |

Redução relativa da CE de teste do MLP sobre o bigrama: 39,69%; da perplexidade: 49,16%. O mesmo vocabulário e os mesmos alvos permitem comparação direta. A diferença não isola contexto versus capacidade paramétrica, não prova generalização fora dos moldes e não constitui evidência de raciocínio. A validade de UTF-8 do tokenizador não implica validade de sequências de IDs produzidas pelo modelo.

**Amostras não selecionadas a posteriori:** de quatro prompts fixados no script, três produziram bytes UTF-8 válidos, duas atingiram EOS e duas chegaram ao limite de 80 tokens. Sem prompt, decodificação gulosa produziu: “Na sala de estudos, a taião. A conclusão depende da evidência apresentada.” Com prompt “A equipe ”, também gulosa, começou com “registra uma io.” e deteriorou-se. “O grupo ” com T=0,75 (semente 42) gerou texto parcialmente deformado; “Um dragão ” com T=0,75 (semente 43), fora dos moldes típicos, produziu bytes inválidos, exibidos com U+FFFD e indicador `valid_utf8=False`. A geração é autorregressiva, mas ainda não é dialogal ou instrucional. O prompt BPE é tokenizado isoladamente; futuras concatenações podem não reproduzir os mesmos limites de fusão que a tokenização do texto completo.

**Artefatos:** [pesos do MLP](../models/synthetic_pt_v1/causal_mlp_v1.json), [relatório estruturado com histórico e IDs de geração](../models/synthetic_pt_v1/evaluation_v1.json). SHA-256 do checkpoint: `2a0d37e3a68f806886fd2804f30844c56c4b7d95f9b973701e253a64bd8ad135`. O checkpoint salva arquitetura, vocabulário e pesos com round-trip exato, não momentos do otimizador; suporta inferência, não retomada bit a bit do Adam.

**Decisão:** aceitar 0.0.7; H-03 recebe suporte em comparação neural exploratória dentro do corpus. Manter o baseline para futuros experimentos. Não promover o modelo a assistente: possui janela de apenas quatro tokens, dados muito restritos, geração frágil e nenhuma integração simbólica ou crítica. Próxima etapa: atenção causal e Transformer próprio, com avaliação de causalidade, custo e ablações; posteriormente, corpus mais diverso e teste novo independente.

**Matéria estudada:** [Laboratório 0.0.7 — O primeiro modelo neural de linguagem](APOSTILA.md#laboratório-007--o-primeiro-modelo-neural-de-linguagem).

---

### 7.2.8 Experimento E-008 — Primeiro Transformer e ablação de atenção

- **Data e versão:** 25/12/2026, 0.0.8.
- **Pergunta:** um primeiro Transformer causal implementado do zero, com janela idêntica à do MLP, melhora a perda de predição; e a atenção aprendida acrescenta valor frente à agregação uniforme causal na mesma arquitetura?
- **Critérios:** (i) engenharia: atenção escalada e máscara causal exata, gradientes verificados, treinamento do zero, checkpoint e geração; (ii) hipótese exploratória: CE de teste menor que a do MLP e da ablação uniforme. Não condicionamos a entrega técnica a um resultado positivo de hipótese.
- **Protocolo:** Python 3.12.16 Linux x86_64, exclusivamente biblioteca padrão, mesmos documentos sintéticos 200/60/60, tokenizer BPE64 e janela 4. 10.954 alvos de treino agrupados em 675 contextos; validação 3.267 e teste 3.266 alvos. O teste já foi usado em E-006 e E-007, os moldes são compartilhados; portanto não é um teste cego independente.
- **Arquitetura:** um bloco decoder-only pre-norm, dimensão residual e uma cabeça de atenção com largura 12, dimensão feed-forward 24, ativação tanh, dois resíduos, LayerNorm por posição antes dos sub-blocos e depois do bloco, epsilon 1e-5. Embeddings de token e de posição treinados; saída completa de 321 classes, BOS excluído. Sem dropout, múltiplas cabeças, cache KV, empilhamento ou dependência externa. 9.345 parâmetros armazenados em 18 blocos (matrizes/vieses/gamma/beta).
- **Controle:** atenção uniforme de pesos 1/(i+1) para as posições j<=i, zero nas posteriores. Mesma inicialização (semente 20261225), lote, largura e orçamento; Q e K não influenciam a previsão no controle, e suas 288 coordenadas têm gradiente zero. Assim há 9.345 coordenadas armazenadas, mas 9.057 estruturalmente ativas no controle; o modelo aprendido também mantém linhas de embeddings não observadas. É um controle arquitetônico explícito, não igualdade perfeita de graus de liberdade.
- **Treinamento e avaliação:** Adam próprio, taxa 0,01, beta1=0,9, beta2=0,999, epsilon=1e-8; até 32 grupos por lote, 22 épocas (484 passos por modelo), melhor perda de validação escolhida inclusive época zero. Só após selecionar as duas variantes calculamos perdas no conjunto de teste. MLP de 0.0.7 carregado do checkpoint verificado e reavaliado; não retreinado nem substituído. Quatro prompts de geração iguais aos de E-007. Diagnósticos de distribuição de atenção ponderados por ocorrências da validação, não por grupos uniformemente.

```bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/train_transformer.py
# Regenerar apenas pesos do Transformer e relatório E-008:
PYTHONPATH=src python experiments/train_transformer.py --write-artifacts
```

**Testes:** 274 aprovados (26 novos), incluindo diferenças finitas centrais em todas as 21 coordenadas de Q/K/V para cada variante (42), 12 coordenadas de uma LayerNorm e 125 coordenadas de parâmetros do modelo em cada variante (250), total de 304 comparações analítico-numéricas. Tolerâncias absolutas respectivas 2e-9, 2e-8 e 3e-7; epsilon de diferenças finitas 1e-5. Verificamos ainda causalidade ponta a ponta por igualdade exata de prefixos: 40 contextos da validação por checkpoint × 3 comprimentos de prefixo × 2 variantes = 240 comparações adicionais, além dos testes unitários. A atenção uniforme apresenta gradiente Q/K nulo; a soma de cada linha de pesos é 1 e todos os pesos futuros são zero.

**Reprodução:** duas execuções completas de 46,61 s e 46,99 s (treino das duas variantes, avaliação e serialização). Os dois hashes dos checkpoints coincidiram exatamente nas duas execuções; curvas de perdas, métricas, seleção e amostras também coincidiram. O relatório final acrescentou apenas diagnóstico da distribuição da atenção na validação. Os tempos dependem da máquina.

| Época | Aprendida CE treino | Aprendida CE validação | Uniforme CE treino | Uniforme CE validação |
|---:|---:|---:|---:|---:|
| 0 | 5,812248 | 5,810547 | 5,810794 | 5,804429 |
| 5 | 3,582142 | 3,567252 | 3,601319 | 3,599712 |
| 10 | 2,521534 | 2,535212 | 2,204666 | 2,229055 |
| 15 | 1,998895 | 2,014720 | 1,365398 | 1,406549 |
| 20 | 1,679959 | 1,700928 | 1,038727 | 1,090009 |
| 21 | 1,607892 | 1,639416 | 0,971418 | 1,024824 (selecionada) |
| 22 | 1,551916 | 1,588916 (selecionada) | 0,994377 | 1,053985 |

| Modelo BPE64 | CE validação | PPL validação | CE teste | PPL teste | Bits/byte teste |
|---|---:|---:|---:|---:|---:|
| Unigrama | 4,299092 | 73,632892 | 4,307768 | 74,274505 | 3,460198 |
| Bigrama | 1,718982 | 5,578847 | 1,704568 | 5,499012 | 1,369188 |
| MLP 0.0.7 | 1,066269 | 2,904523 | 1,028011 | 2,795500 | 0,825746 |
| Transformer aprendido | 1,588916 | 4,898438 | 1,558418 | 4,751297 | 1,251793 |
| Transformer uniforme | 1,024824 | 2,786604 | 1,003771 | 2,728552 | 0,806275 |

**Resultado:** a atenção aprendida obteve CE de teste cerca de 51,6% maior que o MLP, embora supere o bigrama; a uniforme reduziu a CE do MLP em cerca de 2,36%. Comparação restrita a uma semente, orçamento de passos e corpus. O resultado negativo frente ao controle não é evidência de que atenção aprendida é universalmente inferior; mostra que essa implementação/configuração/treinamento não demonstrou benefício neste teste. O MLP anterior continua como baseline de produção experimental, sem promoção automática do Transformer.

**Diagnóstico (validação):** última linha de atenção, ponderada pelos 3.267 alvos: entropia média 0,485661 nats, peso máximo médio 0,814514 e máximo acima de 0,9 em 43,65% das ocorrências para a variante aprendida. A uniforme possui entropia ln(4)=1,386294, máximo 0,25 e nenhuma ocorrência acima de 0,9. A aprendida atribuiu em média 69,44% da massa à última posição (a mais recente). A concentração é observável; sua responsabilidade causal pela pior perda não foi demonstrada. Investigar inicialização, taxa, dimensão, número de cabeças, repetição de sementes, orçamento e contexto maior com validação pré-definida, além de teste novo.

**Geração:** quatro prompts por variante. Aprendida: quatro EOS, três UTF-8 válidos; uniforme: três EOS, duas UTF-8 válidas. Greedy sem prompt na aprendida: “Na sala sala duispoduadudos, a mentpróximo ge uma comparação cuida.” Na uniforme: “Na sala de estumentdção. O próximo passo exige uma comparação cuidadosa.” Ambos apresentam deformações, mesmo quando os bytes são válidos. Os resultados não foram remendados por outro modelo.

**Artefatos:** [pesos da variante aprendida](../models/synthetic_pt_v1/transformer_attention_v1.json) (SHA-256 `e3039c014ac8efca9565f6c51217146b3ab34a47f080edfb7e17232f3be79c38`), [pesos da uniforme](../models/synthetic_pt_v1/transformer_uniform_v1.json) (SHA-256 `a0488479530a9438b06712f62fb18173ac9185c90a06026826d1a47c17ae6f24`), [relatório E-008](../models/synthetic_pt_v1/transformer_evaluation_v1.json). Inferência reproduzível; momentos do otimizador não persistidos.

**Decisão:** concluir a entrega técnica de 0.0.8, registrar a hipótese incremental não apoiada e preservar as três variantes. Avançar para 0.0.9, integração delimitada com evidência explícita e crítica, mantendo pesquisa comparativa de linguagem em ciclos adicionais. Não chamar o modelo de assistente generalista.

**Matéria estudada:** [Laboratório 0.0.8 — Atenção causal e o primeiro Transformer](APOSTILA.md#laboratório-008--atenção-causal-e-o-primeiro-transformer).

---

### 7.2.9 Experimento E-009 — Integração delimitada e revisão de evidências

- **Data e versão:** 25/12/2026, 0.0.9.
- **Questões:** H-04: a inferência integrada melhora estados corretos frente à recuperação direta? H-05: revisão explícita detecta e reduz falhas de rascunhos estruturados sem rejeitar respostas canônicas corretas? Hipótese secundária de engenharia: o modelo neural pode ordenar expressões aprovadas sem modificar fatos, estados ou provas.
- **Arquitetura:** `QueryRequest` contém de 1 a 32 literais ground únicos; `Draft` até 128 respostas com consulta, estado dos quatro possíveis, provas de suporte e refutação. `AthenasEngine` calcula o fecho completo da base de fatos e regras, obtém rascunho por recuperação direta (ou recebe candidato estruturado), revisa cobertura, duplicatas, consultas extras, estado assinado, conjunto canônico de provas de cada polaridade. Em caso de reprovação, reconstrói a resposta pelo fecho e revisa novamente; não libera rascunho reprovado. Se o orçamento de inferência for excedido, abstenção global, sem fatos parciais. Uma resposta UNKNOWN verificada é diferente de abstenção por computação incompleta.
- **Neural:** checkpoint MLP 0.0.7, já treinado inteiramente no projeto, SHA-256 `2a0d37e3a68f806886fd2804f30844c56c4b7d95f9b973701e253a64bd8ad135`. `NeuralPhraseRanker` cria snapshot privado fixo, compara duas formulações por estado pelo custo em bits/byte (inclui EOS), guarda resultado em cache e escolhe entre frases aprovadas. Fallback determinístico diante de falha numérica, frase não aprovada ou ranker ausente. Não há retreinamento ou nova dependência; Transformer e pesos anteriores preservados. A escolha de frase não é estimativa de verdade e nenhum texto gerado livremente introduz evidência.
- **Protocolo:** Python 3.12.16 Linux x86_64, biblioteca padrão. Gerador de grafos sintéticos com 8 nós, componentes, cadeias, possíveis ciclos, fatos negativos explícitos e duas regras de alcance. Splits novos para esta tarefa: 12 cenários de desenvolvimento (semente 20261226) e 48 de teste (20261227), entidades disjuntas; cinco consultas assinadas por cenário, contemplando suporte, refutação, conflito, desconhecido e suporte direto. O gerador usa percurso independente em grafo para referência de alcance, e o verificador independente de provas valida fontes, esquemas de regras específicos, premissas, ordem de derivação e necessidade de todas as etapas, aceitando caminhos alternativos. Não chama o fecho, unificador ou crítico sob teste para decidir a resposta de referência. São tarefas artificiais intencionalmente projetadas, não teste cego de um sistema aberto.
- **Ablações:** comparar recuperação sem regras, inferência com regras e fluxo integrado. Em cada cenário, contrastar rascunho canônico correto com oito intervenções de defeitos controlados. O oráculo determina adequação de estado e prova de todos os itens; revisar e, se necessário, reparar. Medir alertas pelo rótulo de adequação, verificar o tipo de defeito esperado, custo e abstenção sob orçamento insuficiente. Um caso adicional em grafo diamante testa uma derivação alternativa válida, fora do conjunto de rascunhos canônicos. A suíte também repete todas as tarefas sem ranker para testar invariância factual.

```bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/evaluate_integration.py
PYTHONPATH=src python experiments/evaluate_integration.py --write-report
```

**Resultados:** 311 testes aprovados (37 novos). Desenvolvimento: recuperação 36/60, inferência/integração 60/60; 96/96 defeitos detectados e reparados, 12 limpos sem alerta. Teste:

| Condição | Estados corretos | Respostas completas com provas válidas (48 tarefas) |
|---|---:|---:|
| Recuperação direta | 144/240 (60%) | 0/48 |
| Inferência com regras | 240/240 (100%) | 48/48 |
| Fluxo integrado | 240/240 (100%) | 48/48 |

O ganho foi de 96 consultas, ou 40 pontos percentuais. Distribuição dos 240 estados de referência: 96 SUPPORTED, 48 REFUTED, 48 CONFLICT, 48 UNKNOWN. Todos os 48 rascunhos de recuperação direta precisaram de algum reparo; os 240 itens verificados receberam frase escolhida pelo MLP. Reexecução das mesmas tarefas com fallback determinístico deu os mesmos estados, provas e detecções; não há ganho factual atribuível ao neural.

| Tipo de rascunho no teste | Casos | Alertas | Corretos antes | Corretos após revisão/reparo |
|---|---:|---:|---:|---:|
| Canônico limpo | 48 | 0 | 48 | 48 |
| Consulta omitida | 48 | 48 | 0 | 48 |
| Consulta duplicada | 48 | 48 | 0 | 48 |
| Estado incorreto | 48 | 48 | 0 | 48 |
| Prova de suporte removida | 48 | 48 | 0 | 48 |
| Prova de refutação removida | 48 | 48 | 0 | 48 |
| Fonte forjada | 48 | 48 | 0 | 48 |
| Consulta extra | 48 | 48 | 0 | 48 |
| Conflito ocultado | 48 | 48 | 0 | 48 |
| **Total** | **432** | **384** | **48** | **432** |

No protocolo pareado canônico, TP=384, FP=0, FN=0, TN=48; sensibilidade, precisão e especificidade 100% nesse escopo. O tipo de falha esperado foi detectado em 384/384 defeitos; adequação integral passou de 11,11% para 100%. Custo de abstenção: 48/48 cenários com orçamento artificial de um fato retornaram abstenção sem resposta parcial.

**Teste adicional adverso:** um grafo diamante permite inferir reach(alt_a,alt_d) por alt_b ou alt_c. A prova canônica escolheu alt_b; o candidato usou alt_c, com derivações válidas verificadas pelo oráculo independente. O crítico rejeitou a prova alternativa como `invalid_support` e reconstruiu a prova canônica, mantendo conclusão correta. Portanto há um falso alerta fora dos 48 canônicos corretos. Não afirmar FPR zero universal; o verificador de prova neste estágio certifica apenas o conjunto canônico. Necessário verificar derivações alternativas genéricas em 0.1.0.

**Exemplo de ranking neural:** para SUPPORTED, a frase “Há suporte para a consulta e nenhuma refutação na base.” obteve 5,259883 bits/byte, contra 5,418016 da alternativa aprovada. Para REFUTED, CONFLICT e UNKNOWN, frases selecionadas obtiveram 5,216768, 6,006976 e 4,509281 bits/byte respectivamente. Os custos são altos, pois o MLP é limitado; não equivalem à confiança na conclusão nem à preferência humana. A escolha funciona apenas no conjunto fechado das duas alternativas.

**Custo:** execução final do relatório mediu na máquina de trabalho o total de 0,002175 s para recuperação (48 tarefas), 0,015498 s para fecho+resposta, 0,024047 s para fluxo integrado com cache, 0,018770 s para crítica isolada dos 432 rascunhos e 0,176537 s para fluxo completo/reparo dos 432. O aquecimento dos oito candidatos neurais, após carregar snapshot, levou 0,078687 s. Tempos são observações, não garantia; problemas maiores podem exigir fechos caros. Métricas e casos reproduzidos pela suíte sem ranking; wall time não determinístico.

**Artefatos:** [implementação](../src/athenas_zero/integration.py), [experimento](../experiments/evaluate_integration.py), [relatório por tarefa e defeito](../experiments/results/integration_v1.json). Sem pesos novos, sem modelo externo e sem alteração dos checkpoints anteriores.

**Limites e decisão:** concluir 0.0.9. Evidência favorável de H-04/H-05 nas condições delimitadas; não demonstrado entendimento de português, factualidade da base no mundo, validade de fontes proporcionadas pelo usuário, raciocínio livre ou revisão neural sem regras. O crítico é algorítmico e compartilha o fecho com o reparo; não é um avaliador externo independente. O oráculo do experimento é independente e restrito às regras de grafo. A entrada é estruturada, a prova canônica é uma fronteira explícita e erros sistêmicos na base podem persistir. Avançar para protótipo de pesquisa 0.1.0, com interface auditável e verificação de provas alternativas, sem chamá-lo de assistente generalista.

**Matéria estudada:** [Laboratório 0.0.9 — Integração neuro-simbólica e revisão fundamentada](APOSTILA.md#laboratório-009--integração-neuro-simbólica-e-revisão-fundamentada).

---

### 7.2.10 Experimento E-010 — Protótipo operacional e verificação genérica de provas

- **Data e versão:** 25/12/2026, 0.1.0.
- **Pergunta:** o revisor pode aceitar derivações alternativas válidas, rejeitar certificados adulterados e operar por uma interface local estável, mantendo as garantias relativas à base e respeitando abstenção?
- **Critérios:** compilação/execução sem dependências de runtime externas; CLI com exemplos e protocolo estrito, verificador de certificado independente do encadeamento; estados concordantes com um oráculo de referência em famílias diferentes de grafos, aceitação de alternativas, rejeição e reparo de corrupção, abstenção com orçamento insuficiente. Sem regressão na suíte histórica.
- **Certificados:** `verify_certificate` verifica um DAG finito de etapas de uma polaridade. Um fato-base deve citar um subconjunto não vazio e sem duplicatas de fontes efetivamente presentes para aquele literal assinado. Uma etapa derivada cita nome de regra e premissas ground na ordem declarada, sem fontes próprias. O verificador constrói uma única substituição consistente de variáveis ao verificar conclusão e premissas, preservando sinal, predicado, aridade, constantes e termos repetidos. Todas as dependências existem e têm rank estritamente inferior; raiz presente, passos únicos e relevantes, máximo 10.000 etapas por certificado. Uma ordem diferente de apresentação e ranks válidos não canônicos são permitidos. Não verifica ausência da polaridade oposta: o revisor completo ainda exige fecho completo e estado de quatro valores, com certificado válido para cada polaridade presente e nenhum certificado para a ausente.
- **Compatibilidade:** o orquestrador 0.1.0 fornece a base confiável ao revisor, usando modo geral por padrão. O modo canônico permanece como opt-in e E-009 o invoca explicitamente, preservando o relatório histórico. A mudança não reestima pesos. O checkpoint MLP 0.0.7 continua com SHA-256 `2a0d37e3a68f806886fd2804f30844c56c4b7d95f9b973701e253a64bd8ad135`; todos os checkpoints anteriores foram preservados.
- **Interface:** `python -m athenas_zero`, comandos demo/query/verify-proof, formatos texto/JSON, entradas UTF-8 schema 1 com chaves únicas, campos exatos, sem NaN/infinito ou surrogates isolados; máximo 8 MiB por arquivo, orçamentos explícitos. A interface é local e não inicia servidor; códigos 0 (verificado), 2 (entrada inválida), 3 (abstenção ou prova inválida). O resultado serializa apenas a resposta verificada, com diagnósticos da revisão; rascunhos não verificados não são publicados como resposta. Ranker opcional de checkpoint próprio MLP ou Transformer (o formato por si só não autentica origem de um arquivo externo). Manual: [OPERACAO.md](OPERACAO.md); dados fictícios: [examples/diamond](../examples/diamond).
- **Protocolo:** Python 3.12.16 Linux x86_64. Três famílias novas sintéticas: laboratório fictício (junção de reserva/treinamento), registros (variável repetida e constante exigida), inventário (junção item/local e constante de reserva). Cada uma enumera todas as 16 combinações de quatro flags booleanas de fatos; total 48 bases com nomes disjuntos, cinco consultas por caso. O oráculo de estados usa a expressão booleana fechada p=(a∧b)∨c, n=d, qualificador de consequência, consulta negativa, consulta desconhecida e recuperação de fato. Não usa o fecho do motor para rotular. Para os certificados produzidos, o verificador de regra é separado do encadeamento; não representa um oráculo lógico completo independente para todos os domínios. Em cada tarefa, adulterar a fonte da prova positiva ou inserir certificado falso se ausente; observar rejeição sem reparo e reconstrução com reparo. Nos seis casos com duas rotas válidas, gerar a alternativa removendo a regra que produziu a prova canônica em uma cópia da base; verificar a derivação alternativa na base original e comparar os modos. Também forçar orçamento de um fato por tarefa. A suíte CLI executa subprocessos reais, incluindo entrada por arquivos e checkpoint próprio.

```bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/evaluate_prototype.py
PYTHONPATH=src python experiments/evaluate_prototype.py --write-report
PYTHONPATH=src python -m athenas_zero demo --alternative --no-repair
```

**Resultado de aceitação:** 354 testes aprovados (43 novos). Todas as contagens E-009 permaneceram reprodutíveis no modo histórico. E-010:

| Família | Tarefas completas | Estados corretos | Certificados produzidos aceitos | Alternativas válidas aceitas sem reparo |
|---|---:|---:|---:|---:|
| Laboratório fictício | 16/16 | 80/80 | 58/58 | 2/2 |
| Registros fictícios | 16/16 | 80/80 | 58/58 | 2/2 |
| Inventário fictício | 16/16 | 80/80 | 58/58 | 2/2 |
| **Total** | **48/48** | **240/240** | **174/174** | **6/6** |

O modo canônico alertou nos 6/6 candidatos alternativos; o geral aceitou 6/6 mantendo o candidato intacto, sem reparo. 48/48 candidatos adulterados foram rejeitados com reparo desativado e 48/48 reconstruídos com reparo habilitado. 48/48 casos com orçamento de um fato se abstiveram sem resposta parcial. Não houve abstenção nas 48 tarefas normais. A demonstração diamante também aceita o caminho via C e preserva a refutação fornecida de alcance A→D.

**CLI:** 10/10 cenários de aceitação reais (versão, demo alternativa, consulta por arquivos, abstenção, certificado, checkpoint MLP, chave JSON duplicada, certificado forjado, rejeição e reparo de candidato). Adicionalmente executamos demo com checkpoint Transformer uniforme e a escolha neural produziu as três formulações aprovadas sem modificar a prova. Status e códigos de retorno foram verificados. A suíte reproduz os casos e a saída do relatório.

**Artefatos:** [verificador](../src/athenas_zero/certificate.py), [protocolo](../src/athenas_zero/protocol.py), [CLI](../src/athenas_zero/cli.py), [manual](OPERACAO.md), [relatório E-010](../experiments/results/prototype_v1.json). Nenhum modelo novo treinado; pesos anteriores intactos.

**Limites:** os dados de aceitação são artificiais, enumerados com oráculo booleano conhecido e regras restritas, não um benchmark independente do português ou lógica irrestrita. O verificador de prova aceita certificado formatado para regras finitas da base; não valida fontes externas, fatos reais, completude sem fecho, linguagem natural, premissas fora da ordem declarada ou ciclos explícitos na prova. A interface é CLI local sem aplicação gráfica e sem instalador publicado. Limites de passos e arquivo restringem trabalho, mas não constituem sandbox de segurança contra entradas hostis arbitrárias. A exatidão depende da base e da corretude do motor; não se obtém garantia universal de ausência de alucinação.

**Decisão:** aceitar 0.1.0 como protótipo de pesquisa executável do projeto Zero, preservando seus limites e histórico. H-04/H-05 ganham suporte nos novos casos delimitados; o falso alerta de E-009 foi corrigido no protocolo de prova alternativa testado. Próxima fase proposta: 0.1.1, compreensão de português controlado e confirmação de interpretação antes da consulta, sem substituir o contrato estruturado ou recorrer a modelos preexistentes.

**Matéria estudada:** [Laboratório 0.1.0 — Protótipo, certificados e engenharia de verificação](APOSTILA.md#laboratório-010--protótipo-certificados-e-engenharia-de-verificação).

---

### 7.2.11 Experimento E-011 — Interpretação controlada e confirmação

**Pergunta:** é possível ligar uma interface linguística controlada a consultas auditáveis sem confundir declaração de intenção, escolha de significado e verificação factual?

**Artefatos:** [portuguese.py](../src/athenas_zero/portuguese.py), [cli.py](../src/athenas_zero/cli.py), [léxico de exemplo](../examples/diamond/lexicon.json), [testes](../tests/test_portuguese.py), [experimento](../experiments/evaluate_portuguese.py), [relatório individual](../experiments/results/portuguese_v1.json).

**Método:** três domínios sintéticos (laboratório, registros e inventário); 36 entradas por domínio, rotuladas por conjuntos de literais assinados declarados separadamente do algoritmo. Cada domínio contém 13 casos únicos, 7 ambíguos e 16 fora do contrato. Para a validação factual, o oráculo de referência é uma lista fechada de fatos assinados acrescida de uma consequência explicitamente calculada; não utiliza o motor inferencial para produzir o gabarito. Medimos ainda 15 cenários CLI reais, incluindo caminhos de base inexistente na prévia, mudança de texto e léxico, negação, limite de inferência e aridade incompatível. Controles de regressão mantêm E-010 e E-009 segundo seus contratos históricos.

| Indicador | Resultado |
|---|---:|
| Conjuntos completos de literais corretos | 108/108 |
| Únicos corretos | 39/39 |
| Ambiguidades detectadas | 21/21 |
| Entradas não suportadas recusadas | 48/48 |
| Interpretação única indevida em não únicos | 0/69 |
| Candidatos confirmados, com consulta e estado corretos | 111/111 |
| Cenários CLI | 15/15 |
| Suíte integral de regressão | 392/392 |

**Controle de escolha forçada:** uma política que selecionasse o primeiro literal em cada conjunto não vazio decidiria unilateralmente os 21 casos ambíguos. Não se mede a taxa de intenção acertada, pois não dispomos de uma escolha humana nesses casos. O nosso sistema exige confirmação inclusive nos 39 casos únicos.

**Limites e análise:** o léxico é manual; não houve treinamento novo. Os dados compartilham estruturas construídas para a gramática e não constituem amostra aleatória ou teste cego de português natural. Tipos restringem o espaço de busca, não representam verdades inferidas. Recusar por limite ou incompatibilidade não prova impossibilidade semântica. O hash de confirmação não autentica usuário, não vincula versão da base e não autoriza efeitos externos. A base continua potencialmente incompleta ou incorreta. Não há correção ortográfica, pronomes, coordenadas sintáticas compostas ou perguntas abertas.

**Reprodução:**

```bash
cd athenas-zero
export PYTHONPATH=src
python -m unittest discover -s tests -q
python experiments/evaluate_portuguese.py
# Regenerar somente o relatório da etapa
python experiments/evaluate_portuguese.py --write-report
```

**Decisão:** aceitar 0.1.1 no escopo de interpretação declarativa delimitada. Próximo experimento proposto: composição de consultas e contexto explícito; a investigação de linguagem aprendida segue em paralelo, sem atribuir a este interpretador capacidades de um LLM.

---

### 7.2.12 Experimento E-012 — Composição ordenada e contexto referencial

**Pergunta:** uma interface linguística delimitada consegue manter o alcance de cada pergunta, todas as interpretações completas, vínculos explícitos e correspondência de respostas, inclusive quando várias cláusulas consultam o mesmo literal?

**Artefatos:** [composition.py](../src/athenas_zero/composition.py), [portuguese.py](../src/athenas_zero/portuguese.py), [CLI](../src/athenas_zero/cli.py), [context.json](../examples/diamond/context.json), [testes](../tests/test_composition.py), [experimento](../experiments/evaluate_composition.py), [relatório individual](../experiments/results/composition_v1.json).

**Método:** três domínios sintéticos (biblioteca, oficina e catálogo), cada um com 30 pedidos. O oráculo de interpretação declara conjuntos de tuplas ordenadas de literais; não chama o analisador. O oráculo lógico declara fatos assinados e uma consequência da regra manualmente. Os testes examinam estados observados, ordem, polaridade, deduplicação, mapeamento por posição, homônimos, vínculos diretos, combinações até 16 e além, cláusulas inválidas, limites e ausência de pronomes implícitos. Testes CLI verificam preview com base inexistente, ID alterado, contexto alterado, incompatibilidade com IDs individuais, ausência de resposta parcial sob abstenção e rejeição de contexto inválido.

| Indicador | Resultado |
|---|---:|
| Conjunto de planos e classificação/razão corretos | 90/90 |
| Pedidos únicos | 36/36 |
| Pedidos ambíguos | 18/18 |
| Pedidos recusados | 36/36 |
| Recusas por limite de composição | 9/9 |
| Plano indevido em pedido recusado | 0/36 |
| Planos confirmados com ordem, estado e mapa corretos | 120/120 |
| Posições de cláusula com consulta e estado corretos | 270/270 |
| Consultas distintas somadas por plano | 216 |
| Cenários CLI | 17/17 |
| Regressão completa | 432/432 |

**Análise:** a deduplicação evitou 54 repetições de literais na lista de consultas (270 posições − 216 consultas). Não se deduz redução equivalente de latência, porque o motor já calcula o fecho global; esta métrica é de cardinalidade, não de tempo. Uma política de escolha forçada decidiria unilateralmente os 18 pedidos ambíguos, sem gabarito de intenção humana para estimar sua taxa de acerto. Os 36 recusados incluem limites e sintaxe/cláusulas inadequadas; não são amostra representativa.

**Contrato:** lista de 1–8 perguntas independentes e separadas por ponto e vírgula, 2048 caracteres agregados, limites locais de 0.1.1 e até 16 planos; contexto de até 32 referências explícitas. Repetições preservadas no plano e deduplicadas por primeira ocorrência para a inferência; P e ¬P distintos. A confirmação vincula texto, léxico, contexto e tupla ordenada. Não vincula a versão da base e não autentica o usuário. A base e ranker só são abertos após seleção compatível. A abstenção do motor não fornece resultados parciais.

**Reprodução:**

```bash
cd athenas-zero
export PYTHONPATH=src
python -m unittest discover -s tests -q
python experiments/evaluate_composition.py
python experiments/evaluate_composition.py --write-report
```

**Limitações:** todos os dados são sintéticos, construídos para a gramática. Não houve treinamento novo, medida de generalização para língua natural, correferência aprendida, conversação de múltiplos turnos, operadores booleanos compostos ou ações. A composição não testa H-06, que trata continuidade e reinvenção criativa com rubrica humana. O contexto é um arquivo explícito e não memória persistente. O mesmo texto pode receber respostas diferentes se a base for alterada.

**Decisão:** aceitar 0.1.2 no escopo delimitado. Os resultados E-011 e anteriores são preservados e a suíte histórica E-011 passa sem alterar os IDs individuais. Próxima fase proposta: aproximar o laboratório do objetivo de aprendizado linguístico próprio por meio de um proponente semântico treinado do zero e comparado com baselines, mantendo os contratos auditáveis.

---

### 7.2.13 Experimento E-013 — Primeira proposta semântica aprendida

**Pergunta:** um pequeno modelo neural treinado do zero pode sugerir predicados de relação a partir de paráfrases não cadastradas, mantendo um contrato explícito de slots e medindo erros fora do domínio?

**Artefatos:** [semantic.py](../src/athenas_zero/semantic.py), [corpus](../data/semantic_pt_v1/corpus.json) e [proveniência](../data/semantic_pt_v1/README.md), [checkpoint próprio](../models/semantic_pt_v1/relation_mlp_v1.json), [treinamento](../experiments/train_semantic.py), [testes](../tests/test_semantic.py), [relatório por caso](../experiments/results/semantic_v1.json), [léxico](../examples/semantic/lexicon.json).

**Protocolo:** quatro etiquetas de predicados, access/reserve binárias e ready/trained unárias; conjunto vazio representa fora do contrato, dois rótulos representam ambiguidade declarada. Corpus próprio de 184 frases, dividido por grupos: 98/18 treino, 32/8 validação, 54/10 teste. Nenhuma frase normalizada ou grupo cruza splits. Há vocabulário e raízes compartilhadas; não se trata de avaliação externa. O vocabulário de features (612) usa somente treino. A rede de 12 unidades tanh, quatro logits sigmoid, 7408 parâmetros e BCE multirrótulo é inicializada por Glorot uniforme, treinada por SGD (taxa 0,1; até 60 épocas) nas sementes 17, 29 e 43. Seleciona-se menor BCE de validação para a época, depois limiar em grade 0,05–0,95 por exatidão/falsos aceites/FP. Modelo final por validação, nunca por maior acerto do teste. Baselines: alias exato no léxico e maior similaridade Jaccard com exemplos positivos da aridade, com limiar por validação.

| Método | Exatidão de conjuntos teste | Falso aceite OOD | Ambiguidades exatas | Microprecisão | Microrecall |
|---|---:|---:|---:|---:|---:|
| Alias exato | 22/54 | 0/22 | 0/8 | 0% | 0% |
| Jaccard | 33/54 | 11/22 | 7/8 | 63,33% | 95% |
| MLP semente 17 | 41/54 | 7/22 | 5/8 | 82,50% | 82,50% |
| MLP semente 29 | 44/54 | 7/22 | 6/8 | 83,72% | 90% |
| MLP semente 43 (selecionada) | 43/54 | 9/22 | 6/8 | 80,43% | 92,50% |

A semente 43 foi escolhida (26/32 conjuntos na validação, versus 25/32 das demais), época 19, limiar 0,50; BCE validação 0,732099 inicial → 0,147087 na época selecionada → 0,157181 na época 60. BCE treino 0,722737 → 0,017234 → 0,004084. A perda de treino continua diminuindo mesmo após a melhor validação. Não escolher semente 29 retrospectivamente por desempenho no teste. A exatidão da semente selecionada foi 30/32 em casos suportados, 13/22 em recusas corretas; 37 verdadeiros positivos, 9 falsos positivos, 3 falsos negativos no nível de rótulo. A precisão do baseline sem propostas é convencionada como 0 na ausência de denominador.

**Grounding:** 108 casos (54 frases em dois domínios com entidades e IDs novos, incluindo aliases homônimos); 86/108 conjuntos concretos exatos, 0 candidatos com IDs, aridade, tipos ou polaridade inválidos contra o contrato, 2/2 aliases ausentes recusados. Não são 108 frases independentes, e os predicados treinados são os mesmos. 8/8 cenários CLI, 461/461 testes integrais; derivadas de todos os parâmetros de uma rede pequena conferidas por diferenças finitas. O checkpoint foi reproduzido com hash idêntico nas condições locais.

**Resultado negativo essencial:** 9/22 (40,91%) entradas rotuladas fora do domínio receberam propostas. Exemplos: “revogou a autorização de acesso a” → access; “desfez o agendamento de” → reserve; “suspendeu o treinamento” → trained; “ainda está em preparação” → ready. São erros críticos de escopo e de estado, não meros detalhes estilísticos. Duas ambiguidades foram incompletas: “tem acesso com horário previsto para” → reserve apenas, “tem aptidão para operar” → nenhuma proposta. A MLP ganha exatidão de conjunto diante dos baselines mas não melhora todos os indicadores: Jaccard tem maior recall e cobertura de ambiguidades. Sem calibração, score sigmoid não é confiança de verdade ou autorização. A recusa é insuficiente para conectar o componente automaticamente à inferência.

**Reprodução:**

```bash
cd athenas-zero
export PYTHONPATH=src
python -m unittest discover -s tests -q
python experiments/train_semantic.py
# Regenerar checkpoint próprio e relatório da etapa
python experiments/train_semantic.py --write-report
```

**Decisão:** aceitar a etapa *experimental*, não liberar interpretação neural autônoma. O protótipo propõe relações para slots explícitos, preserva a assinatura de polaridade fornecida e limita a combinação de entidades. Não lê base, não produz certificado, não emite confirmação e não aprende entidades nem negação. E-013 apoia uma capacidade de proposta delimitada, não generalização natural, compreensão completa ou criatividade. Próximo trabalho: novo corpus de contrastes difíceis com teste congelado, features sensíveis à ordem e estudo de risco/cobertura.

---

### 7.2.14 Experimento E-014 — Contrastes semânticos, ordem e risco seletivo

**Pergunta:** o aumento de exemplos contrastivos e a representação sensível à ordem, combinados a uma política seletiva de recusa, reduzem falsos aceites sem colapsar a cobertura de relações corretas em famílias novas?

**Artefatos:** [semantic.py](../src/athenas_zero/semantic.py), [robust_semantic.py](../src/athenas_zero/robust_semantic.py), [corpus v2](../data/semantic_pt_v2/corpus.json) e [proveniência](../data/semantic_pt_v2/README.md), [checkpoint seletivo](../models/semantic_pt_v2/selective_relation_v2.json), [script](../experiments/train_robust_semantic.py), [testes](../tests/test_robust_semantic.py), [relatório integral](../experiments/results/robust_semantic_v2.json).

**Protocolo:** 180 frases novas em 100 grupos (70/38 treino, 46/26 validação, 64/36 teste). Há 32/20/28 pares contrastivos nesses respectivos splits, cada par contém exemplo positivo e contraparte fora do contrato no mesmo grupo. Os demais são ambiguidades e distratores. O novo treino soma 98 frases v1 de treino a 70 v2; a validação e o teste v1 não são usados na nova seleção. Nenhuma frase normalizada coincide entre registros v1 e v2 ou dentro de v2. Os 64 exemplos novos incluem 32 suportados, 4 dos quais ambíguos, 32 fora do domínio (OOD) e 4 pares de mesma representação sem ordem e gabaritos distintos.

**Controles:** checkpoint v1 congelado (7.408 parâmetros); três sementes (17, 29, 43) para cada representação, mesmas 168 frases, 12 unidades, taxa 0,1, até 60 épocas, BCE de validação escolhe época. Unordered: 857 features, 10.348 parâmetros. Ordered: 1.331 features com bigramas ordenados de palavras e bordas primeira/última, 16.036 parâmetros. A diferença de número de parâmetros limita a atribuição causal; v1 versus v2 também altera distribuição de treino e validação. O relatório conserva baseline congelado tanto com limiar histórico quanto com política selecionada na nova validação.

**Política seletiva:** para cada etiqueta elegível, score < low exclui, score ≥ high inclui, qualquer score na faixa [low,high) recusa o conjunto inteiro. Limiar simples é low=high; a política de recusa integral explícita é candidata também. Ausência de features léxicas mantém abstenção. Na validação, buscamos falso aceite OOD ≤10% e risco condicional a aceitar ≤10%, maximizando suportados exatos, depois cobertura de suportados e desempates de erros. O risco é indefinido (null) quando nada é aceito, e a política vazia satisfaz as restrições por contagem, mas oferece cobertura zero. Grade fixa de onze limiares: 0,05; 0,10; 0,20; 0,30; 0,40; 0,50; 0,60; 0,70; 0,80; 0,90; 0,95. Seleção final por utilidade de validação, menos parâmetros, BCE e semente. Não se trata de calibração probabilística ou garantia estatística.

| Modelo/política (seleção de cada linha por validação, exceto v1 histórico) | Exatos/64 | Suportados exatos/32 | Falsos aceites OOD/32 | Erros/aceitos |
|---|---:|---:|---:|---:|
| v1 congelado, limiar histórico | 33 | 22 | 21 | 23/45 |
| v1 congelado, política seletiva | 32 | 0 | 0 | 0/0 (indef.) |
| Unordered 17 | 35 | 4 | 1 | 1/5 |
| Unordered 29 | 38 | 16 | 10 | 11/27 |
| Unordered 43 | 36 | 5 | 1 | 2/7 |
| Ordered 17 | 33 | 3 | 2 | 2/5 |
| Ordered 29 | 40 | 11 | 3 | 4/15 |
| Ordered 43, limiar simples (escolhido) | 37 | 18 | 13 | 16/34 |
| Ordered 43, faixa alternativa 0,50–0,60 (controle) | 41 | 18 | 9 | 11/29 |

**Escolha não retrospectiva:** ordered semente 43, época 27, limiar 0,50. Validação: 39/46 conjuntos exatos; 18/24 suportados exatos; 1/22 falsos aceites (4,55%); 1/19 risco (5,26%). BCE de validação 0,684162 inicial, 0,167213 na época 27 e 0,176907 na época 60. O limiar simples superou a faixa na utilidade de validação (18 suportados exatos vs. 17). Não trocamos para faixa ou outra semente com base em seu teste observado.

**Falha de transferência:** no teste, a política selecionada aceitou 34/64 (53,13%) entradas, das quais 16 incorretas (47,06% de risco); 13/32 (40,63%) OOD foram falsamente aceitas, muito acima das metas de 10%. O congelado tinha 21/32 falsos aceites e risco 23/45 (51,11%); a redução de 8 falsos aceites está associada a queda de 22/32 para 18/32 suportados exatos. Não há evidência suficiente para liberação. A faixa alternativa da semente escolhida tem risco 37,93% e 28,13% OOD; também falha. Entre as políticas testadas, algumas têm OOD abaixo da meta à custa de cobertura e risco acima da meta. Não inferir superioridade de uma política escolhida após observar o teste.

**Contrastes pareados:** v1 congelado acertou ambos os membros de apenas 1/28 pares; o selecionado, 5/28. A representação unordered não pode acertar simultaneamente membros com vetores idênticos e gabaritos distintos; nenhum modo unordered acertou os 4 pares de colisão. O modo ordered permite distingui-los em princípio, mas o escolhido acertou 0/4 pares no teste (2/4 na validação). Ordered 29 no limiar bruto 0,5 acertou 1/4, sem consistência entre sementes. A hipótese de suficiência das features ordenadas não recebeu suporte.

**Engenharia:** 494/494 testes gerais, incluindo 33 novos; 8/8 cenários CLI; verificação de gradiente para feature ordenada, compatibilidade byte a byte do checkpoint v1, recusa integral, fronteiras de limiar, formatos estritos e reprodução do checkpoint e das métricas com hash idêntico no ambiente observado. O script retorna sucesso se executou o protocolo e as verificações; o campo transfer_limits_passed=false distingue falha científica. O checkpoint v2 é explícito e não ativado automaticamente; propose não acessa base de conhecimento ou produz IDs de confirmação. Nenhum peso externo.

**Reprodução:**

```bash
cd athenas-zero
export PYTHONPATH=src
python -m unittest discover -s tests -q
python experiments/train_robust_semantic.py
# Regenerar exclusivamente checkpoint e relatório v2
python experiments/train_robust_semantic.py --write-report
```

**Decisão:** aceitar E-014 como experimento válido e preservar o resultado negativo. Nem a calibração empírica em amostra pequena nem o aumento de bigramas garantiram robustez em contraste novo. Nenhum acoplamento automático à inferência. Próxima etapa deve separar seleção de arquitetura e calibração, usar grupos novos mais diversos, investigar sequência temporal e crítico semântico independente, com risco/cobertura e incerteza registrados. E-014 não será reusado como teste novo.

---

### 7.2.15 Experimento E-015 — Crítico recorrente, ordem e transferência de calibração

**Hipótese:** o crítico próprio, treinado com pesos separados, pode identificar propostas semanticamente incompatíveis e preservar propostas corretas; a ordem original pode oferecer informação que a entrada alfabeticamente ordenada perde. Critério preliminar: risco condicional e falsos aceites OOD <= 10% após calibração, com aceites não vazios; maximizar o número de casos suportados exatos. Concordância não avalia verdade do mundo.

**Materiais e protocolo.** Proponente v2 congelado e associado à revisão por SHA-256 da representação canônica. 168 exemplos históricos exclusivamente de treino + 64 novos = 232; validação 40 (24 grupos); calibração 56 (32 grupos); teste retido 76 (44 grupos, 32 pares; oito colisões de saco de features e seis ambiguidades). Corpus novo 236 linhas, sem duplicatas normalizadas entre históricos e atual. Cada grupo pertence a uma só partição. Autoria sintética, sem amostra populacional. O vocabulário contém 1.046 features aprendidas somente no treino. Seis redes: ordem original ou lexicalmente ordenada, sementes 17/29/43, 10 unidades, 10.654 parâmetros cada; 35 épocas de orçamento, SGD 0,10, clipping de norma 5. Escolher época, semente e ordem por BCE de validação; apenas depois calibrar o melhor de cada ordem em 66 pares de limiares (11 valores) e fallback de recusa total. Não escolher pela precisão do teste.

| Ordem | Semente | Época selecionada | BCE validação |
|---|---:|---:|---:|
| Lexical | 17 | 4 | 0,5639 |
| Lexical | 29 | 2 | 0,5872 |
| Lexical | 43 | 6 | 0,5567 |
| Original | 17 | 6 | 0,5238 |
| Original | 29 | 5 | 0,5406 |
| Original | 43 | 3 | 0,6013 |

Vencedora global: ordem original, semente 17, época 6. Faixa low=0,10 high=0,80; calibrada com 2/28 suportados exatos e 0/2 aceites incorretos, 0/28 falsos aceites OOD. Alternativa lexical usa semente 43, época 6, faixa 0,05/0,30; 1/28 suportados, risco 0/1 na calibração. Pouquíssimos aceites tornam a estimativa instável.

| Métrica no teste novo | Proponente v2 | Acordo fixo 0,5 (original 17) | Acordo calibrado (original 17) | Acordo calibrado (lexical 43) |
|---|---:|---:|---:|---:|
| Conjuntos exatos | 45/76 | 37/76 | 38/76 | 39/76 |
| Suportados exatos | 22/38 | 6/38 | 0/38 | 1/38 |
| Falsos aceites OOD | 15/38 | 7/38 | 0/38 | 0/38 |
| Risco condicional | 19/41 | 10/16 | 1/1 | 1/2 |
| Pares ambos exatos | 6/32 | 2/32 | 0/32 | 1/32 |
| Colisões ambos exatos | 0/8 | 0/8 | 0/8 | 0/8 |
| Ambiguidades completas | 3/6 | 0/6 | 0/6 | 0/6 |

A revisão escolhida eliminou 18/19 erros do proponente e 22/22 acertos. Nenhum rótulo novo, mas sua cobertura caiu de 41/76 para 1/76; risco entre aceitos subiu de 46,34% a 100%. A ablação lexical não autoriza substituir a escolha a posteriori; também falhou o limite de risco. Não houve evidência de domínio temporal a partir dos pares de colisão. O crítico isolado do escolhido, diagnóstico com limiar 0,5, fez apenas 28/76 conjuntos exatos; não é um novo proponente.

**Incerteza:** bootstrap de 1.000 amostras de 44 grupos com reposição, semente 171. Intervalos percentis descritivos de 95%: cobertura v2 41,33%–67,11% vs. revisão 0%–4,17%; risco v2 37,84%–55,81% vs. revisão 100%–100% (somente 615 réplicas com aceite; 385 sem risco definido). OOD v2 25%–56,10% vs. revisão 0%–0%. A degeneração não oferece garantia de segurança: sem observações de erro OOD não há suporte empírico para estimar esse risco futuro. Grupos sintéticos e pequeno n impedem inferência populacional.

**Reprodução e engenharia:** 516 testes (494 anteriores + 22 novos), 9/9 cenários CLI, gradientes de todos os parâmetros da rede pequena comparados por diferenças centrais, igualdade do controle de ordem, máscara de aridade, serialização, rejeição integral e confirmação de fingerprint. Reexecução integral sem escrita reproduziu pesos e relatório (exit 0):

```bash
export PYTHONPATH=src
python -m unittest discover -s tests
python experiments/train_semantic_critic.py
# Regenera apenas o checkpoint e relatório E-015:
python experiments/train_semantic_critic.py --write-report
```

Artefatos: [treino](../experiments/train_semantic_critic.py), [rede](../src/athenas_zero/semantic_critic.py), [corpus](../data/semantic_pt_v3/README.md), [checkpoint](../models/semantic_pt_v3/recurrent_critic_v3.json), [relatório detalhado por semente, grade e caso](../experiments/results/semantic_critic_v3.json).

**Decisão:** concluir a entrega de pesquisa 0.1.5, não aprovar a hipótese de transferência (`transfer_limits_passed=false`). O modelo não é independente estatisticamente: compartilha parte dos mesmos dados e rótulos da rede anterior; a arquitetura e pesos próprios não tornam a conclusão um veredito de verdade. Nenhum acoplamento automático ao caminho de confirmação e prova. A alta recusa não deve ser confundida com boa crítica. Próximo passo: representar eventos e estados explicitamente, avaliar pares novos e acrescentar critério mínimo de utilidade. H-06 continua pendente.

### 7.2.16 Experimento E-016 — Composição explícita de estados, eventos e ordem temporal

**Questão:** um mecanismo composicional determinístico, alimentado por eventos declarados, pode distinguir estado final e escopo temporal, superar a recusa indiscriminada de E-015 e fornecer crítica fundamentada sem confundir concordância com verdade? Hipótese exploratória de H-03/H-05, restrita a um contrato conhecido. Critérios: suporte semântico exato >= 50%, risco condicional <= 10% com aceites não vazios, falsos aceites fora do contrato sem alvo positivo <= 10% e, adicionalmente, falsos aceites entre todos os alvos positivos vazios <= 10%. Não há critério de treinamento; não foi ajustado um novo modelo neural.

**Arquitetura e material:** [temporal.py](../src/athenas_zero/temporal.py), [contrato de quatro relações, 56 aliases](../examples/temporal/contract.json). Para cada predicado e aridade, estado inicial unknown salvo hipótese explícita no arquivo inicial; um evento reconhecido atualiza uma única coordenada (active, inactive, unknown), e a negação de evento preserva o estado. O escopo é uma cadeia de até 12 eventos ou um único par binário antes de/depois de. A ordem retrospectiva inverte os índices de superfície. Cláusula fora do contrato, escopo misturado, sintaxe inválida ou excesso de eventos provocam recusa completa, sem trilha parcial. Estados são hipotéticos, vinculados aos mesmos slots; nenhum grounding, fato real, certificado, ID de confirmação ou execução.

**Protocolo:** contrato fixo definido antes de gerar combinações. Corpus original de 200 cenários sintéticos: 64 desenvolvimento (32 grupos, 56 dentro do contrato, 8 fora); 136 teste retido (80 grupos, 88 dentro e 48 fora). O gerador [build_corpus.py](../data/temporal_pt_v1/build_corpus.py) especifica estados esperados e índices cronológicos sem importar parser nem consultar o contrato. Grupos/textos normalizados separados por partição e não reutilização de frases históricas na mesma aridade; a mesma frase com outro estado inicial é entrada distinta. Teste inclui 56 pares, 24 contrastivos com mesmas palavras e multiplicidades, estado inicial igual e alvos positivos distintos. Há 16 paráfrases com alvo positivo anotado, mas fora da gramática, e 32 casos realmente sem alvo positivo fora do contrato. Gabarito gramatical e conjunto positivo esperado são distintos. O teste é interno, sintético, construído para a gramática; não comprova entendimento de linguagem livre. Não houve seleção por teste, treino ou calibração. Redes v2 e v3 congeladas; a versão anterior não recebe o estado inicial, nem negação na expressão, nem textos além dos limites. Em 29 casos (17 contrato de frase, 12 hipótese inicial), contamos abstenção de interface e registramos separadamente os 107 casos comparáveis.

**Resultado de estado e escopo.** Desenvolvimento: 56/56 estados terminais e ordens corretos, 8/8 recusas; ordem superficial 52/56 estados. Teste: 88/88 estados terminais, 88/88 ordens cronológicas, 48/48 casos fora da gramática recusados, 136/136 estados ou recusas contratuais exatos. No controle que aplica as mesmas transições e aliases em ordem superficial, 84/88 estados corretos e 48/48 recusas; erros nos quatro pares retrospectivos do teste. A composição restaura a ordem nestes casos. Os 16 alvos positivos de paráfrases sem alias permanecem erros semânticos, embora a recusa contratual esteja correta.

| Método no teste (136) | Conjuntos exatos | Suporte exato de 64 | Risco entre aceites | Falso aceite OOD de 32 | Falso aceite sem alvo de 72 | Pares ambos exatos de 56 | Pares de mesmas palavras ambos exatos de 24 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Composição cronológica | 120 | 48 | 0/48 | 0 | 0 | 56 | 24 |
| Ordem superficial (mesmo reconhecimento) | 116 | 44 | 0/44 | 0 | 0 | 52 | 24 |
| Proponente v2 congelado | 69 | 23 | 30/53 | 18 | 26 | 12 | 2 |
| Revisão recorrente v3 congelada | 69 | 0 | 3/3 | 3 | 3 | 13 | 0 |
| V2 com diagnóstico de acordo temporal integral | 85 | 13 | 0/13 | 0 | 0 | 29 | 10 |

Subconjunto comum (107, 52 suportados, 27 OOD sem alvo): composição cronológica 91/107 conjuntos, 36/52 suportados; superfície 87/107, 32/52; v2 52/107, 23/52; v3 revisão 52/107, 0/52; v2+temporal 68/107, 13/52. No subconjunto, 18/27 OOD aceitos por v2; 3/27 pela revisão recorrente; zero pelos métodos composicionais. Não comparar redes e contrato como se tivessem mesma capacidade/input; a ablação de ordem usa as mesmas transições reconhecidas, somente muda a aplicação.

**Crítica de propostas:** a revisão composicional nunca cria etiquetas; v2 aceitou 53 propostas, 23 corretas e 30 erradas. O acordo temporal preservou 13 corretas e rejeitou 30 erradas e 10 corretas (43,48% falso alarme). Risco observado 0/13, suporte exato de 13/64 (20,31%), cobertura insuficiente para promoção. Os motivos de recusa no teste incluem 28 abstenções da gramática, 9 estados declarados inativos, 3 desacordos de conjunto e 83 abstenções do proponente; 13 acordos. Mesmo que a crítica preserve mais acertos que a revisão recorrente neste protocolo, não se substitui a revisão global sem novo teste. Resultados empíricos sem garantia estatística; grupos sintéticos dependentes, conjunto de aliases dado e tamanho finito. 0 erros observados não equivale a risco real zero.

**Engenharia e reprodução:** 560 testes (516 históricos + 44 novos), 12/12 cenários CLI, gramática, inversão, escopo, negação, estados desconhecidos, composição multi-predicado, limites, validação de schema, ausência de execução, integridade de hashes e regeneração determinística do corpus e relatório. Executado:

```bash
export PYTHONPATH=src
python data/temporal_pt_v1/build_corpus.py
python -m unittest discover -s tests
python experiments/evaluate_temporal.py
# Regenera apenas o relatório E-016:
python experiments/evaluate_temporal.py --write-report
```

Arquivos: [corpus e protocolo](../data/temporal_pt_v1/README.md), [experimento](../experiments/evaluate_temporal.py), [relatório por caso e família](../experiments/results/temporal_v1.json), [contrato](../examples/temporal/contract.json), [testes](../tests/test_temporal.py).

**Decisão:** concluir 0.1.6. Os critérios empíricos foram atingidos pelo interpretador determinístico nesta amostra (`test_empirical_targets_passed=true`), não pela revisão neural nem pelo português irrestrito. A lacuna lexical dos 16 positivos é a fronteira explícita. O mecanismo não aprende por si; hand-coded é uma baseline para a futura IA aprendida, não substituto da meta. H-05 recebe diagnóstico favorável de redução de erros no recorte com custo alto de cobertura; H-03 temporal aprendida e H-06 continuam abertas. Próxima etapa: proponente de eventos aprendido e composição de transições, sem acesso automático à base.

### 7.2.17 Experimento E-017 — Reconhecimento neural de eventos e propagação composicional de erro

**Questão:** em vez de aprender o estado terminal da expressão inteira, aprender a classificar segmentos em (predicado, efeito) e preservar a semântica composicional de E-016. Testar reconhecimento de paráfrases inéditas e erro acumulado. Critérios por evento e sequência: cobertura suportada exata >= 50%, risco condicional <= 10% com aceites não vazios, e falsos aceites OOD <= 10%. Hipótese de que a separação de reconhecimento e composição pode oferecer aprendizagem maior do que a tabela fixa; não confundir a confirmação de funções matemáticas com generalização lexical.

**Dados:** [corpus E-017](../data/event_pt_v1/README.md) gerado por autoria original com classes anotadas, sem importar rede ou interpretador. 400 novas expressões (base e variante infinitiva para eventos, base e variante prefixada em OOD) e 56 aliases históricos só no treino. Grupos são famílias de paráfrases; palavras/raízes podem repetir entre famílias, sem duplicatas normalizadas de novas frases na mesma aridade entre splits e experimentos históricos. Os 56 aliases são exceção declarada de conhecimento disponível no treino. Teste não contém aliases declarados. Partições:

| Split | Casos | Grupos | Suportadas | OOD | Âncoras |
|---|---:|---:|---:|---:|---:|
| Treino | 232 | 144 | 200 | 32 | 56 |
| Validação | 64 | 32 | 48 | 16 | 0 |
| Calibração | 64 | 32 | 48 | 16 | 0 |
| Teste | 96 | 48 | 72 | 24 | 0 |

Composição de teste: 144 sequências, 72 grupos de pares, 120 válidas e 24 com segmento OOD. Usam componentes de teste e algumas âncoras fixas; cada cenário registra índices de fontes, ordem, posições negadas, estado inicial, trilha e estado esperados. Gabaritos derivam dos efeitos anotados e ordem escolhida pelo autor, não de saídas do parser/neural. O oráculo usa eventos anotados, não terminal de referência. As sequências reutilizam segmentos e não constituem amostras independentes. Corpos pequenos e sintéticos não representam língua portuguesa livre.

**Rede:** [event_learning.py](../src/athenas_zero/event_learning.py). Vocabulário treinado apenas nas 232 linhas de treino: 1.162 features de aridade, palavra, trigramas, bigramas e bordas; normalização esparsa (1/\sqrt{m}), camada tanh com 18 unidades, 14 logits (sete elegíveis por aridade: dois predicados × três efeitos + unsupported). Cada segmento admite exatamente uma classe. CE categórica numericamente estável com máscara, gradientes próprios e SGD, taxa 0,20, Glorot, 45 épocas de orçamento, sementes 17/29/43. 21.200 parâmetros em cada rede. Escolha época e semente exclusivamente pela menor CE na validação; calibrar somente rede escolhida. Grade 9 níveis de confiança × 6 margens + fallback total; rejeitar classe unsupported, ausência de feature lexical, empate ou insuficiência de confiança/margem.

| Semente | Época selecionada | CE treino | CE validação | Diagnóstico bruto no teste |
|---|---:|---:|---:|---:|
| 17 | 5 | 0,204689 | 1,084606 | 64/96 |
| 29 | 7 | 0,064346 | 1,093970 | 68/96 |
| 43 | 4 | 0,302381 | 1,042807 | 55/96 |

Escolha 43, época 4. Na época 45 da semente 43, treino CE 0,002874 e validação 1,364571: sinal de sobreajuste no protocolo sintético. Não substituir pela semente 29 retrospectivamente. Na calibração, 13/55 políticas satisfizeram as restrições de contagem, mas todas com zero aceites. Foi corrigido o desempate para selecionar explicitamente always_abstain nessa situação (antes, a regra de desempate entre aceites vazios escolhia limiar 0,95/margem 0,50; ambos com zero aceites na calibração e no teste). A correção operacional se baseia exclusivamente na ausência de aceites da calibração e não altera pesos, seleção de arquitetura nem métricas; evita que um limiar sem observações úteis possa futuramente liberar sugestões. Risco indefinido, não zero. O fallback é publicado e mantido como não promovido.

| Método no teste de eventos (96) | Exatos (inclui recusa OOD) | Suportados exatos de 72 | Aceites | Risco | Falso aceite OOD de 24 |
|---|---:|---:|---:|---:|---:|
| Alias exato (só novidade) | 24 | 0 | 0 | indefinido | 0 |
| Vizinho Jaccard (treino) | 49 | 40 | 76 | 36/76 | 15 |
| MLP escolhida, decisão fixa (sem limiar adicional) | 55 | 42 | 73 | 31/73 | 11 |
| MLP escolhida, calibrada | 24 | 0 | 0 | indefinido | 0 |

Na decisão fixa, cobertura suportada 58,33%, risco 42,47% e OOD 45,83%. Acertos por efeito (24 por efeito): active 15, inactive 10, unknown 17; OOD 13/24 rejeitados. Não basta elevar a confiança em classe plana: o espaço de eventos é semanticamente confuso e a calibração não obteve margem útil. Os scores não são probabilidades de verdade factual.

**Composição e propagação.** Alias exato tem prioridade; apenas segmentos fora da tabela podem solicitar fallback neural. O hash canônico do contrato e as classes exatas vinculam pesos ao protocolo. A gramática de E-016 continua decidindo ordem e escopo; negação externa é identidade de ocorrência; somente os eventos completos aceitos geram trilha. A saída experimental não tem grounding de entidades, confirmação, base, certificados ou execução. Comparamos os estados terminais e a trilha completa (predicado, efeito, índices, negação, before/after). Um estado terminal correto pode ocultar transição errada posteriormente sobrescrita.

| Método no teste de sequência (144) | Trilha+terminal exatos de 120 | Terminal exato de 120 | Aceites | Risco de trilha | Falso aceite OOD de 24 | Pares ambos exatos de 72 |
|---|---:|---:|---:|---:|---:|---:|
| Alias exato | 0 | 0 | 0 | indefinido | 0 | 12 |
| Oráculo de eventos (não operacional) | 120 | 120 | 120 | 0/120 | 0 | 72 |
| Híbrido, decisão neural fixa | 36 | 58 | 121 | 85/121 | 21 | 19 |
| Híbrido, política calibrada | 0 | 0 | 0 | indefinido | 0 | 12 |

A versão fixa acertou 30% das trilhas válidas e 48,33% dos estados, com 22 estados terminais corretos apesar da trilha errada. Risco entre aceites 70,25%; taxa de falso aceite OOD 87,5%. Reconhecimento de cada segmento é gargalo e suas falhas se propagam: basta um efeito incorreto, a não ser que uma transição posterior o sobrescreva. O oráculo demonstra funcionamento da composição dadas classes corretas, não fornece uma solução de reconhecimento de linguagem. A política calibrada recusa todos os cenários inéditos; não há promoção a componente obrigatório. Conjuntos de teste publicizados e dependentes exigem novos grupos; nenhuma garantia estatística de população.

**Reprodução:** 598 testes (560 históricos + 38 novos), 11/11 cenários CLI. Gradientes numéricos da MLP e máscara por aridade, determinismo, schema, prioridade de aliases, fingerprint inalterado, recusa atômica, ausência de execução, reprodução de todos os pesos e relatório. Reexecução de geração do corpus produziu exatamente os mesmos hashes. Comandos:

```bash
export PYTHONPATH=src
python data/event_pt_v1/build_corpus.py
python -m unittest discover -s tests
python experiments/train_event_learning.py
# Regerar somente checkpoint e relatório de E-017:
python experiments/train_event_learning.py --write-report
```

Artefatos: [treino](../experiments/train_event_learning.py), [rede](../src/athenas_zero/event_learning.py), [corpus](../data/event_pt_v1/README.md), [checkpoint](../models/event_pt_v1/learned_events_v1.json), [relatório por caso, semente e política](../experiments/results/event_learning_v1.json).

**Decisão:** concluir a engenharia de 0.1.7 com investigação de aprendizado parcial, mas `event_targets_passed=false`, `sequence_targets_passed=false`. H-03 recebe evidência exploratória de aprendizado de eventos versus Jaccard; não evidencia calibração robusta. A composição explícita continua fundamentada no contrato, não se atribui a ela o fracasso da classificação nem se habilita decisão neural em tarefas reais. Próximo passo: fatoração de elegibilidade, predicado e efeito, contraste difícil e calibração de sequências; H-06 segue não testada.

### 7.2.18 Experimento E-018 — Cabeças condicionais, contraste modal e revisão de sequência

**Questão:** fatorar a classe plana em ocorrência (binária por aridade), predicado (condicional a ocorrência) e efeito (condicional a ocorrência/predicado) melhora a cobertura e reduz falso aceite de expressão não afirmada, comparada ao modelo plano retreinado? É possível escolher uma política útil de sequências utilizando calibração separada? Critérios iniciais por evento e sequência: >= 50% suportados exatos, aceites não vazios, <=10% de risco entre aceitos e <=10% OOD. Não afirmar verdade nem independência. As classes anotadas são de eventos hipotéticos em slots explícitos, não realidade.

**Dados:** [corpus E-018](../data/event_pt_v2/README.md), 720 expressões novas em 80 famílias nominais, nove entradas por família (três efeitos, cada um em forma finita, infinitiva e modal sem evento afirmado). Gerador independente [build_corpus.py](../data/event_pt_v2/build_corpus.py), não consulta modelo ou parser para o gabarito. O treino agrega exclusivamente as 232 linhas de treino E-017; 448 no total. Novas frases normalizadas na mesma aridade não repetem corpora históricos, famílias não cruzam partições. Há sobreposição de verbos e marcadores entre famílias como parte da construção; algumas modalidades são inéditas no teste, e a amostra não representa língua livre ou distribuição populacional.

| Partição nova | Eventos | Famílias | Suportados | OOD |
|---|---:|---:|---:|---:|
| Treino | 216 | 24 | 144 | 72 |
| Validação | 108 | 12 | 72 | 36 |
| Calibração de evento | 108 | 12 | 72 | 36 |
| Calibração de sequência (componentes) | 108 | 12 | 72 | 36 |
| Teste | 180 | 20 | 120 | 60 |

Sequências de validação 192 (96 pares, 144 válidas, 48 OOD); calibração de sequência 192 (96 pares, 144 válidas e 48 OOD); teste 320 (160 pares, 240 válidas e 80 OOD). Todas contêm eventos inéditos de seus próprios splits, algumas âncoras declaradas de treino. Componentes são reutilizados dentro das partições; não são amostras IID. Gabaritos derivam de ordem, posições negadas e efeitos anotados. Nenhum componente de calibração de evento entra na calibração de sequências. O oráculo fornece classes anotadas, não os estados terminais.

**Arquiteturas:** [factored_events.py](../src/athenas_zero/factored_events.py). Vocabulário comum de 1.455 features construído em treino, largura 18, Glorot, SGD 0,20, 45 épocas de orçamento, sementes 17/29/43 em cada. Inicialização compartilhada da primeira camada por semente. Modelo plano 14 logits e 26.474 parâmetros; fatorado 20 logits (dois de ocorrência por aridade, dois de predicado por aridade e três de efeito por predicado) e 26.588 parâmetros, 114 adicionais (não é contagem idêntica). CE plana e CE fatorada correspondem ao negativo do log-score da classe conjunta. Quando alvo unsupported, somente ocorrência é atualizada na leitura; quando suportado, CE soma ocorrência, predicado e efeito do predicado correto. Os demais heads recebem gradiente zero naquele exemplo, mas a representação oculta é compartilhada. A decisão local usa mesma política sobre scores conjuntos em ambos.

| Arquitetura | Semente | Época | CE validação |
|---|---:|---:|---:|
| Plana | 17 | 9 | 0,493301 |
| Plana | 29 | 7 | 0,417787 |
| Plana | 43 | 8 | 0,501417 |
| Fatorada | 17 | 9 | 0,479511 |
| Fatorada | 29 | 6 | 0,482331 |
| Fatorada | 43 | 10 | 0,506037 |

Selecionadas separadamente pela CE de validação: plana 29 (época 7), fatorada 17 (época 9); não escolher pelo teste. Frozen E-017 é diagnóstico histórico, não ablação de arquitetura equivalente (treino diferente). A MLP plana retreinada permite verificar o impacto do novo corpus sem atribuir tudo à fatoração.

**Calibração:** para cada rede vencedora, 54 pares confiança/margem de E-017 + fallback; as duas escolheram (0,95;0,50). Plana: 51/72 suportados exatos, 1/52 risco, 1/36 OOD. Fatorada: 57/72, 3/60 risco, 3/36 OOD. Em seguida, somente nas 192 sequências de calibração com famílias outras, avaliamos 11 limiares do produto de scores conjuntos dos segmentos aprendidos (aliases declarados não entram no produto), mais fallback explícito. Produto é heurística; não probabilidade conjunta de correção, não presume independência. Recusa de um segmento ou do agregado elimina terminal e trilha inteira. Antes da porta, plana 63/144 válidas, 1/64 risco e 1/48 OOD; fatorada 106/144 válidas, 8/114 risco e 8/48 OOD. Plana escolheu limiar 0,90, sem mudar esses números; fatorada não encontrou nenhum limiar admissível não trivial, escolheu learned_abstain=true. O objetivo de calibração maximiza suporte sob restrições de contagem; cobertura mínima é verificada no teste, recusa sem aceites não passa.

| Método (teste 180 eventos) | Exatos totais | Suporte exato 120 | Risco | OOD falso aceite 60 | Tríades finite/infinitive/modal completas 60 |
|---|---:|---:|---:|---:|---:|
| Alias (expressões inéditas) | 60 | 0 | indef. | 0 | 0 |
| Jaccard treino combinado | 116 | 96 | 56/152 | 40 | 13 |
| E-017 congelado, fixo | 102 | 92 | 66/158 | 50 | 3 |
| E-017 publicado (fallback) | 60 | 0 | indef. | 0 | 0 |
| Plana retreinada, fixa | 156 | 120 | 24/144 | 24 | 36 |
| Plana calibrada | 130 | 73 | 3/76 | 3 | 29 |
| Fatorada fixa | 146 | 118 | 34/152 | 32 | 27 |
| Fatorada calibrada | 153 | 100 | 7/107 | 7 | 42 |

Fatorada calibrada: cobertura de suporte 83,33%, risco 6,54%, OOD 11,67% (acima de 10%). Plana: 60,83%, risco 3,95%, OOD 5%; atende metas empíricas de evento. Por efeito (40 alvos), plana calibrada active 22/inactive 26/unknown 25; fatorada 30/32/38. A fatoração aumenta a cobertura e tríades completas no modo calibrado, ao custo de mais falso aceite OOD; no modo fixo a plana tem mais acertos e menos OOD. Não há superioridade global. Diagnóstico pós-teste de modalidades: entre as 60 expressões OOD, os 7 falsos aceites fatorados ocorreram em relatou que (1/12), desejou (3/12), há rumores que (3/8); plana desejou (1/12), há rumores que (2/8). As duas recusaram todas com pretendia (12), supostamente (12) e possivelmente (4) no teste calibrado. Isso motiva teste por família de modalidade com novos dados, não uma alteração retrospectiva de limiares nem prova de compreensão.

| Método (teste 320 sequências) | Trilha+estado exatos de 240 | Estado exato de 240 | Aceites | Risco de trilha | OOD falso aceite de 80 | Pares ambos exatos de 160 |
|---|---:|---:|---:|---:|---:|---:|
| Alias | 0 | 0 | 0 | indef. | 0 | 20 |
| Oráculo de eventos, não operacional | 240 | 240 | 240 | 0/240 | 0 | 160 |
| E-017 congelado, fixo | 136 | 161 | 262 | 126/262 | 62 | 62 |
| Plana retreinada, fixa | 240 | 240 | 274 | 34/274 | 34 | 129 |
| Plana, política só de evento | 93 | 93 | 96 | 3/96 | 3 | 74 |
| Plana, calibração completa | 93 | 93 | 96 | 3/96 | 3 | 74 |
| Fatorada fixa | 237 | 238 | 284 | 47/284 | 44 | 118 |
| Fatorada, política só de evento | 146 | 146 | 152 | 6/152 | 6 | 102 |
| Fatorada, calibração completa | 0 | 0 | 0 | indef. | 0 | 20 |

Plana calibrada sequência: 38,75% suporte (falha cobertura), 3,125% risco e 3,75% OOD. Fatorada somente regra local: 60,83% suporte, 3,95% risco, 7,5% OOD no teste — números que teriam atendido às metas **se essa regra tivesse sido admissível na calibração de sequência**. Não foi. A sequência calibrada recusa fallback aprendido e mantém risco indefinido, nenhuma utilidade nas cadeias inéditas. Não substituir regra por diagnóstico pós-teste. Critérios registrados: plana event=true/sequence=false, fatorada event=false/sequence=false. Nenhuma promovida ao fluxo inferencial. O oráculo verifica composição dadas classes corretas, não oferece modelo capaz de reconhecer linguagem.

**Engenharia:** contrato SHA-256 canônico e classes exatas, modelo plano/fatorado no checkpoint conditional_temporal_events, políticas de evento e sequência; alias declarado prioritário. Novo comando interpret-factored-state, sem base, confirmação, grounding ou execução. Trajetória hipotética marca fontes e fatores condicionais quando há aceites; recusa atômica remove todo estado/trilha. Antigos comandos e checkpoints preservados. 631 testes (598 + 33 novos) com gradiente numérico completo de exemplos suportado/OOD, máscaras condicionais, normalização de scores, estabilidade, reprodução de seleção/calibração, contratos de CLI e hashes; 12/12 CLI. Regeneração dos dois corpora reproduziu hashes; reexecução comparou dois checkpoints e três relatórios byte a byte.

~~~bash
export PYTHONPATH=src
python data/event_pt_v2/build_corpus.py
python -m unittest discover -s tests
python experiments/train_factored_events.py
# Regenerar somente checkpoints e relatórios E-018:
python experiments/train_factored_events.py --write-report
~~~

Artefatos: [experimento](../experiments/train_factored_events.py), [modelo fatorado](../models/event_pt_v2/factored_events_v1.json), [baseline plana](../models/event_pt_v2/flat_comparison_v1.json), [relatório](../experiments/results/factored_events_v1.json), [casos de evento](../experiments/results/factored_events_cases_v1.json) e [casos de sequência](../experiments/results/factored_sequences_cases_v1.json).

**Decisão:** aceitar engenharia 0.1.8 e evidência preliminar de reconhecimento com corpus contrastivo, inclusive a melhora em relação ao modelo histórico congelado no mesmo teste. A fatoração demonstra compromisso entre utilidade/risco, mas não vence a plana sob todos os critérios; a calibração da sequência fatorada falhou. Dados sintéticos, padrões parcialmente repetidos, grupos dependentes e baixo número de famílias OOD impedem generalização ou garantia de risco. H-03/H-05 permanecem experimentais para linguagem temporal aprendida; H-06 não testada. Próximo objetivo: gate de ocorrência e incerteza por família de modalidade, mantendo calibração de sequência separada e novo teste.

### 7.2.19 Experimento E-019 — Revisão de modalidade independente

**Pergunta:** uma segunda tarefa aprendida de modo independente pode melhorar a elegibilidade dos eventos sem retreinar semântica e efeitos? A fatoração E-018 reconheceu bem os suportados, mas confundiu modalidades e falhou no critério combinado. E-019 intervém no reconhecimento, não no compositor determinístico.

**Arquitetura:** [modality.py](../src/athenas_zero/modality.py), classificador linear de quatro classes, com vetores de indicadores posicionais nas três primeiras palavras. Variante word: unigrama e bigrama posicional; variante subword: tudo isso e indicadores internos de caracteres de comprimentos 2, 3, 4, com fronteiras. Normalização pela raiz do número de indicadores ativos conhecidos; pesos e vieses iniciados em zero, softmax estável, entropia cruzada categórica, gradiente explícito, SGD com embaralhamento pelo seed. As classes são asserted, intention, attributed, uncertain; a primeira é elegibilidade textual, não certeza de fatos. Bare infinitive elegível somente por convenção anterior. O gate exige classe asserted estritamente vencedora e score ≥ limiar; se não, recusa. Em seguida, a cabeça E-018 exige sua política de classe suportada, confiança e margem. A regra de composição permanece contratual e o gate de sequência é o produto heurístico dos scores dos eventos aprendidos aceitos (não de probabilidades factuais). Aliases exatos prioritários. A recusa não contém trilha parcial. Não modificar base, inferir fatos ou executar.

**Dados:** [corpus E-019](../data/event_pt_v3/README.md), 780 eventos prefixais em 52 famílias de 15 entradas: 3 efeitos × 5 formas, 2 afirmadas (finita, infinitiva) e 3 modais (intenção, atribuído, incerto). 448 sequências e 72 sufixos de stress (dois marcadores adicionados aos 36 eventos finitos de teste). Gerador independente reaproveita estruturas lexicais E-018 sem copiar expressões completas; verifica sobreposição normalizada por aridade com corpora anteriores, aliases e dentro da etapa. Grupos prefixais e formas exatas de marcadores não cruzam splits; raízes podem reaparecer, e não se presume toda família morfológica/semântica inédita. A classificação de modalidade recebe somente E-019 treino; o backbone congelado pode conhecer partes das expressões por treinamento anterior. Os sufixos são dependentes das famílias de teste e não usados para seleção.

| Partição | Famílias | Eventos | Suportados | Sequências (suportadas) |
|---|---:|---:|---:|---:|
| Treino | 16 | 240 | 96 | — |
| Validação | 8 | 120 | 48 | 128 (88) |
| Calibração evento | 8 | 120 | 48 | — |
| Calibração sequência | 8 | 120 | 48 | 128 (88) |
| Teste | 12 | 180 | 72 | 192 (132) |
| Stress sufixal | mesmas 12 | 72 | 0 | — |

**Protocolo fixado:** palavras/subwords × sementes (17,29,43), 60 épocas, taxa .3, inicialização zero, apenas a ordem do SGD varia por seed. Seleção independente de época e seed por CE de validação. Word D=413, 1.656 parâmetros; subword D=2.422, 9.692 parâmetros. A diferença dimensional é confounder da comparação de representação. CE validação word seed17=.106825, 29=.107265, 43=.107101; subword 17=.056224, 29=.055399, 43=.056142, todos época60, selecionados 17 e 29. Backbone: checkpoint fatorado E-018 exato por SHA-256 canônico, nenhuma atualização; checkpoint de revisão vincula modelo anterior inteiro e tem políticas próprias, sem substituir/declarar aprovada a política E-018. Controle reaplica grid evento anterior sem gate, no mesmo E-019 evento-calibração; para cada gate, produto cartesiano de 7 limiares asserted e 55 políticas de evento (385 candidatas), escolha pela maior quantidade de suportados exatos com risco/OOD ≤10%, desempates explícitos por erros e limiares. Não selecionar pela cobertura mínima no grid: 50% suportados exatos é critério de teste, não possibilidade de fingir utilidade em fallback. Em sequência-calibração usa 11 limiares de produto mais fallback e os mesmos limites de risco. O teste jamais escolhe pesos ou limiares. Ambos gates selecionaram asserted .95, evento .50 margem .20, sequência .80. Controle escolheu recusa total aprendida.

| Calibração | Eventos suportados exatos | Risco | OOD | Sequências exatas suportadas | Risco seq. | OOD seq. |
|---|---:|---:|---:|---:|---:|---:|
| Controle | 0/48 | indef. | 0/72 | 0/88 | indef. | 0/40 |
| Word | 48/48 | 0/48 | 0/72 | 88/88 | 0/88 | 0/40 |
| Subword | 48/48 | 0/48 | 0/72 | 88/88 | 0/88 | 0/40 |

| Teste prefixal de eventos | Suportados exatos | Aceitos errados/aceitos | OOD aceitos/OOD | Quintetos completos/36 |
|---|---:|---:|---:|---:|
| E-018 política local congelada (diagnóstico) | 52/72 | 23/75 | 23/108 | 11 |
| Controle E-019 recalibrado | 0/72 | 0/0 indef. | 0/108 | 0 |
| Word + backbone | 69/72 | 1/70 | 0/108 | 34 |
| Subword + backbone | 69/72 | 1/70 | 0/108 | 34 |

Classificação modal argmax: word 144/180, CE .989561; subword 150/180, CE .692569. Word confunde 12/36 intenções com asserted; subword 6/36. Ambos confundem 24/36 incertos com atribuídos; a decisão seletiva integra gate e backbone e não aceita as modalidades no teste prefixal. Não confundir erro de classe modal isolado com erro de evento integrado.

| Teste de sequências | Trilhas exatas suportadas | Aceitos errados/aceitos | OOD aceitos/OOD |
|---|---:|---:|---:|
| Oráculo de componentes | 132/132 | 0/132 | 0/60 |
| E-018 publicado | 0/132 | indef. | 0/60 |
| Controle recalibrado | 0/132 | indef. | 0/60 |
| Word só porta de evento (diagnóstico) | 124/132 | 1/125 | 0/60 |
| Subword só porta de evento (diagnóstico) | 124/132 | 1/125 | 0/60 |
| Word e sequência | 98/132 | 0/98 | 0/60 |
| Subword e sequência | 98/132 | 0/98 | 0/60 |

A porta .80 perde cobertura no teste, mas é escolha da calibração separada. Não removê-la com base no pós-hoc. A trilha errada com apenas porta local possuía terminal correto: verificar trilha é indispensável. Ambos atendem as metas prefixais no evento e sequência. **Não passam no stress:** E-018 política local aceita 24/72 sufixos; controle recalibrado 0/72 com utilidade zero; ambos gates aceitam 34/72 não suportados (47,22%). Classificação de modalidade argmax 0/72 correta nos dois, porque a janela inicial contém a formulação afirmada e não a ressalva. Isto é uma falha estrutural e de distribuição, não resolvida pela granularidade de caracteres. A nova porta melhora o domínio observado, piora o stress em relação à antiga política local. Nenhum risco zero amostral constitui garantia populacional.

**Artefatos e reprodução:** [relatório E-019](../experiments/results/modality_v1.json), [eventos e stress](../experiments/results/modality_cases_v1.json), [sequências](../experiments/results/modality_sequences_cases_v1.json), [word](../models/event_pt_v3/word_modality_v1.json), [subword](../models/event_pt_v3/subword_modality_v1.json). O relatório registra SHA-256, decisões de seleção, curvas, matrizes de confusão, contagens por marcador e trilhas por casos; a grade conjunta é reproduzível e o relatório retém contagens e dez configurações viáveis de maior cobertura. A partir da raiz athenas-zero com PYTHONPATH=src:

~~~sh
python data/event_pt_v3/build_corpus.py
python experiments/train_modality.py
python -m unittest discover -s tests
# --write-report regenera apenas dois checkpoints e três relatórios E-019
~~~

660/660 testes (631 históricos + 29 novos), 10/10 CLI; diferença finita em todos os pesos e vieses de um modelo pequeno, estabilidade do softmax, gradientes inativos, treino determinístico, índices de vocabulário sem validação, verificações de esquema/hash, prioridade de alias, recusa atômica e negação. Reexecução integral verificou igualdade dos dois checkpoints e três relatórios; gerador reproduziu três corpora byte a byte. Os antigos artefatos não foram editados; CLI nova interpret-modal-state exige contrato, backbone e checkpoint próprios.

**Decisão:** engenharia 0.1.9 concluída; ambos os modelos experimentais passam somente no teste prefixal delimitado. Escolha de publicar ambos para auditar a ausência de diferença integrada, sem declarar vencedor geral. Reprovação sufixal impede promover reconhecimento a língua livre. H-03/H-05 seguem apoiadas apenas no domínio experimental; H-06 não testada. Próxima versão 0.2.0: escopo de modalidade ao longo do segmento, controles de posição, novo teste de modalidades internas/sufixais e compostas. Critérios por estrato, não otimizar E-019 após observar. Não confundir reconhecer formulação com verificar acontecimento.

### 7.2.20 Experimento E-020 — Segmento completo, posição relativa e pooling de atenção

**Problema:** E-019 funcionou no teste prefixal, mas aceitou ressalvas ao final. A janela de três palavras não contém a informação de escopo sufixal. A intervenção E-020 compara representações e atenção aprendidas do zero, preservando o backbone fatorado E-018, sem retreino dos eventos nem mudança dos testes anteriores. E-019 subword é controle histórico congelado.

**Arquiteturas:** [scope_modality.py](../src/athenas_zero/scope_modality.py). (1) Prefixo: união de indicadores de palavras e n-gramas 2–4 de caracteres das três primeiras palavras; difere da representação posicional E-019, e é controle de mesma família de features que global. (2) Global: mesmo tipo de indicador esparso em todas as palavras do segmento. (3) Relativo: global acrescido de indicadores de palavras e trigramas em buckets primeira, última, meio. As redes lineares aprendem W,b com softmax quatro classes, CE categórica e SGD, inicialização zero e escala 1/sqrt(n de indicadores conhecidos). (4) AttentiveScope: n-gramas e palavra de cada token, features de vizinho adjacente e bucket posicional; embedding tanh compartilhado de largura seis, query treinável q, score q·h_i/sqrt(6), softmax entre tokens, média ponderada u, softmax de classe com W_out,b_out. Gradientes manuais de toda a cadeia (inclui Jacobiano do softmax de atenção e tanh); Xavier uniforme, SGD. Atenção pooling não é self-attention entre tokens e não fornece explicação causal ou árvore sintática. Posição pura não conta como evidência lexical para atenção. Dimensões distintas são um confounder da comparação de capacidade; ninguém declara vitória intrínseca da arquitetura.

Para a interpretação compartilhamos a função de revisão de E-019 sem alterar seu resultado; novo esquema scope_temporal_review e comando interpret-scope-state exigem checkpoint de revisão e backbone E-018 exato por hash. Aliases do contrato prioritários; gate asserted deve vencer e cruzar limiar, evento precisa de classe suportada, confiança e margem, e sequência precisa de produto heurístico aprovado. Sem trilha parcial na recusa, sem base ou execução e sem certeza factual. O modo novo é optativo.

**Dados:** [event_pt_v4](../data/event_pt_v4/README.md), gerador independente de rótulos baseado em construções verbais anteriores. 1.296 expressões em 48 famílias × 27 (3 efeitos × 9 formas: duas afirmadas, intenção prefixal, atribuição nas três posições, incerteza nas três). Desloca o mesmo marcador para início, depois do primeiro verbo ou fim; formas parentéticas sem pontuação por contrato. Formas exatas segregadas, expressão normalizada por aridade não repete corpora históricos/alias/partição, grupo nominal segregado. Novelty de raiz é anotação dos moldes: treino oito raízes; calibração inclui cogitar/pelos/presumir, teste retém almejar/consoante/hipótese sem exposição em todo desenvolvimento E-020. Não garante ausência no backbone E-018 ou no mundo. 12 famílias de teste, quatro com raízes inteiras novas; 4 de colisão lexical por substantivos semanticamente/ortograficamente associados a relatos e hipóteses, não necessariamente marcadores exatos. 24 casos mistos empilhados (uma ressalva no início, outra ao fim) dependentes do teste, diagnóstico, rótulo evento não suportado sem alvo modal único. Sem teste de escopo aninhado geral.

| Partição | Famílias | Eventos (suportados) | Sequências (suportadas) |
|---|---:|---:|---:|
| Treino | 12 | 324 (72) | — |
| Validação | 8 | 216 (48) | 144 (88; reservadas) |
| Calibração evento | 8 | 216 (48) | — |
| Calibração sequência | 8 | 216 (48) | 144 (88) |
| Teste | 12 | 324 (72) | 216 (132) |
| Stress empilhado | mesmas 12 | 24 (0) | — |

**Protocolo:** 4 modelos × seeds 17,29,43, 40 épocas, taxa .2, largura 6 atenção. Seleção de época/seed por CE validação. Prefixo 877 features, 3.512 parâmetros, seed29 época36 CE .42395; global 1.035 features, 4.144 parâmetros, seed43 época40 CE .135806; relativo 1.869 features, 7.480 parâmetros, seed43 época40 CE .11316; atenção 1.560 features, 9.400 parâmetros, seed17 época2 CE .35767 (validações das demais seeds e curvas completas no relatório). Limites pré-declarados: risco seletivo e OOD total ≤10%, OOD de cada posição e raiz vista/inédita ≤10% no evento; cadeia tem OOD por posição ≤10%; mínimo 50% dos casos válidos exatos no teste. Calibração conjunta 385 candidatos gate/evento, sequência 12 candidatos independentes; fallback total admissível mas sem utilidade. Controle sem gate reaplica grade no mesmo conjunto e com os mesmos estratos; E-019 usa política antiga, não retunada.

| Calibração | Gate / confiança / margem | Eventos válidos exatos | Risco | OOD | Seq. produto / válidas exatas |
|---|---|---:|---:|---:|---|
| Controle | — / fallback | 0/48 | indef. | 0/168 | fallback, 0/88 |
| Prefixo | .85/.70/.50 | 24/48 | 0/24 | 0/168 | fallback, 0/88 |
| Global | .65/.80/.50 | 47/48 | 5/52 | 5/168 | .70, 63/88 |
| Relativo | .65/.80/.50 | 47/48 | 5/52 | 5/168 | .70, 63/88 |
| Atenção | .65/.80/.50 | 46/48 | 5/51 | 5/168 | fallback, 0/88 |

Global/relativo/atenção: 5/72 OOD prefixais e 5/84 raiz inédita na calibração de evento, zero nos outros estratos; a cadeia global/relativa recusou 56/56 OOD e 0/63 risco. O teste não orientou nenhuma seleção.

| Teste evento | Suportados exatos | Erros/aceitos | OOD total | Prefixo/108 | Interno/72 | Sufixo/72 | Raiz inédita/84 |
|---|---:|---:|---:|---:|---:|---:|---:|
| E-019 congelado | 72/72 | 89/161 | 89/252 | 0 | 19 | 70 | 40 |
| Controle recalibrado | 0/72 | indef. | 0/252 | 0 | 0 | 0 | 0 |
| Prefixo | 36/72 | 0/36 | 0/252 | 0 | 0 | 0 | 0 |
| Global | 64/72 | 0/64 | 0/252 | 0 | 0 | 0 | 0 |
| Relativo | 65/72 | 0/65 | 0/252 | 0 | 0 | 0 | 0 |
| Atenção | 54/72 | 7/61 | 7/252 | 7 | 0 | 0 | 4 |

Atenção falha risco seletivo (11,48%) apesar de OOD por posição e raiz dentro de limite. Argmax modal isolado E-019 120/324, prefixo 220/324, global 275/324, relativo 283/324, atenção 223/324. CE de teste respectivamente 2.995788, .550214, .423690, .397011, .769089. Global/relativo acertaram 31/36 nonetos inteiros; prefixo 0/36, atenção 20/36. Subconjunto de 24 afirmados de colisão lexical: 16/24 global, 17/24 relativo, 6/24 atenção, 12/24 prefixo; ainda se perde utilidade. Não atribuir a vantagem relativa de um evento à arquitetura sem outras amostras.

| Teste de sequência | Válidas exatas | Risco | OOD | OOD prefixal/36, interno/24, sufixal/24 |
|---|---:|---:|---:|---|
| Oráculo | 132/132 | 0/132 | 0/84 | 0,0,0 |
| E-019 publicado | 122/132 | 20/142 | 20/84 | 0,3,17 |
| Controle | 0/132 | indef. | 0/84 | 0,0,0 |
| Prefixo | 0/132 | indef. | 0/84 | 0,0,0 |
| Global | 107/132 | 0/107 | 0/84 | 0,0,0 |
| Relativo | 107/132 | 0/107 | 0/84 | 0,0,0 |
| Atenção | 0/132 | indef. | 0/84 | 0,0,0 |

Só portas locais da atenção (diagnóstico pós-hoc): 99/132 suportadas e 2/84 OOD, 2/101 risco. Não remover fallback após observar teste. A política .70 de global/relativo não muda decisões do teste versus somente evento; não inferir que sempre será redundante. Os 24 empilhados foram todos recusados, inclusive E-019 e controles; não demonstram vantagem causal de nova representação no stress. A massa média de atenção sobre marcadores prefixais .5692 (uniforme .2227), internos .7152 (.2546), sufixais .7509 (.2546); alocação aprendida não implica explicação causal ou decisão correta. Quanto maior a complexidade, maior o dever de medir benefícios reais.

**Verificação e artefatos:** [relatório](../experiments/results/scope_v1.json), [casos](../experiments/results/scope_cases_v1.json), [sequências](../experiments/results/scope_sequences_cases_v1.json); checkpoints [prefixo](../models/event_pt_v4/prefix_scope_v1.json), [global](../models/event_pt_v4/global_scope_v1.json), [relativo](../models/event_pt_v4/relative_scope_v1.json), [atenção](../models/event_pt_v4/attention_scope_v1.json). 688/688 testes (660 + 28), 33/33 CLI nos modos global/relativo/atenção. Gradiente numérico de todos pesos, query, vieses e readout em modelo pequeno, chaves inativas, normalização da atenção, posição sem léxico, train-only vocabulário, determinismo, hash, aliases, recusa atômica. Segunda execução verifica quatro checkpoints e três relatórios; gerador reproduziu três corpora byte a byte. Com PYTHONPATH=src a partir de athenas-zero:

~~~sh
python data/event_pt_v4/build_corpus.py
python experiments/train_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** global e relativo aprovados somente nas metas pré-fixadas sintéticas, incluindo estratos de posição e raiz; manter ambos e controles para auditoria. Atenção e prefixo não passam conjuntamente as metas, preservar recusa de sequência. Não há prova de estrutura sintática, anexação de operadores, negação de modalidade ou múltiplos escopos reais. Dados não IID, moldes parcialmente conhecidos, limiares amostrais e custos distintos; não promover operação autônoma/língua livre. H-03/H-05 seguem delimitadas; H-06 não testada. Próxima fase: representar explicitamente escopo e anexação e avaliar interpretações em novo corpus que mantenha vocabulário semelhante e varie estrutura lógica.

### 7.2.21 Experimento E-021 — Árvore de escopo, anexação explícita e proposta de marcadores

**Questão:** E-020 mostrou que observar o segmento inteiro melhora a recusa modal, mas um rótulo de segmento não especifica qual evento está sob o operador. Este experimento separa topologia estrutural, identificação do tipo de operador, vínculo de folhas e composição hipotética. Não aprende parênteses nem adivinha anexação em frases livres.

**Gramática e semântica:** [operator_scope.py](../src/athenas_zero/operator_scope.py), [contrato de operadores](../examples/operators/grammar.json). Tokenizador aceita palavras, colchetes e parênteses; índices de spans são tokens normalizados (base zero, [início,fim), delimitadores incluídos). Limites 512 caracteres, 128 tokens, 8 profundidade, 32 nós, marcador 6 palavras, folha 8 palavras/100 caracteres. Átomo [ frase ], unary marcador ( expressão ), then ( expressão ) depois ( expressão ), condition se ( expressão ) então ( expressão ). Oito marcadores declarados, quatro tipos: negate, report, intend, possible. O contrato temporal é vinculado por hash sem alterar aliases E-016. O parser faz descida recursiva, reconhece o marcador exato antes de abrir grupo, dá prioridade a aliases e recusa entrada incompleta. Nó com kind, span, phrase, marker, children, validado; árvore inteira tem limite também ao avaliar objeto já construído.

A avaliação dos estados **declara semântica conservadora de retenção**, não verdade proposicional: qualquer evento descendente de NEG/REPORT/INTEND/POSSIBLE/CONDITION deixa estado anterior intacto, inclusive dupla negação; não se calcula satisfação de antecedente. Condição registra bloqueadores distintos antecedent/consequent. THEN visita filho esquerdo e direito cronologicamente, sem adicionar bloqueador. Um irmão afirmado fora do escopo pode atualizar estado hipotético, enquanto folha sob modalidade permanece retida. A trilha guarda before, after, applied, blocked_by em ordem de ancestralidade e spans; distingue NEG(REPORT(A)) de REPORT(NEG(A)) mesmo quando terminal igual. Vincula todas as folhas a aliases antes de alterar estado local; qualquer folha desconhecida em qualquer ramo produz recusa completa (tree=null, terminal=null, trace vazio). Não é resultado parcial de falha, distinção essencial.

**Dois caminhos de CLI:** interpret-operator-state é exclusivamente declarado, recebe gramática, contrato, aridade, texto e inicial opcional. propose-operator-tree recebe gramática, checkpoint, texto e retorna árvore hipotética de proposta e diagnóstico dos marcadores; não recebe aridade/estado/base e não retorna terminal ou trilha. O modelo aprende tipo do marcador cuja extensão já está delimitada; anexação é determinada pela gramática. Não fornece confirmação, inferência factual ou execução. O checkpoint vincula SHA-256 canônico da gramática. A interpretação recebe texto, não árvore proposta automaticamente, e não usa o modelo.

**Classificadores:** dois softmax lineares esparsos de cinco classes (quatro operadores + unsupported), word com palavras/pares adjacentes/primeira palavra; subword acrescenta caracteres 2–4 com borda. Treino próprio de zero, escala por raiz de número de chaves ativas, CE estável, gradiente categórico e SGD. Word 137 features 690 parâmetros, subword 776 e 3.885 parâmetros; não igualar complexidade. Três seeds 17,29,43, 60 épocas, taxa .3; melhores validações: word seed17 CE .300599, subword seed29 CE .075327, ambos época 60. Seed determina embaralhamento a partir de pesos zero. Seleção por CE e menor seed no desempate; política de marcador confiança/margem (55 candidatas, inclui fallback) calibrada em split próprio; produto heurístico dos scores aprovados dos marcadores aprendidos (não inclui aliases declarados) e 12 políticas de árvore calibradas em outro split. Metas mantidas cobertura válida exata ≥50%, risco/OOD ≤10%. Sem seleção pelo teste.

**Dados:** [operator_pt_v1](../data/operator_pt_v1/README.md), 135 marcadores normalizados distintos: 50 treino (40 válidos), 20 validação (16), 20 marcador-calibração (16), 20 árvore-calibração (16), 25 teste (20). Oito aliases do treino são declarados. Formas exatas segregadas; raízes e construções reaparecem e não afirmamos retenção morfológica completa. Baseline congelado E-020 relative em argmax mapeia intention/attributed/uncertain a tipos; não tem negate nem foi treinado em marcadores isolados, comparação diagnóstica. Não ajustar antigo modelo.

| Árvores | Grupos | Total | Estruturalmente válidas | Semanticamente válidas com oráculo |
|---|---:|---:|---:|---:|
| Calibração | 16 | 256 | 192 | 176 |
| Teste | 20 | 320 | 240 | 220 |

Gerador independente renderiza especificações de árvore, spans e gabarito de trilha sem consultar parser/modelo; 20 no teste com átomo não resolvido sob bloqueador (árvore válida, semântica recusada), 80 árvores malformadas/OOD. Algumas folhas são aliases fixos, outras expressões novas com construções verbais E-018 e sintagmas novos, sem repetir expressões normalizadas anteriores. 88 descrições semanticamente válidas com folhas inéditas no teste, famílias segregadas e topologias de condição/seq novas. 100 pares de teste têm mesmo multiconjunto de palavras, 60 mesma ordem sem delimitadores, 100 árvores distintas e 40 terminais distintos. Assim, uma projeção que descarta delimitadores não pode representar todas as árvores corretas; não confundir descoberta de escopo com leitura explícita de marcação. Corpus sintético por grupos, dependente e de tamanho limitado.

| Calibração | Marcadores válidos exatos | Risco | OOD | Política marcador | Árvores válidas exatas | Risco | OOD | Política árvore |
|---|---:|---:|---:|---|---:|---:|---:|---|
| Word | 0/16 | indef. | 0/4 | recusa aprendida | 48/192 | 0/48 | 0/64 | .95, apenas aliases devido à política local |
| Subword | 15/16 | 0/15 | 0/4 | .40, margem 0 (vencedor estrito) | 192/192 | 0/192 | 0/64 | .60 |

| Teste marcador | Válidos exatos | Erros/aceitos | OOD aceitos |
|---|---:|---:|---:|
| Declarado | 0/20 | indef. | 0/5 |
| E-020 argmax (diagnóstico) | 8/20 | 5/13 | 3/5 |
| Word | 0/20 | indef. | 0/5 |
| Subword | 18/20 | 0/18 | 0/5 |

Argmax isolado word 20/25, subword 24/25. A recusa calibrada word não significa que nada foi aprendido, significa que a configuração sob os critérios localmente não tinha utilidade certificada pela amostra de calibração. O modelo subword generaliza as formas observadas neste conjunto limitado.

| Teste de árvore | Válidas exatas | Erros/aceitos | OOD aceitos | Pares ambos exatos |
|---|---:|---:|---:|---:|
| Oráculo de tipo de marcador | 240/240 | 0/240 | 0/80 | 100/100 |
| Declaração exata | 40/240 | 0/40 | 0/80 | 0/100 |
| E-020 argmax | 104/240 | 36/140 | 12/80 | 32/100 |
| Word | 40/240 | 0/40 | 0/80 | 0/100 |
| Subword | 200/240 | 0/200 | 0/80 | 80/100 |
| Subword só gate local (diagnóstico) | 216/240 | 0/216 | 0/80 | 88/100 |

A política .60 de árvore custa cobertura após seleção na calibração, não retunamos pelo teste. A avaliação de árvore compara AST completo (inclui spans, não somente estado); árvore que contém folha desconhecida pode ser excelente proposta de sintaxe, mas não interpretação válida de estado.

| Diagnóstico semântico offline (validade 220, OOD 100) | Válidas exatas (árvore+trilha+terminal) | OOD aceitos | Folhas novas exatas (88) |
|---|---:|---:|---:|
| Oráculo árvore + oráculo folhas | 220/220 | 0/100 | 88/88 |
| Oráculo árvore + folhas E-018/E-020 congeladas | 209/220 | 0/100 | 77/88 |
| Modo declarado | 12/220 | 0/100 | 0/88 |
| Word árvore + oráculo folhas | 20/220 | 0/100 | 8/88 |
| Subword árvore + oráculo folhas | 180/220 | 0/100 | 72/88 |
| Word árvore + folhas congeladas (diagnóstico adicional) | 19/220 | 0/100 | 7/88 |
| Subword árvore + folhas congeladas (diagnóstico adicional) | 173/220 | 0/100 | 65/88 |

A avaliação semântica com folhas congeladas utiliza política local E-020 e backbone E-018, sem sua política de sequência, por ser diagnóstico offline e não modo publicado. Nenhum dos aceitos nesses diagnósticos estava errado nesta amostra; não é garantia de risco. O modo declarado tem baixa cobertura porque a maioria dos casos são deliberadamente novel, mas aceita controles conhecidos. O oráculo separa a capacidade da representação determinística da detecção aprendida. O terminal por si só é insuficiente: 100 pares têm AST distinto, só 40 têm terminal distinto.

**Artefatos:** [relatório](../experiments/results/operator_scope_v1.json), [casos e scores](../experiments/results/operator_scope_cases_v1.json), [word](../models/operator_pt_v1/word_operators_v1.json), [subword](../models/operator_pt_v1/subword_operators_v1.json). 733/733 testes (688+45), 28/28 CLI. Gradientes de pesos/vieses por diferenças finitas, chaves inativas, normalização, determinismo, vocabulário treino, roundtrip/hashes, limites, tokenização, topologia, negação conservadora, condição, vínculo integral, spans, não emissão de estado via proposta. Gerador reproduziu três corpora exatamente; reexecução dos seis treinos e calibrações verificou dois checkpoints e dois relatórios. E-018 e E-020 não foram modificados. Na raiz athenas-zero com PYTHONPATH=src:

~~~sh
python data/operator_pt_v1/build_corpus.py
python experiments/train_operator_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** aprovar a engenharia e evidência limitada de proposta de rótulo delimitado subword; preservar controle word sem promoção. A AST representa anexação, mas não descobrimos anexação implícita. Dados dependentes, poucos marcadores genuinamente independentes, árvores renderizadas e não língua livre; não confundir retenção com solução da lógica booleana de negação ou condições. H-03/H-05 delimitadas; H-06 não testada. Próximo trabalho 0.2.2: propor fronteiras e anexação com marcas menos explícitas e recusar ambiguidade, avaliar oráculo de spans e árvores, sem permitir estado por proposta.

### 7.2.22 Experimento E-022 — Aprendizado de fronteiras e floresta sintática plana

**Data/versão:** 26/12/2026, 0.2.2. **Questão:** em superfícies sem parênteses e colchetes, podemos reconhecer spans lexicais e devolver conjuntos de interpretações estruturais sem escolher uma anexação arbitrária? Em E-021 os delimitadores determinavam a árvore, aqui os limites dos átomos/marcadores e as anexações são propostas. O alvo não é compreensão de português livre.

**Arquitetura:** [implicit_scope.py](../src/athenas_zero/implicit_scope.py). Gramática E := evento | marcador E | E depois E | se E então E; palavras reservadas fixas. Nova FlatNode com intervalo [i,j), filho pode compartilhar extremidade com pai (diferente da AST delimitada). Para cada span sem conector, até oito palavras, reconhecedor escolhe um entre seis papéis: evento, negate, report, intend, possible, reject. Marcadores até seis palavras, eventos seguem validação anterior. Aliases exatos do contrato/gramática prioritários; hash liga os artefatos. Modelo não prediz aridade, predicado, efeito, verdade ou contexto semântico. Não há modelo externo, pesos reutilizados ou execução. Modelo sem contexto exterior, por decisão de isolar linha de base: a alternativa futura é segmentação contextual e múltiplos rótulos pela distribuição. Vetor esparso normalizado por raiz do número de características ativas; comprimento, primeira/última palavra, unigramas e bigramas; subword inclui n-gramas de caracteres 2/3/4 e posição primeiro/último/interior. Softmax estável, entropia cruzada e SGD manual. Chart preenche intervalos crescentes, combina todas as árvores menores e deduplica pela assinatura. Não há regras epsilon ou unárias sem consumo. A cada span lexical aceito, argmax único com confiança e margem; aliases podem ter múltiplos papéis. Chart exato em relação aos papéis aceitos, não em relação à língua. Até 40 palavras, 512 caracteres, spans até 8, 24 alternativas por célula e 60.000 adições; qualquer estouro descarta todo o resultado. 0 = uma proposta; 4 = ambiguidade/recusa; 2 = entrada inválida. Nenhum estado; propostas não podem ser reinjetadas automaticamente.

**Dados e partições:** [corpus](../data/implicit_pt_v1/README.md), 992 superfícies (346 treino, 178 validação, 178 calibração, 290 teste), renderizadas de especificações independentes. E-018 eventos finitos das partições treino/validação/sequence_calibration/test e marcadores E-021 treino/validação/tree_calibration/test; não declarados disjuntos para treino E-022, porém dados históricos e famílias correlacionadas, topologias repetidas. Controles declarados (10/partição). Anotações incluem spans e conjuntos de assinaturas, não uma escolha única arbitrária; OOD usa marcador não suportado, folha artificial, separador ausente ou conector terminal. Corpus sintético, frases pouco naturais; não é evidência de generalização para texto real. As formas positivas são mantidas positivas se ocorrerem como candidato negativo em outro contexto na mesma partição (uma colisão de forma no treino e na validação). 2.774 formas únicas de treino: 75 evento, 10 negar, 10 relatar, 5 intenção, 5 possibilidade, 2.669 rejeitar. Reamostragem determinística dos positivos: 5.334 exemplos, todos negativos uma vez; validação 1.537 formas sem reamostragem.

**Treino:** dois modos x sementes 17 e 29, 14 épocas, taxa 0,2, inicialização zero; mínimo CE de validação escolhe seed/época sem teste. Word 762 features/4.578 parâmetros seed 29 época 13 CE 0,087956; subword 6.268/37.614 seed 29 época 13 CE 0,035021. Calibração em 25 políticas (8 confianças x 3 margens + somente declarado), busca máximo conjunto exato válido sujeito a risco de conjunto, aceitação OOD e falsa unicidade <=10%; meta de teste cobertura >=50%. Ambas selecionam confiança 0,5, margem 0 (empate recusado). Calibração: word 63/130 válidos, 6/69 risco, 2/48 OOD, 0/52 falsa unicidade; subword 40/130, 1/41, 0/48, 0/52. A cobertura subword na calibração foi apenas 30,77%; não ocultar a diferença entre partições. Não reajustar limiares após teste.

| Método | Conjunto único exato /126 | Conjunto ambíguo exato /84 | Válidos exatos /210 | Risco de conjunto | OOD /80 | Falsa unicidade /84 |
|---|---:|---:|---:|---:|---:|---:|
| Oráculo de spans/tipos | 126 | 84 | 210 | 0/210 | 0 | 0 |
| Declarado | 6 | 4 | 10 | 0/10 | 0 | 0 |
| Word | 66 | 43 | 109 | 17/126 (13,49%) | 0 | 1 |
| Subword | 78 | 50 | 128 | 10/138 (7,25%) | 0 | 1 |

Risco = qualquer conjunto não vazio diferente do gold / entradas que devolvem conjunto não vazio. Falsa unicidade = gold com >1 e retorno com 1, mesmo se a árvore escolhida pertencer ao gold. Recusa em ambíguos: word 35, subword 30. Único incorreto em gold único: word 4, subword 0. Limites de busca não foram atingidos nesse corpus; testes de unidade provocam estouro e verificam recusa atômica. Diagnóstico lexical testado após calibração: word recuperou 452/500 spans de evento, subword 466/500; na intenção 0/45 e 9/45, na possibilidade 9/45 e 18/45; relatório também mede precisão e demais classes. Spans anotados exatos em toda a linha: 143/290 word, 163/290 subword. Métrica estrutural pode aceitar árvores corretas na presença de spans extras inutilizados. Erro compartilhado de falsa unicidade: test_14_wide_or_narrow, “ambicionou cancelou a reserva do arquivo depois restaurou a marcação do almoxarifado”; ambos absorveram ambicionou no span inicial como evento e omitiram duas leituras de intenção. Não existe garantia de unicidade construída pela ausência de outra árvore no chart. Nenhum reranqueamento ou compensação retrospectiva.

**Testes/reprodução:** 777/777 (733+44), 10/10 CLI nos modelos; 24 derivadas por diferenças finitas, estabilidade, determinismo, esquema/hash, no-state, ambiguidade, Catalan, limites, rejeição de pontuação, oráculo em todas as partições. Corpus reproduzido byte a byte, quatro treinos/calibrações reproduziram dois checkpoints e dois relatórios. Artefatos: [relatório](../experiments/results/implicit_scope_v1.json), [casos](../experiments/results/implicit_scope_cases_v1.json), [word](../models/implicit_pt_v1/word_spans_v1.json), [subword](../models/implicit_pt_v1/subword_spans_v1.json). Reproduzir na raiz athenas-zero com PYTHONPATH=src:
~~~sh
python data/implicit_pt_v1/build_corpus.py
python experiments/train_implicit_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** aprovar a estrutura determinística e o resultado subword apenas no domínio sintético da proposta; word não passou risco máximo. Uma falsa unicidade impede qualquer promoção a interpretação de estado. E-021 explícito preservado. Aprendizagem da fronteira demonstrada em teste limitado, não há contextualização exterior, teste de topologias novas, inferência de conectores, pontuação, aridades ou predicados; H-03/H-05 limitadas e H-06 não avaliada. Próxima pesquisa 0.2.3: lattice contextual multi-rótulo, critérios de recusa diante de incerteza lexical e avaliação de topologias inéditas, sem usar teste para ajustar.

### 7.2.23 Experimento E-023 — Lattice contextual e ambiguidade lexical

**Data/versão:** 26/12/2026, 0.2.3. **Pergunta:** a observação das palavras vizinhas de um span e a preservação de papéis alternativos recuperam conjuntos válidos quando uma frase suporta diferentes fronteiras e papéis de operador? E-022 demonstrou falsa unicidade por absorção do marcador no evento. O objetivo aqui é diagnóstico e redução da lacuna, não interpretação livre ou estado.

**Implementação:** [context_scope.py](../src/athenas_zero/context_scope.py) e novo CLI propose-context-tree. Modelo esparso de seis classes, com alvos uniformes sobre os papéis anotados naquele intervalo, inclusive dois papéis, e rejeição única se não anotado. CE = −Σ q log p; gradiente logits p−q. O modo local usa subword e features de posição interna do E-022; o contextual acrescenta até dois tokens de cada lado, indicadores de borda/conector, n-gramas 2/3 externos e combinações de fronteira. Quota lexical comum 3.400 e quota contexto 1.800, seleção por frequência em ocorrências de treino exclusivamente, sem lexicalização exterior como única evidência. A posição é local: não é Transformer contextual nem atenção global. Aliases declarados mantêm prioridade e hash vincula a gramática/contrato. Política admite cada papel não rejeição acima de mínimo absoluto, distância até melhor não rejeição dentro da folga, score estritamente acima de rejeição e margem mínima contra rejeição. Single exige argmax único; multi aceita todos os sobreviventes, inclusive empates. Regras de validade excluem spans de conectores e papéis incompatíveis. O chart E-022 enumera exaustivamente as árvores segundo a relação lexical; nenhum top-k de árvore ou poda silenciosa. Limites anteriores, 40 palavras, 24 árvores por célula, 60.000 adições, preservados. Saída contém diagnósticos de spans/papéis e todas as árvores aceitas, jamais estado, aridade, efeito ou verdade; 0 proposed, 4 ambiguous/abstained, 2 erro. Falta de alternativa no chart não prova ausência real.

**Dados:** [corpus](../data/context_scope_pt_v1/README.md) 768 superfícies, grupos disjuntos (219 treino,147 validação,147 calibração,255 teste). Gold de alternativas derivado de especificações escritas e renderizadas independentemente; união dos spans e papéis em cada superfície. 98 golds únicos, 109 ambíguos, 48 OOD no teste; 24 dual_role, 24 lexical, 36 topologias novel (condição aninhada, prefixo sobre condição e sequência, prefixo em antecedente sequencial), 3 controles declarados, 120 válidos de topologia compartilhada. Marcadores/folhas não declarados disjuntos entre partições, não iguais aos spans positivos do E-022, mas morfologia e estruturas de família correlacionadas; nenhum texto natural, semântica artificial, alguns nomes e frases não naturais. O gold de relato como átomo ou operador é licença operacional, não equivalência semântica no português. Contexto de intenção vs descrição atômica, duplo papel de “conjecturar que” operacional e OOD sintético. Treino conserva 502 ocorrências positivas (341 event, 36 intend, 26 negate, 48 possible, 75 report; 24 multi-target, contagens de papel sobrepostas), amostra 1.004 de 6.669 negativos com seed 17. Validação sem amostra, 338 positivas e 4.647 negativas (16 multi-target). Nenhum peso antigo utilizado no treino novo. O E-022 congelado é baseline apenas.

**Treinamento:** dois modos x seeds 17/29, 12 épocas, η=.2, zero init, modelo escolhido por CE de validação. Local 2.768 features/16.614 parâmetros, seed29 época12 CE .073510; contexto 4.568/27.414, seed29 época12 CE .049854. Menor CE contextual não é suficiência estrutural. Políticas single: 7 mínimos x 2 margens contra reject + fallback, 15. Multi: 7 mínimos x 4 folgas relativas x 2 margens + fallback, 57. Critério máximo de conjuntos válidos exatos sujeito a <=10% de risco de conjunto, aceitação OOD e falsa unicidade, meta adicional teste cobertura >=50%. **Todas as quatro políticas selecionaram declared_only** (3/115 conjuntos na calibração, risco 0/3); nenhuma configuração aprendida na grade respeitou simultaneamente os três tetos. Não alterar política depois de observar teste. Checkpoints continuam com pesos treinados para reprodução, mas sem uso aprendido no modo público.

| Teste (255) | Únicos exatos /98 | Ambíguos exatos /109 | Válidos exatos /207 | Risco | OOD /48 | Falsa unicidade /109 |
|---|---:|---:|---:|---:|---:|---:|
| Oráculo spans/tipos | 98 | 109 | 207 | 0/207 | 0 | 0 |
| Baseline declarado | 2 | 1 | 3 | 0/3 | 0 | 0 |
| Subword E-022 congelado | 9 | 2 | 11 | 7/18 | 0 | 2 |
| Cada uma das quatro políticas selecionadas | 2 | 1 | 3 | 0/3 | 0 | 0 |

**Diagnóstico retrospectivo não promovido.** Após constatar falha, aplicamos como análise a política de cada grade que maximiza cobertura de conjunto na **calibração** sem exigir os três tetos (empate menor risco/erros/false unique/OOD); pesos e políticas publicadas inalterados, não é novo teste confirmatório nem política recomendada. As escolhas de limiar não são iguais, de modo que diferenças entre linhas refletem arquitetura, política e interação com dados. Nenhuma linha corresponde a checkpoint de uso aprendido.

| Diagnóstico | Cal válidos /115 | Cal risco | Cal falsa unicidade /57 | Teste únicos /98 | Teste ambíguos /109 | Teste válidos /207 | Teste risco | Teste falsa unicidade /109 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| local single | 59 | 38/97 | 18 | 76 | 24 | 100 | 48/148 | 24 |
| local multi | 70 | 27/97 | 10 | 70 | 48 | 118 | 30/148 | 12 |
| contexto single | 85 | 30/115 | 13 | 95 | 47 | 142 | 44/186 | 20 |
| contexto multi | 96 | 17/113 | 7 | 86 | 68 | 154 | 29/183 | 11 |

OOD 0/32 calibração e 0/48 teste para esses diagnósticos; isso não torna seguro o conjunto de árvores. Contexto multi tem 74,40% cobertura, risco 15,85%, falsa unicidade 10,09%, os dois últimos acima do teto inclusive no teste; na calibração risco 15,04%, falsa unicidade 12,28%. Recupera integralmente os 24/24 casos dual_role (local multi também 24/24, single 0/24); topologias inéditas 18/36 contexto multi e single, 12/36 local multi/single. Em lexical (átomo vs operador) 13/24 contexto multi, 16/24 contexto single; 11 falsas unicidades do contexto multi são desse subgrupo. Em casos compartilhados 96/120 contra 105/120 no contexto single: múltiplos papéis podem acrescentar hipóteses espúrias. Contexto multi inclui todo gold em 172/207, mas só 154 exatos, portanto cobertura por inclusão não é igualdade. Recupera 597/634 spans gold; 24/24 spans com dois papéis completos, 33 entradas têm spans multi-rótulo (alguns espúrios). Remover limites de spans não-gold eleva conjuntos exatos a 169/207; trocar rótulos pela anotação apenas nos limites recuperados e descartar os extras eleva a 172/207. Intervenções otimistas offline, não prova de causa isolada nem parte da API; o oráculo completo 207/207 identifica perda por descoberta de constituintes. Os limites do chart não estouram nesse corpus; testes unitários cobrem estouro.

**Reprodução:** 819/819 testes (777+42) e 12/12 CLI. 30 derivadas por diferenças finitas para alvo duplo, normalização, janela, evidência lexical, ties multi/single, prioridades, schemas, hash, determinismo, limites/cap e ausência de estado. Corpus idêntico byte a byte; reexecução verificou quatro checkpoints e dois relatórios. Artefatos: [relatório](../experiments/results/context_scope_v1.json), [casos](../experiments/results/context_scope_cases_v1.json), [context multi](../models/context_scope_pt_v1/context_multi_v1.json), [context single](../models/context_scope_pt_v1/context_single_v1.json), [local multi](../models/context_scope_pt_v1/local_multi_v1.json), [local single](../models/context_scope_pt_v1/local_single_v1.json). Na raiz athenas-zero com PYTHONPATH=src:
~~~sh
python data/context_scope_pt_v1/build_corpus.py
python experiments/train_context_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** engenharia concluída, hipótese de melhoria contextual e preservação multi-rótulo recebe evidência diagnóstica, promoção aprendida rejeitada. Todos os checkpoints em modo declarado, E-021/E-022 intactos. 0 falsa unicidade por recusa não é resolução do problema. O próximo passo é 0.2.4 revisão estruturada de hipóteses/fronteiras e recusa seletiva, com novas famílias, sem editar retrospectivamente critérios de aprovação. H-03/H-05 limitadas ao domínio proposto; H-06 não avaliada.

### 7.2.24 Experimento E-024 — Revisão listwise de conjuntos fechados por análise lexical

**Data/versão:** 26/12/2026, 0.2.4. **Questão:** podemos ampliar o envelope de hipóteses para recuperar fronteiras ausentes, preservar todas as anexações com o mesmo arranjo lexical e aprender um escore para conjuntos completos? O problema restante de E-023 foi a falsa unicidade por omissão de um átomo de relato ou de papéis no mesmo span.

**Arquitetura:** [structured_scope.py](../src/athenas_zero/structured_scope.py). Usa pesos próprios E-023 context_multi congelados, hash do arquivo canônico inteiro, apenas como gerador interno: CORE = mínimo .2, folga .65, margem contra reject .1 (diagnóstico histórico, não política publicada E-023), EXPANDED = .12, .75, 0, união explícita. Não se altera a política original declared_only E-023. Fusão de report[i,k)+event[k,j) propõe event[i,j) quando span válido, comprimento <=8 e sem conflito com alias declarado, em uma única passagem sem recursão. A fusão propõe hipótese lexical, não afirma equivalência, efeito ou ocorrência. Chart E-022 preservado, 40 palavras, 512 caracteres, 24 árvores/célula, 60 mil adições. Cada árvore tem assinatura de spans/papéis de marcadores e folhas; grupos de análise lexical incluem todas as anexações de mesma assinatura. Enumeração de todos os subconjuntos não vazios de grupos + opção rejeição (índice 0), até 7 grupos, 128 opções. Se mais, recusa integral; sem top-k ou subconjunto truncado. SetExample alvo = conjunto exatamente gold se representável, opção rejeição caso contrário. Modelo aditivo soma descritores normalizados de grupos, com tipo, fronteira, origem do span, n-gramas, scores binned e fusão; estruturado acrescenta features de cardinalidade, papéis omitidos, interações, dual role e cobertura relativa ao envelope. Softmax listwise de um vetor log-linear de pesos por opções de conjunto, CE de uma sentença e gradiente expectativa das features menos vetor alvo; SGD manual, vocabulário limitado a 5.000 por presença em sentenças de treino, não por multiplicidade das opções. Empate, rejeição superior, baixa confiança ou margem: não retorna nenhuma árvore. Rota declarada prioritária quando existe parse completo conhecido; isso é convenção operacional, não prova de unicidade fora da gramática. Saída contém conjunto aprovado, source, envelope_trees, lexical_groups e review_confidence condicional ao conjunto de opções, não verdade. Novo CLI review-scope-set exige hashes coerentes de gerador, gramática e contrato. 0 proposta única, 4 ambiguidade/recusa, 2 erro. Sem estado, aridade, confirmação, inferência sobre fatos.

**Corpus:** [716 superfícies artificiais](../data/structured_scope_pt_v1/README.md), 207 treino,139 validação,139 calibração,231 teste. 98 únicas,85 ambíguas,48 OOD no teste. Formas não declaradas disjuntas entre splits e não coincidem com spans gold E-022/E-023; repetição de morfologia e famílias. 3 controles declarados por partição. Convenção artificial: marcador de registro + autorização pode constituir um átomo ou relato aplicado, ao contrário de outros relatos ou eventos; dual role conjectura; 24 casos de topologia novel no teste (registro em condição e condição aninhada com duplo papel). Gold de árvores renderizadas independentemente, oráculo de spans/tipos concorda em todas as divisões. Textos artificiais, por vezes pouco naturais; observações dependentes, não português livre. 

**Treino:** gerador congelado, nenhum peso externo. Cada modo usa 150 sentenças competitivas de treino e 96 validação; 54 e 40 casos sem opções competitivas, 3 e 3 rota declarada. **Nenhum alvo de rejeição em exemplos com opções competitivas**. Todos os inválidos e válidos sem gold no treino/validação ficaram sem árvores, então não se aprendeu rejeitar especificamente um envelope não vazio sem gold. Esta limitação invalida alegação de crítico de completude universal. Máximo 32 opções treino,16 validação. Dois modos × seeds17/29, 18 épocas, η=.3, inicialização zero, mínimo CE validação. Aditivo seed29 época18 1.335 parâmetros CE .176774; estruturado seed29 época18 1.407 parâmetros CE .182523. 28 políticas (9 mínimos × 3 margens + declared_only). Tetos de 10% risco, OOD, falsa unicidade na calibração; teste cobertura mínima 50%. Aditivo seleciona confiança .35, margem .15, calibração 92/107, 4/96 risco, 0/32 OOD, 0/41 falsa unicidade. Estruturado confiança .35 margem 0, calibração 92/107, 7/99 risco, 0/32 OOD, 0/41 falsa unicidade. Ambas factíveis, diagnostic coverage-only coincide com a seleção, sem mudança posterior. Teste preparado após congelar escolhas.

| Método (teste 231) | Únicos exatos /98 | Ambíguos exatos /85 | Válidos exatos /183 | Risco | OOD /48 | Falsa unicidade /85 |
|---|---:|---:|---:|---:|---:|---:|
| Oráculo spans/tipos | 98 | 85 | 183 | 0/183 | 0 | 0 |
| E-023 publicado | 2 | 1 | 3 | 0/3 | 0 | 0 |
| CORE diagnóstico congelado | 77 | 49 | 126 | 30/156 | 0 | 12 |
| Expandido sem fusão | 67 | 49 | 116 | 42/158 | 0 | 12 |
| Envelope bruto | 61 | 25 | 86 | 72/158 | 0 | 0 |
| Oráculo seleção de grupos | 85 | 70 | 155 | 0/155 | 0 | 0 |
| Revisão aditiva | 82 | 70 | 152 | 3/155 | 0 | 0 |
| Revisão estruturada | 76 | 70 | 146 | 12/158 | 0 | 0 |

Envelope: CORE inclui todo gold em 141/183, expandido sem fusão 143/183, envelope 155/183 (mesmo número representável). A expansão recupera constituintes mas introduz hipóteses espúrias, reduzindo igualdade antes de revisão; demonstra necessidade de avaliar inclusão e exatidão conjuntamente. 96 spans fundidos adicionais, 73 entradas sem árvore (48 inválidas,25 válidas; 3 controles rota conhecida), máximo 5 árvores no envelope, 4 grupos teste, nenhum estouro nesse corpus. 28 golds não são representáveis no envelope, limite do revisor; oráculo completo 183/183. Aditivo acerta 152/155 representáveis (98,06%) e 152/183 válidos (83,06%); risco 1,94%, 0/85 falsa unicidade. Estruturado 146/183 (79,78%), risco 7,59%. Não afirmar superioridade causal isolada: as políticas calibradas têm margens diferentes. Aditivo nos subgrupos shared 68/84, record 24/24, report 21/24, dual_role 24/24, novel 12/24, control 3/3. CORE record 12/24 com 12 falsas unicidades; aditivo elimina esse erro no subgrupo. Três erros aditivos (test_03/07/11_report_scope): marcador "declararia publicamente que" tratado como negate, duas alternativas incorretas de mesma análise, gold report ausente da envelope. Todos os 12 conditional_record novos foram recusados por ausência de árvore; nested_dual 12/12. Não confundir 0 falsa unicidade nesta amostra com garantia; nada garante que um grupo inteiro correto esteja presente, nem que um subconjunto escolhido seja completo. 0 OOD aceitos se dá porque nenhum dos OOD tinha árvore; não é prova de crítico de OOD com candidatos positivos espúrios.

**Reprodução/testes:** 869/869 (819+50), 10/10 CLI, diferenças finitas para listwise, deduplicação, gestão de grupos, formação não recursiva, invalidação de papel, total de opções e limite, exatidão de target, empates/confiança/margem, contrato/hash, recusa atômica e ausência de estado. Reexecução verificou dois checkpoints e dois relatórios, corpus idêntico byte a byte. Artefatos: [relatório](../experiments/results/structured_scope_v1.json), [casos](../experiments/results/structured_scope_cases_v1.json), [additive](../models/structured_scope_pt_v1/additive_review_v1.json), [structured](../models/structured_scope_pt_v1/structured_review_v1.json). Na raiz athenas-zero com PYTHONPATH=src:
~~~sh
python data/structured_scope_pt_v1/build_corpus.py
python experiments/train_structured_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** promover ambos apenas a propostas experimentais calibradas para este domínio sintético; aditivo referencia menor risco observado. E-023 e anteriores intactos; não promover a interpretação de estado, verdade ou língua livre. Resultado positivo limitado por 28 golds fora do envelope e ausência de rejeições competitivas. H-03/H-05 mantêm escopo limitado, H-06 não testada. Próxima fase 0.2.5 crítica de envelope incompleto, negativos competitivos e recusa; avaliar OOD com envelope não vazio e gold ausente sem usar o teste histórico para ajuste.


### 7.2.25 Experimento E-025 — Guarda de completude com negativos competitivos

**Data/versão:** 26/12/2026, 0.2.5. **Questão:** dado que o revisor retorna uma proposta não vazia, um guardião treinado a partir de contrastes pode detectar que o conjunto não é exatamente o gold do domínio operacional? Hipótese: treinamento com omissões, excessos e OOD competitivo reduz risco observado sem sacrificar substancialmente a cobertura, em relação à ablação de propostas naturais. Não se trata de recuperar candidatos que o gerador nunca produziu.

**Implementação:** [completeness.py](../src/athenas_zero/completeness.py), [train_completeness.py](../experiments/train_completeness.py), CLI guard-scope-set e [test_completeness.py](../tests/test_completeness.py). E-023 ContextProposer e E-024 StructuredProposer aditivo apenas lidos, vinculados por hash canônico juntamente com gramática (contrato validado por declared_roles). Rota declarada mantém prioridade; recusa upstream irrevogável; o guarda não recebe gold na inferência, decide preservar todo o conjunto ou devolver conjunto vazio. Rejeição usa completeness_rejected, sem candidato parcial nem estado, upstream_status e guard_score distinguem etapas.

**Dados:** [corpus](../data/completeness_pt_v1/README.md) de 660 superfícies (194/130/130/206 treino/validação/calibração/teste), spans positivos não declarados separados entre partições e de E-022/23/24, 2 controles declarados por divisão, topologia conditional_record reservada ao teste. Ouro anotado pela convenção de tarefa e conferido pela chart com spans/papéis oraculares. Teste 73 únicos, 73 ambíguos, 60 OOD; foils gramaticalmente plausíveis mas fora do vocabulário operacional (simular passagem, consultar cadastro etc.). Não confundir rótulo OOD artificial com erro de português. 45/60 OOD produziram proposta E-024.

**Contrastes:** ordinário é conjunto selecionado por política E-024; stress testa também conjunto completo, omissão de grupo, adição, substituição, remoção de grupo gold do envelope apresentado, remoção de grupo irrelevante (controle positivo), melhor opção não vazia em OOD/validade não representável. Deduplicação stress por envelope e conjunto dentro da mesma sentença; o ordinário permanece distinto. A referência original do gerador pode ser comparada com envelope modificado; no uso real ambos são iguais. Gold define rótulo e intervenções apenas offline. Não há injeção pública de conjuntos, gold, cenário ou rótulo. Características: contagens, padrões de grupos selecionados/omitidos/ausentes e spans, evidência de fonte, palavras/prefixos, escore, margem, ranking e decisão E-024 observáveis. Nenhum modelo externo.

**Método:** regressão logística própria sobre presença de features normalizada por raiz da quantidade ativa, logit = bias + w·x, sigmoid e BCE estável. Peso de cada variante 1/n da sentença em cada ablação, soma unitária por sentença que gera exemplos; vocabulário por frequência ponderada (até 5000). SGD 40 épocas, taxas .6, sementes 17/29, escolha pela menor BCE de validação, época inclusive zero. Natural: 175 amostras (125 positivas, 50 negativas), validação 107 (74/33), 1751 parâmetros, semente 29 época 39. Competitivo: 809 amostras (331/478) de 176 sentenças; validação 511 (202/309) de 114; 3469 parâmetros, semente 29 época 40. Não confundir número de variantes com amostras independentes. Limiar selecionado na calibração entre .3,.4,.5,.6,.7,.8,.85,.9,.95,.98,.99 e disabled: risco natural, OOD, falsa unicidade <=10% e taxa de aceitação de negativos stress <=10%; maximiza exatos naturais, depois positivos stress, minimiza negativos aceitos e prefere limiar maior em empate. Metas adicionais de teste: >=50% cobertura válida e >=50% aceitação positiva stress. Natural disabled, competitivo .5: 86/90 válidos corretos, 0/86 risco, 0/40 OOD, 0/41 falsa unicidade, 142/142 positivos e 6/292 negativos stress. Teste só preparado após seleção dos dois checkpoints.

| Teste natural (206 sentenças) | Exatos válidos | Propostas erradas / emitidas | OOD aceitos / 60 | Falsa unicidade / 73 |
|---|---:|---:|---:|---:|
| E-024 congelado | 125/146 | 48/173 | 45 | 0 |
| Só natural (desativado) | 2/146 | 0/2 | 0 | 0 |
| Competitivo | 125/146 | 2/127 | 0 | 0 |

| Stress offline (não são sentenças independentes) | Positivos aceitos / 186 | Negativos aceitos / 387 |
|---|---:|---:|
| Decisão E-024 no envelope apresentado | 186 | 165 |
| Guarda natural (desativada) | 0 | 0 |
| Guarda competitiva isolada sobre propostas stress | 186 | 2 |

O protocolo stress consulta a decisão E-024 para baseline e testa o guarda isoladamente inclusive em opções forçadas que E-024 recusaria; na operação natural, ambos têm de aprovar. A guarda aceita 123/123 golds completos e 63/63 controles sem grupo irrelevante; rejeita 96/96 omissões, 63/63 adições, 63/63 substituições, 117/117 golds removidos da referência apresentada e 45/45 OOD competitivos; aceita erroneamente 2/3 opções onde o gold já era irrepresentável na referência original. Na ablação natural o diagnóstico sem restrição de stress tem 125/146 exatos e 342/387 negativos aceitos; não foi promovido. Competitivo mantém 85,62% cobertura, reduz risco natural de 27,75% para 1,57%, taxa OOD de 75% a 0%; aceita 0,52% de negativos stress. Os dois erros são test_03_report_scope e test_11_report_scope, report "declararias expressamente que" confundido com negate, gold ausente. A guarda não corrige nem cria árvores, e perda invisível na referência permanece problema. Dados compartilham moldes e raízes, e foils usam verbos distintivos: não demonstram generalização lexical arbitrária. O teste de remoção explícita observa referência intacta, portanto não é certificação de completude real. H-06 continua não testada.

**Reprodução/testes:** 894/894 (869+25), 10/10 verificações CLI (4 natural, 6 competitivo). Diferenças finitas de BCE ponderada e bias, saturação estável, determinismo, fecho de grupo, ausência de gold na interface, hash, rota declarada, recusa integral e identidade ao aceitar. Dois checkpoints e dois relatórios verificados em reexecução, corpus regenerado com SHA-256 idêntico. [Pesos competitivos](../models/completeness_pt_v1/competitive_guard_v1.json), [ablação](../models/completeness_pt_v1/natural_guard_v1.json), [relatório](../experiments/results/completeness_v1.json), [casos](../experiments/results/completeness_cases_v1.json).
~~~bash
export PYTHONPATH=src
python data/completeness_pt_v1/build_corpus.py
python experiments/train_completeness.py
python -m unittest discover -s tests
~~~

**Decisão:** promover apenas guarda competitiva como modo experimental de proposta; ablação natural fica desativada para caminho aprendido. Não substituir comandos antigos nem promover inferência de estado. Próxima fase 0.2.6: gerador independente e união/desacordo para recuperar papéis ausentes, stress onde ambas as referências perdem gold, novos dados e protocolo congelado. Escolhas de método, corpus e critérios feitas pelo desenvolvimento para aprovação científica, não exigências explícitas do estudante.



### 7.2.26 Experimento E-026 — Recuperação independente de papéis e união de lattices

**Data/versão:** 26/12/2026, 0.2.6. **Hipótese:** um segundo gerador que classifica papéis independentemente e aprende em outras famílias pode aumentar o teto de recuperação quando o gerador E-023 confundiu tipo de operador ou perdeu uma fronteira. A união antes do chart pode gerar análises que não estavam em nenhuma lista de árvores isoladamente; a revisão deve recusar hipóteses não licenciadas. Independência de arquitetura, pesos e dados de ajuste entre geradores não implica independência estatística de erros.

**Implementação:** [recovery.py](../src/athenas_zero/recovery.py), [train_recovery.py](../experiments/train_recovery.py), [test_recovery.py](../tests/test_recovery.py), modo CLI recover-scope-set. Geração alternativa multi-rótulo sobre spans, cinco cabeças sigmoid, vetor binário esparso de presença normalizado pela raiz da quantidade de features (inclusive desconhecidas), vocabulário <=2400 exclusivamente do treino, primeiros caracteres/prefixos/sufixos, posição, bigramas internos, contexto de fronteira e forma de segmento. Features de comprimento isoladas não bastam para evidência lexical. BCE por cabeça, positivos ponderados por min(8,sqrt((N-n_k)/n_k)), média sobre cabeças, SGD. Cabeças independentes permitem múltiplos papéis simultâneos e todas ausentes, não são probabilidades somando 1. As pontuações ponderadas não são posterior calibrada. E-023 e seu mecanismo CORE/EXPANDED e fusão E-024 permanecem congelados; E-024 e E-025 são baselines com pesos/políticas publicados. Declarações têm prioridade por span; parse declarado completo desvia da rota aprendida. Hashes vinculam checkpoint E-023 e gramática, gramática vincula contrato.

**Dados:** [corpus](../data/recovery_pt_v1/README.md), 1512 sentenças autorais. Oito divisões: gen_train, review_train, guard_train (241 cada); gen_validation, review_validation, guard_validation (121 cada); calibration 161; test 265 (121 únicos,84 ambíguos,60 OOD). Um controle declarado por partição. Superfícies positivas não declaradas disjuntas das quatro etapas anteriores e entre as oito divisões; moldes, raízes, convenção de domínio e componentes do léxico ainda são compartilhados. OOD artificiais com mesmo verbo e mudança de objeto; os quatro objetos de foil no teste (visita, reserva, triagem, entrega) não são os objetos de foil de ajuste. Topologias condition_record e condition_neg exclusivas do teste. Igualdade da anotação autoral com chart de spans oraculares exigida. Os três componentes ajustam pesos em famílias distintas, cada um com validação própria; calibração conjunta e teste também distintos.

**Ajuste:** sementes 17/29, menor perda de validação e épocas incluindo zero; gerador 20 épocas, taxa .65; treino 480 spans positivos (24 multirrótulo), 144 negativos completos, 1440 outros negativos amostrados de 8280; validação 240 positivos,72 negativos completos,4140 outros. Cabeças com 12005 parâmetros, semente 17 época 20, BCE ponderada .0138908062 validação. Limiar de papel avaliado exclusivamente gen_validation .35/.45/.55/.65/.75/.85/.9/.95; maximiza teto representável da união, minimiza estouros, OOD não vazios, quantidade de grupos e prefere limiar maior em empate. Escolhido .55; 91/91 golds representáveis gen_validation (24/30 OOD com envelope não vazio). A união ocorre nos pares intervalo/papel, executando chart novamente; preserva candidatos antigos e independentes enquanto os limites permitirem. Limites produzem recusa integral, não poda. Em grupo, proveniência both, old, independent, cross é determinada pela cobertura de todos os papéis em cada lattice, não certeza de verdade. A revisão set-softmax E-024 reutiliza método, não pesos, acrescentando proveniência e bins de sigmoid. Treina em review_train (180 positivos exatos,48 rejeições competitivas,13 sem opções), review_validation 90/24/7; 1633 parâmetros, semente 29 época 25, taxa .35. Política escolhida na review_validation priorizando exatos, reduzindo erros e falsa unicidade, desempate confiança/margem: .6/.05, 91/91 exatos em validação, 0 OOD. 

**Guarda:** 904 variantes (448 positivas/456 negativas) de 228 sentenças em guard_train, 478 (232/246) de 114 em guard_validation; peso total unitário por sentença. 2994 parâmetros, SGD 35 épocas, taxa .6, semente 17 época 34. Variantes incluem proposta ordinária, completo, omissão/adição/substituição, remoção de grupo necessário ou irrelevante, melhor option não vazia em OOD/irrepresentável. A intervenção remove o grupo da referência e da lista apresentada; a função de características recebe somente a lista reduzida (missing:0), não pode inspecionar uma floresta intacta como em E-025. Evidências locais dos papéis presentes nos lattices não são apagadas e podem sobreviver à intervenção; portanto é stress de perda de hipóteses, não uma simulação total de falha lexical. Dedup por sentença/envelope/candidato, ordinário separado. Guarda só aceita/recusa a proposta aprovada pelo revisor. Threshold da guarda selecionado entre .3/.4/.5/.6/.7/.8/.85/.9/.95/.98/.99 e disabled, metas agregadas risco natural, OOD, falsa unicidade e aceites negativos stress <=10%; maximizar exatos naturais, depois positivos stress, minimizar negativos e preferir limiar maior em empate. Escolhido .7: calibração 121/121 exatos, 0/121 risco, 0/40 OOD, 201/201 positivos e 13/355 negativos stress. No estrato blind_gold_removed da calibração 12/97 (12,37%) aceitos; não havia critério separado por estrato, problema que será tratado na etapa seguinte. Metas adicionais de teste: cobertura válida >=50%, aceites positivos stress >=50%, ganho oracular da união sobre antigo >=1. Teste preparado após as escolhas.

| Envelope teste | Gold representável / 205 | Válidos vazios | OOD não vazios / 60 | Grupos (total) | Operações chart (soma) |
|---|---:|---:|---:|---:|---:|
| E-023/E-024 antigo | 157 | 42 | 48 | 361 | 1274 |
| Independente | 175 | 30 | 14 | 242 | 848 |
| União de papéis | 190 | 15 | 48 | 412 | 1413 |

Nenhum estouro; máximo 4 grupos e 7 árvores na união. Contagem de operações das charts, não latência end-to-end (rota união calcula o envelope antigo antes de unir). 33 golds recuperados em relação ao antigo, nenhum representável perdido; 3 representáveis somente por cruzamento de papéis, 15 ausentes de ambos e da união. Teto oracular não mede qualidade de decisão.

| Teste natural, mesma amostra (265) | Exatos / 205 | Errados / emitidos | OOD aceitos / 60 | Falsa unicidade / 84 |
|---|---:|---:|---:|---:|
| E-024 congelado | 141 | 65/206 | 48 | 2 |
| E-025 congelado | 128 | 45/173 | 36 | 0 |
| E-026 união/revisor sem guarda | 187 | 2/189 | 2 | 0 |
| E-026 união/revisor/guarda | 187 | 2/189 | 2 | 0 |

Aumento de 59 conjuntos exatos versus E-025 e nenhum exato perdido, cobertura 91,22%, risco 1,06%, OOD 3,33%. Não atribuir toda a diferença causalmente à união: mudaram dados, características, revisor e guarda; a medição isolada de teto é a evidência direta de recuperação. A guarda não alterou nenhum resultado natural em relação ao novo revisor nesta amostra. Os dois OOD aceitos são test_03_foil_a e test_07_foil_a, "autorizou a visita" com objeto desconhecido do domínio. Todos os 181 válidos de moldes compartilhados (84 shared +48 operator +24 record +24 dual +1 control) exatos. Topologias novas: 24 válidos, 9 representáveis, 6 exatos; 15 golds ausentes e três conjuntos cruzados recuperáveis recusados na revisão, todos sem saída incorreta. Exemplo de recuperação: test_00_report_scope "declararia categoricamente que autorizou a passagem no balneário depois cancelou o cadastro no balneário", duas árvores report corretas.

| Stress offline, sem referência intacta | Aceites positivos / 289 | Aceites negativos / 510 | Gold removido aceito / 154 |
|---|---:|---:|---:|
| Decisão do revisor | 277 | 110 | 108 |
| Guarda isolada | 277 | 14 | 12 |

Guarda testada inclusive sobre opções forçadas que revisor recusaria; operação só aprova interseção. 14/510 (2,75%) negativos: 12/154 blind_gold_removed, 2/48 OOD; zero aceites indevidos em omissão com envelope completo (108), adição (100), substituição (100). Aceites positivos 186/189 completo e 91/100 remoção irrelevante (95,85% total). Não comparar diretamente porcentagens stress de E-025 e E-026: corpus/protocolo diferentes, em E-025 a referência intacta existia. A perda invisível ainda não é solucionada de forma geral. Não confundir testes com distribuição real; adverbios, raízes e templates deliberadamente recorrentes, no teste há 24 topologias novas mas apenas dois moldes. H-06 não testada.

**Reprodução/testes:** 922/922 (894+28), 5/5 verificações CLI; corpus regenerado com SHA-256 idêntico, checkpoint e dois relatórios verificados byte a byte. Diferenças finitas BCE ponderada multi-head, determinismo, multi-rótulo, aliases, união monotônica sob limites, proveniência, fecho de grupo, recusa atômica, hash e ausência de referência intacta/estado. [Checkpoint](../models/recovery_pt_v1/recovery_v1.json), [relatório](../experiments/results/recovery_v1.json), [casos](../experiments/results/recovery_cases_v1.json).
~~~bash
export PYTHONPATH=src
python data/recovery_pt_v1/build_corpus.py
python experiments/train_recovery.py
python -m unittest discover -s tests
~~~

**Decisão:** promover E-026 somente como proposta experimental neste domínio artificial; resultados atingiram metas agregadas. Não modificar E-023/24/25 nem promover inferência de estado. Escolhas de modelo, critérios, corpus e protocolo foram feitas pelo desenvolvimento. Próxima etapa 0.2.7: estudar generalização de topologias condicionais e discriminação núcleo-objeto-fronteira, com estratos de avaliação independentes e critérios específicos de recusa.  



### 7.2.27 Experimento E-027 — Invariância local e fatoração núcleo/objeto

**Data/versão:** 26/12/2026, 0.2.7. **Hipótese:** reduzir dependência de posição externa ao span pode melhorar a composição em estruturas novas; um gate de compatibilidade de quadro que exige evidência específica do núcleo e objeto pode reduzir extrapolação espúria com o mesmo verbo. A classificação local não pretende ser universal: há usos em que contexto é decisivo; aqui a convenção operacional declara papéis por superfície. O método, corpus e critérios foram escolhas do desenvolvimento para testar essa hipótese.

**Implementação:** [factor_scope.py](../src/athenas_zero/factor_scope.py), [train_factor_scope.py](../experiments/train_factor_scope.py), CLI factor-scope-set, [test_factor_scope.py](../tests/test_factor_scope.py). Reuso de arquitetura e treino multi-head sigmoid E-026, dois modelos com pesos novos, mesma amostragem/partições/limites e sementes. Context usa features E-026; local usa features puramente do span (remove edge, left/right, leftfirst/lastright), mantém conteúdo/posição interna. Logo para span textual igual, sua representação local é idêntica mesmo mudando palavras exteriores. Independente de posições externas, não de comprimento ou modificador interno. Limiar/priors de cada variante avaliados na validação. Gate fatorado: extração de cauda artigo + objeto + relação + local de uma palavra, com pelo menos um termo de núcleo antes. Prefixos de quatro caracteres do primeiro termo exterior e primeiro após último que (ou primeiro termo se não há que), artigo, objeto literal, relação formam chave. Não há lista explícita de verbos ou objetos válidos; suporte é conjunto de 9 chaves observadas em spans event positivos do gen_train. Classificador BCE separado aprende features de chave, núcleo, objeto, par, morfologia, comprimento e que. A rota factor exige evidência lexical, sigmoid de papel >= limiar, gate score >= limiar e chave observada. Variante score remove suporte duro; variantes context/local não usam gate. Restrição sobre eventos não declarados, aliases prioritários e operadores não submetidos a gate de eventos. Trata-se de envelope conservador fechado: rejeitar objeto novo pode ser erro se a tarefa permitir novos objetos. Revisor listwise com descritores de quadro e papéis, guarda binária apenas conserva/recusa união de grupos. Sem execução de estado nem modelo externo; novo checkpoint não precisa dos históricos durante inferência, gramática/contrato vinculados. E-026 congelado é baseline de teste.

**Dados:** [corpus](../data/factor_scope_pt_v1/README.md), 2132 sentenças. gen_train/review_train/guard_train 337 cada; respectivas validações 169 cada; calibração 241; teste 373 (169 únicas,96 ambíguas,108 OOD), um controle declarado por divisão. Spans positivos não declarados disjuntos de E-022–26 e entre oito divisões; raízes e frames licenciados se repetem. 48 foils pair de teste (núcleo conhecido/objeto conhecido mas relação não licenciada), 48 foils object (objetos não licenciados), 12 fáceis; pares/objetos de foil distintos dos usados no ajuste E-027. OOD task-relative, não português incorreto como categoria geral. Cinco moldes condicionais compartilhados, dois novos exclusivos da calibração (challenge,16 válidos), três exclusivos do teste (novel,36 válidos). Gold autoral validado por chart com papéis oraculares. Confundimento detectado após teste: gen_train usa "cuidadosamente ainda" (dois modificadores) nas intenções, demais partições usam um; mudança de comprimento não foi cruzada com família, dificultando interpretação causal da generalização lexical. Não corrigimos corpus/pesos após examinar o teste.

**Treinamento:** frame deduplica superfícies candidatas que satisfazem forma de quadro e verifica consistência de rótulo. 540 (72 positivos,468 negativos) de treino, 252 (36/216) de validação, 254 parâmetros, sementes 17/29, 25 épocas, taxa .5, seleção 17 época 19. Cabeças local/context: exatamente mesmas ocorrências amostradas (636 positivas,24 multirrótulo,192 negativas completas,1908 negativas de 11904; validação 318 positivas,108 negativas completas,5574 outras); 12005 parâmetros cada, 18 épocas taxa .65, ambas semente 17 época 18 (BCE ponderadas .0224538130 context e .0263106092 local). Avaliação de limiares na gen_validation: papel .35/.45/.55/.65/.75/.85/.9/.95, para gate .3/.5/.7/.85/.95. Maximizar representável, minimizar estouros/OOD não vazios/grupos, desempate limiares maiores. Context .45, local .55, score/factor .55/.85; teto 85/115 em todas, OOD não vazios 0/54 context,13/54 local,0/54 score/factor. Seleção de rota factor definida previamente, ablações não usadas para ajustar após teste.

**Revisor e guarda:** 168 alvos exatos e 169 sem opções (zero rejeições competitivas) em review_train; validação 84 exatos,85 sem opções. Revisor 782 parâmetros, 22 épocas taxa .35, semente 29 época 22, política .9/.05 por cobertura e risco em review_validation (85/115 exatos, zero erros). Guarda 576 variantes (336 positivas,240 negativas) de 168 sentenças, 288 (168/120) de 84 na validação, peso total unitário; 1388 parâmetros, SGD 32 épocas taxa .6, semente 29 época 32. Stress cego usa apenas envelope reduzido, sem referência intacta; por haver poucos espúrios, apenas variantes completo, omitido e blind_gold_removed foram produzidas (mais ordinário). Não houve negativos OOD competitivos, adições ou remoções de irrelevantes nessa etapa — zero falsos aceites OOD não demonstra capacidade do guarda de detectar tais alternativas. Calibration 241: limites agregados <=10% de risco, OOD, falsa unicidade e negativos stress; adicionalmente <=10% blind_gold_removed e OOD por foil_pair/foil_object; maximizar exatos, challenge, positivos stress, minimizar negativos e desempate limiar maior. Selecionado .9: 129/169 exatos, 0/129 risco, 0/72 OOD, 16/16 challenge; 128/128 positivos e 0/160 negativos stress (0/80 blind). Metas de teste adicionais >=50% cobertura geral, >=50% positivas stress e >=50% cobertura novel. Escolhas finalizadas antes de preparar teste.

| Geração (teste de 373) | Representável / 265 | Novel / 36 | OOD envelopes não vazios / 108 |
|---|---:|---:|---:|
| E-026 congelado | 172 | 3 | 84 |
| Contextual novo | 181 | 12 | 21 |
| Local novo | 193 | 24 | 36 |
| Local + score quadro | 193 | 24 | 0 |
| Local + score e suporte | 193 | 24 | 0 |

Nenhum estouro. Contextual tem BCE de validação menor mas teto de test novel menor: perda de classificação local não substitui métrica composicional. Local vs context mede diferença empírica com dados e arquitetura pareados, porém limiares próprios calibrados por modo. 36 envelopes OOD local correspondem a foils pair; score e factor eliminam todos os OOD deste teste sem perder representáveis em relação à geração local. Métricas de score e suporte coincidem integralmente: não há evidência de valor incremental do suporte duro, incluir a regra é uma escolha conservadora que pode sacrificar objetos válidos inéditos em outro domínio. E-026 não foi ajustado aos dados novos; diferença não é efeito causal isolado. Gate recebeu forma de quadro explícita, portanto não aprendeu sintaxe de português geral.

| Pipeline no mesmo teste | Exatos / 265 | Risco (errados/emitidos) | OOD aceitos / 108 | Novel exatos / 36 |
|---|---:|---:|---:|---:|
| E-026 congelado | 136 | 27/163 | 16 | 3 |
| E-027 sem guarda | 193 | 0/193 | 0 | 24 |
| E-027 completo | 181 | 0/181 | 0 | 12 |

E-027 completo: 68,30% cobertura, 0/96 falsa unicidade, 0/48 pares incompatíveis e 0/48 objetos não licenciados aceitos. Ganha 72 exatos sobre E-026 e perde 27, saldo 45. O risco de zero erros entre 181 aceites é medida amostral, não garantia populacional. 193/265 no teto; 72 golds não representáveis (12 cada intent_event, intent, seq com intenção, cond_intent_possible, cond_intent_atom, cond_record_right). Diagnóstico pós-teste, sem ajuste: test_00_intent_event (idealizara enfaticamente a revisão do cercado) tem suporte de quadro verdadeiro, score quadro .561 < .85 e score papel event .009 < .55; test_00_intent tem score intend .069; posição externa não resolve adverbial/comprimento interno. As 12 cond_report_neg novas são exatas; 12 cond_record_right não representáveis e 12 cond_nested_right novas representáveis, revisor acerta todas estas últimas mas guarda recusa. Exemplo test_00_cond_nested_right: revisor .999934, guarda .785961 < .9. Isso mostra perda tanto de geração quanto de decisão; não atribuir causalidade exclusiva à mudança de comprimento sem controle fatorial novo.

| Stress cego | Positivos aceitos / 192 | Negativos aceitos / 240 | Blind removido / 120 |
|---|---:|---:|---:|
| Revisor | 192 | 120 | 120 |
| Guarda isolada | 180 | 0 | 0 |

Guarda conserva 93,75% positivos stress, rejeita todos os negativos observados, mas sacrifica 12 conjuntos corretos em estruturas nested_right. Revisor não teve negativos competitivos reais no treino de opções, e stress não incluiu OOD não vazios nesta amostra. As metas de risco e stress passaram, cobertura geral passou, mas cobertura novel 12/36 =33,33% <50%; **target_pass=false**. A validação/calibração favorável (challenge 16/16) não substitui teste inédito. Não promover E-027 como substituto de E-026. Publicar módulo experimental, checkpoint e falhas para permitir auditoria; manter parâmetros escolhidos antes dos resultados. H-06 não testada.

**Reprodução/testes:** 951/951 (922+29), 5/5 CLI, corpus regenerado SHA-256 idêntico, checkpoint e dois relatórios verificados byte a byte. Testes de invariância local vs contextual, chave de quadro, suporte aprendido/pontuação separada, pares incompatíveis, aliases, recusa atômica, schema/hash, ausência de estado/gold e referência intacta. [Checkpoint](../models/factor_scope_pt_v1/factor_scope_v1.json), [relatório](../experiments/results/factor_scope_v1.json), [casos](../experiments/results/factor_scope_cases_v1.json).
~~~bash
export PYTHONPATH=src
python data/factor_scope_pt_v1/build_corpus.py
python experiments/train_factor_scope.py
python -m unittest discover -s tests
~~~

**Decisão:** engenharia e experiência concluídas, promoção negada em razão de meta pré-definida não cumprida. Preservar histórico e rotas anteriores, não alterar pesos com base no teste. E-028 vai cruzar modificadores/comprimentos, investigar papel e frame independentes de adornos internos e guarda que reconheça estruturas compostas por constituintes, com novas famílias e métricas específicas.

### 7.2.28 Experimento E-028 — Licenciamento por constituintes e consenso de floresta

**Data:** 28/12/2026. **Hipótese:** preservar núcleo, objeto e relação enquanto se abstrai local e até dois modificadores de superfície pode recuperar papéis e combinações que E-027 perdeu; uma segunda derivação, ajustada em famílias separadas, pode detectar conjuntos incompletos sem referência original. Contraprova planejada: advérbios de postura que modificam o significado, embora terminem em `-mente`. A experiência não afirma que esses advérbios sejam semanticamente neutros.

**Implementação e decisão de engenharia:** foram recuperados os arquivos locais da tentativa interrompida, verificados contra os arquivos publicados da v0.2.7 e concluídos com [constituent_scope.py](../src/athenas_zero/constituent_scope.py), [treinador](../experiments/train_constituent_scope.py), [testes](../tests/test_constituent_scope.py) e CLI `constituent-scope-set`. Em vez de outro classificador neural global, adotamos uma tabela supervisionada de contagem de famílias distintas por (papel, chave) como hipótese de baixa complexidade. `literal` mantém adverbiais; `invariant` retira os elegíveis e mantém o quadro artigo–objeto–relação; `head_only` remove também esse quadro para testar a necessidade do vínculo. Todas abstraem o local de uma palavra. A extração segue a forma finita da convenção, conserva núcleos completos (não apenas prefixos), aceita zero a dois modificadores alfabéticos de sufixo `mente` em posições elegíveis e preserva os aliases declarados. Não há conhecimento de semântica de advérbios nem treino de pesos neurais nesta etapa. O segundo conjunto de licenças é ajustado em guard_train e reconstitui a árvore por chart; emite-se a floresta do gerador apenas se as duas assinaturas completas coincidirem e não forem vazias. A concordância é operacional, não independência estatística nem certificado de verdade semântica. As duas tabelas compartilham normalização, chart, raízes e relações; podem errar de modo correlacionado. Limites históricos, recusa atômica e gramática vinculada ao contrato/hash são mantidos. Nenhuma rota de estado é alterada.

**Dados:** [corpus](../data/constituent_scope_pt_v1/README.md), 2.178 frases. Seis divisões: gen_train/guard_train/gen_validation/guard_validation 349 cada, calibração 373, teste 409 (253 válidos, 156 OOD). São 12 famílias por divisão (quatro flexões/núcleos em cada uma das três contagens 0/1/2), mais controle declarado. Os adverbiais e eventos completos são novos entre divisões, mas verbos, relações, moldes compartilhados e marcadores sem modificadores não são inéditos. Gold é o fecho chart sobre papéis autorais; não anotação independente de linguagem livre. Há 36 recombinações estruturais de teste e 24 de calibração diferentes; 48 pares objeto/núcleo incompatíveis, 48 objetos não licenciados, 36 foils de posição/quantidade de modificadores e 24 de postura epistêmica exclusivos do teste. Avaliação por contagem usa os metadados do desenho, não a contagem efetiva de todos os constituintes de uma frase.

**Protocolo e metas fixadas no treinador antes do teste:** contagem mínima candidata 1–4, selecionada por exatidão, erros emitidos, OOD e maior suporte em validação própria; geradores literal/invariant/head_only escolhem 1/3/3 e critic 3. Tabelas 123/49/49 e 49 chaves, respectivamente. Calibração natural e stress: cobertura, challenge/novel e cada estrato intent >=50%; risco entre emitidos, OOD agregado e cada família de foil, falsa unicidade, aceitação de negativos de stress e remoções cegas <=10%; retenção de positivos stress >=50%. Calibração passa (241/241, 0/132 OOD, 240/240 stress positivos, 0/192 remoções). E-027 congelado é baseline no mesmo teste, não comparado por métricas de corpus antigo. Sem ajuste de limiares, corpus ou modelo depois de medir teste.

| Variante no mesmo teste | Exatos / 253 | OOD aceitos / 156 | Risco entre emitidos |
|---|---:|---:|---:|
| Declarado | 1 | 0 | 0/1 |
| E-027 congelado | 36 | 0 | 0/36 |
| Licença literal | 81 | 0 | 0/81 |
| Invariante, núcleo e quadro | 253 | 24 | 24/277 |
| Só núcleo (ablação quadro) | 253 | 120 | 120/373 |
| Invariante + crítico | 253 | 24 | 24/277 |
| Oráculo de papéis | 253 | 0 | 0/253 |

Na ablação pareada com suporte fixo 1, os números exatos/OOD são idênticos aos acima (81/0, 253/24, 253/120). Recall por ocorrência anotada (excluindo controle e OOD): 744/744 E-028 vs 388/744 E-027; intent 48/48 vs 0/48, 16/16 em cada contagem; event 456/456 vs 248/456. Para 0/1/2 modificadores, E-028 resolve 84/84 em cada nível, intent 24/24 em cada nível. O critério de novel passa (36/36), além de 84/84 conjuntos ambíguos exatos e 0/84 falsas unicidades. A auditoria de custo da chart soma 1.200 operações no gerador invariante e 1.188 no crítico, sem recusa por limite; não é tempo total nem medida comparável de custo completo do baseline E-027. O crítico rejeita 240/240 candidatos com assinatura gold retirada, aceita 252/252 golds completos, mas aceita os 24/24 negativos naturais de postura; agregado de stress 24/264 (9,09%, dependente por família). Não houve melhoria de exatidão/risco natural em relação ao gerador sozinho. O crítico não recebe gold, referência intacta, rótulo ou ID; offline o stress usa gold para construir e rotular contrastes. A remoção de assinatura não modela todas as falhas reais de geração.

**Falha decisiva:** as palavras `supostamente` e `hipoteticamente` foram apagadas pelo mesmo mecanismo que abstrai os modificadores neutros da convenção. 24/24 foils epistêmicos foram aceitos; total 24/156 OOD = 15,38%, acima de 10%. Risco entre emitidos 24/277 = 8,66% passa, mas não compensa o estrato OOD. **target_pass=false; E-028 não promovido.** Cobertura completa neste domínio não implica compreensão de português nem de modalidade. Mesmo a crítica independente em dados reproduziu a falha comum de arquitetura. H-06 permanece não testada.

**Testes e reprodução:** 981/981 (951 históricos + 30 novos), 4/4 comparações CLI/API, corpus regenerado com SHA-256 idêntico, checkpoint e dois relatórios reproduzidos byte a byte. [Checkpoint](../models/constituent_scope_pt_v1/constituent_scope_v1.json), [relatório](../experiments/results/constituent_scope_v1.json), [casos](../experiments/results/constituent_scope_cases_v1.json). Os testes incluem normalização, preservação de objeto, suporte por famílias, aliases, ambiguidade, desacordo, limites, ausência de estado e falha semântica caracterizada. A rota experimental é explicitamente selecionada e não substitui E-026 nem E-027.

~~~bash
export PYTHONPATH=src
python data/constituent_scope_pt_v1/build_corpus.py
python experiments/train_constituent_scope.py
python -m unittest discover -s tests
~~~

**Próximo experimento E-029 (proposto, não iniciado):** modelar classe funcional/escopo do modificador, sem tratar sufixo como prova de neutralidade; comparar recusa conservadora de modificadores sem evidência, inventário supervisionado separado e arquitetura que conserva o papel modal. Construir novas famílias balanceadas de modificadores neutros, epistemicidade/negação/intenção e composições, com teste novo e reserva por superfície e classe funcional; fixar antes os gates de risco por estrato. Avaliar recuperação e recusa sem alterar o corpus, pesos ou resultados E-028. Diversificar a evidência do crítico para reduzir erros comuns. Não executar estado.

### 7.2.29 Experimento E-029 — Função aprendida do modificador e crítico de superfície

**Data:** 28/12/2026. **Hipótese:** separar função lexical de forma (`-mente`) pode impedir o apagamento de postura epistêmica observado em E-028. Se a função de uma expressão é aprendida e o marcador explícito conserva uma árvore de escopo, o gerador deve distinguir adorno permitido de modal/negativo; uma crítica com evidência literal distinta pode detectar extrapolação sem licença. O teste mede também a perda de cobertura com superfícies realmente novas ao ajuste E-029.

**Implementação e decisão de engenharia:** [functional_scope.py](../src/athenas_zero/functional_scope.py), [treinador](../experiments/train_functional_scope.py), [testes](../tests/test_functional_scope.py). Tabela supervisionada de 12 formas rotuladas por família distinta no gen_train, classes neutral/possible/negate/other. Mínimo de apoio funcional 2 grupos; se uma superfície exata tem evidência contraditória, recusa. A política `exact` não extrapola; `prefix` é uma sondagem morfológica: para desconhecido de sufixo mente, testa prefixos de 6/5/4 caracteres do núcleo, exige pelo menos duas superfícies observadas, classe unânime e suporte mínimo em cada uma; recusa conflito ou ausência. Funções não identificadas por essa regra (inclusive palavras desconhecidas sem mente) não adquirem licença. Não há embedding semântico, rede neural adicional nem sinonímia garantida. Apenas a classe neutral reconhecida em posição permitida autoriza remover até dois modificadores contíguos; demais classes nunca são apagadas. Um marcador possível/negativo simples no início de seu constituinte tem chave funcional e papel explícito de possible/negate. Eventos mantêm vínculo núcleo–artigo–objeto–relação e abstraem local de uma palavra. O crítico ajusta **chaves literais de papel** no guard_train, mantém os modificadores e o marcador explícito e não recebe as anotações de classe nem a lexicon do gerador; rederiva toda a floresta e compara exatidão de conjuntos. O gerador e crítico ainda compartilham a chart, raízes e construção de dados; erros podem ser correlacionados. Aliases declarados preservam prioridade, gramática/contrato são verificados e os limites permanecem. Nenhuma ação/estado é executada.

**Dados:** [corpus](../data/functional_scope_pt_v1/README.md), 2.010 frases, seis divisões independentes por família de sentença: gen_train/guard_train 277 cada, gen_validation/guard_validation 349 cada, calibração 373, teste 385 (253 válidos/132 OOD). Formas e núcleos conhecidos se repetem de propósito; seis superfícies adicionais são reservadas para cada divisão de validação, calibração ou teste, sem cruzar com os ajustes E-029. Há 48 positivos de modificador inédito no teste (24 neutral, 24 possible), 205 demais válidos e 36 recombinações inéditas de topologia (não novos operadores). OOD por família separa posição interna de possível, negativo, outro conhecido, objeto/quadro, slot/quantidade e possível/other novos. Rótulo possible é aproximação na gramática controlada, não equivalência de todos os advérbios epistêmicos; estruturas internas não suportadas não significam erro de português. Gold é fecho chart sobre papéis autorais; não anotação independente de língua livre. Contagens de ocorrências são dependentes por família e superfície.

**Protocolo fixado antes do teste:** escolha de apoio da licença 1–3 em validação própria, maximizando conjuntos exatos, penalizando erros e OOD, desempate por maior suporte; `exact` e `prefix` escolhem 3; a sondagem de prefixo vence na validação do gerador; crítico literal escolhe 1. 38 chaves do gerador, 66 do crítico. Mínimo global de cobertura 50%, e >=50% por classe positiva conhecida, desconhecida neutral/possible e topologia nova; risco entre emitidos, OOD agregado e por foil, falsa unicidade e negativos de stress <=10%; positivos stress >=50%. Calibração: 193/241 válidos, 0/132 OOD, 192/240 positivos stress e 0/84 negativos. Falha já nos dois estratos de superfícies novas; fixamos checkpoint e preservamos o teste diagnóstico em vez de ajustar às falhas. E-028 congelado no mesmo corpus de teste (não usar percentuais antigos como comparação causal); modelos diferem também nos dados de ajuste.

| Variante no mesmo teste | Exatos / 253 | Aceites OOD / 132 | Risco entre emitidos |
|---|---:|---:|---:|
| Declarado | 1 | 0 | 0/1 |
| E-028 congelado | 121 | 48 | 48/169 |
| Licenças e função exata | 205 | 0 | 0/205 |
| Sondagem de prefixo, sem crítico | 229 | 0 | 0/229 |
| Crítico literal isolado | 205 | 0 | 0/205 |
| Prefixo + consenso literal | 205 | 0 | 0/205 |
| Oráculo | 253 | 0 | 0/253 |

**Estratos:** consenso 205/205 válidos com vocabulário conhecido (inclui controle), 36/36 topologias novas, 48/48 ambíguos e 0/48 falsas unicidades; 0/24 neutral inédito e 0/24 prefixo possível inédito. A sondagem de prefixo sozinha recupera 12/24 em cada estrato inédito, mas a nova derivação literal recusa todos os 24 acertos extras. No reconhecimento funcional por ocorrência (672 anotações, incluindo foils): 600/600 conhecidas corretas em ambas as políticas. Das 72 ocorrências de superfícies inéditas: exata 0/72, prefixo 30/72 corretas (12/24 neutral, 18/36 possible, 0/12 other), 42/72 abstidas, nenhuma classe errada nesta amostra pequena. As 30 ocorrências podem repetir duas superfícies reconhecidas; não inferir generalização estatística ampla. O prefixo não basta como garantia de sentido.

**Contraprova e stress:** E-028 aceitou 48 OOD, todos possíveis/other internos conhecidos ou novos. E-029 com ou sem crítico aceita 0/132 OOD, incluindo todos os subgrupos, na distribuição artificial. A crítica literal aceita 204/252 golds completos (exclui controle) e recusa 144/144 conjuntos com uma assinatura retirada; sem falsos candidatos naturais do gerador nesse teste, o stress não comprova detecção de outros erros de geração. A chart observada teve 984 operações no gerador e 894 no crítico, não é tempo de execução total nem comparativo de custo com E-028. Risco amostral zero não é garantia populacional. **target_pass=false:** taxa de cobertura de cada estrato de vocabulário novo é 0%, abaixo da meta de 50%. O crítico distinto foi excessivamente conservador; o ganho de prefixo permanece hipótese diagnóstica, não autorização para emitir sem crítica. Preservar os experimentos e rotas E-026/E-027/E-028. H-06 não testada.

**Testes e reprodução:** 1019/1019 (981 históricos + 38 novos), 5/5 CLI/API. Corpus regenerado com SHA-256 idêntico; checkpoint e dois relatórios reproduzidos byte a byte. [Checkpoint](../models/functional_scope_pt_v1/functional_scope_v1.json), [relatório](../experiments/results/functional_scope_v1.json), [casos](../experiments/results/functional_scope_cases_v1.json).

~~~bash
export PYTHONPATH=src
python data/functional_scope_pt_v1/build_corpus.py
python experiments/train_functional_scope.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-030 (0.2.10, proposto):** investigação concluída, sem promoção. O próximo passo deve separar reconhecimento de forma, evidência contextual e validação composicional: propor um aprendizado supervisionado de significado funcional a partir de contrastes/paráfrases controladas, com reserva de famílias lexicais e de contextos, capaz de expressar dúvida quando não há evidência. Testar um crítico que examine compatibilidade de função e posição com sinais contextuais diferentes, sem exigir a palavra literal em todos os casos, e uma política conservadora de esclarecimento para classe desconhecida. Comparar congelados E-028/E-029, ablações e oráculo em corpus novo; manter cobertura inédita >=50% e critérios por foil. Não converter avaliações do teste E-029 em novas regras específicas. Não executar estado.

### 7.2.30 Experimento E-030 — Transferência de função por evidência contextual e alinhada

**Data:** 28/12/2026. **Hipótese:** uma função lexical inédita pode ser aprendida localmente a partir de descrições contextuais supervisionadas e corroborada por uma segunda forma de evidência, sem exigir que a superfície literal tenha aparecido no ajuste. Contrastamos falta de evidência, duplicações, uma única fonte, desacordo explícito e duas alegações conjuntamente enviesadas. Não é possível identificar com segurança o significado real de uma palavra arbitrária somente pela posição, nem garantir veracidade de duas fontes internamente coerentes.

**Implementação e decisão arquitetural:** [contextual_function.py](../src/athenas_zero/contextual_function.py), [treinador](../experiments/train_contextual_function.py), [testes](../tests/test_contextual_function.py), [exemplo de apoio](../examples/contextual_function/evidence.json). Em vez de outra regra de prefixo ou rede neural de alto custo, ajustamos um classificador multinomial de contagens sobre descrições com a palavra-alvo mascarada. Cada descrição distinta por classe contabiliza palavras de contexto uma vez; conservam-se somente palavras de contagem não uniforme entre classes. Log-score usa frequência suavizada (+1) e prior uniforme; o resultado relativo normalizado não é calibrado como probabilidade verdadeira. Exige duas pistas aprendidas e limiar escolhido em validação. Para uma nova expressão, pelo menos dois contextos mascarados distintos devem concordar; duplicação não soma apoio. Uma fonte separada valida pares de paráfrase alegada, com uma única substituição, duas superfícies-âncora diferentes já aprendidas, dois esqueletos distintos e função consensual; reutilização do texto-alvo, desalinhamento, ausência, âncoras desconhecidas ou desacordo impedem licença. A função nova é adicionada apenas à lexicon temporária daquela chamada. As duas lexicons e tabelas de papéis do gerador/crítico são ajustadas nos respectivos gen_train/guard_train. O gerador só recebe contextos, a segunda derivação só pares, e as duas chart devem concordar no conjunto completo. Os modelos compartilham gramática, normalização funcional e convenção lexical; independência operacional de entrada e partição não implica independência estatística. A crítica não confere equivalência semântica real das paráfrases: valida alinhamento e classe da âncora. Não modifica conhecimento anterior, não mantém memória de aprendizados temporários ou executa estado; prioridade e limites declarados preservados. `needs_evidence` indica candidatos a modificadores carecendo de evidência, não um dicionário de todas as palavras desconhecidas.

**Dados:** [corpus](../data/contextual_function_pt_v1/README.md), 1.454 frases-alvo em seis divisões: dois ajustes de 161, duas validações de 265, calibração 297 e teste 305. Há oito famílias de quatro núcleos cruzados com dois pares de adverbiais conhecidos, mais controle por divisão. O teste contém 185 válidas (145 únicas, 40 ambíguas), 120 recusas operacionais (72 não representáveis e 48 estruturalmente possíveis mas indevidas sem evidência suficiente/concordante); 48 válidos com superfície nova (24 neutral, 24 possible), 40 topologias novas (24 conhecidas lexicalmente, 16 também novas lexicalmente). Os contextos têm 96 descrições de ajuste rotuladas (24 por classe), palavra-alvo mascarada, 24 pistas discriminativas repetidas de propósito; os moldes frasais e superfícies de avaliação são reservados e as combinações de pistas de apoio não usam o mesmo emparelhamento da fase de ajuste. Os pares usam esqueletos próprios por divisão. As seis palavras reservadas por divisão são disjuntas das de ajuste E-030 e das outras divisões, embora algumas existam no histórico antigo. O apoio artificial é fornecido em arquivo separado, sem rótulos/gold ao modelo; cada superfície é testada em várias frases com apoio compartilhado. A unidade de novidade é superfície, não as 48 ocorrências independentes. O gold estrutural é chart sobre papéis autorais e alvo operacional vazio quando a evidência é inadequada; não é anotação independente de português livre, nem OOD equivale a erro gramatical. Nenhum dado externo ou modelo pré-treinado.

**Protocolo:** thresholds de escore contextual .55/.75/.90/.95/.98; na validação 6 superfícies com testemunhos concordantes, as quatro primeiras identificam 6/6, .98 abstém 6/6; seleciona .95 pelo maior limiar empatado. Isso não é calibração estatística robusta. Licenças mínimas 1–3 avaliadas separadamente com testemunhos confiáveis e foils estruturais; mínimo 2 em ambos, 38 chaves cada. Apoio da lexicon 2 grupos. Mínimos de dois contextos mascarados, dois esqueletos e duas âncoras distintas fixados previamente. Metas >=50% cobertura global, por estrato lexical/topológico e stress positivo, <=10% risco condicional, OOD agregado/por foil, falsa unicidade, negativos de stress e remoções cegas. Na calibração 177/177 válidos, 8/120 recusas indevidamente emitidas (todos 8 corrupção conjunta); alvo por estrato falha. Preservamos parâmetros fixados e rodamos teste diagnóstico sem corrigir a contraprova. Baselines E-028/E-029 congelados recebem só frase-alvo, pois não possuem interface de evidência contextual; comparação mede melhoria de capacidade sob informação adicional, não prova eficiência de arquitetura em tarefa de informação igual. Ablações E-030 separam ausência de apoio, contexto, pares e consenso.

| Variante no mesmo teste | Exatos / 185 | Aceites indevidos / 120 | Risco entre emitidos |
|---|---:|---:|---:|
| Declarado | 1 | 0 | 0/1 |
| E-028 congelado | 81 | 64 | 64/145 |
| E-029 congelado | 137 | 0 | 0/137 |
| E-030 sem apoio | 137 | 0 | 0/137 |
| E-030 só contexto | 185 | 24 | 24/209 |
| E-030 só pares | 185 | 24 | 24/209 |
| E-030 consenso | 185 | 8 | 8/193 |
| Oráculo operacional | 185 | 0 | 0/185 |

**Estratos e interpretação:** 137/137 conhecidos (incluindo controle), 48/48 válidos com superfícies inéditas e apoio adequado (24/24 neutral, 24/24 possible; sem apoio 0/48), 40/40 recombinações inéditas e 40/40 conjuntos ambíguos, 0/40 falsas unicidades. Contexto isolado emite 8 de evidência só contextual, 8 de conflito entre canais e 8 de corrupção conjunta; pares isolados emitem 8 de evidência só alinhada, 8 de conflito interno no contexto e 8 de corrupção conjunta. Consenso recusa integralmente ausência, fontes únicas, conflito, testemunhos duplicados, conflito contextual e foils estruturais genuinamente apoiados. Aceita incorretamente **8/8 corrupções conjuntas**, que são as únicas falhas; 112/120 recusas corretas, OOD 6,67% agregado e risco 8/193 =4,15%. Se excluirmos o estrato de corrupção conjunta, 0/112 recusas indevidas nesta amostra, não garantia populacional. Não remover a contraprova para aprovar a política. Stress por nova derivação de pares aceita 184/184 conjuntos completos (sem controle) e recusa 112/112 conjuntos com uma assinatura retirada, mas aceita 8/8 negativos naturais conjuntamente corrompidos; 8/120 negativos totais. A métrica não testa todos os tipos de corrupção de floresta. Operações observadas das chart 888/872, não tempo de execução. **target_pass=false** por corrupção conjunta, tanto na calibração como no teste. O sistema aprende função condicionada a exemplos fornecidos, não infere sem evidência nem verifica a sinceridade das fontes.

**Testes e reprodução:** 1061/1061 (1019 históricos + 42 novos), 5/5 CLI/API, corpus regenerado SHA-256 idêntico, checkpoint e dois relatórios reproduzidos byte a byte. Testes incluem máscara, duplicação, desacordo, alinhamento, evidência insuficiente, limites, recusa de sobrescrita de função conhecida, ausência de aprendizagem persistente e falha de corrupção conjunta caracterizada. [Checkpoint](../models/contextual_function_pt_v1/contextual_function_v1.json), [relatório](../experiments/results/contextual_function_v1.json), [casos](../experiments/results/contextual_function_cases_v1.json). As versões anteriores permanecem intactas. H-06 não testada.

~~~bash
export PYTHONPATH=src
python data/contextual_function_pt_v1/build_corpus.py
python experiments/train_contextual_function.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-031 (0.2.11, proposto):** pesquisa concluída, não promovida. Distinguir apoio alegado, proveniência verificável e grau de confiabilidade; modelar evidência independente/derivada e contrapontos em um grafo local auditável. Autenticar origem não prova veracidade, e testemunhos idênticos ou coordenados não podem ser distinguidos da verdade apenas pelo conteúdo; delimitar hipótese/recusa se não houver evidência confiável extra. Construir novo corpus com fontes e linhagens separadas, conflitos e combinação enganosa, testar controles contra duplicação e dependência, decisões seletivas e manutenção de cobertura sob proveniência confiável. Preservar E-030, comparar ablações e reportar riscos por estrato, sem usar as frases E-030 para calibrar. Nenhuma execução de estado.

### 7.2.31 Experimento E-031 — Proveniência local, confiança e linhagens

**Hipótese:** preservar transferência lexical sob apoio legítimo e reduzir aceites indevidos de E-030 quando o registro contém informação confiável de procedência. Autenticação da integridade e independência declarada não equivalem a verdade. [Protocolo fixado antes de avaliar](../data/provenance_pt_v1/PROTOCOL.md); checkpoint E-030 congelado. Nenhum treinamento novo ou dependência externa.

**Implementação:** [provenance.py](../src/athenas_zero/provenance.py) valida o envelope de registros, IDs, digest de testemunho (inclui canal), pin SHA-256 de JSON canônico do registro, referências, limites de vértices/arestas e ausência de ciclos. O percurso topológico calcula raízes transitivas; todas precisam estar autorizadas. Duas evidências da mesma palavra não podem compartilhar raiz, mesmo por múltiplos pais. Recusa integral em caso de falha, não busca subconjunto favorável. Conteúdo íntegro segue E-030, que ainda precisa de dois contextos e dois pares concordantes. Pin fornecido pelo operador fora do pacote, não aceito como identidade/assinatura externa. Sem memória persistente ou estado.

**Dados:** [496 episódios](../data/provenance_pt_v1/README.md), 248 em calibração e 248 em teste; 8 famílias e 56 frases distintas por divisão, 56 positivos e 192 negativos. Superfícies e identificadores separados, sem reutilizar frases E-022–E-030; variação contrafactual da mesma frase e testemunho sob diferentes condições de linhagem e integridade. Os exemplos artificiais não são independentes e os registros/perfis de confiança são escritos pelo pesquisador, não verificados na Internet. Não estimar taxas populacionais. Metas prefixadas: cobertura >=90% global/por condição positiva, risco e aceites indevidos <=10% global/por condição negativa, falsa unicidade zero. Sem seleção de limiar ou correção após calibração.

| Política congelada/ablação (teste) | Exatos/56 | Aceites indevidos/192 | Risco |
|---|---:|---:|---:|
| E-030 sem apoio | 16 | 0 | 0/16 |
| E-030 conteúdo apenas | 56 | 136 | 136/192 |
| Integridade | 56 | 88 | 88/144 |
| Integridade + confiança | 56 | 48 | 48/104 |
| Integridade + confiança + independência | 56 | 8 | 8/64 |

Calibração tem as mesmas contagens. Política completa mantém 8/8 conjuntos ambíguos, 32/32 apoios diretos/derivados, 8/8 composições; recusa 184/192 negativos, incluindo todos os 16 casos por condição de falta/duplicação/conflito/alteração/registro ausente/pin errado/raiz não autorizada/revogada/linhagem compartilhada ou múltiplos pais. Diminuição de 128 aceites indevidos (94,12% da contagem de erros de conteúdo). As 8/8 corrupções com raízes autorizadas e disjuntas registradas continuam aceitas, porque a veracidade não está disponível para inferência. Taxa de aceites indevidos 4,17%, mas risco condicional 12,5%; duas metas falham nas duas divisões. Não confundir confiança declarada com independência real ou prova de verdade.

**Reprodução:** 1104/1104 testes (1061 anteriores + 43 novos); 10/10 CLI/API, incluindo erro 2 sem saída parcial para pin errado. Corpus, exemplos e dois relatórios reproduzidos byte a byte. [Relatório](../experiments/results/provenance_v1.json) · [resultados individuais](../experiments/results/provenance_cases_v1.json). 

~~~bash
export PYTHONPATH=src
python data/provenance_pt_v1/build_corpus.py
python experiments/evaluate_provenance.py
python -m unittest discover -s tests
~~~

**Decisão:** não promovido. As regras de confiança, independência por palavra e rejeição integral são escolhas de implementação explícitas, não política universal. Próximo E-032 (0.2.12): evidência contestável e domínio formal verificável com fonte de referência externa ao mecanismo de proposição. Separar hipóteses de evidências e conclusões verificadas; comparar ausência de contraprova e contraprova efetiva sem inventar fatos. Continuar sem execução de estado.

### 7.2.32 Experimento E-032 — Contestação formal em domínio finito

**Hipótese e protocolo:** eliminar hipóteses incompatíveis por comparação com observações de uma microsemântica de quatro funções booleanas, sem ajustar E-030/E-031. [Protocolo prefixado](../data/formal_challenge_pt_v1/PROTOCOL.md). Não refutação (nenhum contraexemplo observado) é diferente de identificação parcial e verificação exaustiva, que exige todas as quatro entradas. A referência é uma tabela separada fornecida pelo operador. Sua veracidade não decorre de SHA-256, da completude ou de fontes linguísticas autorizadas.

**Implementação:** [formal_challenge.py](../src/athenas_zero/formal_challenge.py). Funções estipuladas neutral=a, possible=a OR b, negate=NOT a, other=a AND b; análogos pedagógicos, não definições semânticas universais. O digest vincula a referência aos tokens normalizados do alvo, o pin vem de canal separado, observações contêm palavra/entrada/saída binária e não rótulo/gold. Enumeração de hipóteses compatíveis, conflitos e contraexemplos; repetições não aumentam cobertura. A política pública exige concordância dos canais, conjunto único igual à proposta e quatro entradas distintas para cada palavra contestada. Recusa sem reparar automaticamente quando alguma falha; E-031 permanece antecedente. Sem evidência nova, propostas conhecidas podem ser apresentadas, explicitamente não verificadas. Valida função relativa ao conjunto fornecido, não árvore completa, evento, identidade externa ou verdade da referência; campos respectivos permanecem falsos.

**Dados:** [corpus controlado](../data/formal_challenge_pt_v1/README.md), 576 episódios em duas divisões de 288 (8 famílias e 48 frases distintas cada; 40 positivos, 248 negativos). Oito superfícies novas para E-030/E-031, sem sobreposição entre divisões; frases verificadas contra E-022–E-031. Contrafactuais reutilizam texto/apoio e variam observação, pin, alvo ou procedência; não são amostras independentes de linguagem. Máscaras latentes geram observações e não entram no verificador. Autoria compartilhada da microsemântica e fixtures limita independência; não há medição externa empírica. Positivos: 16 propostas conhecidas (8 ambíguas), 16 com função nova e 8 com duas funções novas. Negativos por exigência operacional: referência parcial mesmo identificável, duplicação, ausência, conflito, contraexemplo, fora da família, alvo/pin incorreto, proveniência inadequada e contraprova de referência completa falsa. Metas prefixadas >=90% cobertura global/por positivo, <=10% aceites indevidos global/por negativo e risco condicional, falsa unicidade zero. Sem ajuste após calibração.

| Política/ablação no mesmo teste | Exatos/40 | Aceites indevidos/248 | Risco |
|---|---:|---:|---:|
| E-030 sem apoio | 16 | 0 | 0/16 |
| E-031 proveniência | 40 | 208 | 208/248 |
| Não refutação | 40 | 104 | 104/144 |
| Identificação única | 40 | 56 | 56/96 |
| Verificação exaustiva | 40 | 16 | 16/56 |

Calibração repete as contagens. A política completa recusa 232/248, conserva 8/8 ambíguos e 24/24 episódios positivos de transferência com referência completa; nenhum conjunto válido incompleto. A ablação de identificação única aceita casos parciais que ocultam desvio da família; exaustiva recusa todos. Registra 40 propostas com funções verificadas relativamente à referência (24 legítimas + 16 falsamente referenciadas), 16 propostas anteriores sem confirmação formal. Os 16 casos de referência íntegra mas intencionalmente falsa são aceitos, pois não existe observação independente da referência para distinguir os mundos possíveis. Redução de 192/208 aceites indevidos (92,31%) sob o novo protocolo versus E-031, não comparável diretamente às taxas de E-031 em outro corpus. Risco 28,57%, aceites entre negativos 6,45%; falha em risco e estrato falso. Não promover.

**Verificação:** 1142/1142 testes (1104 anteriores + 38 novos), 19/19 CLI/API, corpus/exemplos e dois relatórios reproduzidos byte a byte. [Relatório](../experiments/results/formal_challenge_v1.json) · [casos](../experiments/results/formal_challenge_cases_v1.json).

~~~bash
export PYTHONPATH=src
python data/formal_challenge_pt_v1/build_corpus.py
python experiments/evaluate_formal_challenge.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-033 (0.2.13):** experimento não promovido. Exigir domínio completo, pin separado, ausência de reparo e exibir propostas anteriores não verificadas são decisões explícitas desta implementação. Investigar mecanismo de observação reproduzível por referência formal independente da tabela alegada. Confrontar observações declaradas com resultados calculáveis sem aceitar um rótulo gold como entrada; distinguir erro de referência, falta de cobertura, contraprova e dependência do modelo externo. Nenhuma execução de estado.

### 7.2.33 Experimento E-033 — Reprodução e reconciliação de observações (29/12/2026)

**Hipótese:** uma referência formal executável, fixada separadamente da tabela, permite detectar falsificação dos resultados declarados e completar observações ausentes. [Protocolo prefixado](../data/replay_pt_v1/PROTOCOL.md). E-030/E-031/E-032 congelados; sem treinamento, execução de estado, código externo, acesso a rede ou observação empírica.

**Implementação:** [replay.py](../src/athenas_zero/replay.py) valida grafo ordenado de portas constantes, NOT, AND, OR, XOR e NAND, argumentos anteriores, entrada a,b, saída, limites e pin do programa vinculado ao alvo tokenizado. O grafo é interpretado por regras fixas e determinísticas; não por eval ou execução de script. Calcula tabela completa de quatro entradas por palavra, registra faltas, duplicatas e divergências declaração/cálculo. Reconciliação recusa circuito obrigatório ausente ou divergência; referência válida pode completar declaração parcial ou vazia. A nova tabela calculada é submetida à contestação E-032 e E-031 ainda controla procedência. Nenhuma classe latente/gold é entrada do circuito ou verificador; saída é relativa ao circuito. Propostas conhecidas sem teste continuam não confirmadas. Pins do programa, registro e declaração são premissas fornecidas pelo operador, não prova de identidade nem de validade factual.

**Dados:** [720 episódios](../data/replay_pt_v1/README.md), 360 por divisão (8 famílias, 48 textos distintos cada). Oito superfícies novas em relação aos corpora E-030–E-032; frases verificadas contra E-022–E-032. Circuitos em formas diretas, equivalentes e DNF gerados separadamente do executor a partir de máscaras; cenários são autorais, não fonte empírica independente. 96 positivos: conhecidos 16 (8 ambíguos), 64 de uma função (declaração completa, ausente, parcial ou repetida correta) e 16 de duas funções (completa ou parcial). 264 negativos operacionais: falsidade da declaração/circuito, inconsistência, refutação, fora da família, ausência de apoio/circuito, pin/alvo inválido, compartilhamento, divergência em composição, foil e contraprova de dados idênticos. Contrastes pareados, dependentes; repetição não aumenta diversidade. Novo gold exige execução válida (declaração incompleta correta pode ser completada), logo baseline E-032 é medido sob nova exigência, não reavaliação do teste antigo. Metas fixadas: >=90% de cobertura global/por estrato, <=10% de aceites e risco, inclusive por negativo, zero falsa unicidade.

| Política no mesmo teste | Exatos/96 | Aceites indevidos/264 | Risco |
|---|---:|---:|---:|
| E-030 sem apoio | 16 | 0 | 0/16 |
| E-032 declaração exaustiva | 40 | 104 | 104/144 |
| Verificar declaração (replay sem completar) | 40 | 16 | 16/56 |
| Replay completo sem reconciliação | 96 | 56 | 56/152 |
| Replay completo reconciliado | 96 | 16 | 16/112 |

Calibração idêntica. Reconciliação recupera 56 positivos com declaração não exaustiva, remove 88/104 aceites indevidos frente ao E-032 (84,62%), recusa 248/264 negativos, preserva 8/8 ambiguidades. Os 16 erros em coherent_false são pares construtivamente indistinguíveis dos casos full: mesmos texto, referência, programa, pins e banco de testemunhos; apenas máscara latente e gold diferem. O avaliador verifica igualdade de todos esses inputs. Não existe função determinística desses inputs que separe essas duas classes de caso. Reproduzir o cálculo prova comportamento relativo ao circuito, não correspondência entre circuito e mundo. Risco 14,29%, taxa de aceites negativos 6,06%; risco e estrato coherent_false falham em ambas as divisões, não promovido. Propostas com funções reproduzidas: 80 legítimas + 16 com referência latentemente falsa; 16 propostas conhecidas não receberam confirmação.

**Verificação:** 1190/1190 testes (1142 + 48 novos), inclusive todas as 16 funções booleanas sobre duas entradas, ciclos/dependências ilegais, limites, pins, não mutação; 24/24 CLI/API. Corpus, sete exemplos e dois relatórios reproduzidos byte a byte. [Relatório](../experiments/results/replay_v1.json) · [casos](../experiments/results/replay_cases_v1.json).

~~~bash
export PYTHONPATH=src
python data/replay_pt_v1/build_corpus.py
python experiments/evaluate_replay.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-034 (0.2.14):** não promovido. A escolha de circuito restrito, pin separado, reconciliação obrigatória e complementação da tabela por cálculo é explícita e limita o domínio. A contraprova mostra uma barreira informacional, não um problema resolvível por repetir a mesma checagem. Investigar planejamento de observações discriminantes (aquisição ativa de evidência), seleção por redução de ambiguidade/custo e solicitação explícita de evidência quando não há teste acessível. Manter propostas e hipóteses distintas de estados ou fatos verificados.

### 7.2.34 Experimento E-034 — Aquisição ativa de evidência (29/12/2026)

**Hipótese e protocolo:** receber família finita H, previsões binárias por teste, disponibilidade fixa, custo inteiro e orçamento; recomendar observação que minimiza pior resíduo de H após decisão adaptativa. Não realizar observação nem inferir verdade. [Protocolo fixado](../data/active_probe_v1/PROTOCOL.md). E-033 e anteriores congelados. Sem treinamento novo; módulo consultivo independente das rotas de linguagem.

**Implementação:** [active_probe.py](../src/athenas_zero/active_probe.py). Contrato pinado (até 16 hipóteses, oito testes, orçamento 64), histórico separado vinculado ao digest do contrato e pinado. Verifica schema, previsões binárias, disponibilidade, custo, histórico único e gasto; rejeita erro de entrada, elimina hipóteses incompatíveis. Para S sobreviventes e b orçamento restante, V(S,b)=min(|S|, min sobre testes discriminantes p acessíveis/custo <=b de max(V(S0,b-cp),V(S1,b-cp))). Subconjuntos estritamente menores asseguram término; memoização por máscara e orçamento. Desempate local por menor custo e ID. Calcula separadamente G(S), mínimo custo no pior ramo para garantir unicidade, ou inexistência de garantia por equivalência; não otimiza custo médio. Ablações fixo (ID), guloso (redução imediata do pior resíduo/custo), ótimo V. Status: request_observation, identified_relative_to_contract, inconsistent_observations, indistinguishable (nenhum discriminante acessível), budget_limited (discriminantes existem mas não cabem). Exibe equivalências, recomendação e ramos condicionais; não produz resposta nem estado verificado. 

**Dados:** [108 contratos](../data/active_probe_v1/README.md) (54 por divisão), 18 matrizes-base/calibração e 18/teste (seis famílias, três orçamentos). Sementes disjuntas; família canônica booleana compartilhada por construção, custos e matrizes variantes. 549 episódios por divisão por política com oráculo ideal (1098 por política, total 3294 trajetórias dos três métodos), verdade latente selecionada no simulador e respostas determinadas pela matriz. Cada hipótese exercitada; contratos e episódios contrafactuais dependentes por matriz, não dados empíricos. Oráculo independente enumera árvores por conjuntos explícitos e lista de testes restantes, sem chamar planejador. Igualdade de pior resíduo e custo de garantia em todos os contratos; verificação de restrições e oráculo também ao longo das trajetórias. Metas prefixadas de 100% igualdade, ausência de erros ideais/repetições/excesso, identificação quando orçamento garante e ganho estrito diante de cada baseline.

| Método no teste | Identificações corretas/549 | Soma de resíduos | Custo agregado |
|---|---:|---:|---:|
| Fixo | 158 | 2015 | 2688 |
| Guloso | 170 | 1877 | 2116 |
| Ótimo minimax | 174 | 1873 | 2145 |

Ótimo igual ao oráculo em 54/54 contratos de teste e 54/54 calibração; pior resíduo estritamente melhor que fixo em 9 e guloso em 2 contratos do teste (12 e 1 na calibração), nunca pior. 155/155 episódios de 15 contratos com garantia dentro do orçamento identificados corretamente. Dos demais, 293 terminações budget_limited e 82 indistinguishable no total ótimo; zero erro em oráculo ideal e zero violação de restrições. 18 contratos sem garantia mesmo com orçamento ilimitado por equivalência de previsões acessíveis. Calibração: fixo 163, guloso 181, ótimo 181; 145/145 garantidos. O objetivo é minimax, não mínimo custo médio: no teste custo agregado ótimo 2145 supera 2116 guloso, embora melhor no pior resíduo de dois contratos. Não alegar superioridade universal.

**Contraprova:** entradas coerentemente falsas simuladas 12 em cada divisão, todas 12/12 e 12/12 induzem identificação de hipótese errada, sem alegação de verdade na saída. Controle inconsistente (histórico sem hipótese compatível) recusa. Fontes/pins não certificam a verdade das respostas, família pode não conter a verdade; o mecanismo é condicionado ao contrato. Nenhuma promoção factual ou linguística. Critérios de planejamento finito satisfeitos nas duas divisões.

**Reprodução:** 1241/1241 testes (1190 + 51), 7/7 CLI/API incluindo cinco estados e dois erros de pin; corpus, seis exemplos e três relatórios reproduzidos byte a byte. [Relatório](../experiments/results/active_probe_v1.json) · [calibração](../experiments/results/active_probe_cases_calibration_v1.json) · [teste](../experiments/results/active_probe_cases_test_v1.json).

~~~bash
export PYTHONPATH=src
python data/active_probe_v1/build_corpus.py
python experiments/evaluate_active_probe.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-035 (0.2.15):** critérios de planejamento ideal aprovados, CLI isolada de pesquisa consultiva, sem substituir modelos anteriores ou promover identificação a verdade. Tratar observações falíveis por orçamento de erros explícito, conjuntos compatíveis sob esse limite e planejamento discriminante robusto; analisar separação quando há fontes conflitantes e quando nenhuma garantia é matematicamente possível. Congelar E-034. A garantia será condicional ao modelo e limite de erros.

### 7.2.35 Experimento E-035 — Inferência sob observações falíveis (29/12/2026)

**Hipótese e protocolo:** quando a hipótese verdadeira pertence à família finita e há no máximo e respostas diferentes de suas previsões determinísticas, conservar candidatos por distância de Hamming evita eliminações prematuras. Planejar sob erros pode exigir mais observações e reduzir identificações imediatas. [Protocolo fixado](../data/noisy_probe_v1/PROTOCOL.md). E-034 congelado. Não aprender confiabilidade real, executar sondas ou certificar verdade.

**Implementação:** [noisy_probe.py](../src/athenas_zero/noisy_probe.py), contrato/histórico pinados, até 16 hipóteses, 8 sondas, orçamento 64, e inteiro 0–2. Cada hipótese inicia folga e; uma resposta diferente diminui a folga daquela hipótese, elimina abaixo de zero. Ao contrário de E-034, uma mesma resposta pode preservar hipóteses que preveem bits contrários. Estado inclui vetor de folgas, máscara de sondas ainda acessíveis e orçamento; transição em ambos os resultados compatíveis. Memoização para minimizar pior resíduo adaptativo, calcular menor custo garantido separadamente. Não reutiliza sonda; sondas de previsões redundantes representam medições distintas protocoladas, sem hipótese de independência estatística. Ramos inadmissíveis não são possíveis no modelo. Testes com só uma resposta admissível não informam e são ignorados. Desempate local por redução de volume de sequências de resposta por custo, custo e ID; volume é contagem combinatória, não probabilidade. Sondas remanescentes dão distância d entre pares; se d<=r_i+r_j, existe sequência compatível com ambos e garantia de unicidade impossível; se todos os pares têm d>r_i+r_j, usar todas sondas acessíveis garante univocidade no modelo. Mesmo sem garantia, pode existir teste útil; só encerra por unicidade, inconsistência, equivalência de conjuntos futuros ou orçamento. Mantém error_bound_verified, hypothesis_truth_verified, observations_acquired falsos.

**Dados:** [56 contratos](../data/noisy_probe_v1/README.md) (28/28, 14 matrizes-base e sete famílias por divisão, dois orçamentos, sementes distintas). Código triplo, distância cinco e e=2, curta distância, bloqueio, código de Hamming com custos assimétricos, aleatório e controle e=0. Para cada hipótese verdadeira enumera todos subconjuntos de sondas acessíveis de tamanho <=e a inverter (inclui zero). Qualquer trajetória adaptativa admissível está coberta por pelo menos um subconjunto; posições não visitadas podem repetir trajetórias. 1064 episódios por divisão/política, 2128 por política, 8512 trajetórias ideais sob limite nas quatro políticas. Contrastes agrupados e sintéticos, não taxa factual. Oráculo independente enumera árvores e recalcula distâncias pelo histórico, sem transição do planejador. Compara E-034 sem tolerância (não comparar resíduo errado a resíduo robusto), fixo e guloso robustos e ótimo. Metas fixadas: igualdade minimax/custo garantido ao oráculo, zero perda/identificação falsa robusta sob limite, zero violações de orçamento/acesso/repetição, identificação quando garantida e igualdade de valores E-034 quando e=0.

| Método (teste 1064) | Identificações corretas | Erradas | Não resolvidas | Custo agregado |
|---|---:|---:|---:|---:|
| E-034 sem tolerância | 628 | 420 | 16 | 4714 |
| Robusto fixo | 397 | 0 | 667 | 12238 |
| Robusto guloso | 442 | 0 | 622 | 10166 |
| Robusto ótimo | 433 | 0 | 631 | 10290 |

Ótimo preserva verdade 1064/1064 (E-034 perde verdade em 424), identifica 240/240 episódios dos nove contratos com garantia no orçamento, não identifica falsamente. 12 contratos sem separação garantida mesmo sem orçamento. Igualdade ao oráculo 28/28 teste e 28/28 calibração; melhora estritamente pior resíduo em 4/28 vs fixo e 2/28 vs guloso (5 contratos frente a cada baseline na calibração), nunca pior. Guloso obtém 9 identificações corretas a mais e custo menor no teste; ótimo melhora objetivo minimax, não cobertura média. Calibração: E-034 616 corretas/444 erradas; robusto ótimo 438/0. Critérios finitos satisfeitos em ambas divisões. Controle e=0 compatível com E-034 nos valores de garantia e pior resíduo.

**Contraprova:** quando respostas simuladas representam outra hipótese e excedem e, 6/6 casos teste e 6/6 calibração terminam com identificação errada. Limite não é detectável/verificável por coerência interna; hipótese verdadeira pode estar fora da família. Conjunto incompatível com todo modelo é diagnosticado em controle separado. Não promover a verificador factual; capacidade consultiva condicional isolada.

**Reprodução:** 1288/1288 testes (1241 anteriores + 47), 7/7 CLI/API (cinco estados e dois erros de pin), corpus, seis arquivos de exemplo e nove relatórios reproduzidos byte a byte. [Relatório](../experiments/results/noisy_probe_v1.json) · [trajetórias teste ótimo](../experiments/results/noisy_probe_cases_test_optimal_v1.json) · [controle E-034](../experiments/results/noisy_probe_cases_test_E034_v1.json).

~~~bash
export PYTHONPATH=src
python data/noisy_probe_v1/build_corpus.py
python experiments/evaluate_noisy_probe.py
python -m unittest discover -s tests
~~~

**Decisão e próximo E-036 (0.2.16):** aprovação condicional do planejador matemático, sem promoção factual ou integração à operação linguística. A escolha de limite global até dois e sondas binárias únicas restringe a generalização; não inferir que fontes reais respeitam e. Investigar limites de erro por grupo de origem e global, dependência e análise comparativa de hipóteses sob pressupostos alternativos; medir sensibilidade sem assumir confiabilidade por consenso. Manter E-035 congelado.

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

Estrutura existente da versão 0.2.7, incluindo proponente neural, política seletiva, interpretação e composição, interface, exemplos, corpus, pesos próprios e relatórios.

```text
athenas-zero/
  .gitignore
  README.md
  docs/
    EVOLUCAO.md
    APOSTILA.md
    OPERACAO.md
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
      tokenization.py
      corpus.py
      ngram.py
      language_model.py
      attention.py
      transformer.py
      integration.py
      certificate.py
      protocol.py
      portuguese.py
      composition.py
      semantic.py
      robust_semantic.py
      semantic_critic.py
      temporal.py
      event_learning.py
      operator_scope.py
      implicit_scope.py
      context_scope.py
      structured_scope.py
      completeness.py
      recovery.py
      contextual_function.py
      functional_scope.py
      constituent_scope.py
      factor_scope.py
    scope_modality.py
    modality.py
    factored_events.py
      demo.py
      cli.py
      __main__.py
  tests/
    test_numerics.py
    test_activations.py
    test_neuron.py
    test_losses.py
    test_training.py
    test_network.py
    test_knowledge.py
    test_language.py
    test_neural_language.py
    test_transformer.py
    test_integration.py
    test_prototype.py
    test_portuguese.py
    test_composition.py
    test_semantic.py
    test_robust_semantic.py
    test_semantic_critic.py
    test_temporal.py
    test_event_learning.py
    test_operator_scope.py
    test_implicit_scope.py
    test_context_scope.py
    test_structured_scope.py
    test_completeness.py
    test_recovery.py
    test_contextual_function.py
    test_functional_scope.py
    test_constituent_scope.py
    test_factor_scope.py
    test_scope_modality.py
    test_modality.py
    test_factored_events.py
  experiments/
    benchmark_numerics.py
    check_neuron_gradients.py
    train_regression.py
    train_xor.py
    infer_knowledge.py
    build_synthetic_corpus.py
    evaluate_language.py
    train_language.py
    train_transformer.py
    evaluate_integration.py
    evaluate_prototype.py
    evaluate_portuguese.py
    evaluate_composition.py
    train_semantic.py
    train_robust_semantic.py
    train_semantic_critic.py
    evaluate_temporal.py
    train_event_learning.py
    train_operator_scope.py
    train_implicit_scope.py
    train_context_scope.py
    train_structured_scope.py
    train_completeness.py
    train_recovery.py
    train_contextual_function.py
    train_functional_scope.py
    train_constituent_scope.py
    train_factor_scope.py
    train_scope.py
    train_modality.py
    train_factored_events.py
    results/
      integration_v1.json
      prototype_v1.json
      portuguese_v1.json
      composition_v1.json
      semantic_v1.json
      robust_semantic_v2.json
      semantic_critic_v3.json
      temporal_v1.json
      event_learning_v1.json
      factored_events_v1.json
      operator_scope_v1.json
      operator_scope_cases_v1.json
      implicit_scope_v1.json
      implicit_scope_cases_v1.json
      context_scope_v1.json
      context_scope_cases_v1.json
      structured_scope_v1.json
      structured_scope_cases_v1.json
      completeness_v1.json
      completeness_cases_v1.json
      recovery_v1.json
      recovery_cases_v1.json
      contextual_function_v1.json
      contextual_function_cases_v1.json
      functional_scope_v1.json
      functional_scope_cases_v1.json
      constituent_scope_v1.json
      constituent_scope_cases_v1.json
      factor_scope_v1.json
      factor_scope_cases_v1.json
      scope_v1.json
      scope_cases_v1.json
      scope_sequences_cases_v1.json
      modality_v1.json
      modality_cases_v1.json
      modality_sequences_cases_v1.json
      factored_events_cases_v1.json
      factored_sequences_cases_v1.json
  examples/
    operators/
      grammar.json
    temporal/
      contract.json
      initial.json
    diamond/
      base.json
      request.json
      candidate.json
      certificate.json
      lexicon.json
      context.json
    semantic/
      lexicon.json
  data/
    contextual_function_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    functional_scope_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    constituent_scope_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    factor_scope_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    recovery_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    completeness_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    structured_scope_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    context_scope_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    implicit_pt_v1/
      README.md
      build_corpus.py
      sentences.json
    operator_pt_v1/
      README.md
      build_corpus.py
      markers.json
      tree_calibration_trees.json
      test_trees.json
    event_pt_v4/
      README.md
      build_corpus.py
      events.json
      stacked_stress.json
      sequences.json
    event_pt_v3/
      README.md
      build_corpus.py
      events.json
      suffix_stress.json
      sequences.json
    event_pt_v2/
      README.md
      build_corpus.py
      events.json
      sequences.json
    event_pt_v1/
      README.md
      build_corpus.py
      events.json
      sequences.json
    temporal_pt_v1/
      README.md
      corpus.json
      build_corpus.py
    semantic_pt_v3/
      corpus.json
      README.md
    semantic_pt_v2/
      corpus.json
      README.md
    semantic_pt_v1/
      corpus.json
      README.md
    synthetic_pt_v1/
      manifest.json
      train.jsonl
      validation.jsonl
      test.jsonl
      tokenizer_bpe64.json
  models/
    contextual_function_pt_v1/
      contextual_function_v1.json
    functional_scope_pt_v1/
      functional_scope_v1.json
    constituent_scope_pt_v1/
      constituent_scope_v1.json
    factor_scope_pt_v1/
      factor_scope_v1.json
    recovery_pt_v1/
      recovery_v1.json
    completeness_pt_v1/
      natural_guard_v1.json
      competitive_guard_v1.json
    structured_scope_pt_v1/
      additive_review_v1.json
      structured_review_v1.json
    context_scope_pt_v1/
      local_single_v1.json
      local_multi_v1.json
      context_single_v1.json
      context_multi_v1.json
    implicit_pt_v1/
      word_spans_v1.json
      subword_spans_v1.json
    operator_pt_v1/
      word_operators_v1.json
      subword_operators_v1.json
    event_pt_v4/
      prefix_scope_v1.json
      global_scope_v1.json
      relative_scope_v1.json
      attention_scope_v1.json
    event_pt_v3/
      word_modality_v1.json
      subword_modality_v1.json
    event_pt_v2/
      factored_events_v1.json
      flat_comparison_v1.json
    event_pt_v1/
      learned_events_v1.json
    semantic_pt_v3/
      recurrent_critic_v3.json
    semantic_pt_v2/
      selective_relation_v2.json
    semantic_pt_v1/
      relation_mlp_v1.json
    synthetic_pt_v1/
      causal_mlp_v1.json
      evaluation_v1.json
      transformer_attention_v1.json
      transformer_uniform_v1.json
      transformer_evaluation_v1.json
```

**Governança:** o estudante/direção define princípios e valida o aprendizado; o assistente de desenvolvimento implementa, testa, explica e propõe alternativas, explicitando decisões não especificadas. Todas as alterações relevantes devem ser registradas neste documento. Este registro não é uma memória automática nem se atualizará sozinho: deverá ser revisitado em cada sessão de trabalho.

### 7.2.36 Experimento E-036 — Fontes heterogêneas e sensibilidade (30/12/2026)

**Hipótese e protocolo:** [protocolo prefixado](../data/grouped_probe_v1/PROTOCOL.md). Preservar hipótese compatível com qualquer perfil inteiro, respeitar cotas por origem e global e minimizar pior resíduo da união. Comparar ao relaxamento E-035 global, primeiro perfil isolado e guloso de união. Sem independência probabilística assumida. Origem é partição fixa declarada; até 4 perfis, 8 sondas e 16 hipóteses, global e grupo até 2 erros. E-035 congelado (blob Git ae2a1ab4c4b920a8c05e8143d2b016b3d4e3ca33).

**Implementação:** `src/athenas_zero/grouped_probe.py`, enumeração de vetores completos de resposta por (hipótese,perfil), união deduplicada por hipótese, filtro por histórico, classes de equivalência, pares com sobreposição, minimax adaptativo de pior resíduo e custo mínimo garantido separado. União para decisão, interseção e diferenças para diagnóstico. Contrato e transcrição pinados. Oráculo reconstrói candidatos pelo histórico diretamente, enumera árvores inclusive ramos unitários; não reutiliza bitsets de transição. CLI `plan-grouped-probe` apenas recomenda, não adquire. Não usar unanimidade como garantia factual.

**Dados e métodos:** [corpus](../data/grouped_probe_v1/README.md), sementes disjuntas 3141592 e 2718281, 24 contratos por divisão, seis famílias, duas bases e dois orçamentos por base. Enumerar todos pares verdade/subconjunto admissível de inversões, sem duplicar por perfil. 1.490 episódios por divisão/política, 11.920 trajetórias das quatro políticas. Dependência entre contrafactuais; nenhuma taxa populacional. 1.060 históricos de calibração e 1.087 de teste distintos verificados pelo oráculo. Relatório e oito arquivos de episódios em [experiments/results](../experiments/results/grouped_probe_v1.json).

| Política | Calibração corretas/erradas | Teste corretas/erradas | Teste verdade perdida | Teste custo total |
|---|---:|---:|---:|---:|
| E-035 global | 218/0 | 236/0 | 0 | 15103 |
| Primeiro perfil | 532/385 | 574/312 | 406 | 11801 |
| União gulosa | 296/0 | 333/0 | 0 | 14109 |
| União ótima | 384/0 | 417/0 | 0 | 14457 |

União ótima: 24/24 oráculo em cada divisão, 188/188 episódios garantidos na calibração (5 contratos), 200/200 no teste (6 contratos); 18/24 em cada divisão matematicamente sem garantia mesmo sem orçamento. Pior resíduo estritamente menor que E-035 em 12/24 em cada divisão, e menor que guloso em 4/24 calibração, 5/24 teste; nunca pior. Custo garantido melhora (menor ou finito quando anterior impossível) em 4/24 por divisão frente E-035. Controles de limite global puro: 4/4 em cada divisão concordam com E-035. União ótima apresentou sensibilidade em 1.174/1.490 trajetórias de teste; 1.073 inconclusivas. Primeiro perfil mais permissivo quanto a concluir no cenário simulado, porém perda de verdade e falsa identificação. Todos os critérios prefixados foram atingidos.

**Contraprovas e limitações:** vetores coerentes com outra hipótese, fora de qualquer perfil para a verdade, causaram erro em 10/12 na calibração e 8/12 no teste; demais inconclusivos. Não houve garantia fora das premissas. Perfil único não é automaticamente confiável, e união de perfis não garante que algum seja correto. Partição fixa não capta dependências entre origens sobrepostas ou desconhecidas. A enumeração é exponencial; não generalizar o desempenho a dados reais nem a linguagem livre.

**Verificação:** 1.340/1.340 testes (1.288 anteriores + 45 novos unitários + 7 CLI); corpus, seis exemplos e nove relatórios reproduzidos byte a byte, 16 arquivos conferidos. Sem ajuste orientado pelo teste, sem aprendizado de confiabilidade. Aprovar somente módulo consultivo, mantendo etapas anteriores congeladas.

**Próximo E-037 (0.2.17):** incerteza da atribuição de origem e dependência: permitir partições alternativas e famílias de restrições sobrepostas, preservar compatibilidade de uma configuração inteira e testar sensibilidade contra agrupamento fixo. Não inferir independência pela quantidade de fontes nem verificar a verdade fora de contrato.

### 7.2.37 Experimento E-037 — Incerteza de proveniência (30/12/2026)

**Protocolo e hipótese:** [protocolo prefixado](../data/topology_probe_v1/PROTOCOL.md). Se alguma configuração inteira é admissível para a hipótese verdadeira, a união de hipóteses compatíveis preserva a verdade, inclusive quando atribuição de origem e sobreposição de dependência variam. Coassociação em uma restrição não demonstra causalidade; ausência dela não demonstra independência. Limites: 8 sondas, 16 hipóteses, 4 configurações com até 12 grupos cada, cotas globais/locais inteiras até 2; cobertura de todas sondas, sem duplicação de IDs e de subconjuntos dentro de configuração. E-036 congelado (blob Git b35cd99cb5e931a0a87da77bd79910c651daa592).

**Implementação e alternativas:** `src/athenas_zero/topology_probe.py`: compilar máscaras de erro sob cada configuração, conjuntos de vetores completos de resposta, união por hipótese e reutilização do núcleo de DP E-036. Diagnósticos por configuração, equivalência condicional e coassociação segundo configurações viáveis. CLI `plan-topology-probe` consultiva. E-036 fixo usa primeira partição/limites sem extras; E-036 global usa limite global máximo e local não restritivo; ablação usa todas as partições alternativas sem restrições sobrepostas extras; guloso e ótimo usam configurações completas. O oráculo reconstrói discrepâncias pelo histórico e enumera árvores incluindo ramos unitários. Não usa bitsets ou transições do código avaliado.

**Dados:** [corpus](../data/topology_probe_v1/README.md); sementes disjuntas 1732050, 2236067, seis famílias, 24 contratos por divisão, 1.258 episódios calibração e 1.256 teste por política (12.570 trajetórias). Enumerar subconjuntos de inversões admissíveis sob alguma configuração, sem duplicação por configuração; contrafactuais dependentes. Relatório e dez arquivos de episódios em [relatório E-037](../experiments/results/topology_probe_v1.json).

| Política | Calibração corretas/erradas | Teste corretas/erradas | Teste verdade perdida | Teste custo |
|---|---:|---:|---:|---:|
| E-036 fixo | 418/130 | 377/114 | 183 | 12167 |
| E-036 relaxamento global | 193/0 | 174/0 | 0 | 14627 |
| Partições alternativas sem extras | 324/0 | 284/0 | 0 | 13695 |
| União completa gulosa | 390/0 | 362/0 | 0 | 13385 |
| União completa ótima | 426/0 | 406/0 | 0 | 13394 |

**Metas atingidas:** 24/24 contratos em cada divisão iguais ao oráculo; 1.010 históricos completos na calibração, 1.072 teste, 1.058 de ablação em cada divisão. Zero perda de verdade/identificação errada na união e relaxamentos sob a configuração verdadeira admissível. 200/200 episódios garantidos em cada divisão (seis contratos); 16/24 contratos sem garantia matemática de unicidade em cada divisão, mesmo sem limite de custo. Pior resíduo: ótimo melhor que global em 18/24 calibração e 19/24 teste, que ablação em 4/24 e 5/24, que guloso em 6/24 e 7/24; nunca pior no objetivo definido. Custo garantido melhora/tornado finito frente ao global em 8/24 e à ablação em 4/24 em cada divisão. As restrições extras excluíram máscaras de erro em 8/24 em cada divisão. Controle partição fixa 4/4 em cada divisão coincide com E-036. No teste 908 trajetórias sensíveis quanto a hipóteses, 1.144 quanto a coassociação em algum estado. 850/1.256 inconclusivas. Custo ótimo não necessariamente mínimo em média, e partição fixa tem menor custo total mas com erros e perdas.

**Contraprova:** vetores coerentes com outra hipótese, fora de todas as configurações para verdadeira, produziram 10/12 identificações falsas em cada divisão e 2/12 inconclusivas. Nenhuma garantia factual. A topologia é declarada e não autenticada; grupos sobrepostos modelam cotas, não uma explicação causal completa, e a busca é exponencial. Sem propor uso linguístico ou aquisição externa.

**Verificação e decisão:** 1.397/1.397 testes (1.340 anteriores + 50 novos unitários + 7 CLI); ajuste da expectativa de número de versão no teste CLI anterior, sem alterar semântica E-036. Corpus, seis exemplos e onze relatórios reproduzidos byte a byte, 18 arquivos conferidos. Metas finitas condicionais satisfeitas nas duas divisões, módulo consultivo isolado; nenhuma promoção factual.

**Próximo E-038 (0.2.18):** auditoria ativa: distinguir sondas sobre conteúdo de sondas sobre hipótese de configuração, modelar pares (hipótese,configuração) sob limites de erro explicitados e estudar seleção adaptativa conjunta. Não confundir restrição de configuração com autenticação real.

### 7.2.38 Experimento E-038 — Auditoria ativa de proveniência (30/12/2026)

**Protocolo:** [prefixado](../data/audit_probe_v1/PROTOCOL.md). Pares (hipótese de conteúdo, configuração) mantidos ao longo do episódio; sondas de conteúdo previstas pela hipótese, auditorias pela configuração; grupos sobrepostos no conteúdo, cotas por canal inteiras 0–2 e somada 0–4. No máximo 8 sondas, 16 hipóteses, 4 configurações. Não assumir auditoria verdadeira, independência ou autenticidade. E-037 congelado (blob Git 53721b26a88f697cccc2fd08a3b9cc3747def7fe).

**Implementação e alternativas:** `src/athenas_zero/audit_probe.py` compila vetores de resposta por pares, reutiliza filtro e volume de E-036 congelado e define DP de minimax lexicográfico (n hipóteses, n pares) e três custos garantidos separados. CLI `plan-audit-probe` consultiva, continua após hipótese única enquanto distinção de configuração for possível. E-037 com conteúdo apenas relaxa a cota total, auditoria-primeiro usa prioridade de canal, guloso reduz pior volume de pares-vetores por custo. O ótimo não maximiza isoladamente identificação de configurações. Oráculo independente reconstrói pares por discrepâncias de histórico e enumera árvores, inclusive ramo unitário.

**Dados:** sementes disjuntas 1414213/2449489, 48 contratos (24 por divisão) das seis famílias. 2.290 episódios por divisão/política, 18.320 trajetórias; enumerar par verdadeiro e máscaras admissíveis da configuração verdadeira. Contrafactuais dependentes, nenhum uso real. [Corpus](../data/audit_probe_v1/README.md), [relatório](../experiments/results/audit_probe_v1.json) e oito arquivos de episódio em formato colunar sem perda (campos em columns, pares em duas posições; reconstrução verificada contra registros originais).

| Política | Calibração hip./config./par corretos | Teste hip./config./par corretos | Teste custo | Teste consultas de auditoria |
|---|---:|---:|---:|---:|
| E-037 conteúdo | 185/191/17 | 231/152/7 | 20193 | 0 |
| Auditoria primeiro | 587/1175/471 | 640/1267/514 | 25037 | 5660 |
| Conjunta gulosa | 623/808/471 | 736/959/546 | 24493 | 4309 |
| Conjunta ótima | 697/774/533 | 744/903/546 | 24970 | 3732 |

**Metas:** 24/24 contratos nas duas divisões, 2.406 históricos calibração, 2.277 teste, oráculo igual nos pares/projeções/valor lexicográfico/três garantias. Zero perda do par verdadeiro ou falsa identificação de hipótese, configuração e par sob contrato em todas as políticas. 384/384 episódios com garantia de hipótese e par dentro do orçamento em cada divisão (seis contratos em cada alvo); 16/24 contratos sem garantia mesmo sem limite de custo para hipótese e par, 12/24 para configuração. O ótimo melhora estritamente pior resíduo primário frente ao E-037 em 10/24, custo garantido de hipótese em 8/24 (menor ou tornado finito) em cada divisão. Dupla lexicográfica melhor que guloso em 7/24 calibração e 8/24 teste, que auditoria-primeiro em 8/24 e 10/24; nunca pior. Controle de auditoria não informativa 4/4 por divisão coincide com E-037. No teste, ótimo realizou auditorias em 1.741/2.290 episódios, menos que auditoria-primeiro/guloso 2.098/2.290; 1.546 hipóteses e 1.744 pares inconclusivos. Não dominou custo médio, obteve menos configurações corretas que auditoria primeiro, e empatou no número de pares corretos com guloso no teste. A decisão de priorizar hipóteses é arquitetural e não universalmente ótima para outros objetivos.

**Contraprovas:** fora de cotas, vetor coerente com outro par de conteúdo distinto provocou 9/12 falsas hipóteses e 5/12 pares falsos em cada divisão, outras respostas inconclusivas para esses alvos. Adulterando somente auditorias fora das premissas, 6/8 falsas configurações e 5/8 falsos pares em cada divisão; zero falsas hipóteses nas oito contraprovas. Isso não protege conteúdo em todo ataque possível. A validade de previsões/auditoria e cobertura do par verdadeiro são pressupostos não verificados.

**Verificação e decisão:** 1.458/1.458 testes (1.397 anteriores + 53 unitários + 8 CLI); atualização apenas das expectativas da versão em testes CLI anteriores, E-037 sem mudança. Corpus, seis exemplos e nove relatórios reproduzidos byte a byte, 16 arquivos; detalhes compactados sem perda e relatório principal inalterado. Todas as metas finitas condicionais satisfeitas; manter módulo consultivo. Não adquirir evidência automaticamente nem promover a factual/linguagem livre.

**Próximo E-039 (0.2.19):** contestar cobertura de contrato; modelar explicitamente unknown/fora da família, sondas de falsificação e recusa, contrastar dados representáveis e não representáveis. Investigar fronteiras de impossibilidade de separar vetores iguais. Não assumir que desconhecido é uma hipótese concreta verificada.

### 7.2.39 Experimento E-039 — Contestação de cobertura (30/12/2026)

**Protocolo:** [prefixado](../data/open_probe_v1/PROTOCOL.md). Pares internos mantidos sob E-038; alternativas externas 1–8 com pelo menos uma coordenada desconhecida e mapa de respostas efetivamente observáveis 0/1/null. Não são hipóteses aprendidas, não pressupõem probabilidades, cotas internas ou completude. Padrão irrestrito legítimo, mas obstrui aceitação interna garantida. E-038 congelado (blob Git cd7e99c7c6362aa2d39260ded988ac7b52934d59). Incluir controles e=0 e falíveis antes de executar avaliação, para testar garantias positivas e impossibilidades.

**Implementação:** `src/athenas_zero/open_probe.py` utiliza compilador E-038 e filtra palavras externas de padrões ternários. União externa única para decisão, IDs de padrões preservados para diagnóstico; não alternar respostas entre padrões. Minimax (ambiguidade de cobertura, hipóteses internas, pares internos), custo mínimo garantido separado para cobertura/conteúdo-ou-fora/par-ou-fora. Aceitar só par interno único com externos excluídos; fora exclusivo contesta internos sob envelope, não identifica identidade externa. CLI `plan-open-probe` consultiva. Baselines E-038 fechado, guarda pós-hoc seguindo consultas E-038 e guarda gulosa de pior score imediato. Oráculo independente calcula diretamente discrepâncias e correspondência de respostas fixas; enumera árvores incluindo ramos unitários.

**Dados:** sementes 1618033/3162277, 48 contratos, 24 por divisão, seis famílias. 748 internos em cada divisão, 668 externos na calibração/494 no teste, 2.658 episódios por política, 10.632 trajetórias. Externos enumerados por anotação de identidade e palavra acessível, deduplicados por essa chave; internos por par/máscara admissível. Contrafactuais dependentes. [Corpus](../data/open_probe_v1/README.md), [relatório](../experiments/results/open_probe_v1.json), oito arquivos de episódios colunares sem perda.

| Política | Cal. internos corretos/748 | Cal. falsos aceites externos/668 | Cal. externos contestados/668 | Teste internos corretos/748 | Teste falsos aceites externos/494 | Teste externos contestados/494 | Custo teste |
|---|---:|---:|---:|---:|---:|---:|---:|
| E-038 fechado | 191 | 355 | 0 | 201 | 333 | 0 | 7891 |
| Guarda pós-hoc | 34 | 0 | 0 | 56 | 0 | 0 | 7891 |
| Guarda gulosa | 97 | 0 | 291 | 109 | 0 | 226 | 8662 |
| Guarda ótima | 97 | 0 | 310 | 110 | 0 | 248 | 8877 |

**Metas:** 24/24 contratos em cada divisão iguais ao oráculo, 1.444 históricos calibração e 1.419 teste; zero falsa aceitação/pair errada/contestação falsa ou perda da verdade admissível nas três guardas. E-038 fechado não representa externos, logo perde todos os externos por definição (668/494; corrigida a métrica inicialmente computada no envelope de referência para medir o estado do baseline, sem alterar política ou desfechos). Ótimo garantias dentro do orçamento: cobertura 336/336 cada divisão (10 contratos), conteúdo/fora 76/76 calibração (4 contratos), 92/92 teste (5); par/fora 60/60 em cada (3 contratos). 14/24 sem garantia matemática de cobertura, 18/24 sem garantia de conteúdo/par, mesmo sem limite de custo. Controles curinga 4/4 sem aceite conhecido em cada divisão. Pior score ótimo melhora contra guloso 6/24 em cada divisão, contra pós-hoc 14/24 cal., 12/24 teste; nunca pior no objetivo. Guarda ótima recusa 638 internos e 246 externos no teste; custo maior, cobertura interna menor que fechado. A opção por proteção contra aceites externos explicitamente declarados tem trade-off de cobertura e custo.

**Contraprova:** por base de orçamento alto, mundo desconhecido imitando palavra interna ideal não abrangida por padrões externos declarados: 5/9 falsos aceites em cada divisão, quatro recusas. Palavras observáveis iguais não se distinguem por sondas disponíveis; desconhecido irrestrito impede aceitação interna; padrões externos estreitos não abrangem toda realidade. Nenhuma verificação de completude, identidade do desconhecido ou verdade.

**Verificação e decisão:** 1.512/1.512 testes (1.458 anteriores + 46 novos unitários + 8 CLI); atualização de expectativas de versão nos testes CLI anteriores, E-038 inalterado. Corpus, seis exemplos e nove relatórios reproduzidos byte a byte, 16 arquivos. Metas finitas condicionais satisfeitas nas duas divisões; manter consultivo isolado, sem promoção factual/linguagem livre. Não interpretar 0 falsos aceites declarados como reconhecimento universal.

**Próximo E-040 (0.2.20):** expansão controlada do espaço de hipóteses por discrepância, propostas parciais e previsões testáveis em sondas não usadas para gerar candidatos. Testar critérios de generalização e recusa frente a memorização e guarda E-039 congelada, sem completar dados ausentes como fatos.

### 7.2.40 Experimento E-040 — Expansão controlada de hipóteses (30/12/2026)

**Protocolo:** [prefixado](../data/induction_v1/PROTOCOL.md). Hipóteses candidatas são bases XOR correções com até dois monômios de grau até dois em até quatro atributos binários. Família finita, domínio completo, partições discovery/validation/reserved pinadas. Preservar candidatos compatíveis com observações exatas de descoberta; validação só elimina propostas fixas. Testar generalização em reserved não observado pela API, sem promover unicidade a fato. E-039 congelado (blob Git 4b2f842c771c7d80dfb6be81f2711fc9189db831).

**Implementação:** `src/athenas_zero/induction.py`, CLI propose-correction e validate-correction. Deduplicar tabelas por hash com representações equivalentes; recompilar proposta integralmente somente de contrato/discovery e comparar objeto/pin, impedindo cherry-picking mesmo se pin recomputado. Validação parcial nunca declara unicidade apoiada; reservado excluído; consenso são previsões. Baselines mínimos esparsos e memorização pontual; E-039 com originais e externo irrestrito, não gera candidatos e não aceita par conhecido. Oráculo inverso de Möbius recupera coeficientes da diferença de tabelas e testa grau/esparsidade, comparando conjuntos discovery/validation sem enumerar monômios diretamente.

**Dados:** [corpus](../data/induction_v1/README.md), sementes 2645751/3316624, seis famílias 16 mundos cada, 96 por divisão (64 representáveis/32 fora). Duas bases afins, quatro atributos, 16 pontos; partições 4 discovery/3 validation/9 reserved. As quatro primeiras famílias representáveis por construção, remendo pontual e três inversões fora da gramática por coeficiente de grau quatro. Separar cases.json de references.json; avaliador fixa todas propostas antes de validar, lê referências só após validação. [Relatório](../experiments/results/induction_v1.json) e dois arquivos de episódios. Dados sintéticos dependem de gerador, não são amostra populacional.

| Política | Cal. verdade retida /64 | Cal. unicidades corretas/falsas (96) | Teste verdade retida /64 | Teste unicidades corretas/falsas (96) | Teste consenso reservado corretas/cobertas |
|---|---:|---:|---:|---:|---:|
| Memorização | 16 | 29/22 | 16 | 29/19 | 392/452 |
| Mínimo esparso | 48 | 37/13 | 43 | 35/9 | 409/442 |
| Família completa | 64 | 23/9 | 64 | 7/10 | 323/361 |

**Metas:** candidato/sobrevivente estruturado e mínimo coincidem 96/96 por divisão com oráculo inverso; 64/64 verdade representável preservada em cada divisão, zero falsas unicidades representáveis do completo. No teste completo: 7 corretas (6 novas), 57 ambíguas nos representáveis; fora da gramática 10 falsas, 11 refutadas, 11 ambíguas. Calibração: 23 corretas (20 novas), 41 ambíguas representáveis; fora nove falsas, dez refutadas, 13 ambíguas. Consenso reservado dentro da família 243/243 teste, 342/342 calibração; fora da família 80/118 teste, 80/124 calibração. Mínimo esparso perde 21 verdades representáveis no teste (quatro falsas unicidades dentro), 16 na calibração (três falsas dentro); memorização preserva 16/64 representáveis e 16/32 fora (remendo). E-039 curinga contesta bases em 76/96 teste, 77/96 calibração, zero aceites. Controle sem viés: 512 tabelas completam sete observações de 16 pontos.

**Resultados negativos e contraprovas:** desempenho de unicidade completa globalmente inferior a ambos baselines no teste; maior preservação não significa maior quantidade de conclusões corretas. Variação 23 para 7 unicidades corretas entre divisões; dez falsas unicidades fora da gramática no teste. Alterar apenas um ponto reserved produz mundo desconhecido coerente em descoberta/validação: falsa unicidade em 1/16 teste e 3/16 calibração; demais ambíguas. Inverter um ponto de validação fora de premissa de exatidão elimina verdade em 16/16 ambas divisões, três falsas unicidades no teste e seis na calibração. Pins não atestam que observações de validação são independentes/autênticas, nem comprovam cronologia de registro. Não generalizar à linguagem ou mundo.

**Verificação e decisão:** 1.571/1.571 testes (1.512 anteriores + 51 unitários + 8 CLI); expectativas de versão atualizadas, E-039 permanece inalterado. Dois arquivos de corpus, oito artefatos de exemplo e três relatórios reproduzidos byte a byte (13 arquivos). Metas matemáticas delimitadas cumpridas; não promover o método para conhecimento factual, transferência universal ou seleção automática de explicação. Preservar método completo consultivo, reportar que escolha de família e quantidade/posição de validação limitam conclusão.

**Próximo E-041 (0.2.21):** seleção prospectiva de pontos de validação sob orçamento, minimax ou guloso, proposta fixa; avaliar redução de ambiguidade por ordem de consulta sem leitura prévia dos valores. Manter auditoria cega e contraprovas fora da gramática, não readequar hipótese ao teste como se fosse confirmatório.

### 7.2.41 Experimento E-041 — Seleção prospectiva de validação (30/12/2026)

**Protocolo:** [prefixado](../data/validation_design_v1/PROTOCOL.md). Pergunta: selecionar observações sob orçamento reduz a ambiguidade garantida sem modificar hipóteses geradas? Comparar fixa (menor custo/ID), gulosa (redução imediata do pior resíduo por unidade de custo) e minimax exato (menor pior residual terminal no horizonte), sob mesmos custos e saldo. Em cada passo, eliminar apenas candidatos incompatíveis com observação realmente fornecida. E-040 congelado (blob Git b9abfba45ab86d68ceb4a5e30b6744eb53164a4a); representação por tabelas deduplicadas sem prior; minimax não maximiza número médio de acertos.

**Implementação e dados:** `src/athenas_zero/validation_design.py`, CLI `plan-validation`; pin de design vinculado ao contrato/proposta e transcript ao design; regenerar proposta completa de descoberta, reexecutar decisões a cada passo; rejeitar até transcript repinado que não obedeça à escolha comprometida, custos ou término. Tabelas em bitsets, cache finito por estado. Continuar testando singleton quando possível; nunca marcar unicidade apoiada E-040 antes de todos os pontos validation. Corpus [documentado](../data/validation_design_v1/README.md), sementes 4222221/5518943, 96 mundos por divisão, 64 representáveis/32 externos, quatro discovery, sete validation, cinco reserved, custos 1–5, budget 6. Oráculo inverso ANF para família e árvores exaustivas de conjuntos de tabelas independentes do bitset para política, escolhas, ramos e resíduo; referências lidas depois de todas as simulações. [Relatório](../experiments/results/validation_design_v1.json).

| Política | Cal. pior resíduo agregado | Cal. singleton correto/falso | Teste pior resíduo agregado | Teste resíduo real | Teste singleton correto/falso | Teste custo |
|---|---:|---:|---:|---:|---:|---:|
| Fixa | 297 | 18/10 | 343 | 258 | 13/10 | 480 |
| Gulosa | 244 | 21/13 | 275 | 217 | 19/7 | 510 |
| Minimax | 237 | 20/14 | 265 | 214 | 15/8 | 524 |
| Integral (fora do orçamento) | não medido | 64/5 | não medido | 78 | 59/5 | 1967 |

**Metas:** 96/96 mundos por divisão coincidem com oráculo em todas as três políticas, 64/64 verdade representável mantida por todas nas duas divisões, nenhum singleton errado dentro da família em observação exata, nenhum orçamento excedido, aquisição/promoção ou uso de reserved. Pior residual minimax estritamente melhor que fixa 53/96 teste, 47/96 calibração; melhor que gulosa 10/96 teste, 7/96 calibração, nunca pior na métrica. Soma de máximos condicionais não é resíduo real. No teste 289/281/275 consultas (fixa/gulosa/minimax), 65/64/67 ambíguos e 8/6/6 refutados; nenhuma validação integral por orçamento. Consenso reserved correto/coberto no teste 187/218, 217/245, 214/238 (de 480); dentro da família 147/147, 173/173, 165/165. Integral mostra limites de identificabilidade (7 ambíguos) e consome 1967 contra cap agregado 576, não concorrente em igualdade de custo.

**Resultados negativos:** minimax tem menor máximo residual mas menos singletons corretos que guloso no teste (15 vs 19), mais falsos (8 vs 7), maior custo (524 vs 510), e preserva menos previsões de consenso corretas representáveis (165 vs 173); não afirmar superioridade geral nem economia garantida. Contraprova coerente: alterar um bit reserved apenas em known_base gera singletons falsos 2/16 fixa, 1/16 gulosa e 1/16 minimax no teste (2/16 cada calibração). Ruído na primeira resposta solicitada elimina a verdade 16/16 em cada política e divisão, singletons falsos teste 3/16, 2/16, 1/16, calibração 4/16, 3/16, 2/16. Pins vinculam conteúdo, não certificam tempo, autenticidade, completude ou independência.

**Verificação e decisão:** 1.601/1.601 testes (1.571 anteriores + 24 novos unitários + 6 CLI); seis arquivos do corpus, dez exemplos/pins, três relatórios reproduzidos byte a byte (19 arquivos). E-040 intacto. Metas matemáticas condicionais cumpridas; manter as três estratégias consultivas separadas, sem eleição automática de hipótese, ingestão de fato ou aquisição externa. Não declarar transferência ao mundo real.

**Próximo E-042 (0.2.22):** validação de hipóteses comprometidas sob discrepâncias admissíveis e alternativas externas explícitas, mantendo dados cegos e oráculo independente; confrontar perda da verdade por erro único e falsa unicidade em mundo não representado. Comparar com E-041 congelado, registrar aumento de custo/recusa, não prometer verdade sob ruído arbitrário.

### 7.2.42 Experimento E-042 — Validação robusta sob cotas explícitas (30/12/2026)

**Protocolo:** [prefixado](../data/robust_validation_v1/PROTOCOL.md). Proposta estruturada completa E-040 com descoberta exata; E-041 congelado (blob Git 02f6fd8f52c8925afbb67ce34ef9d810824f5601; E-040 b9abfba45ab86d68ceb4a5e30b6744eb53164a4a). Aplicar cota separadamente a cada hipótese/padrão em observações validation; extremos 0–2, corpus cota 1. Padrões externos 0/1/null (null não consome cota) modelam respostas, não tabelas verdadeiras completas. Distinguir known_only, outside_only, ambiguous e inconsistent no envelope. Guarda singleton só se externo nenhum sobrevive e uma tabela interna vive, declaração externa não vazia; unicidade condicional adicionalmente exige todos validation. Minimax de escore lexicográfico (cobertura mista, contagem interna), nenhum pressuposto probabilístico.

**Implementação:** `src/athenas_zero/robust_validation.py`, CLI `plan-robust-validation`, bitmasks disjuntas por nível de discrepância, transição por máscara de match, curinga não consome cota, custo positivo e limite de oito pontos. Regenerar proposta de descoberta, reexecutar política inteira com design/transcript pinados, sem adquirir resposta. Consenso reserved suprimido quando externo sobrevivente. Oráculo inverso ANF para família e árvores exaustivas de pares (alternativa, folga) para política, sem bitsets do módulo; comparar decisões, discrepâncias, sobreviventes, ramos, pior escore e consenso. Testar E-041 exato minimax congelado, robusto fechado minimax, guarda robusta fixed e minimax. 

**Dados:** [corpus](../data/robust_validation_v1/README.md), sementes 6337941/7521967, 96 mundos por divisão (64 representáveis, 16 externos declarados e 16 não modelados); quatro discovery, sete validation, cinco reserved, custo 1–5, orçamento 8. Três padrões externos por mundo gerados de bases e domínio, sem consultar verdade escolhida; sorteio posterior de tabela externa para família declarada. Coincidência observável ideal externa 16/16 declarados e 2/16 não modelados teste (6/16 não modelados calibração). Propostas/designs vazios antes da leitura do simulador, respostas solicitadas uma a uma; referências completas lidas após todos os episódios. Estresse um erro inverte a primeira resposta adquirida de cada política (ponto pode variar; mesma quantidade de erros, não mesma trajetória). [Relatório](../experiments/results/robust_validation_v1.json).

| Política | Teste limpo: singleton certo/falso | Teste 1 erro: verdade retida /64 | Teste 1 erro: singleton certo/falso | Teste 1 erro: custo | Teste 1 erro: cobertura mista |
|---|---:|---:|---:|---:|---:|
| E-041 exato | 33/13 | 0 | 0/42 | 678 | 0 |
| Robusto fechado | 1/2 | 64 | 5/4 | 705 | 0 |
| Guarda fixa | 2/0 | 64 | 3/0 | 656 | 78 |
| Guarda minimax | 0/0 | 64 | 3/0 | 714 | 69 |

**Metas:** 192/192 mundos, decisões e sobreviventes iguais ao oráculo; as robustas preservam 64/64 verdades representáveis em cada divisão, clean e um erro, zero singleton errado representável e zero falsa cobertura outside_only sob cota; 16/16 externos declarados mantêm padrão admissível, sem singleton interno ou known_only; nenhum custo excedido, aquisição, uso de reservado ou promoção. Guarda minimax pior escore estritamente melhor que fixa em 65/96 teste, 54/96 calibração, nunca pior. Soma de piores escores por mundo no teste (95,532) vs (96,641) guarda fixa, não frequência observada. No teste com um erro: 24 known_only (21 representáveis/3 externos não modelados), 2 outside_only (declarados), 69 ambíguos, 1 inconsistente. Com guarda curinga total 16/16 ambíguos em ambos conjuntos, zero singleton ou cobertura known_only. Nenhuma validação integral nas trajetórias com orçamento; singleton é diagnóstico parcial. Calibração com 1 erro: exato 0/64, 0/37; fechado 64/64, 6/5; guarda fixa 64/64, 6/0; guarda minimax 64/64, 4/0 (retenção representável, singleton correto/falso).

**Resultados negativos:** o custo da robustez é menor discriminação e mais recusas. Limpo, guarda minimax não produz singleton correto no teste (exato 33), apesar de preservar todas as verdades representáveis. No teste de um erro, 3/96 corretos e 0 falsos singletons da guarda não são garantia universal: 3/16 não modelados erroneamente conhecidos como cobertura known_only (4/16 limpo), ainda ambíguos entre internas. Consenso reservado da guarda minimax 41/45 correto/coberto de 480 sob erro (13/19 limpo); 4 previsões erradas fora da família mesmo sem singleton errado. Duas inversões em known_base: verdade excluída 16/16 em todas as políticas e divisões; no teste guarda fixa 4 outside_only falsos e minimax 12 coberturas mistas (nenhum singleton falso). Contraprova coerente pós-hoc (bit reserved invertido): 7/16 falsos singletons exato em cada divisão, 0/16 robustas por ambiguidade na amostra. Teste unitário construtivo: base constante zero, padrão externo constante um, descoberta e validação zero, cota 1 e todos pontos observados; altera-se só um reserved impossível na família, transcript idêntico, unicidade condicional interna errada para mundo alterado. Portanto, não extrapolar zero falso singleton empírico a desconhecido irrestrito. A guarda não verifica limite de erros, completude, autenticidade/cronologia ou independência; descoberta exata permanece premissa.

**Verificação e decisão:** 1.633/1.633 testes (1.601 anteriores + 26 unitários + 6 CLI), E-040/E-041 inalterados; seis arquivos do corpus, dez artefatos de exemplo e treze relatórios reproduzidos byte a byte (29 arquivos). Metas condicionais cumpridas. Manter pesquisa consultiva, sem alteração automática de base de fatos, escolha factual ou aquisição externa.

**Próximo E-043 (0.2.23):** robustez desde descoberta com cotas separadas e propostas intactas, comparando E-040/E-042 congelados; medir custo extra de manter famílias e detectar influência de erros na descoberta, sem usar validação para reconstruir a proposta retroativamente.

### 7.2.43 Experimento E-043 — Robustez da descoberta e da validação (30/12/2026)

**Protocolo:** [prefixado](../data/joint_induction_v1/PROTOCOL.md). Separar cota de descoberta (e_D) da cota de validação (e_V), inteiros 0–2. Enumerar família E-040 inteira antes de filtrar por d_D<=e_D; guardar d_D de todas admitidas (não escolher mínimo) e proposta integral pinada. Regerar proposta/pin e replay do design na validação; começar contador d_V em zero e exigir d_V<=e_V independentemente de d_D. Não somar ou transferir tolerâncias. Externos são projeções validation e não filtrados por discovery, pois não há modelo dela; guarda conservadora. Cotas, pins, completude e autenticidade não verificados. E-040 e E-042 congelados (blobs Git b9abfba45ab86d68ceb4a5e30b6744eb53164a4a e 4f4208d3f864a0eb68852cd3608e881478414304).

**Implementação:** `src/athenas_zero/joint_induction.py`, CLI `propose-robust-correction` e `plan-joint-robust-validation`; reusar construtor da família E-040 e motor de máscaras/planejamento E-042 sem modificar seus módulos. Política bounded_discovery, proposta robust_correction_proposal, design robust_validation_design vinculado à nova proposta. Rejeitar alterações de contagens/tabelas/subconjuntos, política, papéis e replay divergente mesmo com novo pin. Consenso reserved suprimido com externo; singleton sob envelope exige nenhum externo vivo e unicidade condicional exige todos validation além de declaração externa. Oráculo independente inversa ANF de toda família e filtragem de Hamming, pares explícitos de folga de validation e árvore de decisão E-042. Zero promoção.

**Dados:** [corpus](../data/joint_induction_v1/README.md), sementes 8341201/9534103; 192 mundos, cada divisão 64 representáveis/16 declarados/16 não modelados. Quatro discovery, sete validation, cinco reserved; três padrões externos gerados independentemente da verdade escolhida, um curinga parcial; custo 1–5, orçamento 8. Em cada mundo simular primeira inversão discovery por ID, primeira resposta validation adquirida (ponto pode diferir por política), ambos ou nenhum. Quatro políticas all minimax e mesma guarda, baseline E-040+E-042 e_V=0/1, E-043 e_D=1 e_V=0/1. Propostas/designs iniciais fixados antes do simulador; toda trajetória antes de referências. 3.072 trajetórias fatoriais e 96 de estresse, 3.168 total; oráculo conferiu 7.018 decisões/estados na calibração e 7.004 no teste (14.022). [Relatório](../experiments/results/joint_induction_v1.json).

| Estratégia (e_D/e_V) | Teste limpo: retidas /64 | Só erro discovery | Só erro validation | Erro em ambas | Ambas: singleton certo/falso |
|---|---:|---:|---:|---:|---:|
| Exata (0/0) | 64 | 0 | 0 | 0 | 0/25 |
| Só validação (0/1) | 64 | 0 | 64 | 0 | 0/1 |
| Só descoberta (1/0) | 64 | 64 | 0 | 0 | 0/4 |
| Conjunta (1/1) | 64 | 64 | 64 | 64 | 0/0 |

**Metas:** 192/192 mundos iguais ao oráculo, com propostas, d_D, d_V, ramos, sobreviventes, escolhas, custo e estados; para ambos erros 128/128 verdades preservadas pela conjunta e 0/128 pelas outras; sob cotas admissíveis nenhuma falsa unicidade representável ou falsa cobertura outside_only, todos externos com padrão ideal admitido preservados sob cota validation, 16/16 declarados por divisão. 4/16 não modelados correspondem à projeção externa ideal em cada divisão, não identidade factual. Sem uso de reservado, aquisição ou promoção. 16/16 conhecidos sob duas inversões discovery perderam a verdade antes de validar; 16/16 com duas validation a perderam apesar de descoberta limpa e folga não usada, em ambas divisões. Curinga total: 16/16 mistos, 0 conhecidos exclusivos em ambas.

| Estratégia | Teste ambas: total propostas | Internas sobreviventes | Cobertura conhecida/mista/externa/inconsistente | Custo | Consenso reservado certo/coberto (de 480) |
|---|---:|---:|---:|---:|---:|
| Exata | 878 | 105 | 49/14/11/22 | 702 | 111/176 |
| Só validação | 878 | 391 | 16/76/4/0 | 723 | 19/31 |
| Só descoberta | 4053 | 473 | 67/24/1/4 | 720 | 52/75 |
| Conjunta | 4053 | 1766 | 14/82/0/0 | 733 | 0/0 |

**Resultados negativos:** proteção conjunta preserva verdade, não a identifica. No teste, zero singleton correto/falso em todos quatro cenários; nem consenso reservado nos cenários limpo/ambos, e 82/96 coberturas mistas sob ambos erros. Em clean, exata tem 24 singletons corretos/4 falsos; conjunta amplia propostas 1.033 para 4.232 e termina com 1.863 internas (exata 161), 86 mistos. Nenhuma validação integral no corpus, singleton é diagnóstico parcial. Calibração conjunta sob ambos erros 4.033 propostas, 1.669 internas, 71 mistos, 1/1 consenso certo/coberto, zero singleton. Teste conjunto sob ambos erros: 3/16 externos não modelados conhecidos exclusivos por erro de cobertura (sem singleton); calibração 5/16. Contraprova alteração reserved em known_base clean: exata 1/16 falsos singletons em ambas divisões; demais zero por ambiguidade, não prova cobertura universal (contraexemplo construtivo E-042 permanece). A cota é pressuposto, não inferida de dados; padrões externos não interrogam discovery. Proteger ambas fases aumenta custo/resíduo; estratégia não é solução de identificação geral.

**Verificação e decisão:** 1.668/1.668 testes (1.633 anteriores + 28 unitários + 7 CLI); seis arquivos de corpus, doze artefatos de exemplo, treze relatórios reproduzidos byte a byte (31 arquivos). E-040/E-041/E-042 intactos. Metas finitas de conservação e separação alcançadas, manter consultivo, sem promoção a fatos ou conclusão única automática.

**Próximo E-044 (0.2.24):** desenho ativo de descoberta em família integral, comparar seleção fixa/minimax antes de fixar proposta, com orçamento/cotas separados e auditoria cega. Testar redução de resíduo e não apenas aumento de cobertura de propostas. Desconhecido e ruído fora do contrato continuam limites explícitos.


### 7.2.44 Experimento E-044 — Desenho ativo da descoberta (31/12/2026)

**Protocolo:** [prefixado](../data/active_discovery_v1/PROTOCOL.md). Antes de observar, enumerar toda a gramática E-040 e fixar contrato, custos, orçamento e cota da descoberta. Comparar ordem fixa (menor custo, depois ID) com minimax (minimiza o pior número de tabelas internas sobreviventes ao término, desempate pelo pior resíduo imediato, custo e ID). Orçamento 8 e cota 1 em cada fase. A proposta só existe ao término por exaustão, incompatibilidade ou saldo insuficiente; registra todos os candidatos sobreviventes e desacordos, separando pontos discovery ainda não observados. Validar com nova cota e novo saldo; não transferir folga nem reclassificar pontos. Reexecutar política de ambas as fases; commit e pins vinculam conteúdo, não autenticam cronologia, independência ou verdade. E-040/E-041/E-042/E-043 preservados.

**Implementação:** `src/athenas_zero/active_discovery.py`, CLI `plan-active-discovery` e `plan-active-discovery-validation`. Reutilização do motor de máscaras E-042 sem modificar aquele módulo. A descoberta não declara cobertura externa; na validação, padrões externos declarados são preservados independentemente do histórico de descoberta. Oráculo independente enumera correções por inversão ANF e usa pares explícitos (ID, erros restantes), Hamming direto e árvore de decisão. Não usa as máscaras do planejador.

**Dados:** sementes 8442026/9442026, 24 mundos de calibração (18 representáveis) e 32 de teste (24 representáveis), duas bases, seis pontos discovery, seis validation e quatro reserved, custos 1–5. Contratos e custos gerados antes da verdade, dados de resposta separados de referências completas, consultadas após trajetórias; guarda externa curinga total deliberadamente conservadora. Duas políticas de descoberta, mesma validação minimax, quatro cenários: limpo, erro discovery, erro validation, ambos (inversão na primeira resposta adquirida em cada fase; pontos podem variar por política). 448 trajetórias, 3.995 verificações de decisões/estados (1.679 calibração, 2.316 teste). [Relatório](../experiments/results/active_discovery_v1.json).

| Teste, erro nas duas fases | Fixa | Minimax |
|---|---:|---:|
| Verdades representáveis retidas ao final | 24/24 | 24/24 |
| Resíduo de descoberta (soma observada, 32 mundos) | 1.927 | 1.895 |
| Resíduo interno após validação | 775 | 743 |
| Custo de descoberta agregado | 212 | 239 |
| Custo de validação agregado | 236 | 229 |
| Cobertura mista | 32/32 | 32/32 |
| Singleton sob envelope | 0 | 0 |

**Pior caso prospectivo:** minimax nunca pior, estritamente melhor em 23/32 teste e 11/24 calibração, soma de piores resíduos 2.059 contra 2.306 no teste (redução de 10,71%) e 1.758 contra 1.836 na calibração. Não são frequências observadas nem probabilidades. Sob ambos erros, resíduo de descoberta observado menor/igual/maior em 15/10/7 mundos de teste (7/15/2 calibração). No teste limpo, 2.068 vs 1.916 resíduos observados (14 menores, 12 iguais, 6 maiores); na calibração limpa minimax teve 1.677 vs 1.659. Portanto não há dominância em cada mundo observado. Custo cresce na descoberta; a otimização não minimiza custo observado.

**Limitações e decisão:** 24/24 verdades representáveis de teste e 18/18 calibração sobreviveram para cada política e cada combinação. Todas as trajetórias mistas e nenhum singleton, incluindo não modelados, porque o curinga total permanece; não demonstra identificação externa nem interna. Dois erros podem eliminar a verdade (teste unitário), e um mundo que difere só em reserved é indistinguível sem cobertura da família. Nenhuma aquisição, uso de resultados reserved, validação empírica da cota ou promoção. Metas condicionais do E-044 alcançadas; manter consultivo.

**Verificação:** 1.690 testes (1.668 anteriores + 22 métodos novos, incluindo exercícios de CLI e árvore de todos históricos em contrato pequeno). Seis arquivos de corpus, 14 artefatos de exemplo/pins e um relatório reproduzíveis pelo procedimento abaixo (21 arquivos). Comandos: `PYTHONPATH=src python data/active_discovery_v1/build_corpus.py`, `PYTHONPATH=src python data/active_discovery_v1/build_example.py`, `PYTHONPATH=src python experiments/evaluate_active_discovery.py`, `PYTHONPATH=src python -m unittest discover -s tests`.

**Próximo E-045 (0.2.25):** testar guarda externa prospectiva na própria descoberta, com padrões parciais e cotas separadas, comparando o curinga total com guardas discriminativas prefixadas. Medir perda de cobertura e custo de discriminação; preservar contraprovas de mundos não modelados. Não tratar eliminação de padrões declarados como prova de que a família é completa.


### 7.2.45 Experimento E-045 — Guarda externa prospectiva em duas fases (31/12/2026)

**Protocolo:** [prefixado](../data/guarded_discovery_v1/PROTOCOL.md). O contrato fixa a família E-040. Um único design vincula estratégia, custos, orçamento e cota de cada fase, mais 1–8 padrões externos parciais com IDs estáveis ext_ e projeções discovery/validation. Nenhum ponto reserved é permitido no padrão. A descoberta filtra internas e externas por discrepância d_D. A proposta terminal registra seus IDs e distâncias sem escolher subconjunto; a validação reexecuta toda a descoberta, transporta apenas os IDs admitidos e inicia d_V=0 com saldo independente. Não é suficiente que algum padrão explique D e outro diferente explique V. Cota não usada não passa entre fases. Pins não certificam cronologia ou cobertura.

**Implementação:** `src/athenas_zero/guarded_discovery.py`, CLI `plan-guarded-discovery` e `plan-guarded-discovery-validation`; reusa replay E-044 e motor E-042 sem modificá-los. Validação ligada por digest derivado do design conjunto e da proposta. Padrões eliminados não reaparecem mesmo com cota maior na validação. Singleton sob envelope é diagnóstico; unique_supported_conditionally exige ambas as fases completas e ausência de externo vivo. Nenhuma promoção.

**Dados e confronto:** 16 mundos calibração (8 representáveis, 4 externos declarados, 4 não modelados), 24 teste (12, 6, 6), sementes 8452026/9452026. Custos 1–5, orçamentos 8/8, cotas 1/1. Contratos, custos e três padrões (um null em cada fase por padrão) prefixados antes da escolha da verdade. Comparação entre curinga total, mesmas guardas mas D todo null, e guarda conjunta parcial. Todas minimax. Quatro cenários fatoriais de primeira inversão causal em cada fase. 480 trajetórias, 4.096 verificações de decisões/estados (1.625 calibração, 2.471 teste), oráculo E-044 por inversão ANF e árvore de pares explícitos, distância independente. Respostas solicitadas uma a uma, referências após trajetórias. [Relatório](../experiments/results/guarded_discovery_v1.json).

| Teste (24 mundos, erro nas duas fases) | Curinga total | Só validação | Guarda conjunta |
|---|---:|---:|---:|
| Verdades internas retidas | 12/12 | 12/12 | 12/12 |
| Externas declaradas retidas | 6/6 | 6/6 | 6/6 |
| Cobertura mista final | 24 | 23 | 18 |
| Conhecido exclusivo sob envelope | 0 | 1 | 6 |
| Não modelados erroneamente known_only | 0/6 | 0/6 | 4/6 |
| Resíduo interno final | 635 | 640 | 620 |
| Custo D / V | 175 / 179 | 175 / 179 | 173 / 175 |
| Singletons | 0 | 0 | 0 |

**Resultado negativo central:** reduzir ambiguidade declarada não é melhorar cobertura real. A guarda conjunta produz 6 conhecidos exclusivos, quatro deles externos não modelados; o curinga total não produz esse erro, mas não discrimina. Na calibração com ambos erros, falsa cobertura known_only 2/4 conjunta, 1/4 só validação e 0/4 curinga. Resíduo interno conjunto 477 vs 461 no curinga, pior apesar de menos mistos. No teste limpo, conjunta 16 mistos, 8 conhecidos exclusivos, 3/6 não modelados conhecidos exclusivos, resíduo 646 vs 624 curinga. Em cada estratégia e cenário, 12/12 representáveis teste e 8/8 calibração conservados; padrões de verdade externa declarada 6/6 e 4/4 conservados, nenhuma falsa cobertura exclusiva para classes representadas no envelope. Todos episódios sem singleton; nenhum outside_only ou inconsistente nessa amostra. Isso não é garantia geral: testes construtivos mostram externo sobreviver sem interna, impossibilidade da união de IDs de fases diferentes, contraprova de mundo alterado apenas em reserved, e perda possível sob cotas violadas.

**Decisão:** metas de consistência e conservação condicional atingidas; **não aprovar a guarda discriminativa como verificador factual**, pois houve perda de cobertura para desconhecidos. O módulo expõe o diagnóstico relativo à família e mantém outside_coverage_verified=false e hypothesis_truth_verified=false. Nenhuma aquisição, uso de observações reserved ou promoção; preservar E-040 a E-044. 1.712 testes (1.690 anteriores + 22 novos métodos, inclusive CLI), 21 artefatos experimentais reproduzidos (seis corpus, 14 exemplos/pins, um relatório).

**Próximo E-046 (0.2.26):** separar identificação condicional do envelope de aceitação científica em mundo aberto; acrescentar uma contestação residual explícita e comparar regras de abstenção prospectivas (sem inventar probabilidades de desconhecidos). Medir cobertura/risco seletivo em casos não modelados, preservar evidência negativa e evitar converter known_only em certeza.


### 7.2.46 Experimento E-046 — Contestação residual e abstenção seletiva (31/12/2026)

**Protocolo:** [prefixado](../data/residual_abstention_v1/PROTOCOL.md). Universo declarado U = todas as tabelas booleanas definidas em 4, 8 ou 16 pontos (16, 256 ou 65.536 tabelas). C são as compatíveis com as duas cotas separadas nos pontos efetivamente observados: discrepância D ≤ e_D e V ≤ e_V. Partição disjunta de C: internas em F; externas a F que completam exatamente algum padrão externo (bits null são livres); resto residual R. Remover duplicatas/interpretar padrões sobrepostos uma única vez. Não confundir compatibilidade sob ruído com pertencer à estrutura declarada do padrão. A prova condicional é simples: se a verdade está em U e respeita as cotas, pertence a C. Se R vazio e não há padrão externo vivo, uma tabela compatível externa declarada é impossível (ela faria o padrão correspondente sobreviver). Logo C está contido em F. Isso é pertença condicional, não uma hipótese única e não autentica U, cotas ou medições.

**Implementação:** `src/athenas_zero/residual_abstention.py`, CLI `assess-residual-abstention`; replay E-045 intacto, política vinculada ao design por pin. Máscaras inteiras e popcount de Hamming para varrer todas as tabelas. Resultado inclui contagens disjuntas, primeiro contramodelo residual canônico (tabela sintética), pin, consenso reserved sobre todas as tabelas compatíveis, motivos de abstenção. Não observar reserved. Três regras prefixadas na mesma trajetória terminal: envelope_only aceita known_only; complete_envelope exige também completude das duas fases; residual_guarded exige zero residuais compatíveis. Todas aguardam se o replay recomenda uma nova observação; todas têm scientific_acceptance=false. Critério comparativo é aceitar pertença à família, não verdade única. Não inferir probabilidades de tabelas.

**Corpus:** 60 mundos (24 calibração, 36 teste), sementes 8462026/9462026; cada estrato 2/3/4 features tem 8/12 mundos por divisão, metade interna, 1/4 declarados, 1/4 não modelados. Estrato 2 limpo, cotas 0/0, orçamento completo 1/2, positivo/negativo de controle. Estratos 3/4 cotas 1/1, orçamento 8/8, custo 1–5, quatro cenários de inversão causal inicial. Contratos e padrões gerados antes da verdade; políticas prefixadas antes de obter respostas. 72/108 trajetórias calibração/teste, 216/324 avaliações das três regras; referência após todas trajetórias. Oráculo independente: inversão ANF para família, completamentos de pontos não observados e combinações explícitas de inversões em cada partição; compara contagens, classe, testemunha canônica e consenso em cada avaliação. [Relatório](../experiments/results/residual_abstention_v1.json).

| Teste (108 trajetórias) | Envelope exclusivo | Envelope completo | Guarda residual |
|---|---:|---:|---:|
| Aceitações / corretas / falsas | 25 / 13 / 12 | 7 / 5 / 2 | 3 / 3 / 0 |
| Abstenções | 83 | 101 | 105 |
| Cobertura observada (aceitas/total) | 23,15% | 6,48% | 2,78% |
| Risco seletivo (falsas/aceitas) | 48,00% | 28,57% | 0/3 |
| Falso aceito entre 27 episódios não modelados | 12 | 2 | 0 |

**Resultados negativos:** guarda residual aceita 3/12 no estrato pequeno limpo e **nenhum** dos 48+48 episódios nos estratos 3/4. Nesses estratos risco seletivo indefinido (não houve aceitações), não zero estimado. Na calibração envelope-only 16 aceitações/5 falsas; completos 4/0 e residual 4/0, ambos aceitam exclusivamente no controle pequeno. No teste, até a regra completo falha em 2/12 episódios do estrato pequeno, pois reserved não é observação. Contraexemplo construtivo: família constante zero, observações 000, reservado livre; alterá-lo produz uma tabela residual compatível e refuta pertença. Controle positivo: gramática admite ambas as completudes de reserved, portanto pertença condicional sem singleton. Cota violada pode tornar conclusão condicional incorreta (teste unitário). A amostra contém múltiplas trajetórias por mundo, não tentativas independentes; risco seletivo não é probabilidade real nem garantia empírica geral. O procedimento é exponencial no número de pontos; não escala automaticamente e não contempla fenômenos fora do universo binário. O exemplo sintético fixo tem cobertura known_only mas 16.341 residuais de 16.384 compatíveis.

**Decisão:** metas finitas de igualdade e conservação atingidas; não promover. A abstenção evita a falsa aceitação dos não modelados **sob o universo/cotas**, mas o custo de cobertura é alto. Não substituir conhecimento factual nem E-045. 1.731 testes (1.712 anteriores + 19 novos métodos, inclusive CLI), 23 artefatos reproduzidos (seis corpus, 16 exemplos/pins, um relatório).

**Próximo E-047 (0.2.27):** investigar planejamento prospectivo orientado à redução dos contramodelos residuais, em comparação com o escore de cobertura do envelope; manter pontos reserved fora da decisão, medir orçamento/abstenção/risco e não relaxar a regra para obter mais aceitações. A exaustão finita E-046 permanece como oráculo; não extrapolar para o mundo aberto.


### 7.2.47 Experimento E-047 — Planejamento ativo contra contramodelos (31/12/2026)

**Hipótese:** a seleção minimax que considera tabelas externas e residuais, em vez de somente o envelope, reduz o pior escore de ambiguidade sob orçamento fixo, sem relaxar a guarda E-046.

**Método:** proposta E-045 reproduzida antes de qualquer validação; política de escolha fixada por digest; ligação derivada à proposta e ao transcript de descoberta; cotas D/V separadas; dois modos (envelope_minimax e countermodel_minimax), mesma descoberta e orçamento. Exploração exata do universo finito das tabelas booleanas, com classificação por discrepâncias. O oráculo independente usa enumeração direta e reconstrução ANF, verifica cada estado e estratégia; referência consultada somente após as trajetórias. Corpus e protocolo: [E-047](../data/countermodel_planning_v1/PROTOCOL.md). [Relatório integral](../experiments/results/countermodel_planning_v1.json).

| Métrica | Calibração (36 pares) | Teste (72 pares) |
|---|---:|---:|
| Escore lexicográfico pior estritamente melhor | 10 | 26 |
| Componente externo pior estritamente menor | 8 | 24 |
| Soma do componente externo pior (envelope → contramodelo) | 175.992 → 163.718 | 438.547 → 370.143 |
| Soma do residual observado | 168.761 → 162.589 | 403.429 → 367.861 |
| Custo de validação total | 226 → 224 | 465 → 476 |
| Aceites corretos (ambos os modos) | 1 | 3 |
| Aceites falsos (ambos) | 0 | 0 |

**Interpretação:** o pior escore lexicográfico não piorou em nenhum par, mas o residual observado piorou em 8/72 casos de teste (10 melhoraram, 54 empataram). A redução agregada de contagens não é uma probabilidade. Zero falso aceite observado não equivale a risco zero; ambos se abstiveram em 69/72 e não aceitaram nos estratos maiores. A hipótese sobre o objetivo de planejamento é sustentada neste corpus; a melhoria de cobertura não foi demonstrada. Não promover a conhecimento factual, memória operacional ou linguagem livre. As cotas são premissas e o universo é finito.

**Reprodutibilidade:** 1.751 testes locais aprovados; 25 artefatos gerados novamente com hashes idênticos, 36 mundos, 108 pares, 216 trajetórias e 858 verificações por oráculo.

**Próximo passo E-048 / 0.2.28:** medir identificabilidade estrutural e custo mínimo de evidência antes da aquisição; verificar se o pertencimento pode ser distinguido mesmo com observações admissíveis máximas e cotas fixadas. Não reduzir a guarda nem usar respostas reservadas na seleção.


### 7.2.48 Experimento E-048 — Identificabilidade estrutural e custo de evidência (31/12/2026)

**Hipótese:** parte da abstenção observada nas etapas E-046/E-047 resulta da estrutura do problema, e não somente da escolha da próxima observação. A análise prospectiva pode certificar quando nenhum subconjunto V produzirá positivo guardado e calcular, quando houver possibilidade, o custo mínimo de evidência.

**Método:** replay terminal E-045; contrato, desenho, histórico D e proposta com pins. Universo de tabelas admitidas em D; cotas independentes. Enumerar todos os subconjuntos de V e respostas hipotéticas; custo mínimo existencial de uma resposta positiva guardada; custos fixos e adaptativos minimax de distinção universal de classes com e sem guarda positiva. Custos mínimos fixos por candidato, para todas as respostas compatíveis dentro da cota V; apresentar testemunha de palavra V completa partilhada. A aquisição virtual permite parada antecipada e não substitui a política E-047. O oráculo independente enumera tabelas com inversão ANF, projeta uniões das extensões completas de cada palavra V e verifica as métricas e testemunhas. Usar somente D, sem consultar respostas V ou referência de verdade. [Protocolo](../data/structural_identifiability_v1/PROTOCOL.md) · [Relatório](../experiments/results/structural_identifiability_v1.json).

| Indicador | Calibração (20) | Teste (40) |
|---|---:|---:|
| Positivo guardado possível no orçamento | 4 | 8 |
| Positivo guardado impossível mesmo com toda V | 16 | 32 |
| Positivo exige orçamento adicional | 0 | 0 |
| Palavra V completa de classe mista | 20 | 40 |
| Distinção universal possível | 0 | 0 |
| Instâncias de candidatos após D | 767 | 1706 |
| Instâncias robustamente certificáveis por conjunto fixo no orçamento | 12 | 28 |
| Estados hipotéticos enumerados por ambos os métodos | 6084 | 12168 |

**Interpretação:** nos oito históricos de teste com positivo possível, o menor custo existencial foi 1 ou 2. Nos estratos maiores, 32/32 históricos não admitem positivo guardado. Mesmo os favoráveis têm uma palavra V completa ambígua, de modo que não existe estratégia que garanta distinguir a classe em todos os resultados admissíveis. Não houve casos de custo adicional no corpus; testes adversariais demonstram que esse estado e a distinção universal com custo positivo podem ocorrer. Nenhuma resposta foi adquirida, nenhuma aceitação científica foi executada; não confundir viabilidade com cobertura de conclusões.

**Limitações:** universo finito de tabelas com no máximo 16 pontos, cotas assumidas, históricos do mesmo mundo correlacionados. Custos virtuais permitem parada antecipada, não são garantias do E-047. Certificados individuais não pressupõem conhecimento da verdade. A ausência de testemunha de guarda bloqueada neste corpus não implica ausência geral (demonstrada nos testes).

**Verificação:** 1.773 testes locais, 27 artefatos gerados novamente com hashes idênticos. Não promover como substituto de inferência factual ou linguagem livre.

**Próximo passo E-049 / 0.2.29:** comparar prospectivamente desenhos experimentais discriminantes, com partições e custos fixados antes de adquirir evidência. Investigar quais desenhos eliminam ambiguidades estruturais ou melhoram a robustez; não reclassificar pontos reservados em contratos em execução nem utilizar resultados futuros.


### 7.2.49 Experimento E-049 — Desenho experimental discriminante (31/12/2026)

**Hipótese:** reorganizar prospectivamente descoberta e validação pode reduzir pares de alternativas confundíveis, sem alterar a gramática, cotas, orçamento, custo individual ou partição reservada. A distinção robusta pode continuar impossível por razões estruturais.

**Método:** contrato/desenho E-045 usados somente como modelos de novos experimentos, pins verificados, sem entrada de transcript, proposta ou resposta. Enumerar todas as repartições D/V preservando cardinalidades, reserva e custos. Ambas as fases usam agenda fixa menor custo/ID; não é comparação contra E-047. Par (g interno, h externo) confundível iff distâncias nas agendas D e V não excedem, separadamente, duas vezes as respectivas cotas. Contagem de pares via bola cartesiana e pares internos; guarda de padrões com wildcards; maximizar certificáveis robustos, minimizar pares, custo e ID. Oráculo independente usa inversão ANF, histograma de XOR projetado e enumeração de respostas compatíveis das agendas escolhida e original. [Protocolo](../data/discriminating_design_v1/PROTOCOL.md) · [Relatório](../experiments/results/discriminating_design_v1.json).

| Indicador | Calibração (12) | Teste (24) |
|---|---:|---:|
| Atribuições verificadas | 3.788 | 7.576 |
| Palavras compatíveis verificadas (duas agendas) | 2.134 | 3.324 |
| Contratos com melhora do objetivo científico | 7 | 14 |
| Contratos com redução apenas de custo | 1 | 0 |
| Pares confundíveis baseline → recomendado | 24.140.698 → 19.427.666 | 45.264.986 → 37.039.658 |
| Certificáveis robustos baseline → recomendado | 30 → 30 | 64 → 64 |
| Instâncias de candidatas | 798 | 1590 |
| Instâncias irredutivelmente ambíguas (mesma projeção visível) | 768 | 1526 |
| Soma de gastos virtuais | 103 → 124 | 225 → 249 |
| Contratos com distinção universal | 0 → 0 | 0 → 0 |

**Interpretação:** redução agregada de 19,52% em calibração e 18,17% em teste. No teste, 14/24 reduziram pares, dez empataram; a cobertura robusta não aumentou. A contagem 1.526/1.590 com completude externa de projeção observável idêntica prova teto de 64 certificáveis nesse conjunto de contratos, qualquer que seja a repartição D/V com R preservada. Ambas atingem o teto. Isso não representa taxa de acerto nem garantia de verdade; pares e instâncias são contagens em universos finitos e podem referir-se a tabelas semelhantes em contratos diferentes.

**Limitações:** custo agregado aumentou, apesar de respeitar orçamento de cada fase; o ótimo é relativo ao catálogo de atribuições e agenda fixa. Nenhuma resposta futura, de D/V/R ou referência de verdade foi usada. Um caso adversarial unitário demonstra melhoria real de certificados sob orçamento diferente (0 → 4), portanto a ausência de ganho no corpus não é impossibilidade geral. Não promover nem ativar experimento em curso.

**Verificação:** 1.795 testes aprovados, incluindo replay fixo E-045 e guarda E-046 em todas as respostas admissíveis de casos unitários; 23 artefatos reproduzidos por hash; 36 contratos, 11.364 atribuições e 5.458 palavras compatíveis checadas.

**Próximo passo E-050 / 0.2.30:** certificar requisitos mínimos de observabilidade e reserva em novos contratos independentes. Comparar quais partições reservadas prospectivas permitem separação, quais restrições tornam o objetivo impossível e quais custos mínimos seriam requeridos, sem mover pontos reservados ou usar respostas de qualquer experimento já iniciado.


### 7.2.50 Experimento E-050 — Requisitos mínimos de observabilidade e reserva (31/12/2026)

**Hipótese:** há requisitos exatos, anteriores aos resultados, para distinção universal de pertencimento no universo finito. A impossibilidade detectada em E-048/E-049 pode decorrer de coordenadas essenciais irremovíveis.

**Resultado teórico:** i é essencial se há tabela interna g cujo flip em i é externo. Como a família é invariante aos flips não essenciais, observar todas as essenciais em fases de cota zero é condição necessária e suficiente para separação universal da classe, nas agendas completas. Um padrão externo que admite tabela interna impede guarda universal; se todos os padrões são disjuntos da família, observação limpa das essenciais elimina as guardas. A reserva máxima estrutural é min(N-2, número de não essenciais) quando exige-se D e V não vazias. As duas cotas não são somadas. Não há garantia de identidade individual.

**Método:** contrato e desenho fonte como modelos, policy fixada com preços de pontos antes reservados, preços D/V preservados, mínimo de reserva >= original. Novo desenho independente apenas, sem resultados. Enumerar divisões das essenciais em fases limpas, adicionar apenas um não essencial em cada fase vazia; preços positivos asseguram ótimo nesse catálogo para todas as agendas completas. Classes pura e guardada, custos sem orçamento e com orçamento separado. Padrões projetados sem inventar valores. Oráculo independente reconstrói ANF e analisa fibras por coordenada; exclusão necessária de reserva/capacidade; restantes por enumeração de atribuições e Hamming direto. [Protocolo](../data/observability_requirements_v1/PROTOCOL.md) · [Relatório](../experiments/results/observability_requirements_v1.json).

| Resultado | Nativos calibração (12) | Nativos teste (24) | Sondas calibração (8) | Sondas teste (16) |
|---|---:|---:|---:|---:|
| Reserva incompatível | 12 | 24 | 1 | 2 |
| Cota/capacidade incompatível | 0 | 0 | 2 | 4 |
| Orçamento adicional necessário | 0 | 0 | 1 | 2 |
| Classe separável, guarda bloqueada | 0 | 0 | 2 | 4 |
| Desenho guardado viável | 0 | 0 | 2 | 4 |
| Coordenadas essenciais | 112/112 | 224/224 | 36/48 | 72/96 |

**Interpretação:** os 36 modelos nativos não admitem distinção universal com reserva não vazia, ainda que o orçamento fosse ilimitado e as cotas fossem zero. As sondas positivas testam viabilidade real no modelo: custos mínimos de 3 e 7, sem reduzir a reserva, e uma fase ruidosa pode observar exclusivamente coordenadas não essenciais. O caso de família completa tem zero essenciais, mas exige ao menos duas observações por convenção do protocolo; a guarda pode impedir certificação universal mesmo assim. As sondas não são amostra de prevalência. Não afirmar universalidade da impossibilidade para outras famílias nem que todos os resultados condicionais sejam inconclusivos.

**Verificação:** 1.817 testes aprovados, incluindo replay de toda resposta interna admissível em sondas guardadas; 60 modelos, 444 testemunhas de essencialidade, 45 exclusões analíticas, 17.820 atribuições verificadas por oráculo e 96 agendas mínimas; 35 artefatos regenerados com hashes idênticos. Nenhuma aquisição, promoção factual, alteração de contrato ativo ou verificação física das cotas e independência.

**Próximo passo E-051 / 0.2.31:** certificação de propriedades parciais invariantes no conjunto de tabelas compatíveis; medir o que pode ser sustentado sem decidir pertencimento integral, com contraexemplos e abstenção para cada propriedade, sem afrouxar a guarda E-046.


### 7.2.51 Experimento E-051 — Certificação de propriedades parciais invariantes (01/01/2027)

**Hipótese:** mesmo quando o pertencimento integral permanece inconclusivo, propriedades prefixadas podem ser sustentadas ou refutadas condicionalmente por unanimidade em todas as tabelas compatíveis, sem relaxar a guarda E-046/E-047.

**Método:** replay exato E-047 countermodel_minimax, mesma descoberta e validação. Policy E-051 com hashes do desenho/policy E-047, 1..64 predicados prefixados de valores, intervalos de contagem, paridade e implicação. Universo U completo pelas cotas D/V separadas; máscaras de verdade/falsidade, divisão internas/declaradas/residuais, testemunhas e hash do certificado terminal. Abstenção se dois valores possíveis ou universo vazio; diagnóstico sem certificado em prefixo pendente. Unanimidade interna é comparador diagnóstico, não aceitação operacional. Oráculo independente por ANF, Hamming direto e aritmética de predicados verificou contagens, testemunhas e certificados; referências só depois das trajetórias. [Protocolo](../data/partial_property_certification_v1/PROTOCOL.md) · [Relatório](../experiments/results/partial_property_certification_v1.json).

| Indicador dentro das cotas | Calibração (36 trajetórias) | Teste (72 trajetórias) |
|---|---:|---:|
| Consultas terminais | 1672 | 3344 |
| Conclusões por unanimidade interna | 489 | 1116 |
| Divergências da referência (internas) | 11 | 27 |
| Conclusões certificadas por universo completo | 341 | 778 |
| Divergências da referência (universo) | 0 | 0 |
| Unanimidades internas contestadas | 171 | 338 |
| Abstenções de propriedades (universo) | 1331 | 2566 |
| Abstenções de pertencimento com conclusão parcial | 30/34 | 63/69 |

**Estratos:** no teste, 174 conclusões no estrato n2, 218 em n3 e 386 em n4. Das 778 decisões, 407 sustentadas, 371 refutadas; 722 intervalos de contagem, 24 valores de ponto, 16 paridades, 16 implicações. A conclusão pode existir independentemente de unanimidade interna (23 na calibração, zero no teste). Não confundir ausência de decisão de pertencimento com ausência de informação condicional.

**Sondas fora das cotas:** 12 trajetórias de calibração e 24 de teste separadas; 11 violações efetivas na calibração e 24 no teste (uma sonda de calibração encerrou antes da violação); 25 divergências em 136 decisões no estrato de violação efetiva de calibração; 41 em 300 no teste. Isso explicita que a garantia exige verdade dentro de U. Não combinar sondas com teste primário nem alegar risco nulo geral. As propriedades são correlacionadas e não medem prevalência ou capacidade geral de linguagem.

**Verificação:** 1.840 testes aprovados, 36 mundos, 144 trajetórias, 6.504 consultas terminais mais 52 de prefixo verificadas; 39 artefatos reproduzidos com hashes idênticos. Nenhum resultado reserved usado pelo módulo, nenhum novo comportamento operacional ou aceitação de pertencimento. Certificação somente condicional; sem promoção factual.

**Próxima etapa E-052 / 0.2.32:** planejar observações de validação buscando identificar o maior conjunto de propriedades prefixadas sob orçamento, com análise minimax de ramos, comparação ao planejador E-047 e preservação da guarda e reserva. Avaliar custo, cobertura e abstenção sem decisões prematuras.


### 7.2.52 Experimento E-052 — Planejamento ativo orientado a propriedades (01/01/2027)

**Hipótese:** para catálogo pré-especificado, o minimax lexicográfico orientado à ambiguidade deve maximizar o piso de propriedades identificáveis diante dos ramos possíveis, sem mudar a regra terminal de pertencimento. Implementado property_validation_planning; política e binding próprios com hashes da proposta, desenho, E-047 e E-051. O score terminal é (não identificadas, externas à família, residuais, padrões externos, internas), minimizado no pior ramo; mesmos custos, cotas independentes, parada por orçamento/envelope, sem acesso a R. E-047 e E-051 compartilham replay/certificação, mantendo resultados anteriores idênticos; E-052 apenas altera recomendações consultivas. [Protocolo](../data/property_validation_planning_v1/PROTOCOL.md) · [Relatório](../experiments/results/property_validation_planning_v1.json).

| Indicador dentro das cotas | Calibração E-047 (36 pares) | Calibração E-052 | Teste E-047 (72 pares) | Teste E-052 |
|---|---:|---:|---:|---:|
| Consultas por método | 1684 | 1684 | 3368 | 3368 |
| Certificados terminais | 186 | 203 | 421 | 471 |
| Divergências da referência | 0 | 0 | 0 | 0 |
| Abstenções em propriedades | 1498 | 1481 | 2947 | 2897 |
| Observações V | 84 | 84 | 204 | 196 |
| Custo V | 225 | 224 | 470 | 481 |
| Soma dos pisos minimax de certificados | 159 | 178 | 340 | 396 |
| Aceitações de pertencimento | 0 | 0 | 0 | 0 |

**Resultados pareados:** teste, piso melhor em 32/72, igual em 40/72, nenhum inferior por construção e verificação exaustiva. Certificados realizados maiores em 23, iguais em 47, menores em 2; sequências distintas em 45. Desempenho por tamanho (n2, n3, n4): 104→130, 163→171, 154→170 certificados; custo 8→8, 234→233, 228→240. Custo agregado aumentou 11 unidades; portanto não houve dominância em custo. Na calibração, 10 melhores, 23 iguais, 3 piores; piso melhor em 15. Catálogo dirigido pode favorecer predicados relacionados; não tratar como fatos independentes nem inferir efeito geral.

**Sondas de premissas violadas:** 12 pares de calibração e 24 de teste, todos com violação efetiva de D. Calibração: divergências 14/85 (E-047), 20/103 (E-052); aceitações incorretas de pertencimento 0 e 1. Teste: 33/194 e 46/225; aceitações condicionais 1 e 3, das quais 1 e 2 incorretas. Não misturar com estrato primário. A mesma guarda não impede erro se a verdade não estiver em U.

**Verificação:** 1.861 testes passaram; 36 mundos, 144 pares (288 trajetórias de validação), 1.016 verificações de planejamento, 13.152 consultas terminais e 17.291 de prefixo (30.443). 63 artefatos novos reproduzidos com hashes idênticos e os 39 artefatos E-051 permaneceram idênticos após o refatoramento. O oráculo reconstrói máscaras por enumeração aritmética, discrepâncias por cubos e família por ANF; referências somente após trajetória. Nenhuma verificação de cronologia física, independência das medições ou verdade das premissas; nenhuma promoção.

**Próxima etapa E-053 / 0.2.33:** investigar fronteira prospectiva de custo e cobertura de propriedades, incluindo opções de parada explicitamente comprometidas, limites de ganho e análise de pior caso; preservar a guarda de pertencimento e medir o custo da informação, sem usar resultados reservados.


### 7.2.53 Experimento E-053 — Fronteira de custo do conhecimento condicional (01/01/2027)

**Hipótese:** é possível preservar o maior piso minimax de propriedades identificáveis E-052 e minimizar custo de aquisição de observações para atingi-lo. Módulo property_cost_planning, política E-053 com hashes e alvo prefixado; modo preserve_maximum_floor (derivação inicial antes de V) ou explicit_floor (rejeitar inviável). Vetor C_q mínimo custo máximo entre ramos 0/1 ou zero se alvo alcançado; fronteira não dominada. Oráculo dual H(s,b) maximiza garantia por limite de custo, com união de cubos e família ANF independentes. Regra E-047 de disponibilidade, cotas e reserva preservadas; parada voluntária com ação admissível força abstenção de pertencimento mesmo com cobertura known_only e nenhum contramodelo. Certificados E-051 vinculados a E-052/E-053, sem promoção. [Protocolo](../data/property_cost_planning_v1/PROTOCOL.md) · [Relatório](../experiments/results/property_cost_planning_v1.json).

| Indicador dentro das cotas | Calibração E-052 (36 pares) | Calibração E-053 | Teste E-052 (72 pares) | Teste E-053 |
|---|---:|---:|---:|---:|
| Consultas por método | 1684 | 1684 | 3368 | 3368 |
| Piso agregado de propriedades | 194 | 194 | 352 | 352 |
| Custo máximo agregado | 228 | 224 | 464 | 400 |
| Custo realizado | 228 | 203 | 455 | 388 |
| Observações V | 88 | 81 | 172 | 149 |
| Certificados realizados | 229 | 224 | 415 | 411 |
| Divergências da referência | 0 | 0 | 0 | 0 |
| Aceitações de pertencimento | 0 | 0 | 1 | 1 |
| Paradas voluntárias | 0 | 7 | 0 | 18 |

**Resultados pareados:** teste, custo máximo estritamente menor em 36/72, igual em 36/72; custo realizado menor em 34, igual em 38, nenhum maior nesta amostra. Economia agregada realizada 67 unidades (14,7%); redução do pior custo agregado 64 unidades (13,8%). Cobertura realizada maior em 8, igual em 52, menor em 12; 42 sequências distintas, dois alvos zero. Piso preservado não é cobertura realizada idêntica. Por estrato n2/n3/n4: custo 8→8, 208→183, 239→197; certificados 134→134, 115→121, 166→156. Uma aceitação de pertencimento correta em cada método. Calibração: custo menor em nove, igual em 27; cobertura igual em 33 e menor em três; pior custo menor em quatro. Não generalizar dominância de custo realizado.

**Sondas acima das cotas:** 12 pares de calibração e 24 de teste, todos violação efetiva D. Calibração: 19 divergências em 110 certificados E-052 e 19/109 E-053; uma aceitação correta de pertencimento em cada. Teste: 40/204 e 40/202, duas aceitações condicionais de pertencimento em cada, uma incorreta em cada. Tabela verdadeira pode estar excluída; não confundir garantia de cobertura/custo no modelo com adequação empírica das premissas, nem misturar estratos.

**Verificação:** 1.884 testes aprovados, 36 mundos, 144 pares (288 trajetórias V), 918 verificações de planejamento, 584 verificações de fronteira e 1.237 de pontos não dominados, 13.152 consultas terminais e 30.142 de prefixo (43.294). 67 artefatos novos reproduzidos com hashes idênticos; os 63 artefatos E-052 permaneceram idênticos depois da extensão. Custo em unidades arbitrárias, propriedades correlacionadas, domínio finito e busca exponencial; modo explícito exercitado em testes, não ajustado aos dados. Nenhuma verificação física de cotas, independência ou cronologia; nenhuma promoção ou execução de observações. A guarda de pertencimento não foi relaxada; o critério adicional de parada mantém abstenção.

**Próxima etapa E-054 / 0.2.34:** desenvolver desenho prospectivo de controles e replicações para investigar consistência das cotas e efeitos de erros entre fontes, distinguindo indícios de violação de prova da premissa. Sem reclassificar contratos comprometidos, usar resultados reservados ou promover hipóteses sem verificação.


### 7.2.54 Experimento E-054 — Auditoria prospectiva de premissas por fonte e fase (01/01/2027)

**Hipótese:** replicações e controles comprometidos em desenho separado podem contestar premissas de erro que uma única resposta por ponto não contesta. Módulo replication_audit usa matriz completa fontes × D/V e controles (duas polaridades por fase), cotas fonte/fase separadas, orçamento e prefixo pinados. Universo de todas atribuições observáveis; não restringir à família geradora. Conflito se nenhuma atribuição atende simultaneamente às cotas, incluindo discrepâncias de controles. Núcleo mínimo por deleção, relaxação mínima, testemunha observável, diagnósticos condicionados às outras faixas. Prefixo sem certificado, terminal hash de conflito condicional. Não comprovar referência, estabilidade, independência ou cronologia; não atribuir falha de fonte, alterar contratos anteriores, adquirir nem promover. [Protocolo](../data/replication_audit_v1/PROTOCOL.md) · [Relatório](../experiments/results/replication_audit_v1.json).

| Indicador | Medição única | Replicação de pontos | Replicação + controle |
|---|---:|---:|---:|
| Calibração, premissas violadas (72) | 0 | 20 | 52 |
| Calibração, alertas em válidos (24) | 0 | 0 | 0 |
| Teste, premissas violadas (144) | 0 | 40 | 104 |
| Teste, alertas em válidos (48) | 0 | 0 | 0 |
| Teste, violações não detectadas | 144 | 104 | 40 |
| Teste, medições nos 192 históricos | 1344 | 4032 | 6336 |
| Teste, custo agregado | 1344 | 6720 | 10560 |

**Estratos de teste (24 por cenário; contagem de alertas):** limpo 0/0/0, dentro de cotas 0/0/0, excesso primário D 0/24/24, excesso secundário V 0/8/8, excesso controles 0/0/24, excesso misto 0/8/24, viés comum de pontos 0/0/0, referência de controle inválida 0/0/24. A vista completa sinalizou 80/120 excessos de erro e 24/24 referências incorretas, 104/144 no total (72,2%). Os 40 omitidos incluem os 24 vieses comuns e 16 secundários. A referência de controle inválida é um cenário de zero erros reais de instrumento; a contradição contesta uma conjunção de premissas, não autoriza atribuição. Pooled global e por fase (diagnóstico) sinalizaram 56/144 na vista completa, versus 104/144 com faixas separadas. Não usar pooling para autorização.

**Verificação:** 1.906 testes aprovados; 36 mundos, 288 históricos terminais, 96 prefixos, 1.152 vistas independentes verificadas; 156 certificados de conflito terminais nas duas divisões. 55 artefatos novos reproduzidos com hashes idênticos; 67 artefatos E-053 permanecem idênticos. Oráculo por enumeração direta fatorada por partições, sem ler resultados verdadeiros antes da avaliação; nenhum resultado R sequer gravado no corpus de observações/referências. n2 limpo e dentro das cotas coincidem; oito cenários por mundo não são independentes. Custo agregado cresceu; domínio limitado e sintético, sem taxa física de detecção ou garantia acima das premissas.

**Próxima etapa E-055 / 0.2.35:** investigar controles discriminantes contra famílias predeclaradas de viés compartilhado (inclusive controles afetados pela mesma origem), medir detectabilidade, custo e equivalência de explicações. Não afirmar independência física, eliminar reserva ou promover fatos.


### 7.2.55 Experimento E-055 — Controles discriminantes contra viés compartilhado (02/01/2027)

**Hipótese:** controles selecionados prospectivamente separam mais alternativas declaradas de viés comum do que controles ordinários de mesmo custo. Desenho separado, cotas por fonte/fase; XOR de exposições nos pontos e controles; prova de separação por distância de Hamming maior que 2k em alguma faixa. Quando não separados, testemunha de resposta comum e tabelas alternativas. Seleção exata sob orçamento, máximo de pares nulo/viés, depois máximo de todos os pares, mínimo custo e IDs. Auditoria por perfil com dedução de discrepâncias de controles, interseção de tabelas efetivas, reversão de XOR, testemunhas e consenso. Necessidade condicional somente no terminal com nulo excluído e algum perfil sobrevivente. [Protocolo](../data/shared_bias_controls_v1/PROTOCOL.md) · [Relatório](../experiments/results/shared_bias_controls_v1.json).

| Indicador | Ordinário | Discriminante |
|---|---:|---:|
| Calibração: viés requerido (144) | 23 | 104 |
| Calibração: alertas válidos sem viés (24) | 0 | 0 |
| Teste: pares nulo/viés garantidamente separados (144) | 8 | 104 |
| Teste: todos os pares separados (504) | 48 | 424 |
| Teste: viés requerido (288) | 47 | 208 |
| Teste: perfil único correto (288) | 47 | 112 |
| Teste: alertas válidos sem viés (48) | 0 | 0 |
| Teste: viés não sinalizado | 241 | 80 |
| Teste: custo agregado (288 históricos com viés) | 11232 | 11232 |
| Teste: medições (288 históricos com viés) | 7200 | 7104 |
| Teste: nenhum perfil compatível fora do modelo (24) | 24 | 24 |
| Teste: viés condicionalmente requerido com referência incorreta, sem viés de instrumento (24) | 0 | 24 |

**Estratos válidos com viés (48 históricos por perfil, ordinário/discriminante):** bias_a 0/48, bias_alias 0/48, bias_b 0/48, bias_global 47/48, bias_weak 0/16, bias_unanchored 0/0. 80 omissões por viés sem assinatura discriminante (48) ou fraco (32). bias_a e alias permanecem indistinguíveis entre si. Ambos os métodos gastaram 4 unidades de controles por mundo, orçamento 6. A política ótima seleciona subconjunto de controles sem consultar resultados; a comparação usa mesmas respostas potenciais e erros. As referências erradas em 24 históricos não modelados imitam exatamente a exposição de bias_a, demonstrando que certificado condicional não atribui causa física.

**Verificação:** 1.928 testes aprovados, 36 mundos, 1.512 pares de perfis verificados independentemente (duas políticas), 1.152 replays terminais e 48 prefixos com oráculo de enumeração, 103 artefatos reproduzidos com hashes idênticos. Resultados reservados não escritos/consultados; sem promoção, independência verificada ou revisão retroativa. Exponencial no número de controles/pontos, família de vieses finita, simulação correlacionada por mundo. Não generalizar porcentagens ao mundo real. Certificado matemático condicionado à validade das referências, exposição e cotas.

**Próxima etapa E-056 / 0.2.36: auditoria de validade de referências de controle, modelando alternativas de corrupção de referências e dependência de mecanismos, sem confundir evidência condicional com verdade física.**


### 7.2.56 Experimento E-056 — Auditoria condicional de referências (02/01/2027)

**Hipótese prospectiva:** admitir referências corrompidas como hipóteses concorrentes evitará atribuições indevidas de viés quando o conjunto modelado contém a verdade. Checagens de exposição declarada distinta diferenciam mais categorias a custo igual que checagens sujeitas ao mesmo viés. Desenho novo com contrato/desenho/política E-055 pinados, cinco perfis de referência, sete de viés, verificações pareadas nos controles discriminantes. XOR de tabela/perfil/corrupção/exposição; erros locais limitados por fonte/fase ou mecanismo/fase. Enumeração conjunta de pares, witnesses, consenso, possibilidade de zero discrepâncias locais. Decisão consultiva, sem promoção. [Protocolo](../data/reference_audit_v1/PROTOCOL.md) · [Relatório](../experiments/results/reference_audit_v1.json).

| Indicador (teste, modelo conjunto cobre a geração; 480 históricos) | Trusted (refs válidas assumidas) | Joint (sem checagem) | Shared | Diverse |
|---|---:|---:|---:|---:|
| Categoria única correta | 96 | 16 | 16 | 96 |
| Categoria única incorreta | 192 | 0 | 0 | 0 |
| Categoria ambígua | 176 | 464 | 464 | 384 |
| Nenhum par compatível | 16 | 0 | 0 | 0 |
| Par único correto | 48 | 0 | 0 | 32 |
| Viés requerido | 288 | 16 | 16 | 128 |
| Viés falsamente requerido | 160 | 0 | 0 | 0 |
| Corrupção de referência requerida (288 realmente corrompidos) | 0 | 16 | 16 | 224 |
| Erro local requerido | 160 | 160 | 160 | 160 |
| Custo agregado | 18720 | 18720 | 20480 | 20480 |
| Observações | 11840 | 11840 | 13600 | 13600 |

**Estratos:** dos 192 históricos apenas com referência incorreta, trusted requereu viés em 160, nenhuma política conjunta o requereu; diverse requereu corrupção em 128, mas não identificou categoria exclusiva de referência (viés sem assinatura pode coexistir). Dos 96 com ambas as causas, diverse requereu corrupção em todos e identificou ambas unicamente em 64. Dos 144 apenas com viés, diverse requereu viés em 64 e identificou categoria em 32. Nos 48 sem as duas causas, nenhum falso requisito de B/R nas políticas conjuntas; nenhum caso de categoria única. Calibração 240 históricos cobertos: categoria correta shared 8, diverse 48; falsa necessidade de viés trusted 80 e conjunta 0. Ganho a igual custo entre checagens, 9,4% de custo adicional vs joint. Nenhum modelo conjunto correto excluído em histórias cobertas. Não afirmar que ausência de necessidade é ausência da causa.

**Stress independente das métricas cobertas:** 24 referências corretas com viés instrumental e dependência real não declarada no mecanismo diverse; 24/24 requisitos errados de corrupção, nenhuma categoria única. 24 históricos acima das cotas de ponto, todas as políticas sem par compatível, sem atribuir causa. Portanto, a hipótese recebe suporte apenas no envelope simulado; não prova validade de referências nem de independência. O corpus tem perfis/padrões compartilhados e trajetórias correlacionadas, não representa população real. Perfis finitos e erros acima das cotas continuam podendo enganar.

**Verificação:** 1.955 testes aprovados (27 novos); 36 mundos; 792 históricos distintos, 3.168 replays terminais e 96 prefixos, 91.392 verificações de pares por enumeração direta independente, 792 equivalências do comparador trusted com E-055. 205 artefatos novos reproduzidos com SHA-256 idêntico. Sem resultados reservados. Sem dependências externas de execução, promoção, decisão de pertencimento modificada ou afirmação de independência física.

**Próxima etapa E-057 / 0.2.37:** alternativas explícitas de exposição e dependência de mecanismos de verificação; planejamento prospectivo da informação de proveniência necessária para separar erro instrumental, referência incorreta e falha do mecanismo de auditoria, com abstenção e custo quantificado.


### 7.2.57 Experimento E-057 — Auditoria de dependências dos mecanismos de verificação (02/01/2027)

**Hipótese:** admitir exposições alternativas protege contra falsa atribuição causal quando o mecanismo verdadeiro está no envelope. Marcadores de proveniência discriminantes melhoram identificabilidade de dependência a custo igual comparado aos ordinários, que são deliberadamente de assinatura constante neste desenho. Contrato/desenho E-056 pinados; cinco topologias, sete vieses, cinco referências, 2–14 marcadores, cotas por mecanismo/fase. Para cada topologia compatível, replay condicional E-056 (cronograma fixo); união das triplas e testemunhas, conclusão universal no conjunto não vazio terminal. Seleção exata por distância de Hamming; prova de separabilidade condicional/testemunhas de resposta comum. [Protocolo](../data/dependency_audit_v1/PROTOCOL.md) · [Relatório](../experiments/results/dependency_audit_v1.json).

| Indicador (teste, 672 histórias cobertas pelo catálogo aberto) | Nominal somente (E-056) | Aberto sem marcadores | Ordinário | Discriminante |
|---|---:|---:|---:|---:|
| Dependência requerida (480 com dependência) | 0 | 0 | 0 | 384 |
| Falso requisito de dependência (192 nominais) | 0 | 0 | 0 | 0 |
| Topologia única correta | 192* | 0 | 0 | 144 |
| Topologia única incorreta | 480* | 0 | 0 | 0 |
| Topologia ambígua | 0* | 672 | 672 | 528 |
| Categoria B/R única correta | 80 | 39 | 39 | 39 |
| Categoria B/R única incorreta | 29 | 0 | 0 | 0 |
| Corrupção falsamente requerida | 189 | 0 | 0 | 0 |
| Corrupção requerida (corretamente, políticas abertas) | 301† | 23 | 23 | 71 |
| Tripla única correta | 0 | 0 | 0 | 16 |
| Erro local requerido | 240 | 224 | 224 | 224 |
| Nenhuma tripla | 0 | 0 | 0 | 0 |
| Custo agregado | 28672 | 28672 | 30912 | 30912 |
| Observações | 19040 | 19040 | 21280 | 21280 |

* Nominal_only fixa uma topologia, portanto as 192 identificações corretas e as 480 incorretas refletem a restrição prévia e não evidência independente. † 301 requisitos nominais incluem 189 falsos. As políticas abertas não cometeram falso requisito de corrupção, viés ou dependência dentro do envelope.

**Estratos:** discriminante: hidden_shared 192/192 requeridos, hidden_alias 96/96 (48 únicos), hidden_partial 96/96 (96 únicos), hidden_unanchored 0/96. Em 48 históricos de hidden_shared com bias_a e referência válida, nominal_only exigiu incorretamente corrupção em todos, política aberta/discriminante em nenhum; discriminante exige dependência em todos, sem categoria B/R única. Calibração: 192/240 dependências, 72 topologias corretas, zero falsos requisitos na política aberta. Cada mundo: separação garantida nominal/alternativa 3/4, todos os pares 8/10; ordinário 0/4 e 0/10. 96 dependências sem assinatura discriminante omitidas. Identificar topologia não identifica necessariamente a causa instrumental ou de referência: categoria correta não melhorou com os marcadores. Custo +7,8% frente a aberto sem marcadores; igual ao ordinário.

**Stresses fora do envelope:** 24 dependências ocultadas por assinatura nominal adulterada: requisito incorreto de referência 24/24 com discriminante (0/24 aberto/ordinário). 24 assinaturas dependentes adulteradas com topologia realmente nominal: requisito falso de dependência 24/24 discriminante. Em 24 excessos de erro de ponto, todos os métodos sem tripla viável, sem atribuição. O mecanismo não verifica validade física de marcadores, independência, estabilidade nem completude do catálogo. Os marcadores são assinaturas sintéticas e comuns por tipo de mundo, não inspeção real de proveniência. Resultado sustenta hipótese de separação de dependência dentro do modelo, não aumento de classificação única de B/R nem generalização.

**Verificação:** 1.983 testes aprovados (28 novos); 36 mundos, 1.116 históricos distintos, 4.464 replays terminais, 96 prefixos, 1.440 pares de desenho, 18.240 vistas de topologia, 199.500 pares B/R enumerados diretamente por oráculo independente (cache explícito para replays idênticos), 1.116 equivalências nominais E-056. 217 artefatos novos reproduzidos integralmente. Nenhuma resposta reservada, promoção, aquisição ou revisão da decisão anterior.

**Próxima etapa E-058 / 0.2.38:** introduzir hipóteses de comprometimento dos próprios marcadores, planejar contrastes de proveniência com custo e abstenção, e medir a identificabilidade sem assumir que uma cadeia de verificadores seja fisicamente confiável.


### 7.2.58 Experimento E-058 — Auditoria da integridade da proveniência (02/01/2027)

**Hipótese prospectiva:** modelar comprometimento de marcadores evita atribuição inadequada quando o catálogo contém a verdade; contrastes prospectivos recuperam parte da identificabilidade. Contrato/desenho E-057 discriminante pinados; cinco topologias D e cinco perfis C, réplica de marcador ou desafio de referência sintética, exposições do contraste ao perfil C, cotas por mecanismo/fase. Seleção exata lexicográfica por separação de pares críticos (presença de dependência ou comprometimento difere), depois todos os pares, custo e IDs; fronteira de escore por teto de custo. Para cada D/C compatível, replay E-056 sob D; união de quádruplas D/C/B/R, testemunhas, consenso observável e necessidade condicional de causas. [Protocolo](../data/provenance_integrity_v1/PROTOCOL.md) · [Relatório](../experiments/results/provenance_integrity_v1.json).

| Indicador (teste, 720 históricos cobertos pelo catálogo aberto) | Marcador tido íntegro | Canais abertos | Ordinário | Contraste ótimo |
|---|---:|---:|---:|---:|
| Comprometimento requerido (384 reais) | 0 | 0 | 0 | 288 |
| Falso requisito de comprometimento (336 íntegros) | 0 | 0 | 0 | 0 |
| Dependência requerida (432 reais) | 336* | 0 | 0 | 240 |
| Falso requisito de dependência | 144 | 0 | 0 | 0 |
| Falso requisito de corrupção R | 112 | 0 | 0 | 0 |
| Perfil C único correto | 336* | 0 | 0 | 352 |
| Perfil C único incorreto | 384* | 0 | 0 | 0 |
| Estado D/C único correto | 96 | 0 | 0 | 144 |
| Estado D/C único incorreto | 96 | 0 | 0 | 0 |
| Estado D/C ambíguo | 528 | 720 | 720 | 576 |
| Categoria B/R única correta | 32 | 32 | 32 | 32 |
| Quádrupla única correta | 16 | 0 | 0 | 16 |
| Erro local requerido | 240 | 240 | 240 | 240 |
| Nenhuma quádrupla compatível | 0 | 0 | 0 | 0 |
| Custo dos contrastes | 0 | 0 | 2400 | 1920 |
| Custo total | 33120 | 33120 | 35520 | 35040 |
| Observações | 22800 | 22800 | 25200 | 24240 |

* trusted_markers fixa intact antes dos dados; os 336 acertos de C são consequência dessa restrição, e os 336 requisitos de dependência incluem 144 falsos. A política aberta sem contrastes evita erro mas não identifica D/C. Em todos os históricos cobertos, a verdadeira quádrupla sobrevive nas políticas abertas, nenhum falso requisito B/R/C/D. Estrato primário mascarado 48/48 comprometimentos e dependências requeridos pelo ótimo, zero falsa corrupção vs 48/48 em trusted; estrato falso primário nominal 48/48 comprometimentos requeridos, zero falsa dependência vs 48/48 em trusted. Por canal (ótimo): flip_primary 144/144, flip_secondary 96/96, flip_both 48/48, covert_primary 0/96. Calibração 144/192 comprometimentos, 72 estados D/C únicos, zero falsos requisitos em abertos.

**Fronteira e custo:** 25 estados formam 300 pares, 168 prioritários em cada mundo. Sem contraste e ordinário, 129/168 prioritários, 233/300 totais separados. n=2, pontos custo 0 (129,233), 1 (149,270), 2 (155,282). n=3/4, custo 0 (129,233), 1 (141,257), 2 (149,270), 3 (155,282), orçamento 4 sem ganho adicional. Ordem lexicográfica de escores, não fronteira de todos os critérios separados. 13 pares prioritários, 18 totais permanecem não separados pelos contrastes escolhidos; testemunhas de respostas comuns em plan. O ótimo diminui 20% do gasto **adicional** de contrastes e 1,35% do custo total na amostra (480 unidades); ordinários foram deliberadamente réplicas afetadas pelo mesmo caminho. Catálogo finito, contrastes sintéticos e cotas estipuladas, não experiência física. Categoria B/R única não aumentou.

**Stresses:** 24 contrastes forjados em canal de marcadores íntegro induziram falso requisito de C e D em 24/24 na política ótima. Em 24 contrastes mascarados, C não requerido apesar do comprometimento; não voltou o falso requisito de R. Em 24 excessos locais de ponto nenhuma quádrupla viável, sem atribuição. Os 96 covert_primary permanecem indistinguíveis quanto ao comprometimento, 192 dependências reais não requeridas, 576 estados D/C ambíguos. Não afirmar integridade da proveniência nem independência física, nem usar sucessão de verificadores como prova de verdade. Resultado limitado à família de inversões e assinaturas simuladas.

**Verificação:** 2.013 testes aprovados (30 novos); 36 mundos, 1.188 históricos, 4.752 terminais, 96 prefixos, 43.200 comparações de pares de desenho, 528 pontos de fronteira conferidos, 96.960 vistas D/C, 212.100 pares B/R enumerados diretamente com cache de cenários idênticos, 1.188 equivalências trusted_markers com E-057. 217 artefatos novos reproduzidos integralmente; sem consulta à reserva, aquisição, promoção, decisão retroativa ou dependência de serviços de IA.

**Próxima etapa E-059 / 0.2.39:** fronteiras adversariais de validade simultânea de premissas de contraste com abstenção e certificação parcial robusta, sem criar uma cadeia indefinida de referências que o sistema tomaria como verdade.

### 7.2.59 Experimento E-059 — Certificação sob premissas adversariais (02/01/2027)

**Hipótese:** ampliar o espaço de contramodelos por falhas simultâneas de grupos prefixados reduz falsa certificação ao custo de maior abstenção, sem novo custo de aquisição. Envelopes com 4 grupos unitários (marcadores/contrastes por fase) e grupo transversal de custo 2 parcialmente sobreposto, limite 2; sinais cobertos arbitrários, erros locais continuam fora da união, mantendo o modelo de base. Menor custo por D,C e por valor de cada propriedade encontrado por enumeração exata de até 256 subconjuntos. Não solicitar ou usar resultados reservados. Certificados apenas terminais, não vazios e unânimes.

| Teste — 234 históricos dentro da cobertura de orçamento 2 (936 propriedades) | Limite 0 (E-058) | Limite 1 | Limite 2 |
|---|---:|---:|---:|
| Certificações corretas | 180 | 42 | 24 |
| Certificações incorretas | 78 | 54 | 0 |
| Propriedades ambíguas | 582 | 840 | 912 |
| Propriedades sem modelo | 96 | 0 | 0 |
| Históricos com verdade compatível | 144 | 180 | 234 |
| Históricos com alguma certificação incorreta | 48 | 36 | 0 |
| Custo experimental | 11388 | 11388 | 11388 |

Dos 144 históricos ordinários, os três limites preservam a verdade; 132→24 certificações corretas. Nos 90 históricos com injeção coberta, 48 corretas e 78 incorretas no limite 0 passam a zero de ambas no limite 2: todas as 360 propriedades ambíguas. As 18 forjas de contraste induzem 36 falsos certificados no limite 0, zero no limite 1/2; isso não significa detecção de ataque. No stress dupla inversão dos contrastes, limite 1 tem 36 falsas certificações, embora o limite 0 rejeite os modelos: relaxação insuficiente pode liberar alternativas erradas. Nos 54 históricos fora da hipótese de orçamento/base, limite 2 produz 6 certificações incorretas, 138 ambiguidades, 72 propriedades sem modelo (18 históricos), e somente 18 verdades sobrevivem. Todas as 6 incorretas são na intervenção all_four. O stress de sobreposição tem custo de injeção 3, mas pode ser explicado por alternativa permitida de custo menor. Não contabilizar a contagem de falhas injetadas como limite mínimo inferido.

**Verificação:** 2.041 testes aprovados (28 novos); 27 mundos, 432 replays terminais, 24 prefixos, 364.800 verificações diretas de estado/subconjunto, 79.800 pares B/R por enumeração de tabelas, 432 equivalências de limite zero com E-058. 118 artefatos E-059, 217 artefatos E-058 reproduzidos sem alteração. Protocolo e artefatos reproduzíveis, sem validação empírica nem promoção.

**Limitação e próxima etapa E-060 / 0.2.40:** explorar seleção experimental robusta aos grupos de falha prefixados: maximizar margem de separação de propriedades, em vez de reduzir arbitrariamente o orçamento de incerteza; compare alternativas sob custo e explicite pares impossíveis de resolver. Não garantir que existam intervenções fisicamente independentes.

### 7.2.60 Experimento E-060 — Planejamento experimental adversarialmente robusto (02/01/2027)

**Hipótese prospectiva:** selecionar sinais adicionais pela separação de pares de estados D,C sob envelopes de falha rivais recupera certificação condicional com custo adicional igual ao de repetições. Quatro grupos alternativos e 12 candidatos (4 ordinários, 8 diversos), custo 4, limite de falha 2 mantido. Grupos novos e cotas locais zero nas leituras extras são premissas declaradas, não fatos físicos. Comparar base_only (E-059), ordinary_fixed, zero_failure_optimal (seleciona nominalmente, avalia com falhas) e robust_optimal.

| Teste — 180 históricos cobertos, 720 propriedades | Base | Ordinário | Ótimo nominal | Ótimo robusto |
|---|---:|---:|---:|---:|
| Pares prioritários separados robustamente (de 168) | 0 | 0 | 4–12 | 82 |
| Pares totais separados robustamente (de 300) | 0 | 0 | 8–16 | 150 |
| Certificações corretas | 16 | 16 | 24 | 88 |
| Certificações incorretas | 0 | 0 | 0 | 0 |
| Propriedades ambíguas | 704 | 704 | 696 | 632 |
| Verdade compatível | 180 | 180 | 180 | 180 |
| Custo experimental total | 8760 | 9480 | 8940 | 9480 |
| Custo adicional | 0 | 720 | 180 | 720 |

**Desenho:** fronteira robusta n2 (custo, prioritários, totais) 0,0,0; 1,15,26; 2,41,75; 3,68,125; 4,82,150. n3/4: 0,0,0; 1,12,16; 2,32,58; 3,54,110; 4,82,150. No limite quatro, todas as quatro alternativas de desafio C foram escolhidas, não as réplicas D. Ótimo nominal seleciona uma réplica diversa: 163/168 prioritários sem falha (vs 155 do robusto), mas perde vantagem quando se consideram os grupos.

**Replays:** ganho de 72 certificados sobre ordinário, 60 de comprometimento e 12 de dependência. Ataques cobertos (84 históricos) resultado robusto 48 corretas, zero erradas, 288 ambíguas; ordinário zero corretas, 336 ambíguas. No stress de duas falhas novas (12 históricos), robusto certifica 24 propriedades, 24 ambíguas; forjas anteriores permanecem totalmente ambíguas. Fora da cobertura (60 históricos, incluindo excesso nos pontos), robusto 16 incorretas, 176 ambíguas, 48 sem modelo; ordinário 4 incorretas. A causa comum não declarada produz 12 falsos certificados adicionais de canal em 12 históricos. Fora do catálogo não há superioridade garantida, e a cota zero nas novas leituras limita a validade.

**Verificação:** 2.071 testes aprovados (30 novos); 18 mundos, 360 históricos, 1.440 replays terminais, 48 prefixos, 360 equivalências E-059. 17.150.400 comparações de pares/subconjuntos e 1.641.600 verificações de diferenças de palavras reportadas por reuso de cálculos cacheados de assinaturas estruturais; 1.413.600 verificações diretas de estados/subconjuntos no replay, 64.050 pares B/R por tabelas diretas. 150 artefatos novos e 118 artefatos E-059 reproduzidos sem alteração, sem promoção.

**Próxima etapa E-061 / 0.2.41:** tornar explícita a disputa entre envelopes rivais de falhas comuns dos caminhos novos e planejar certificados invariantes entre eles. Avaliar a perda de separação e quando nenhuma aquisição dentro do orçamento é suficiente.

### 7.2.61 Experimento E-061 — Robustez perante estruturas concorrentes (02/01/2027)

**Hipótese prospectiva:** considerar a união das estruturas alternativas de falhas compartilhadas pode evitar falsos certificados que dependem da separação de caminhos. Planejamento maximiza separação sobre a união, não basta interseção de separação dentro de cada estrutura. Extensão E-060, grupos/cotas originais preservados; novas estruturas separated, paired_left, paired_right e common. As duas rivais pareadas permitem custo 1 cobrindo dois desafios C cada; common permite custo 2 cobrindo todos os candidatos diversos. Limite 2, aquisição 4, mesmo custo realizado nas cinco estratégias; novos caminhos continuam com cota zero fora dos grupos. Rótulos de falha separados.

| Teste — 216 históricos cobertos pelo catálogo pleno (864 propriedades) | Separado fixo | Parcial fixo | Parcial ótimo | Pleno fixo | Pleno ótimo |
|---|---:|---:|---:|---:|---:|
| Certificações corretas | 88 | 82 | 155 | 70 | 105 |
| Certificações incorretas | 44 | 12 | 16 | 0 | 0 |
| Propriedades ambíguas | 732 | 770 | 693 | 794 | 759 |
| Verdade compatível (históricos) | 180 | 204 | 204 | 216 | 216 |
| Históricos com algum erro | 36 | 12 | 12 | 0 | 0 |
| Custo total | 11376 | 11376 | 11376 | 11376 | 11376 |

Parcial não cobre common, e separado exclui falhas pareadas e comuns; **o denominador é o mesmo conjunto de teste coberto pelo catálogo pleno**, não a cobertura individual de cada estratégia. Para 180 históricos cobertos desde separado, todos os métodos preservam a verdade e não erram; corretas 88,82,151,70,105, respectivamente. Nos 36 históricos de compartilhamento coberto, pleno fixo e ótimo preservam verdade e se abstêm de todas as 144 propriedades; separado apresenta 44 erros, parcial fixo 12, parcial ótimo 16.

**Desenho:** 168 pares prioritários e 300 totais. Separado fixo: 82/150 (prioritários/totais). Parcial fixo: n2 41/75, n3/4 29/51, apesar de cada pareada isolada separar 68/125 ou 53/99 respectivamente: 27 ou 24 pares prioritários com sobreposição apenas cruzada. Parcial ótimo: 77/131 (n2) ou 74/142 (n3/4). Pleno fixo: 41/75 (n2) ou 29/51 (n3/4); pleno ótimo: 53/91 ou 45/85, seleciona alt_c0, alt_c2, alt_d0, alt_d1. Custo 4 em cada. No replay pleno fixo há 62 propriedades contingentes, no pleno ótimo 60: algum certificado específico de estrutura não é universal no catálogo.

**Stresses:** 60 fora da cobertura (limite/base), pleno fixo 16 erradas, 176 ambíguas e 48 sem modelo, pleno ótimo 36 erradas, 4 corretas, 152 ambíguas e 48 sem modelo; ambos preservam 24 verdades. O excesso de falhas comum+forja antiga e o cenário all_four concentram os erros do pleno ótimo. Não promover o redesenho como superior fora do modelo.

**Verificação:** 2.103 testes aprovados (32 novos); 18 mundos, 414 históricos, 2.070 replays terminais, 60 prefixos, 414 equivalências E-060. 21.438.000 pares/subconjuntos e 2.052.000 diferenças de palavras reportados em replays do desenho com cache de estruturas, 27.000 verificações de pares com desenho selecionado; 6.858.600 verificações diretas de estados/subconjuntos por replay, 70.070 pares B/R por tabelas diretas. 206 novos artefatos reproduzidos integralmente; 150 artefatos E-060 reproduzidos sem alteração. Sem validação empírica.

**Próxima etapa E-062 / 0.2.42:** medir margem de refutação de certificados sobre múltiplas estruturas ao elevar o orçamento adversarial em análise de sensibilidade, comparando guarda seletiva e abstenção em cenários prefixados. Não usar sofrimento de erros do teste para retunar retrospectivamente critérios de aceitação.

### 7.2.62 Experimento E-062 — Sensibilidade ao orçamento adversarial e abstenção seletiva (02/01/2027)

**Hipótese prospectiva:** submeter certificados do limite nominal 2 de E-061 a contramodelos no catálogo pleno com orçamento de guarda 3 pode suspender certificados incorretos sem adquirir novas observações. Horizonte prefixado 4; guarda 4 é comparador de sensibilidade, não retuning. Mesma aquisição full_optimal, mesmas cotas locais, compatibilidade B/R e grupos. 18 mundos novos, sementes 10622027/20622027; 25 históricos por mundo, rótulos separados. Dois stresses novos (falha comum + alt0, custo 3; comum + marcador + alt1, custo 4). Política guarda 3 é a escolha experimental explicitada antes de avaliar.

| Teste — 300 históricos, 1.200 propriedades | Nominal 2 | Guarda 3 | Guarda 4 |
|---|---:|---:|---:|
| Certificações corretas | 114 | 28 | 16 |
| Certificações incorretas | 44 | 0 | 0 |
| Certificações nominais suspensas por fragilidade | 0 | 130 | 142 |
| Propriedades ambíguas no nominal | 994 | 994 | 994 |
| Propriedades sem modelo nominal (abstenção) | 48 | 48 | 48 |
| Históricos com verdade compatível no respectivo orçamento | 252 | 276 | 288 |
| Custo experimental | 15800 | 15800 | 15800 |

Nos 216 históricos cobertos pelo nominal, 110 corretas tornam-se 28 (guarda 3) ou 16 (guarda 4), zero erros nos três. Nos 36 históricos de custo de injeção 3, a verdade já é compatível no nominal: custo injetado não é custo mínimo inferido. Quatro corretas são suspensas nas guardas. Nos 36 históricos de custo de injeção 4, 44 certificações incorretas no nominal são suspensas em ambas guardas; 24 verdades sobrevivem no limite 3, as 36 no limite 4. Os 12 históricos fora da base permanecem sem modelo em todos os orçamentos. Nos 84 históricos fora do limite nominal/base, guarda 3 e 4 não emitem nenhum certificado (nominal: 4 corretas e 44 incorretas). Não confundir risco observado zero após abstenção total com desempenho generalizável.

**Margens:** entre 158 certificações nominais, 130 têm contramodelo mínimo de custo 3, 12 de custo 4, 16 não têm oposição até o horizonte 4 (censura à direita; margem inferior 3). A guarda 3 elimina todas as 44 falsas ao custo de 86 certificações corretas suspensas; cobertura 158/1200→28/1200 (13,17%→2,33%). A guarda 4 suspende 12 corretas adicionais. Não estimar probabilidades de falhas nem afirmar que estruturas ou custos são verdadeiros. A fronteira relaxada é diagnóstico; a guarda jamais promove um certificado inexistente no nominal. Os estados e testemunhas são reproduzíveis; sem promoção factual.

**Verificação:** 2.129 testes aprovados (26 novos); 450 replays terminais com 450 equivalências ao E-061 no nominal; 12 prefixos; 12.035.100 verificações diretas de subconjuntos/estados, 24.150 pares B/R por enumeração de tabelas. 56 artefatos experimentais reproduzíveis. Catálogo, cotas e custos não validados empiricamente.

**Próxima etapa E-063 / 0.2.43:** recuperar cobertura a custo igual por desenho experimental prospectivo orientado à margem (e não reduzindo a severidade da guarda). Comparar desenho nominal e desenho que prioriza separação ao orçamento 3, preservando o catálogo pleno, reportando pares não separáveis e a perda de certificação sob stresses fora do modelo.
