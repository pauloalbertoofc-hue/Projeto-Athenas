# ATHENAS ZERO — Fundamentos e engenharia da inteligência artificial

**Apostila de formação científica e profissional · Volume I**  
**Edição 2.52 | Janeiro de 2027 | Português brasileiro**  
**Projeto de referência:** [Registro de pesquisa, objetivos e evolução](EVOLUCAO.md)

## Prefácio

O estudo da inteligência artificial não deve começar pela aparência de um chatbot, nem pela memorização de uma biblioteca. Começa por uma pergunta: como representar um problema de maneira que um computador consiga tratá-lo, e como verificar se o mecanismo construído realmente adquiriu a capacidade que lhe atribuímos?

Esta apostila é um curso progressivo de matemática, ciência da computação e engenharia de IA, escrito para quem pretende compreender e construir modelos próprios. O projeto Athenas Zero é seu laboratório. Nenhum modelo existente ou pré-treinado será incorporado ao sistema. Estudar arquiteturas conhecidas, entretanto, é uma exigência científica, não uma violação do princípio de independência.

O método consiste em passar do conceito à definição, da definição à expressão matemática, da expressão ao algoritmo e do algoritmo à demonstração experimental. Não confunda o exemplo didático com um sistema completo. Os trechos dos capítulos gerais são exercícios ilustrativos, com resultados calculados ou previstos, salvo quando explicitamente vinculados a um experimento versionado e executado. Os laboratórios 0.0.1 a 0.1.4 apresentam a implementação efetiva do núcleo numérico, aprendizado neural próprio, memória simbólica, primeiros baselines probabilísticos e primeiro modelo neural de linguagem, primeiro Transformer treinados do zero e integração delimitada de memória, inferência, revisão e linguagem, incluindo resultados negativos e controles experimentais. A etapa 0.1.0 consolida o primeiro protótipo executável local, com verificação genérica de certificados e protocolo JSON. A etapa 0.1.1 investiga a interface semântica com português controlado e confirmação explícita. A etapa 0.1.2 acrescenta composição ordenada e contexto referencial declarado. A etapa 0.1.3 investiga uma primeira proposta semântica neural treinada do zero, com gabaritos multirrótulo e análise explícita de falhas fora do domínio. A etapa 0.1.4 testa contrastes semânticos e recusa seletiva, registrando a falha de transferência de limites empíricos.

O curso tem nível progressivamente universitário: poderá exigir revisão dos fundamentos e, depois, demonstrações, cálculo, análise de erros e leitura de literatura técnica em inglês. Não é necessário terminar todos os capítulos antes de iniciar o código: devemos estudar e experimentar em paralelo, respeitando pré-requisitos.

## Sumário

- [Capítulo 1 — A natureza da inteligência artificial](#capítulo-1--a-natureza-da-inteligência-artificial)
- [Capítulo 2 — A linguagem da matemática](#capítulo-2--a-linguagem-da-matemática)
- [Capítulo 3 — A álgebra linear e a representação](#capítulo-3--a-álgebra-linear-e-a-representação)
- [Capítulo 4 — Computação, algoritmos e engenharia](#capítulo-4--computação-algoritmos-e-engenharia)
- [Laboratório 0.0.1 — A fundação numérica da Athenas](#laboratório-001--a-fundação-numérica-da-athenas)
- [Capítulo 5 — Cálculo e otimização](#capítulo-5--cálculo-e-otimização)
- [Capítulo 6 — Probabilidade, estatística e informação](#capítulo-6--probabilidade-estatística-e-informação)
- [Capítulo 7 — O neurônio artificial](#capítulo-7--o-neurônio-artificial)
- [Laboratório 0.0.2 — O primeiro neurônio](#laboratório-002--o-primeiro-neurônio)
- [Capítulo 8 — Aprendizado de máquina](#capítulo-8--aprendizado-de-máquina)
- [Laboratório 0.0.3 — O primeiro aprendizado](#laboratório-003--o-primeiro-aprendizado)
- [Capítulo 9 — Redes profundas e retropropagação](#capítulo-9--redes-profundas-e-retropropagação)
- [Laboratório 0.0.4 — A primeira rede multicamadas](#laboratório-004--a-primeira-rede-multicamadas)
- [Capítulo 10 — Lógica, memória e inferência](#capítulo-10--lógica-memória-e-inferência)
- [Laboratório 0.0.5 — Memória e inferência fundamentada](#laboratório-005--memória-e-inferência-fundamentada)
- [Capítulo 11 — Linguagem natural e modelos de linguagem](#capítulo-11--linguagem-natural-e-modelos-de-linguagem)
- [Laboratório 0.0.6 — Representação linguística](#laboratório-006--representação-linguística)
- [Laboratório 0.0.7 — O primeiro modelo neural de linguagem](#laboratório-007--o-primeiro-modelo-neural-de-linguagem)
- [Capítulo 12 — Atenção e Transformers](#capítulo-12--atenção-e-transformers)
- [Laboratório 0.0.8 — Atenção causal e o primeiro Transformer](#laboratório-008--atenção-causal-e-o-primeiro-transformer)
- [Capítulo 13 — Arquitetura cognitiva e crítica](#capítulo-13--arquitetura-cognitiva-e-crítica)
- [Laboratório 0.0.9 — Integração neuro-simbólica e revisão fundamentada](#laboratório-009--integração-neuro-simbólica-e-revisão-fundamentada)
- [Capítulo 14 — Treinamento, avaliação e pesquisa](#capítulo-14--treinamento-avaliação-e-pesquisa)
- [Laboratório 0.1.0 — Protótipo, certificados e engenharia de verificação](#laboratório-010--protótipo-certificados-e-engenharia-de-verificação)
- [Laboratório 0.1.1 — Interpretação de português controlado](#laboratório-011--interpretação-de-português-controlado)
- [Laboratório 0.1.2 — Composição de consultas e contexto referencial](#laboratório-012--composição-de-consultas-e-contexto-referencial)
- [Laboratório 0.1.3 — Proposta semântica neural multirrótulo](#laboratório-013--proposta-semântica-neural-multirrótulo)
- [Laboratório 0.1.4 — Contrastes semânticos e risco seletivo](#laboratório-014--contrastes-semânticos-e-risco-seletivo)
- [Capítulo 15 — Trilha avançada e formação profissional](#capítulo-15--trilha-avançada-e-formação-profissional)
- [Apêndice — Gabarito, glossário e bibliografia](#apêndice--gabarito-glossário-e-bibliografia)

---

## Capítulo 1 — A natureza da inteligência artificial

### 1.1 Problema, representação e comportamento

Inteligência artificial é um campo de estudo que investiga sistemas computacionais capazes de desempenhar tarefas que envolvem, por exemplo, aprendizagem, percepção, inferência, planejamento e linguagem. Não há uma única definição que resolva todos os debates sobre inteligência. Convém tratar cada capacidade como um objeto mensurável.

Uma calculadora resolve expressões aritméticas com exatidão, mas não aprende a partir da experiência. Um sistema de regras pode deduzir fatos novos, mas não necessariamente adaptar suas regras. Uma rede neural aprende relações estatísticas mediante ajustes numéricos, mas não garante que suas conclusões sejam verdadeiras.

Considere o problema de reconhecer uma fruta: podemos programar regras sobre cor e forma, medir semelhanças a exemplos ou treinar uma função que classifique imagens. Essas abordagens não são equivalentes. A primeira explicita o conhecimento; a segunda usa a proximidade; a terceira modifica parâmetros a partir de exemplos.

### 1.2 Três níveis de análise

1. **Problema computacional:** o que deve ser calculado? Que tipo de saída é aceitável?
2. **Representação e algoritmo:** como codificar o problema? Quais operações transformam entrada em saída?
3. **Implementação:** como essas operações são realizadas em hardware e software?

Um erro comum é avançar diretamente ao terceiro nível. Um sistema sofisticado pode não resolver o problema pretendido se sua função objetivo estiver errada.

### 1.3 Paradigmas

| Paradigma | Mecanismo | Limitação típica |
|---|---|---|
| Simbólico | Fatos, regras, busca e inferência | Fragilidade diante de linguagem ambígua e conhecimento incompleto |
| Estatístico | Probabilidades e estimação | Hipóteses distribucionais podem falhar |
| Neural | Composição de funções parametrizadas, ajustadas por dados | Custo, opacidade e generalização imperfeita |
| Evolutivo | Busca por variação e seleção | Custo de avaliação e ausência de garantia de ótimo |
| Híbrido | Combinação de mecanismos | Interfaces complexas e propagação de erros |

Athenas Zero poderá investigar a abordagem híbrida. A escolha precisa ser apoiada em experimentos, e não apenas em uma preferência arquitetônica.

**Questões:** (1A) Por que armazenar respostas prontas não demonstra aprendizagem? (1B) Dê um caso em que uma dedução simbólica possa ser mais adequada que uma previsão neural.

---

## Capítulo 2 — A linguagem da matemática

### 2.1 Números, propriedades e prioridade de operações

Os naturais servem à contagem; os inteiros admitem negativos; os racionais são representáveis por razões de inteiros (denominador não nulo); os reais abrangem também irracionais. Computadores não representam arbitrariamente todos os reais com precisão infinita.

Uma expressão é uma combinação de símbolos e operações. Uma equação declara igualdade entre expressões. Resolver uma equação significa encontrar valores que tornam essa igualdade verdadeira. Ao somar a mesma quantidade aos dois membros ou multiplicá-los por um número não nulo, preservamos as soluções.

Exemplo: solve $3x+2=14$. Subtraindo 2, $3x=12$. Dividindo por 3, $x=4$. A operação inversa explica a solução; a regra não é uma receita arbitrária.

### 2.2 Funções: a relação fundamental

Uma função associa a cada elemento do domínio exatamente um elemento do contradomínio. Escrevemos $f:A\to B$. Quando $f(x)=2x+1$, fornecemos uma regra: para a entrada 3 a saída é 7.

A inclinação da função afim $f(x)=ax+b$ é $a$; o termo $b$ desloca sua interseção com o eixo vertical. Modelos neurais usam inúmeras transformações afins, combinadas com não linearidades.

A composição $g(f(x))$ aplica primeiro $f$ e depois $g$. Essa ordem importa: para $f(x)=2x$ e $g(x)=x+3$, $g(f(1))=5$, mas $f(g(1))=8$. Uma rede neural é, em grande medida, uma composição de funções.

### 2.3 Potências, exponenciais e logaritmos

Uma potência inteira positiva $a^n$ é uma multiplicação repetida. A função exponencial $e^x$ é especial porque sua taxa instantânea de variação é ela própria. O logaritmo natural, $\ln x$, é sua inversa para $x>0$.

$$\ln(ab)=\ln a+\ln b,\qquad \ln(a^k)=k\ln a\quad(a,b>0).$$

O logaritmo permite converter produtos de probabilidades em somas, úteis para evitar valores extremamente pequenos e para formular a perda de modelos de linguagem. A desigualdade $e^z>0$ para todo $z$ real será utilizada na função sigmoid.

### 2.4 Somatórios, conjuntos e demonstrações

O símbolo $\sum_{i=1}^n a_i$ significa $a_1+a_2+\cdots+a_n$. Se $a=(2,3,5)$, a soma é 10. Uma soma ponderada multiplica cada elemento por seu peso antes de somá-los.

$$z=\sum_{i=1}^{n}w_i x_i+b.$$

É essencial compreender o índice $i$: não representa uma multiplicação, mas uma posição variável.

Conjuntos permitem representar coleções sem repetição. A união reúne elementos; a interseção retém os comuns. Uma relação pode associar pares ordenados. Em matemática discreta, essas ideias fundamentam grafos, conjuntos de dados e inferência.

Demonstrações podem ser diretas, por contraposição, por contradição ou por indução. Uma demonstração por indução estabelece um caso base e prova que a validade em $n$ implica validade em $n+1$. Exemplo:

$$1+2+\cdots+n=\frac{n(n+1)}{2}.$$

Caso $n=1$: ambos os membros valem 1. Suponha a fórmula válida para $n$. Ao somar $n+1$, teremos $n(n+1)/2+n+1=(n+1)(n+2)/2$. Logo, a fórmula vale para todo inteiro positivo.

**Exercícios:** (2A) resolva $5x-7=18$ e justifique as operações; (2B) calcule $\sum_{i=1}^4 i^2$; (2C) explique por que a composição não é necessariamente comutativa; (2D) demonstre a fórmula da soma dos primeiros $n$ números ímpares.

**Aplicação:** experimento 0.0.1 — criar operações que traduzam notação matemática em código.

---

## Capítulo 3 — A álgebra linear e a representação

### 3.1 Vetores e dimensão

Um escalar é um valor único. Um vetor de $\mathbb{R}^n$ é uma lista ordenada de $n$ reais. Um vetor pode representar coordenadas geométricas, características de uma observação ou a representação latente de uma palavra. A dimensão expressa quantas coordenadas são necessárias nessa representação, não necessariamente dimensões físicas.

Se $x=(1,2)$ e $y=(3,4)$, então $x+y=(4,6)$ e $2x=(2,4)$. Operações entre vetores exigem convenções dimensionais. O produto interno padrão é

$$x^\top y=\sum_{i=1}^n x_i y_i.$$

Para os vetores anteriores, $1\cdot3+2\cdot4=11$. A norma euclidiana $\|x\|_2=\sqrt{x^\top x}$ mede comprimento. A distância entre vetores é $\|x-y\|_2$. O cosseno entre vetores não nulos é $x^\top y/(\|x\|_2\|y\|_2)$; pode medir alinhamento, mas não prova identidade semântica.

### 3.2 Matrizes e transformações

Uma matriz de $m$ linhas e $n$ colunas pertence a $\mathbb{R}^{m\times n}$. Na convenção de vetores-coluna, $A\in\mathbb{R}^{m\times n}$ transforma $x\in\mathbb{R}^n$ em $Ax\in\mathbb{R}^m$.

$$
A=\begin{pmatrix}1&2\\3&4\end{pmatrix},\quad x=\begin{pmatrix}2\\1\end{pmatrix},\quad Ax=\begin{pmatrix}4\\10\end{pmatrix}.
$$

A multiplicação de matrizes deriva de compor transformações. Se $A$ tem forma $m\times n$ e $B$ tem forma $n\times p$, então $AB$ tem forma $m\times p$, e $(AB)_{ij}=\sum_{k=1}^n A_{ik}B_{kj}$. As dimensões internas devem coincidir. Em geral $AB\ne BA$.

Uma transformação linear preserva soma e multiplicação por escalar. $Wx+b$, quando $b\ne0$, é afim, não estritamente linear. A função de uma camada neural tem precisamente essa forma antes da ativação.

### 3.3 Espaços vetoriais, bases e tensores

Um conjunto de vetores linearmente independentes não contém um vetor que possa ser escrito como combinação linear dos demais. Uma base é um conjunto independente que gera o espaço. O posto de uma matriz representa a dimensão de sua imagem; deficiência de posto implica perda de informação sobre algumas direções.

Para uma matriz quadrada, um autovetor não nulo satisfaz $Av=\lambda v$. Nesse caso a transformação mantém sua direção, podendo alterar magnitude e sinal. A decomposição em valores singulares $A=U\Sigma V^\top$ permite investigar direções dominantes e aproximações de posto reduzido.

No aprendizado profundo, **tensor** é frequentemente o nome de um arranjo multidimensional: um lote de 8 sequências de 16 tokens representados por vetores de 32 coordenadas tem forma $(8,16,32)$. O termo matemático mais geral possui significado próprio ligado a transformações e espaços vetoriais; não convém confundir as duas acepções.

### 3.4 Laboratório de implementação

~~~python
def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Dimensões incompatíveis")
    if not a:
        raise ValueError("Vetor vazio não admitido neste laboratório")
    return sum(x * y for x, y in zip(a, b))


def matvec(A, x):
    if not A or not x:
        raise ValueError("Matriz e vetor precisam de elementos")
    if any(len(row) != len(x) for row in A):
        raise ValueError("Forma da matriz incompatível")
    return [dot(row, x) for row in A]


assert dot([1, 2], [3, 4]) == 11
assert matvec([[1, 2], [3, 4]], [2, 1]) == [4, 10]
~~~

O código percorre cada linha, verifica a quantidade de colunas e aplica o produto interno. A verificação evita o truncamento silencioso de zip quando as listas têm comprimentos diferentes. A primeira versão usa listas Python para revelar o mecanismo. NumPy poderá posteriormente representar os mesmos objetos em memória de maneira mais eficiente.

**Exercícios:** (3A) compute $(2,-1,4)^\top(3,2,1)$; (3B) multiplique uma matriz $2\times3$ por uma $3\times4$ e indique a forma resultante; (3C) explique por que uma transformação afim com viés não preserva o vetor zero; (3D) adicione testes de entradas inválidas ao laboratório e compare duas implementações.

**Aplicação:** versão 0.0.1 — operações numéricas, formas e testes.

---

## Capítulo 4 — Computação, algoritmos e engenharia

### 4.1 Dados e código

Um algoritmo é uma sequência finita de operações bem definidas para resolver um problema. A programação o expressa em linguagem executável. Uma variável vincula um nome a um dado; funções encapsulam operações; módulos agrupam responsabilidades; contratos definem entradas, saídas e erros.

Python possui inteiros de precisão arbitrária limitada pelos recursos disponíveis, mas seu tipo float geralmente representa números de ponto flutuante de precisão dupla. A expressão 0.1 + 0.2 não é necessariamente exatamente 0.3 em representação binária. Comparamos números aproximados com tolerâncias, não com igualdade indiscriminada.

~~~python
from math import isclose
assert isclose(0.1 + 0.2, 0.3, rel_tol=1e-9, abs_tol=1e-12)
~~~

Uma tolerância relativa controla diferenças proporcionalmente à magnitude; uma absoluta é importante perto de zero. O valor apropriado depende da tarefa.

### 4.2 Complexidade

A notação assintótica $O(g(n))$ descreve um limite superior de crescimento, sob condições adequadas, e não o tempo exato de execução. Somar $n$ números custa $O(n)$ operações. Multiplicar densamente uma matriz $m\times n$ por uma $n\times p$ pelo algoritmo convencional custa $O(mnp)$. Um algoritmo que inspeciona todos os pares de $n$ tokens tem custo quadrático no comprimento.

O custo espacial mede memória adicional utilizada. Para avaliar uma implementação, defina o tamanho da entrada, meça tempo e memória e compare curvas. Mais parâmetros não significam automaticamente melhor inteligência, e mesmo a mesma complexidade pode esconder diferenças grandes de eficiência.

### 4.3 Estruturas de dados

- Lista: sequência indexada, adequada a pequenos vetores.
- Dicionário/hash: referência rápida aproximada por chave em condições usuais.
- Fila: primeiro a entrar, primeiro a sair; útil em busca em largura.
- Pilha: último a entrar, primeiro a sair; útil em travessia e chamadas.
- Árvore: relações hierárquicas, índices e decomposição.
- Grafo: nós e arestas, útil para conhecimento, dependências e busca.

Um grafo pode representar proposições como (Athenas, possui, módulo de memória). A estrutura não torna a afirmação verdadeira; é preciso preservar sua procedência.

### 4.4 Engenharia de pesquisa

Organize cada biblioteca em funções pequenas e testáveis, mas sem fragmentação artificial. Cada interface deve declarar tipos, formas, unidades e condições de erro. Testes unitários verificam componentes; integração verifica interação; regressão impede que um comportamento validado seja perdido.

Git registra versões do conteúdo. Um commit descreve uma mudança coerente; uma ramificação isola trabalho; uma revisão identifica consequências. Dados volumosos não devem ser copiados indiscriminadamente ao Git; mantenha manifestos de origem, versão e hash. Sementes controlam fontes de aleatoriedade, mas não garantem reprodutibilidade bit a bit entre plataformas.

**Exercícios:** (4A) por que procurar todos os pares de 100 elementos não é equivalente a visitar cada elemento uma vez? (4B) liste testes normais, extremos e inválidos para dot; (4C) explique a diferença entre uma exceção e um resultado numérico incorreto.

---

## Laboratório 0.0.1 — A fundação numérica da Athenas

**Situação:** implementado e testado em 25/12/2026.  
**Leitura anterior:** capítulos 2, 3 e 4.  
**Código real:** [numerics.py](../src/athenas_zero/numerics.py) · [testes](../tests/test_numerics.py) · [benchmark](../experiments/benchmark_numerics.py).  
**Registro experimental:** [E-001](EVOLUCAO.md#721-experimento-e-001--validação-do-núcleo-numérico).

### L1. O que construímos e por quê

Uma inteligência neural necessita representar entradas, parâmetros e estados intermediários numericamente. Antes de treinar, precisamos garantir que uma operação tão elementar quanto multiplicar uma matriz por um vetor tenha o significado matemático esperado.

A versão 0.0.1 implementa as entidades Vector e Matrix usando a biblioteca padrão de Python. Não se trata ainda de um modelo de aprendizagem. É a camada computacional sobre a qual serão construídos neurônios, redes e modelos de linguagem.

| Operação | Expressão | Método |
|---|---|---|
| Soma vetorial | $x+y$ | Vector.add |
| Subtração vetorial | $x-y$ | Vector.subtract |
| Multiplicação por escalar | $cx$ | Vector.scale |
| Produto interno | $x^\top y$ | Vector.dot |
| Norma euclidiana | $\sqrt{\sum x_i^2}$ | Vector.norm |
| Transposição | $A^\top$ | Matrix.transpose |
| Produto matriz-vetor | $Ax$ | Matrix.matvec |
| Produto matriz-matriz | $AB$ | Matrix.matmul |

Matrizes também possuem soma, subtração, escala, criação de matriz zero e identidade. Os objetos são imutáveis: realizar uma operação gera outro objeto, de modo que a entrada original permanece intacta.

### L2. Da matemática à representação computacional

Para $x=(2,1)^\top$ e $A=\begin{pmatrix}1&2\\3&4\end{pmatrix}$, devemos obter

$Ax=\begin{pmatrix}1\cdot2+2\cdot1\\3\cdot2+4\cdot1\end{pmatrix}=\begin{pmatrix}4\\10\end{pmatrix}.$

O vetor contém duas coordenadas. A matriz contém duas linhas e duas colunas. Cada componente do vetor de saída é o produto interno de uma linha com o vetor original.

~~~python
from athenas_zero import Matrix, Vector
x = Vector([2, 1])
A = Matrix([[1, 2], [3, 4]])
y = A.matvec(x)
assert y.values == (4.0, 10.0)
~~~

Esta igualdade é verificada pelo teste real test_matvec. No núcleo, um vetor é uma tupla de floats e uma matriz é uma tupla de tuplas. Tuplas são imutáveis. A construção copia os valores fornecidos, impedindo que a edição posterior de uma lista altere silenciosamente a representação.

Uma decisão deliberada foi aceitar apenas estruturas não vazias, retangulares e valores reais finitos. Vetores de dimensão zero existem matematicamente, mas não fazem parte do contrato deste laboratório. Números complexos também não são suportados nesta versão. O código converte entradas reais, inclusive inteiros e frações, em ponto flutuante; isso pode perder precisão. Booleanos são rejeitados, ainda que Python os trate como subtipo de int.

### L3. Anatomia da implementação: dimensões e produto interno

Trecho efetivo do núcleo:

~~~python
def _dot(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    return _result(fsum(_result(x * y) for x, y in zip(a, b)))
~~~

O método público Vector.dot valida primeiro as dimensões e o tipo do outro vetor, antes de chamar _dot. O gerador percorre os pares correspondentes, multiplica e entrega os produtos ao somatório. _result rejeita resultados não finitos.

Por que validar a dimensão? Porque zip([1, 2], [3]) produz apenas um par em Python. Sem verificação, teríamos um resultado que parece numérico, mas representa uma operação diferente daquela especificada. Na matemática escolhida, o produto interno padrão exige vetores no mesmo espaço $\mathbb R^n$. O programa deve falhar explicitamente onde a operação não está definida.

### L4. Por que usamos math.fsum?

Considere três parcelas: $10^{16}+1-10^{16}=1$ em aritmética real. Com ponto flutuante, o valor intermediário $10^{16}+1$ pode arredondar para $10^{16}$, perdendo a unidade. Um somatório sequencial ingênuo por acumulador pode produzir 0. Observe:

~~~python
from math import fsum
values = [1e16, 1.0, -1e16]
naive = 0.0
for v in values:
    naive += v
print(naive)         # esperado: 0.0 em float binário de 64 bits
print(fsum(values))  # esperado: 1.0
~~~

O teste test_dot_cancellation valida que o núcleo devolve 1 nesse caso. fsum acompanha somas parciais para reduzir o erro de arredondamento de acumulação. Não recupera informações perdidas durante a própria multiplicação dos operandos. O método usa matemática computacional da biblioteca padrão e não um modelo de IA.

Para a norma, empregamos math.hypot: calcular diretamente $x^2+y^2$ pode exceder a faixa de representabilidade antes que a raiz seja tomada. Com $x=y=10^{308}$, a norma real é aproximadamente $1{,}4142\times 10^{308}$ e cabe em float de 64 bits, embora os quadrados separados não caibam. O teste test_norm_large_finite verifica essa situação. Se o resultado final não couber, o núcleo rejeita explicitamente o overflow.

### L5. Multiplicação matricial e custo

Suponha

$A=\begin{pmatrix}1&2&3\\4&5&6\end{pmatrix},\quad B=\begin{pmatrix}7&8\\9&10\\11&12\end{pmatrix}.$

A primeira célula de $AB$ é $1\cdot7+2\cdot9+3\cdot11=58$. A célula superior direita é $1\cdot8+2\cdot10+3\cdot12=64$. Analogamente, as demais células são 139 e 154.

O método matmul valida a compatibilidade das dimensões internas, constrói uma coleção das colunas da segunda matriz com zip(*other.rows) e aplica o produto interno para cada par de linha e coluna. Para formas $(m,n)$ e $(n,p)$, há $mp$ células de resultado. Cada célula necessita de $n$ produtos e somas, portanto o trabalho do algoritmo convencional cresce como $O(mnp)$. Para matrizes quadradas de tamanho $n$, o custo é $O(n^3)$; o produto interno entre dois vetores é $O(n)$. Não há processamento paralelo nesta versão.

### L6. O teste como demonstração experimental

O teste com valores calculados à mão verifica a implementação em um caso particular. Isso não prova que todos os casos são corretos. Testes de propriedades examinam relações matemáticas além de exemplos isolados:

- Produto interno simétrico: $a^\top b=b^\top a$.
- Distributividade: $a^\top(b+c)=a^\top b+a^\top c$.
- Identidade: $I_mA=A=AI_n$.
- Transposição de produto: $(AB)^\top=B^\top A^\top$.
- Associatividade: $(AB)C=A(BC)$ quando as formas são compatíveis.

Para casos aleatórios, escolhemos inteiros pequenos e semente 2026. Os valores intermediários ficam dentro de uma faixa em que a aritmética usada nos exemplos é exata, possibilitando comparar por igualdade. Para operações gerais em floats, usamos math.isclose com tolerâncias apropriadas: igualdade real e igualdade bit a bit não são a mesma coisa.

**Resultados observados da execução: 44 testes aprovados, nenhum erro e nenhuma falha.** Dos testes de propriedades, 100 casos avaliam simetria e distributividade e 50 avaliam associatividade e transposição. Essas amostras são verificações empíricas, não substituem demonstrações matemáticas.

### L7. Medição do desempenho

Rodamos um microbenchmark com Python 3.12.16 em Linux x86_64, sem GPU, com semente 2026 e aquecimento antes de cada série. Cada número abaixo é a mediana de 15 repetições de produto interno ou sete de produto matricial:

| Operação | Tamanho | Mediana observada |
|---|---:|---:|
| Produto interno | 100 | 0,006 ms |
| Produto interno | 1.000 | 0,055 ms |
| Produto interno | 10.000 | 0,638 ms |
| Multiplicação | 8 × 8 | 0,065 ms |
| Multiplicação | 16 × 16 | 0,390 ms |
| Multiplicação | 32 × 32 | 2,674 ms |
| Multiplicação | 64 × 64 | 18,428 ms |

Dobrar a dimensão de uma matriz quadrada multiplica por oito o número de produtos escalares individuais na multiplicação convencional ($n^3$). Entre 32 e 64, o tempo mediano observado cresceu cerca de 6,9 vezes, não exatamente oito. Isso é plausível porque tempo real inclui alocação, validação, interpretador, cache e ruído. O tempo medido não demonstra sozinho a complexidade, e os resultados não devem ser extrapolados para matrizes gigantes.

O benchmark não compara com NumPy nem mede memória; a comparação futura deverá fixar dados, ambiente, repetições e contabilizar custos de conversão. Uma biblioteca otimizada pode usar armazenamento contíguo, instruções vetoriais e paralelismo. Aprenderemos essas técnicas após compreender o algoritmo elementar.

### L8. Atividade de estudo (sem copiar o código)

1. Calcule à mão o produto interno de $u=(2,1,-2)$ e $v=(3,0,4)$.
2. Explique por que uma matriz $2\times3$ não pode multiplicar um vetor de dimensão 2 na convenção adotada.
3. Calcule $AB$ para $A=\begin{pmatrix}1&0\\2&1\end{pmatrix}$ e $B=\begin{pmatrix}3&4\\5&6\end{pmatrix}$; depois calcule $BA$. O que a diferença demonstra?
4. Dê um exemplo em que o módulo deveria rejeitar uma entrada válida como lista Python, mas inválida sob o contrato matemático.
5. Explique o que o teste de cancelamento demonstra e o que ele não demonstra.
6. Preveja o retorno de Matrix.identity(2).matvec(Vector([7, -3])) e justifique.
7. Relacione a implementação à equação do neurônio $z=w^\top x+b$. Quais operações já existem? O que falta?

**Respostas para conferência:** (1) $6+0-8=-2$. (2) são necessários três elementos para cada produto interno. (3) $AB=\begin{pmatrix}3&4\\11&14\end{pmatrix}$, $BA=\begin{pmatrix}11&4\\17&6\end{pmatrix}$; o produto não comuta em geral. (4) exemplo: matriz com uma linha de dois elementos e outra de um. (5) melhora a acumulação em um caso específico, não comprova aritmética exata universal. (6) vetor original $(7,-3)^\top$. (7) produto interno e adição escalar já são possíveis; falta formalizar os parâmetros, calcular a ativação e depois desenvolver o aprendizado.

**Ponte para 0.0.2:** construiremos um neurônio real sobre essa API, não uma simulação de conversa. A saída será uma função da entrada e dos pesos inicialmente fixos. Só no marco seguinte desenvolveremos ajuste de parâmetros por gradiente.

---

## Capítulo 5 — Cálculo e otimização

### 5.1 Limites e continuidade

A derivada nasce do estudo da variação instantânea. Um limite $\lim_{x\to a} f(x)=L$ afirma que as saídas podem ficar arbitrariamente próximas de $L$ quando $x$ se aproxima suficientemente de $a$ (sem exigir $x=a$). Mais rigorosamente: para todo $\varepsilon>0$ existe $\delta>0$ tal que $0<|x-a|<\delta$ implica $|f(x)-L|<\varepsilon$.

Uma função é contínua em $a$ quando seu valor existe e coincide com o limite. Nem toda função contínua é derivável: $|x|$ forma um canto em zero.

### 5.2 Derivada: de onde vem a fórmula

A inclinação de uma secante é a diferença de saídas dividida pela diferença de entradas. Aproximando as duas entradas, obtemos

$$f'(x)=\lim_{h\to0}\frac{f(x+h)-f(x)}{h}.$$

Para $f(x)=x^2$, expandimos $(x+h)^2=x^2+2xh+h^2$. O quociente torna-se $2x+h$ para $h\ne0$. Tomando o limite, $f'(x)=2x$. A regra não foi decorada: surgiu da definição.

Se $f(x)=x^3$, a expansão dá $3x^2+3xh+h^2$. Logo $f'(x)=3x^2$. Para potências inteiras positivas, o teorema binomial permite a generalização. Outras potências exigem cuidado com o domínio.

### 5.3 Regras e composição

Regra do produto: $(uv)'=u'v+uv'$. Regra da cadeia: se $y=f(g(x))$, então

$$\frac{dy}{dx}=f'(g(x))\,g'(x).$$

Exemplo: $(2x+1)^2$ tem derivada $2(2x+1)\cdot2=8x+4$. A regra da cadeia é central para a retropropagação, porque redes são funções compostas.

A integral definida pode ser construída como limite de somas de Riemann; para condições usuais de continuidade, representa acumulação e área algébrica. Pelo teorema fundamental do cálculo, se $F'=f$ então $\int_a^b f(x)\,dx=F(b)-F(a)$. Exemplo $\int_0^2 2x\,dx=[x^2]_0^2=4$. Derivadas descrevem variação; integrais acumulam variação.

### 5.4 Derivadas parciais, gradientes e jacobianos

Para $f(x,y)=x^2+3xy+y^2$, variamos $x$ mantendo $y$ fixo: $\partial_x f=2x+3y$. Analogamente, $\partial_y f=3x+2y$. O gradiente reúne essas derivadas:

$$\nabla f=(2x+3y,\ 3x+2y)^\top.$$

O gradiente de uma função diferenciável aponta para a direção de maior aumento local na métrica euclidiana, quando não é zero. A matriz jacobiana reúne derivadas parciais das saídas de uma função vetorial. A Hessiana reúne derivadas de segunda ordem de uma função escalar e informa curvatura local.

### 5.5 Otimização e descida do gradiente

Considere $L(w)=(w-3)^2$. Seu mínimo está em $w=3$ e $L'(w)=2(w-3)$. Queremos reduzir a perda, portanto deslocamos o parâmetro contra a derivada:

$$w_{t+1}=w_t-\eta L'(w_t),$$

onde $\eta$ é taxa de aprendizado. Com $w_0=0$ e $\eta=0{,}1$, temos gradiente $-6$, novo peso $0{,}6$ e perda $5{,}76$, menor que 9. Aqui $w_{t+1}-3=(1-2\eta)(w_t-3)$: há convergência para $0<\eta<1$. Essa condição é específica deste exemplo, não universal.

Verificar gradientes numericamente:

$$\frac{\partial L}{\partial w}\approx\frac{L(w+\epsilon)-L(w-\epsilon)}{2\epsilon}.$$

A aproximação central sofre erro de truncamento e arredondamento; $\epsilon$ excessivamente pequeno pode piorar a estimativa por cancelamento. Compare com a derivada analítica em vários pontos.

~~~python
def loss(w):
    return (w - 3.0) ** 2

w, eta = 0.0, 0.1
e = 1e-5
numeric_grad = (loss(w + e) - loss(w - e)) / (2 * e)
analytic_grad = 2 * (w - 3.0)
assert abs(numeric_grad - analytic_grad) < 1e-6
w -= eta * analytic_grad
~~~

**Exercícios:** (5A) derive $x^3$ pela definição; (5B) derive $(3x-2)^2$ pela cadeia; (5C) calcule a segunda atualização de $w$ no exemplo; (5D) investigue $\eta=1{,}1$: o que ocorre e por quê? (5E) calcule $\int_0^3 x^2 dx$.

**Aplicação:** 0.0.3 — gradientes analíticos, diferenças finitas e regressão.

---

## Capítulo 6 — Probabilidade, estatística e informação

### 6.1 Incerteza

Uma variável aleatória associa resultados de um experimento a valores numéricos. Uma distribuição atribui probabilidades a eventos. Para eventos mutuamente exclusivos, a probabilidade da união é a soma. Para uma variável discreta, a soma das probabilidades possíveis é 1.

A esperança $\mathbb E[X]=\sum_x xP(X=x)$ é uma média ponderada. A variância $\mathbb E[(X-\mathbb E[X])^2]$ mede dispersão quadrática. Não é uma probabilidade. Em uma moeda justa, representando cara por 1 e coroa por 0, a esperança é 0,5 e a variância é 0,25.

### 6.2 Condicionamento e Bayes

Para $P(B)>0$, $P(A\mid B)=P(A\cap B)/P(B)$. Pela simetria da interseção,

$$P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}.$$

É o teorema de Bayes: atualiza a probabilidade de uma hipótese à luz de uma observação. Se uma hipótese vale 10% a priori, um sinal aparece em 80% dos casos dessa hipótese e em 20% dos demais, então $P(H\mid S)=0{,}08/(0{,}08+0{,}18)\approx30{,}77\%$. A evidência não torna a hipótese certa.

### 6.3 Amostragem, inferência e generalização

Uma amostra é apenas parte da população. Erros observados nela não são necessariamente iguais aos erros na população. Um intervalo de confiança frequentista de 95% refere-se à cobertura do procedimento em repetições, não a uma probabilidade posterior de 95% do parâmetro fixo. Um resultado com poucos exemplos não sustenta afirmações amplas.

Separar dados em treino, validação e teste é indispensável para investigar generalização. Treino ajusta parâmetros; validação escolhe hiperparâmetros; teste estima desempenho em dados mantidos fora das decisões. Ajustar o modelo reiteradamente ao teste transforma esse conjunto em validação.

### 6.4 Entropia e entropia cruzada

Para distribuição discreta $p$, a entropia em bits é

$$H(p)=-\sum_i p_i\log_2 p_i,$$

com convenção $0\log0=0$. Uma moeda justa tem entropia de 1 bit; uma moeda determinística, 0. A entropia cruzada entre distribuição verdadeira $p$ e previsão $q$ é $-\sum_i p_i\ln q_i$, em nats quando usamos logaritmo natural. Uma previsão que atribui probabilidade pequena ao evento observado recebe penalidade alta.

Para uma observação de classe correta $k$, a perda é $-\ln q_k$. Se $q_k=0{,}9$, a perda é aproximadamente 0,105; se $q_k=0{,}1$, é aproximadamente 2,303.

A divergência de Kullback–Leibler é $D_{KL}(p\|q)=\sum_i p_i\ln(p_i/q_i)$ sob as condições de suporte adequadas. É não negativa e geralmente não simétrica; mede diferença entre distribuições, mas não é uma distância métrica.

**Exercícios:** (6A) compute a esperança de um dado comum; (6B) refaça o cálculo de Bayes sem olhar a fórmula; (6C) compare as perdas de previsões 0,8 e 0,2 para a classe observada; (6D) explique por que um corpus de teste com trechos duplicados do treino invalida parte da avaliação.

---

## Capítulo 7 — O neurônio artificial

### 7.1 Modelo matemático

Um neurônio artificial simples calcula uma transformação afim seguida de uma função de ativação:

$$z=w^\top x+b=\sum_i w_i x_i+b,\qquad \hat y=f(z).$$

$w$ é o vetor de pesos, $x$ representa a entrada e $b$ é o viés. O viés permite deslocar a fronteira de decisão. Os pesos não são "palavras" nem regras explícitas; são parâmetros ajustáveis que influenciam a saída.

Para $x=(0{,}8,0{,}4)$, $w=(0{,}6,-0{,}3)$ e $b=0{,}1$, $z=0{,}48-0{,}12+0{,}1=0{,}46$. A sigmoid é

$$\sigma(z)=\frac{1}{1+e^{-z}},$$

e sua saída é aproximadamente 0,6130. Ela mapeia reais no intervalo aberto $(0,1)$. Isso não significa que qualquer saída sigmoid seja automaticamente uma probabilidade calibrada.

### 7.2 Derivação da sigmoid

Reescreva $\sigma(z)=(1+e^{-z})^{-1}$. Pela regra da cadeia,

$$\sigma'(z)=\frac{e^{-z}}{(1+e^{-z})^2}=\sigma(z)(1-\sigma(z)).$$

Quando $z$ é muito positivo ou muito negativo, a derivada tende a zero. Em redes profundas isso pode contribuir para gradientes muito pequenos.

Outras funções: $\operatorname{ReLU}(z)=\max(0,z)$, não derivável em zero (implementações escolhem um subgradiente ou convenção); $\tanh(z)$, com saída em $(-1,1)$; e softmax, que normaliza um vetor de pontuações em uma distribuição.

### 7.3 Laboratório de neurônio

~~~python
from math import exp, isclose

def sigmoid(z):
    # As duas formas são equivalentes matematicamente.
    # Esta divisão evita exp de valores positivos muito grandes.
    if z >= 0:
        return 1.0 / (1.0 + exp(-z))
    e = exp(z)
    return e / (1.0 + e)

def neuron(x, w, b):
    if len(x) != len(w) or not x:
        raise ValueError("Dimensões inválidas")
    z = sum(x_i * w_i for x_i, w_i in zip(x, w)) + b
    return sigmoid(z)

assert isclose(neuron([.8, .4], [.6, -.3], .1), .6130141761,
               rel_tol=1e-8)
assert sigmoid(0) == .5
assert 0.0 <= sigmoid(-1000) <= sigmoid(1000) <= 1.0
~~~

Em precisão finita, valores extremos podem arredondar para 0 ou 1. Essa é uma questão numérica, distinta do intervalo matemático aberto. Não calcularemos logaritmos dessas probabilidades arredondadas de maneira ingênua durante o treinamento.

### 7.4 Perceptron e fronteira

Um classificador linear decide uma classe pelo sinal de $w^\top x+b$. O algoritmo perceptron atualiza pesos quando erra uma classificação. Converge sob hipóteses de separabilidade linear, não para qualquer conjunto de dados.

XOR associa 1 a $(0,1)$ e $(1,0)$ e 0 a $(0,0)$ e $(1,1)$. Uma única fronteira reta não separa esses quatro pontos. Essa limitação motiva camadas não lineares.

**Exercícios:** (7A) calcule a soma ponderada de $(1,3)$ com pesos $(-2,1)$ e viés 0; (7B) derive $\sigma'(z)$ e avalie em zero; (7C) explique por que o viés modifica a fronteira de decisão; (7D) proponha testes de estabilidade.

---

## Laboratório 0.0.2 — O primeiro neurônio

**Situação:** implementado e testado em 25/12/2026.  
**Pré-requisitos:** capítulos 3, 5 e 7 e Laboratório 0.0.1.  
**Código real:** [activations.py](../src/athenas_zero/activations.py), [neuron.py](../src/athenas_zero/neuron.py), [test_activations.py](../tests/test_activations.py), [test_neuron.py](../tests/test_neuron.py), [check_neuron_gradients.py](../experiments/check_neuron_gradients.py).  
**Registro experimental:** [E-002](EVOLUCAO.md#722-experimento-e-002--neurônio-e-verificação-de-derivadas).

### N1. O neurônio como função composta

O objeto Neuron representa uma única função parametrizada. O cálculo efetivo utiliza o produto interno já implementado em 0.0.1:

$z=w^\top x+b,\qquad \hat y=f(z).$

Os símbolos representam entradas $x$, parâmetros $w$ e $b$, pré-ativação $z$ e saída $\hat y$. Um neurônio **não** contém conhecimento linguístico por definição. Tampouco aprende só porque possui pesos. Nesta etapa, seus parâmetros são fornecidos manualmente e permanecem imutáveis.

Para $w=(0{,}6,-0{,}3)$, $x=(0{,}8,0{,}4)$ e $b=0{,}1$:

$z=(0{,}6\cdot0{,}8)+(-0{,}3\cdot0{,}4)+0{,}1=0{,}46.$

A implementação oferece duas formas de inspeção: forward devolve apenas a saída; evaluate devolve também a pré-ativação. A segunda permite verificar exatamente onde ocorreu um erro, sem confundir a soma ponderada com sua transformação.

~~~python
from athenas_zero import Activation, Neuron, Vector

neuron = Neuron(Vector([0.6, -0.3]), 0.1, Activation.SIGMOID)
x = Vector([0.8, 0.4])
out = neuron.evaluate(x)
print(out.preactivation, out.output)
~~~

**Saída observada:** a pré-ativação foi 0,45999999999999996 em ponto flutuante; a saída, 0,6130141761393355. O primeiro número é uma aproximação representável do 0,46 matemático, não um erro na equação.

### N2. Quatro funções de ativação: forma, domínio e propriedades

| Função | Expressão | Derivada (nos pontos diferenciáveis) | Observação |
|---|---|---|---|
| Identidade | $f(z)=z$ | $1$ | Baseline para regressão; não cria não linearidade |
| Sigmoid | $\sigma(z)=1/(1+e^{-z})$ | $\sigma(z)(1-\sigma(z))$ | Saída real entre 0 e 1 |
| Tanh | $\tanh z=(e^z-e^{-z})/(e^z+e^{-z})$ | $1-\tanh^2 z$ | Saída real entre −1 e 1 |
| ReLU | $\max(0,z)$ | $0$ se $z<0$; $1$ se $z>0$ | Não diferenciável em zero |

Uma composição de transformações puramente afins continua afim. A não linearidade permite expressar relações que uma única fronteira linear não pode representar, mas o ganho efetivo dependerá da arquitetura, do treinamento e dos dados. A identidade é indispensável como referência controlada; não devemos utilizar sigmoid em toda tarefa simplesmente porque se assemelha a uma saída probabilística.

Na ReLU, para $z=0$, o limite lateral esquerdo da inclinação é 0 e o direito é 1. Como os limites diferem, a derivada clássica não existe. O código adota 0 como convenção de subgradiente, documentada e testada. Uma diferença finita **central** retornaria 0,5 naquele ponto; essa média não torna 0,5 a derivada verdadeira.

### N3. Por que a forma da expressão importa em computação?

Duas expressões iguais sobre os números reais podem comportar-se de maneira diferente em ponto flutuante. Consideremos a sigmoid para $z<0$ muito negativo. A expressão ingênua calcularia $e^{-z}$, que pode exceder a capacidade do tipo float. Multiplicando numerador e denominador por $e^z$, obtemos

$\sigma(z)=\frac{e^z}{1+e^z}.$

Assim, usamos a primeira fórmula quando $z\ge0$ e a segunda quando $z<0$. Em ambas, o expoente calculado não é positivo. O valor 0 ou 1 pode aparecer em ponto flutuante por arredondamento ou subfluxo, mesmo que a imagem matemática esteja no intervalo aberto.

A própria derivada merece tratamento: a identidade $\sigma'(z)=\sigma(z)(1-\sigma(z))$ é correta nos reais, mas quando sigmoid(40) arredonda para 1, o segundo fator se torna zero. Escrevemos a derivada em função de $q=e^{-|z|}$:

$\sigma'(z)=\frac{q}{(1+q)^2}.$

Por que o valor absoluto? A derivada é uma função par: substituir $z$ por $-z$ não modifica seu valor. Para $z$ positivo, a forma resulta diretamente da derivação de $(1+e^{-z})^{-1}$. Para negativo, multiplicar numerador e denominador pelo fator exponencial adequado produz a mesma expressão com $e^{-|z|}$.

Tanh admite raciocínio semelhante. Para $z\ge0$, seja $q=e^{-2z}$. Temos $\tanh z=(1-q)/(1+q)$. Pela regra do quociente e $dq/dz=-2q$,

$\frac{d}{dz}\tanh z=\frac{4q}{(1+q)^2}.$

A derivada de tanh é par, portanto para todo real $z$ podemos tomar $q=e^{-2|z|}$. O núcleo utiliza essas fórmulas estáveis para as derivadas e a função tanh da biblioteca matemática padrão para o valor. Não usamos uma biblioteca de aprendizado de máquina.

Trecho representativo do código efetivo:

~~~python
if self is Activation.SIGMOID:
    e = exp(-abs(z))
    return e / (1.0 + e) ** 2
if self is Activation.TANH:
    e = exp(-2.0 * abs(z))
    return 4.0 * e / (1.0 + e) ** 2
~~~

A execução observou sigmoid'(40) aproximadamente $4{,}248354255292\times10^{-18}$ e tanh'(20) aproximadamente $1{,}699341702117\times10^{-17}$, ambas positivas embora suas saídas tenham arredondado para 1. Em valores ainda mais extremos, as derivadas podem arredondar ou subfluir para zero. Não ganhamos precisão infinita.

### N4. Derivadas do neurônio inteiro: uma aplicação do cálculo multivariável

A saída é uma função de vários valores: $\hat y=f(z)$ e $z=\sum_i w_ix_i+b$. Para determinar a influência infinitesimal de um peso $w_j$, mantenha os outros pesos, as entradas e o viés fixos. Temos $\partial z/\partial w_j=x_j$; pela regra da cadeia,

$\frac{\partial \hat y}{\partial w_j}
=\frac{d f}{dz}\frac{\partial z}{\partial w_j}=f'(z)x_j.$

Variando uma entrada $x_j$, obtemos $\partial z/\partial x_j=w_j$. Variando $b$, $\partial z/\partial b=1$. Reunimos:

$\nabla_w\hat y=f'(z)x,\qquad\nabla_x\hat y=f'(z)w,\qquad\frac{\partial\hat y}{\partial b}=f'(z).$

Para o exemplo de N1, observamos $f'(0{,}46)\approx0{,}237227795992$. Portanto:

| Parâmetro ou entrada | Derivada observada |
|---|---:|
| $w_1$ | 0,189782236793 |
| $w_2$ | 0,094891118397 |
| $b$ | 0,237227795992 |
| $x_1$ | 0,142336677595 |
| $x_2$ | −0,071168338797 |

O sinal negativo da última derivada mostra que um pequeno aumento em $x_2$, mantendo os demais valores fixos, tende a reduzir a saída nesse ponto. Trata-se de sensibilidade local, não de uma afirmação causal geral sobre dados no mundo.

O método derivatives retorna esses valores em um objeto NeuronDerivatives. Sua implementação reutiliza Vector.scale:

~~~python
z = self.evaluate(inputs).preactivation
slope = self.activation.derivative(z)
return NeuronDerivatives(
    inputs=self.weights.scale(slope),
    weights=inputs.scale(slope),
    bias=slope,
)
~~~

A denominação dos campos é importante: inputs representa derivadas em relação às entradas, não as entradas originais; weights representa derivadas em relação aos pesos, não os pesos do modelo.

### N5. Derivada da saída não é gradiente de treinamento

A questão anterior foi “quanto a saída muda se o peso mudar?”. Para aprendizagem, precisamos responder “quanto o **erro** muda se o peso mudar?”. Se o alvo observado é $y$ e definimos $L=\frac12(\hat y-y)^2$, então

$\frac{\partial L}{\partial w_j}
=\underbrace{(\hat y-y)}_{\text{derivada da perda em relação à saída}}
\underbrace{f'(z)x_j}_{\text{derivada da saída em relação ao peso}}.$

O próximo passo será calcular esse gradiente e escolher uma atualização. Mesmo que a derivada da saída em relação a um peso seja positiva, o gradiente da perda pode ser negativo quando $\hat y<y$. Logo, não podemos simplesmente diminuir todos os pesos positivos nem aumentar todos os negativos.

Nesta versão não existe perda implementada, ajuste de parâmetros ou retropropagação multicamadas. O código é a primeira peça dessa cadeia. Peso imutável significa que chamadas forward e derivatives não modificam o modelo; a futura atualização produzirá explicitamente um novo estado.

### N6. Verificação analítica versus diferenças finitas

A derivada analítica foi deduzida da matemática. Para conferir se o programa representa essa dedução, usamos a aproximação central

$D_h f(t)=\frac{f(t+h)-f(t-h)}{2h}.$

Para funções suficientemente suaves, a expansão de Taylor nos dois sentidos cancela o termo quadrático da diferença e o erro de truncamento é tipicamente $O(h^2)$. Já o arredondamento da subtração pode crescer quando $h$ é pequeno demais. Por isso nem $h$ muito grande nem $h$ arbitrariamente próximo de zero é universalmente adequado.

O experimento utiliza $h=10^{-5}$. math.isclose verifica as diferenças com tolerância relativa $10^{-7}$ e absoluta $10^{-9}$; basta satisfazer o maior dos limites relativo e absoluto, segundo seu contrato. A tolerância absoluta permite avaliar derivadas próximas de zero.

Nas funções, variamos a própria pré-ativação. No neurônio, perturbamos um peso, uma entrada ou o viés de cada vez, mantendo os demais fixos, exatamente como na definição de derivada parcial. Foram escolhidos dois estados de viés, um com pré-ativação positiva (0,46) e outro negativa (−0,64), para investigar ambos os lados da ReLU sem cruzar seu ponto não diferenciável.

**Medição observada:**

| Função | Verificações diretas | Verificações no neurônio | Maior erro absoluto combinado |
|---|---:|---:|---:|
| Identidade | 7/7 | 10/10 | 3,786e-11 |
| Sigmoid | 7/7 | 10/10 | 8,402e-12 |
| Tanh | 7/7 | 10/10 | 3,333e-11 |
| ReLU | 6/6 | 10/10 | 3,786e-11 |

Foram aprovadas as 67 comparações. A suíte completa de testes aprovou 81 métodos, sendo 37 novos. As duas contagens se referem a procedimentos distintos e não devem ser somadas. Nenhuma comparação da derivada clássica foi realizada na origem da ReLU, pois ela não existe ali.

Uma diferença finita que concorda com uma fórmula em pontos específicos não a prova para todos os reais. Ela complementa a demonstração analítica e ajuda a encontrar erros de implementação. Na saturação extrema, o valor computado da função pode ficar constante por arredondamento e a diferença finita deixar de revelar pequenas derivadas reais; testamos essas caudas separadamente.

### N7. Exercícios de domínio

1. Calcule $z$ para $x=(1,2)$, $w=(2,-1)$ e $b=0$. Determine as quatro ativações nesse ponto.
2. Para o neurônio acima, derive $\nabla_w\hat y$, $\nabla_x\hat y$ e $\partial_b\hat y$ se a ativação for sigmoid. Resolva sem consultar o código.
3. Explique por que sigmoid(z) e sigmoid(-z) somam 1 em aritmética real, e por que sua derivada é par.
4. Para ReLU, calcule as inclinações laterais e a aproximação central em 0. Por que não existe derivada clássica?
5. Se $f(z)=z$, $\hat y=2$, $y=3$ e $x_1=4$, qual é $\partial L/\partial w_1$ para $L=(\hat y-y)^2/2$? Em qual direção o gradiente descendente moveria esse peso?
6. Diga qual dos seguintes demonstra aprendizado: (a) computar uma saída usando pesos fornecidos; (b) computar derivadas; (c) ajustar pesos por dados, reduzir a perda e avaliar exemplos não utilizados no ajuste. Justifique.
7. Na revisão do neurônio, por que vale a pena observar a pré-ativação e a saída separadamente?

**Gabarito:** (1) $z=0$; identidade 0, sigmoid 0,5, tanh 0 e ReLU 0. (2) $f'(0)=1/4$; derivadas dos pesos $(0{,}25,0{,}5)$, das entradas $(0{,}5,-0{,}25)$, do viés $0{,}25$. (3) a segunda expressão é $e^{-z}/(1+e^{-z})$ quando a primeira é $1/(1+e^{-z})$; a soma é 1 e a fórmula da derivada depende de $|z|$. (4) esquerda 0, direita 1, central 0,5; os limites laterais não coincidem. (5) $(2-3)\cdot4=-4$; a descida do gradiente aumenta o peso para taxa positiva. (6) somente (c) fornece evidência de aprendizagem em uma tarefa delimitada; a robustez da evidência depende do protocolo. (7) separa erros da combinação afim de erros da não linearidade.

**Ponte para 0.0.3:** introduzir uma função de perda e a atualização de pesos. Pela primeira vez, o sistema deverá modificar parâmetros com base em dados, e mediremos a redução da perda e a generalização em exemplos sintéticos separados.

---

## Capítulo 8 — Aprendizado de máquina

### 8.1 Aprendizado e função de perda

Aprendizado consiste em ajustar parâmetros em função dos dados e de um critério objetivo. Um programa que devolve todas as respostas memorizadas não demonstra capacidade de generalização. Precisamos distinguir parâmetros aprendidos (pesos) de hiperparâmetros escolhidos pelo pesquisador (taxa de aprendizado, tamanho da camada etc.).

No aprendizado supervisionado, há exemplos com alvos. No não supervisionado, procura-se regularidades sem alvos externos específicos. No auto-supervisionado, o próprio dado fornece o alvo (como prever o próximo token). No aprendizado por reforço, um agente seleciona ações e recebe recompensas, procurando otimizar um retorno esperado.

### 8.2 Regressão linear

Se $\hat y=wx+b$, o erro quadrático médio (MSE) para $n$ observações é

$$L(w,b)=\frac1n\sum_{i=1}^n(wx_i+b-y_i)^2.$$

Derivando cada termo:

$$\frac{\partial L}{\partial w}=\frac2n\sum_i x_i(wx_i+b-y_i),\qquad
\frac{\partial L}{\partial b}=\frac2n\sum_i(wx_i+b-y_i).$$

Os pesos são ajustados simultaneamente com os gradientes calculados no mesmo estado.

~~~python
pairs = [(0., 1.), (1., 3.), (2., 5.)]
w, b, eta = 0., 0., 0.05

for epoch in range(1000):
    n = len(pairs)
    errors = [(w*x+b-y, x) for x, y in pairs]
    dw = 2 * sum(err*x for err, x in errors) / n
    db = 2 * sum(err for err, _ in errors) / n
    w, b = w-eta*dw, b-eta*db

assert abs(w-2) < 1e-3 and abs(b-1) < 1e-3
~~~

Os dados foram construídos por $y=2x+1$, logo conhecemos o alvo. O experimento verifica capacidade numérica de aprender essa relação; seria insuficiente para avaliar generalização em dados ruidosos. O próximo trabalho é reservar observações inéditas e adicionar ruído controlado.

### 8.3 Classificação, perda e métricas

Para classificação binária, a entropia cruzada de uma amostra com rótulo $y\in\{0,1\}$ e previsão $p$ é

$$L=-[y\ln p+(1-y)\ln(1-p)].$$

Uma implementação robusta calcula a perda diretamente dos logits, evitando logaritmos de valores arredondados a zero. Um limiar de 0,5 pode transformar previsões em classes, embora o limiar deva depender do custo dos erros e da validação.

A matriz de confusão contabiliza verdadeiros positivos, falsos positivos, verdadeiros negativos e falsos negativos. Precisão $TP/(TP+FP)$ e revocação $TP/(TP+FN)$ respondem a perguntas diferentes; F1 é a média harmônica de ambas (quando os denominadores estão definidos). Acurácia pode ser enganosa com classes muito desequilibradas.

### 8.4 Regularização e sobreajuste

Um modelo com erro pequeno no treino e erro grande no teste pode estar sobreajustado. Regularização L2, parada antecipada e arquitetura adequada podem ajudar; nenhuma solução é universal. A função objetivo regularizada pode assumir $L+\lambda\sum_j w_j^2$. O gradiente inclui $2\lambda w_j$.

**Exercícios:** (8A) compute MSE para alvos $(1,3)$ e previsões $(2,1)$; (8B) explique o que é um baseline; (8C) proponha uma divisão de 100 amostras e descreva como impedir duplicatas entre os conjuntos; (8D) explique a razão de um modelo memorizar e não generalizar.

---

## Laboratório 0.0.3 — O primeiro aprendizado

**Situação:** implementado e testado em 25/12/2026.  
**Pré-requisitos:** capítulos 5, 6, 7 e 8 e Laboratório 0.0.2.  
**Código real:** [losses.py](../src/athenas_zero/losses.py), [training.py](../src/athenas_zero/training.py), [test_losses.py](../tests/test_losses.py), [test_training.py](../tests/test_training.py) e [train_regression.py](../experiments/train_regression.py).  
**Registro:** [Experimento E-003 — hipótese H-01](EVOLUCAO.md#723-experimento-e-003--primeiro-aprendizado-e-hipótese-h-01).

### A1. Aprender não é simplesmente calcular

No laboratório anterior, fornecemos os pesos. Nesta etapa, fornecemos exemplos de entrada e alvo, uma função de perda e um critério de alteração dos parâmetros. O algoritmo parte de parâmetros iniciais e ajusta-os com base na discrepância observada. Não é necessário indicar a fórmula geradora dos alvos ao treinador.

A tarefa experimental é limitada: descobrir a relação linear aproximada entre números de entrada e saída. Conhecemos a relação geradora para poder conferir o resultado. Essa estratégia é importante em engenharia de aprendizado de máquina: antes de tentar resolver um problema sem resposta conhecida, comprovamos o mecanismo em um problema controlado.

### A2. Derivando a função de perda

Considere um neurônio com ativação identidade, $\hat y=w^\top x+b$. A previsão $\hat y$ pode diferir do alvo observado $y$. Definimos o erro $e=\hat y-y$.

O erro simples pode ser negativo ou positivo; médias de erros podem cancelar-se. Ao elevar ao quadrado, obtemos penalidade não negativa e maior sensibilidade a erros de grande magnitude. Escolhemos duas variantes:

$\ell_{\text{quadrática}}(\hat y,y)=(\hat y-y)^2,\qquad \ell_{\text{meia}}(\hat y,y)=\frac12(\hat y-y)^2.$

A segunda possui um fator $1/2$ que simplifica sua derivada: $\partial\ell_{\text{meia}}/\partial\hat y=\hat y-y$. A derivada da primeira é $2(\hat y-y)$. Ambas têm o mesmo minimizador quando aplicadas ao mesmo conjunto, mas escalam o gradiente diferentemente. Mantendo a taxa de aprendizado igual, a atualização com a perda quadrática completa tem o dobro da magnitude da atualização com a meia perda quadrática.

O objetivo do treinador de lote completo é a **média** das perdas individuais:

$J(w,b)=\frac1N\sum_{i=1}^N\ell(f(w^\top x_i+b),y_i).$

A média evita que duplicar todos os exemplos, sem alterar suas proporções, simplesmente duplique a atualização. O teste test_batch_mean_not_sum verifica essa propriedade em um caso determinístico.

### A3. Regra da cadeia: da saída à perda

O módulo neuron.py já calcula as sensibilidades $\partial\hat y/\partial w_j$, $\partial\hat y/\partial x_j$ e $\partial\hat y/\partial b$. Para a meia perda quadrática, a composição produz

$\begin{aligned}
\frac{\partial J}{\partial w_j}&=\frac1N\sum_{i=1}^N(\hat y_i-y_i) f'(z_i)x_{ij},\\
\frac{\partial J}{\partial b}&=\frac1N\sum_{i=1}^N(\hat y_i-y_i) f'(z_i).
\end{aligned}$

Aqui $x_{ij}$ significa a coordenada $j$ da observação $i$, e $f'(z_i)$ é a derivada da ativação. Não se deve confundir essas derivadas com as da saída do neurônio: o erro observado multiplica a sensibilidade, alterando inclusive seu sinal.

No treinador há uma fronteira explícita entre módulos. loss.derivative calcula a derivada da perda em relação à previsão. neuron.derivatives calcula as sensibilidades da saída. O gradiente de cada exemplo surge ao multiplicá-las, como mostrado pelo trecho efetivo:

~~~python
prediction = neuron.forward(sample.inputs)
per_example_loss.append(loss(prediction, sample.target))
factor = loss.derivative(prediction, sample.target)
sensitivities = neuron.derivatives(sample.inputs)
per_example_weights.append(sensitivities.weights.scale(factor).values)
per_example_bias.append(_result(factor * sensitivities.bias))
~~~

As contribuições são reunidas e divididas pelo número de exemplos. A implementação guarda as contribuições por exemplar para transparência didática, consumindo memória proporcional a $Nd$, com $N$ observações e $d$ coordenadas. Futuramente poderemos acumular gradientes sem manter todas as contribuições, medir a economia e comparar a precisão.

### A4. Atualização simultânea e descida do gradiente

Se $\theta=(w,b)$ denota o conjunto dos parâmetros, uma expansão de Taylor de primeira ordem em torno de $\theta$ dá

$J(\theta+\Delta)\approx J(\theta)+\nabla J(\theta)^\top\Delta.$

Escolhendo $\Delta=-\eta\nabla J(\theta)$, para $\eta>0$ pequeno, obtemos

$J(\theta+\Delta)\approx J(\theta)-\eta\|\nabla J(\theta)\|^2.$

Isso explica a direção da descida: o termo de primeira ordem é não positivo. Não garante queda para passos arbitrariamente grandes, nem globalidade de um mínimo em problemas não convexos.

O método utilizado é full-batch gradient descent. Calculamos o gradiente de todos os exemplos sobre o **mesmo estado inicial da época**; só então produzimos novos pesos e novo viés. Não é correto atualizar um peso e calcular a derivada do próximo no estado parcialmente atualizado, pois isso descreve outra regra.

~~~python
new_weights = state.weights.subtract(grad.weights.scale(config.learning_rate))
new_bias = _result(state.bias - _result(config.learning_rate * grad.bias))
state = Neuron(new_weights, new_bias, state.activation)
~~~

O histórico contém a perda média em época 0 (antes de qualquer ajuste), e após cada uma das atualizações. O modelo inicial permanece intacto. Um ponto com gradiente zero não se move por esse algoritmo; em problemas não convexos pode ser mínimo, máximo ou ponto de sela, dependendo da geometria local.

### A5. Calculando uma época à mão

Nosso primeiro experimento utiliza as entradas inteiras $x\in\{-3,-2,-1,0,1,2,3\}$ e os alvos $y=2x+1$. A média das entradas é zero; a média de $x^2$ é $28/7=4$. Portanto a função objetivo com ativação identidade se simplifica:

$J(w,b)=\frac12\left[4(w-2)^2+(b-1)^2\right].$

As derivadas são $\partial_w J=4(w-2)$ e $\partial_b J=b-1$. Com $w=0$, $b=0$ e $\eta=0{,}1$, os gradientes são −8 e −1. A primeira atualização dá

$w_1=0-0{,}1(-8)=0{,}8,\qquad b_1=0-0{,}1(-1)=0{,}1.$

A perda inicial é $J(0,0)=8{,}5$ e a nova perda $J(0{,}8,0{,}1)=3{,}285$. Esses valores coincidiram com a execução real.

Na época seguinte, o novo gradiente de $w$ é $4(0{,}8-2)=-4{,}8$, e o de $b$ é $0{,}1-1=-0{,}9$. Assim $w_2=1{,}28$ e $b_2=0{,}19$. Observe que não fornecemos 2 e 1 ao algoritmo de treinamento; apenas os alvos. A forma fechada foi usada aqui para compreender o comportamento e verificar o resultado.

### A6. Uma referência independente: mínimos quadrados

A exatidão da lei geradora é conhecida, mas dados ruidosos não se ajustam perfeitamente. Precisamos de uma referência que represente o melhor ajuste linear para a amostra, não apenas a lei geradora. Em regressão univariada, anulando as derivadas do erro quadrático e rearranjando as equações, obtemos

$w^*=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}{\sum_i(x_i-\bar x)^2},\qquad b^*=\bar y-w^*\bar x.$

O denominador deve ser diferente de zero, ou seja, as entradas não podem ser todas iguais. A segunda equação vem de $\sum_i(wx_i+b-y_i)=0$; substituí-la na primeira produz a expressão de $w^*$. Essa solução fechada de mínimos quadrados ordinários (OLS) é calculada separadamente no experimento, não usada para atualizar o neurônio.

Quando a matriz Hessiana é positiva definida, como nesta regressão com entradas distintas, existe mínimo global único. Na forma exata de N5, a Hessiana da meia perda média é diagonal com elementos 4 e 1. Isso permite analisar a convergência sem depender apenas de uma curva observada.

### A7. Por que um passo grande demais causa divergência?

A atualização do peso no caso exato pode ser reescrita

$w_{t+1}-2=(1-4\eta)(w_t-2),\qquad b_{t+1}-1=(1-\eta)(b_t-1).$

Para convergência de qualquer estado inicial nesse caso específico, ambos os fatores devem ter módulo inferior a 1. Para o peso, $|1-4\eta|<1$ implica $0<\eta<0{,}5$; para o viés, $0<\eta<2$. A interseção é $0<\eta<0{,}5$. Com $\eta=0{,}1$, os fatores são 0,6 e 0,9. Com $\eta=0{,}6$, o fator do peso é −1,4: o erro muda de sinal e aumenta em magnitude.

Executamos essa contraprova: em 12 épocas, a perda passou de 8,5 para 25713,5976033. Nem todo ajuste resultará em aprendizagem bem-sucedida. A divergência foi prevista pela matemática e observada experimentalmente. A faixa de convergência acima depende da curvatura desta função e não deve ser aplicada automaticamente a modelos distintos.

Em uma quadrática de Hessiana simétrica definida positiva, o passo constante da descida do gradiente convergente em todas as direções satisfaz $0<\eta<2/\lambda_{\max}$, onde $\lambda_{\max}$ é o maior autovalor da Hessiana. A razão é que cada direção própria tem fator de atualização $1-\eta\lambda$. A generalização a funções não quadráticas exige hipóteses adicionais.

### A8. Verificação experimental e generalização delimitada

No experimento E-003, ambos os neurônios começaram com peso zero e viés zero. Treinamos durante 200 épocas à taxa de 0,1. A avaliação foi realizada em entradas não usadas no treinamento. No caso ruidoso, usamos ruído gaussiano independente (desvio padrão 0,3), sementes diferentes e entradas distintas.

| Caso | Amostras de treino | Amostras reservadas para teste | Peso final | Viés final |
|---|---:|---:|---:|---:|
| Exato | 7 | 5 | 2,000000000000 | 0,999999999294 |
| Ruidoso | 25 | 24 | 2,034386832588 | 0,984091825723 |

| Época | Meia perda média exata | Meia perda média ruidosa |
|---:|---:|---:|
| 0 | 8,5 | 7,26246602198 |
| 1 | 3,285 | 3,50930536525 |
| 10 | 0,0610808199705 | 0,114274369513 |
| 50 | 0,0000132806994438 | 0,0528246220971 |
| 100 | 3,52753955431e-10 | 0,0528117609217 |
| 200 | 2,4887069157e-19 | 0,0528117605801 |

Na avaliação, relatamos MSE (perda quadrática média, duas vezes a meia perda média para os mesmos dados). Não compare diretamente meia perda de treino com MSE de teste como se fossem a mesma escala.

| Teste MSE | Modelo aprendido | Solução fechada OLS | Preditor constante |
|---|---:|---:|---:|
| Exato | 4,97741517415e-19 | 0 | 26,85 |
| Ruidoso | 0,0732681030719 | 0,073268103024 | 11,7809189043 |

A diferença máxima entre parâmetros aprendidos e OLS foi de aproximadamente $7{,}055\times10^{-10}$ no caso exato e $6{,}943\times10^{-10}$ no ruidoso. O pequeno erro restante é compatível com o número finito de épocas e a precisão numérica. No problema com ruído, os parâmetros estimados são aproximadamente 2,0344 e 0,9841; a divergência em relação à lei geradora 2 e 1 não significa que o otimizador falhou. O modelo reproduz a melhor solução linear da amostra de treino, e o teste ruidoso não deveria necessariamente ter erro zero.

O resultado mostra aprendizagem em uma tarefa limitada e generalização para esses exemplos sintéticos. O algoritmo já conhece a família de funções afins por sua arquitetura; não descobriu arbitrariamente a forma de toda função possível. Os conjuntos são pequenos e o teste não estabelece validade em dados reais, novas distribuições ou problemas de linguagem. Não estimamos intervalo de confiança populacional a partir dessa única realização. Um estudo profissional ampliaria as repetições, investigaria erro fora da faixa de treino e avaliaria sensibilidade a outras distribuições e níveis de ruído.

### A9. Verificação do gradiente da perda

O laboratório 0.0.2 verificou $\partial\hat y/\partial w$ e $\partial\hat y/\partial b$. Aqui verificamos $\partial J/\partial w$ e $\partial J/\partial b$, uma função diferente.

Para cada ativação e para cada uma das duas perdas, variamos separadamente dois pesos e o viés em $h=10^{-5}$, com os mesmos exemplos. A diferença finita central da média das perdas foi comparada ao gradiente analítico calculado pelo treinador. Os pontos escolhidos são diferenciáveis para ReLU. Foram $4\times2\times3=24$ comparações.

**Resultados:** 24/24 aprovadas; maior discrepância absoluta observada de $1{,}494\times10^{-11}$ usando tolerâncias relativa $10^{-7}$ e absoluta $10^{-9}$. A suíte completa executou 116 métodos de teste (35 novos), todos aprovados. Entre eles estão verificação de atualização simultânea, perda, dimensões, conjuntos vazios, valores não finitos, trajetória de treinamento, regressão com múltiplas entradas, aprendizado de alvos sigmoid e contraexemplo de divergência. As comparações individuais da verificação numérica não constituem métodos unitários adicionais.

### A10. Como reproduzir

No diretório athenas-zero:

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/train_regression.py
~~~

Para experimentar um treinamento mínimo no interpretador:

~~~python
from athenas_zero import Activation, Example, Loss, Neuron, TrainingConfig, Vector, mean_loss, train

initial = Neuron(Vector([0]), 0, Activation.IDENTITY)
training = [Example(Vector([x]), 2*x+1) for x in range(-3, 4)]
result = train(initial, training, TrainingConfig(epochs=200, learning_rate=.1))
test = [Example(Vector([4.5]), 10)]
print(result.model.weights.values, result.model.bias)
print(result.loss_history[0], result.loss_history[-1])
print(mean_loss(result.model, test, Loss.SQUARED))
~~~

Compare a saída com a tabela. Observe que os exemplos de teste não são passados à função train. Não selecione repetidamente a taxa de aprendizado usando o conjunto de teste: use dados de validação quando começar a ajustar hiperparâmetros.

### A11. Exercícios de compreensão

1. Calcule a meia perda quadrática e sua derivada em relação à previsão quando $\hat y=4$, $y=7$.
2. No neurônio identidade com uma entrada $x=2$, alvo 5, peso e viés iniciais 0, calcule o gradiente e a primeira atualização com $\eta=0{,}1$. Calcule a nova perda.
3. Prove que duplicar todos os exemplos de treino não altera a média das perdas nem seu gradiente.
4. Derive a equação do viés de mínimos quadrados partindo de $\partial J/\partial b=0$.
5. Para a quadrática exata de A5, determine o efeito de $\eta=0{,}5$. O erro do peso converge para zero se o peso inicial difere de 2?
6. Por que não podemos interpretar o MSE ruidoso de 0,0733 como evidência de aprendizagem de qualquer função arbitrária?
7. O que deveria acontecer com a atualização quando todos os alvos coincidirem com as previsões?
8. Para um neurônio ReLU inativo com alvo positivo, a perda pode ser positiva e o gradiente zero? Explique.
9. Qual a diferença entre parâmetros aprendidos e hiperparâmetros nesta implementação?

**Gabarito comentado:** (1) 4,5 e −3. (2) inicialmente $\hat y=0$, erro −5, gradientes de peso e viés −10 e −5; novos peso 1 e viés 0,5, previsão 2,5, perda 3,125. (3) numerador e denominador são multiplicados por dois, cancelando o fator. (4) $\sum_i (wx_i+b-y_i)=0$ implica $w\bar x+b=\bar y$. (5) fator $1-4\eta=-1$, erro alterna sem diminuir; não converge para 0 salvo se já for 0. (6) a arquitetura é afim, os dados são sintéticos e pequenos; generalização foi medida apenas nesse protocolo. (7) gradiente zero na perda quadrática e ausência de mudança. (8) sim; a derivada da ativação é zero na região inativa, interrompendo a propagação do gradiente. (9) peso e viés são aprendidos; taxa, épocas, escolha de ativação e função de perda são configurações.

**Ponte para 0.0.4:** uma única transformação afim seguida de ativação monotônica não permite representar XOR por uma fronteira linear. Construiremos uma rede com camadas não lineares, derivaremos a retropropagação camada a camada e verificaremos os gradientes de todos os parâmetros. O passo científico seguinte é H-02, não uma alegação de inteligência geral.

---

## Capítulo 9 — Redes profundas e retropropagação

### 9.1 Composição de camadas

Adotando vetores-coluna, uma camada $l$ computa

$$z^{(l)}=W^{(l)}a^{(l-1)}+b^{(l)},\qquad a^{(l)}=f^{(l)}(z^{(l)}).$$

Se todas as ativações forem identidades, a composição das camadas é afim, independentemente da profundidade. Portanto duas camadas afins sem não linearidade não conseguem solucionar XOR como classificador linear.

### 9.2 Uma demonstração mínima de retropropagação

Considere $h=\sigma(w_1x+b_1)$, $\hat y=w_2h+b_2$ e $L=\tfrac12(\hat y-y)^2$. A cadeia de derivadas fornece

$$
\frac{\partial L}{\partial w_2}=(\hat y-y)h,\qquad
\frac{\partial L}{\partial w_1}=(\hat y-y)w_2h(1-h)x.
$$

Para $x=1$, pesos 1, vieses 0, alvo 1, temos $h\approx0{,}73106$ e $\hat y-y\approx-0{,}26894$. O gradiente de $w_2$ é aproximadamente -0,19661; o de $w_1$, -0,05288. Descendo o gradiente, os pesos aumentam nesse exemplo.

A retropropagação é um procedimento eficiente para computar derivadas reutilizando resultados intermediários. Não é sinônimo de otimização: o gradiente informa sensibilidade; o otimizador decide como mudar parâmetros.

### 9.3 Otimizadores, inicialização e fluxo de gradientes

Descida de gradiente em lote usa todos os exemplos; métodos estocásticos usam amostras ou minibatches. Momentum acumula direção de atualização; Adam estima momentos de primeira e segunda ordem dos gradientes e aplica correções de viés. Antes de implementar Adam, estudaremos suas recorrências e compararemos com SGD em problema controlado.

Inicializar todos os pesos de uma mesma camada com valores idênticos pode preservar simetrias e dificultar que neurônios desenvolvam funções diferentes. Inicializações aleatórias adequadas às dimensões ajudam a controlar a escala das ativações. Gradientes podem explodir ou desaparecer; normalização, inicialização e arquitetura influenciam o fenômeno.

### 9.4 Laboratório XOR

O XOR pode ser representado exatamente em entradas binárias com uma rede pequena usando ReLU:

$$h_1=\max(0,x_1+x_2),\quad h_2=\max(0,x_1+x_2-1),\quad \hat y=h_1-2h_2.$$

| Entrada | $h_1$ | $h_2$ | Saída |
|---|---:|---:|---:|
| (0,0) | 0 | 0 | 0 |
| (0,1) | 1 | 0 | 1 |
| (1,0) | 1 | 0 | 1 |
| (1,1) | 2 | 1 | 0 |

Isto é uma construção manual, não evidência de aprendizado. O verdadeiro experimento inicializará parâmetros aleatórios, calculará gradientes, treinará e comparará a rede a um classificador linear.

**Exercícios:** (9A) derive os gradientes dos vieses no exemplo; (9B) mostre algebricamente por que a composição de duas transformações afins é afim; (9C) compute o XOR manual para as quatro entradas; (9D) defina um teste de diferença finita por parâmetro.

---

## Laboratório 0.0.4 — A primeira rede multicamadas

**Situação:** implementado e testado em 25/12/2026.  
**Pré-requisitos:** composição de funções, álgebra linear, regra da cadeia, derivadas parciais e Laboratórios 0.0.1–0.0.3.  
**Código real:** [network.py](../src/athenas_zero/network.py), [test_network.py](../tests/test_network.py), [train_xor.py](../experiments/train_xor.py).  
**Registro:** [Experimento E-004 — hipótese H-02](EVOLUCAO.md#724-experimento-e-004--rede-multicamadas-e-hipótese-h-02).

### R1. Da unidade à camada

Um neurônio calcula uma transformação afim e uma função de ativação. Uma camada densa reúne múltiplos neurônios, cada um com seu vetor de pesos e viés. Se a entrada possui $d$ coordenadas e a camada possui $m$ neurônios, organizamos os pesos em $W\in\mathbb R^{m\times d}$, com uma linha por neurônio:

$z=Wa+b,\qquad a_{\mathrm{novo}}=f(z).$

A função de ativação atua coordenada por coordenada. Tome, por exemplo, $W=\begin{pmatrix}1&2\\-1&3\end{pmatrix}$, $a=(1,2)^\top$, $b=(0{,}5,-1)^\top$. O produto é $(5,5)^\top$ e a pré-ativação $(5{,}5,4)^\top$. Uma ativação identidade mantém esse vetor. O teste test_layer_forward_and_trace verifica exatamente esse cálculo.

As formas não são meramente convenções de programação: se uma camada gera quatro ativações, a próxima precisa consumir quatro entradas. Em $2\to4\to1$, temos $W^{(1)}$ com forma $4\times2$ e $W^{(2)}$ com forma $1\times4$. O número total de parâmetros é $4\cdot2+4+1\cdot4+1=17$. O baseline $2\to1$ tem três parâmetros.

No código, DenseLayer possui Matrix de pesos, Vector de vieses e Activation. DenseNetwork contém uma tupla de camadas com dimensões validadas. Matrix e Vector continuam sendo os objetos imutáveis desenvolvidos na fundação 0.0.1. A representação não utiliza bibliotecas externas de redes neurais.

### R2. Passagem direta e memória intermediária

Denotemos $a^{(0)}=x$ e, para $l=1,\ldots,L$,

$z^{(l)}=W^{(l)}a^{(l-1)}+b^{(l)},\qquad a^{(l)}=f^{(l)}(z^{(l)}).$

A saída é $a^{(L)}$. A fim de derivar o erro posteriormente, o programa registra a entrada, a pré-ativação e a saída de cada camada em um LayerTrace. Essa memória é transitória dentro do cálculo, não uma memória cognitiva de fatos.

~~~python
def evaluate(self, inputs):
    z = self.weights.matvec(inputs).add(self.biases)
    return LayerTrace(inputs, z, Vector(self.activation(v) for v in z.values))
~~~

O método DenseNetwork.evaluate percorre as camadas em ordem. Cada saída torna-se a entrada da camada seguinte. A avaliação forward retorna somente a saída final. O rastreamento dos intermediários permite examinar saturação, dimensões e erros, além de fornecer os valores necessários às derivadas.

### R3. Por que um neurônio único não resolve XOR?

A disjunção exclusiva booleana vale 1 quando exatamente uma das entradas vale 1:

| $x_1$ | $x_2$ | XOR |
|---:|---:|---:|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

Suponha um neurônio sigmoid com saída classificada como 1 quando $\sigma(w_1x_1+w_2x_2+b)\ge 0{,}5$. Pela monotonicidade da sigmoid, isso equivale a $w_1x_1+w_2x_2+b\ge0$. Para acertar os quatro casos, seria necessário:

$b<0,\quad w_2+b\ge0,\quad w_1+b\ge0,\quad w_1+w_2+b<0.$

Somando as duas desigualdades centrais, $w_1+w_2+2b\ge0$. Logo $w_1+w_2+b\ge-b>0$, contradizendo a última desigualdade. Portanto tal classificador não pode acertar a tabela toda. Essa é uma impossibilidade matemática, não uma limitação que mais épocas ou uma taxa de aprendizado melhor possam eliminar.

Uma composição de camadas **sem** ativações não lineares também não resolve o problema, pois a composição de funções afins permanece afim:

$W_2(W_1x+b_1)+b_2=(W_2W_1)x+(W_2b_1+b_2).$

Ao inserir tanh, ReLU ou outra ativação não linear, a rede deixa de se reduzir a uma transformação afim única. O ganho depende de encontrar parâmetros adequados. É esse o papel do treinamento.

### R4. Inicialização e quebra de simetria

No laboratório anterior, iniciamos um neurônio identidade com parâmetros zero, uma escolha adequada à regressão estudada. Em uma camada com múltiplos neurônios, iniciar todos com pesos idênticos pode manter suas atualizações idênticas, tornando-os redundantes. Inicialização aleatória controlada quebra essa simetria.

Definimos duas escalas. Para uma camada com $d$ entradas e $m$ saídas usamos Glorot uniforme para as ativações identidade, tanh e sigmoid, sorteando de $U[-c,c]$, $c=\sqrt{6/(d+m)}$. Para ReLU usamos He uniforme com $c=\sqrt{6/d}$. Para variável uniforme em $[-c,c]$, média zero e variância $c^2/3$; assim as variâncias teóricas são $2/(d+m)$ e $2/d$, respectivamente. Essas heurísticas procuram equilibrar escalas das ativações e gradientes sob hipóteses simplificadas, não garantem treinamento bem-sucedido.

O código cria um gerador pseudoaleatório Random(seed), local à rede, e amostra os pesos; os vieses começam em zero. Os pesos são originados por nós, sem checkpoints. A semente reproduz a sequência do gerador no ambiente compatível; a reprodutibilidade entre plataformas não é automaticamente garantida bit a bit.

### R5. Derivando a retropropagação

O objetivo de uma amostra com $q$ saídas e vetor-alvo $y$ é

$J=\frac{1}{q}\sum_{k=1}^q \ell(a_k^{(L)},y_k).$

O lote possui $N$ amostras; o objetivo total é a média de seus $J$. A perda média por saída é uma escolha explícita: dobrar o número de coordenadas não dobra automaticamente a escala de todo gradiente.

Defina $\delta^{(l)}=\nabla_{z^{(l)}}J$, o vetor que mede a sensibilidade da perda em relação a cada pré-ativação da camada $l$. No último nível, a regra da cadeia dá

$\delta^{(L)}=\nabla_{a^{(L)}}J\odot f^{(L)\prime}(z^{(L)}),$

onde $\odot$ é o produto elemento a elemento. Cada coordenada do primeiro fator é $\partial\ell/\partial a_k^{(L)}$ dividido por $q$.

Para uma camada intermediária, como $z^{(l+1)}=W^{(l+1)}a^{(l)}+b^{(l+1)}$, a derivada de $z_i^{(l+1)}$ em relação a $a_j^{(l)}$ é $W_{ij}^{(l+1)}$. Portanto

$\frac{\partial J}{\partial a_j^{(l)}}=\sum_i W_{ij}^{(l+1)}\delta_i^{(l+1)},$

ou, em forma vetorial,

$\delta^{(l)}=\left((W^{(l+1)})^\top\delta^{(l+1)}\right)\odot f^{(l)\prime}(z^{(l)}).$

A transposição não é arbitrária. Se $W^{(l+1)}$ tem forma $m_{l+1}\times m_l$, o produto de sua transposta por $\delta^{(l+1)}\in\mathbb R^{m_{l+1}}$ retorna um vetor de dimensão $m_l$, exatamente a dimensão requerida.

Agora derive a perda em relação a um peso da camada atual. Como $z_i^{(l)}=\sum_j W_{ij}^{(l)}a_j^{(l-1)}+b_i^{(l)}$, temos $\partial z_i^{(l)}/\partial W_{ij}^{(l)}=a_j^{(l-1)}$. Consequentemente,

$\nabla_{W^{(l)}}J=\delta^{(l)}(a^{(l-1)})^\top,\qquad \nabla_{b^{(l)}}J=\delta^{(l)}.$

O primeiro termo é um produto externo: se $\delta$ tem dimensão $m$ e $a$ dimensão $d$, ele gera exatamente uma matriz $m\times d$, a forma dos pesos. Isso é diferente do produto interno usado na avaliação.

Trecho efetivo da implementação:

~~~python
slopes = Vector(layer.activation.derivative(z)
                for z in trace.preactivation.values)
delta = _hadamard(upstream, slopes)
dw = Matrix((_result(d*x) for x in trace.inputs.values)
            for d in delta.values)
gradients.append(LayerGradient(dw, delta))
if index > 0:
    upstream = layer.weights.transpose().matvec(delta)
~~~

O algoritmo percorre as camadas de trás para frente reutilizando os valores intermediários. Só depois de calcular e reunir os gradientes de todas as camadas e de todos os exemplos a atualização é realizada. Retropropagação calcula sensibilidades; descida do gradiente usa essas sensibilidades. São operações diferentes.

### R6. Uma rede pequena calculada à mão

Considere duas camadas escalares, identidades, peso inicial $w_1=2$, $w_2=3$, vieses 0, entrada $x=1$, alvo $y=1$. A passagem direta produz $a^{(1)}=2$ e $\hat y=6$. A meia perda quadrática é $12{,}5$.

A última camada tem $\delta^{(2)}=\hat y-y=5$, gradientes $\partial_{w_2}J=5\cdot2=10$ e $\partial_{b_2}J=5$. Recuando uma camada, $\delta^{(1)}=3\cdot5=15$, gradientes $\partial_{w_1}J=15\cdot1=15$ e $\partial_{b_1}J=15$.

Com taxa 0,1, os parâmetros novos são $w_1=0{,}5$, $b_1=-1{,}5$, $w_2=2$, $b_2=-0{,}5$. Esses valores correspondem ao teste test_simultaneous_update_across_layers. Nesse exemplo, a nova previsão é −2,5 e a perda cai para 6,125. Uma taxa arbitrária pode aumentar a perda; o objetivo do teste é verificar a fórmula de atualização simultânea, não garantir convergência.

Observe a necessidade de utilizar $w_2=3$, o estado anterior à atualização, para propagar $\delta^{(1)}$. Usar o novo $w_2=2$ no mesmo cálculo mudaria o método.

### R7. Auditoria do gradiente de toda a rede

Para cada elemento de cada matriz e cada vetor de vieses, alteramos somente aquele parâmetro em $+h$ e $-h$. Aplicamos novamente a avaliação e calculamos a diferença finita central da perda média. Comparamos esse valor com seu equivalente obtido pela retropropagação. O procedimento é caro (duas passagens por parâmetro), mas serve para pequenos modelos como instrumento de validação.

O primeiro modelo de auditoria possui arquitetura 2→3→2→2, três camadas, ativações tanh, sigmoid e identidade, duas coordenadas de saída, 23 parâmetros. O segundo tem 2→2→1, ReLU e sigmoid, nove parâmetros e exemplos deliberadamente afastados do ponto não diferenciável da ReLU. Para cada modelo, auditamos as duas perdas quadráticas disponíveis.

| Modelo | Parâmetros | Comparações | Aprovadas | Maior erro absoluto |
|---|---:|---:|---:|---:|
| Suave 2→3→2→2 | 23 | 46 | 46 | 7,667e-12 |
| ReLU 2→2→1 | 9 | 18 | 18 | 2,473e-12 |

O passo foi $h=10^{-5}$ e as tolerâncias relativa $10^{-7}$ e absoluta $10^{-9}$. Todas as 64 comparações foram aprovadas. A suíte de testes executou 143 métodos, sendo 27 novos, todos aprovados. A verificação multicamadas complementa as auditorias do neurônio; ela não prova o comportamento de todo programa para quaisquer dados ou ativações.

### R8. Aprendendo XOR: comparação experimental

Treinamos uma rede $2\to4\to1$ (tanh oculta, sigmoid final) e um baseline $2\to1$ (sigmoid). Ambos receberam os quatro vértices da tabela e descida do gradiente de lote completo, meia perda quadrática média, taxa 1,0 e 1.200 épocas. A comparação usa as sementes 2026–2030, mesmos dados e quantidade de épocas, mas a rede maior executa mais operações. Fizemos uma execução piloto antes do registro final; os experimentos são exploratórios, não evidência confirmatória independente de seleção de hiperparâmetros.

| Semente | Baseline: acertos | Multicamadas: acertos | Perda final multicamadas |
|---|---:|---:|---:|
| 2026 | 3/4 | 4/4 | 0,000851306 |
| 2027 | 3/4 | 4/4 | 0,000806507 |
| 2028 | 3/4 | 4/4 | 0,000806375 |
| 2029 | 1/4 | 4/4 | 0,000783700 |
| 2030 | 3/4 | 4/4 | 0,000617851 |

O baseline convergiu para perda de aproximadamente 0,125; suas saídas ficaram muito próximas de 0,5, fazendo a classificação depender de diferenças pequenas no limiar. A mediana da perda multicamadas foi 0,000806375. Para a semente 2026:

| Época | Baseline | Rede multicamadas |
|---:|---:|---:|
| 0 | 0,139990715 | 0,134796002 |
| 1 | 0,138600503 | 0,133094970 |
| 10 | 0,131699717 | 0,127691679 |
| 100 | 0,125468495 | 0,114286658 |
| 300 | 0,125004660 | 0,017097822 |
| 600 | 0,125000012 | 0,002699107 |
| 1200 | 0,125000000 | 0,000851306 |

As saídas aprendidas para (0,0), (0,1), (1,0), (1,1) nessa semente foram 0,020355; 0,957567; 0,954729; 0,050458. A rede aprendeu uma função que classifica corretamente os quatro casos. Isso não significa que as saídas sejam probabilidades calibradas; só verificamos os valores e o limiar escolhido.

### R9. A limitação que o acerto perfeito esconde

Todo o domínio do XOR booleano foi usado no treino. Logo, quatro acertos não medem generalização a novos pontos booleanos. Para investigar outra capacidade, definimos explicitamente uma extensão contínua no quadrado unitário:

$g(x_1,x_2)=\mathbf 1[(x_1\ge0{,}5)\ne(x_2\ge0{,}5)].$

Essa função não foi fornecida à rede durante o treinamento, a não ser por seus valores nos vértices. Ela é uma das infinitas extensões possíveis, e o aprendiz não pode inferi-la univocamente apenas pelos quatro exemplos.

Sondamos 16 combinações dos valores 0,1; 0,2; 0,8; 0,9 (afastados da fronteira) e quatro combinações de 0,49; 0,51 (perto da fronteira). Nas cinco sementes, a rede acertou 16/16 sondagens afastadas, porém apenas 2/4 sondagens de fronteira. Todos esses pontos foram mantidos fora do treino.

A conclusão é mais informativa que um único indicador “100%”: a arquitetura não linear permite ajustar a tabela XOR, mas a fronteira de decisão aprendida não coincide precisamente com a extensão escolhida. A falha pode depender da distribuição insuficiente de exemplos, dos parâmetros, da arquitetura e da função objetivo. Em um experimento posterior poderíamos amostrar o interior do quadrado, reservar dados de teste, avaliar erro por distância da fronteira e comparar sementes independentes. Não se deve alterar o modelo repetidamente com base nesses mesmos pontos e depois chamá-los de teste independente.

### R10. Reproduzir, estudar e aprofundar

Os comandos a seguir, executados dentro de athenas-zero, reproduzem a suíte e o experimento documentado.

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/train_xor.py
~~~

A etapa usa CPU, sem framework de aprendizado, e guarda contribuições de gradientes de cada exemplo para clareza. Para modelos grandes, seria necessário limitar memória intermediária, usar minibatches e implementar operações eficientes. Nada disso é exigido para validar a primeira rede pequena; tudo precisará de experimentação futura.

**Exercícios:**

1. Determine as formas das matrizes e dos vieses de uma arquitetura 3→5→2; calcule o número de parâmetros.
2. Refaça a contradição das quatro desigualdades de XOR sem consultar a demonstração.
3. Por que duas camadas identidade não acrescentam uma fronteira não linear?
4. Calcule o produto externo de $\delta=(2,-1)^\top$ e $a=(3,4,5)^\top$.
5. Em uma rede 2→3→1, indique as formas de $\delta^{(2)}$, $(W^{(2)})^\top\delta^{(2)}$ e do gradiente da primeira matriz.
6. Na rede escalar de R6, calcule a previsão após a atualização e explique por que a fórmula correta não implica diminuição da perda para qualquer taxa.
7. Qual é a diferença entre escolher um limiar e calibrar uma probabilidade?
8. Proponha uma experiência em que pontos entre os vértices do XOR sejam usados no treino e uma nova divisão independente seja usada para testar a extensão contínua.

**Gabarito:** (1) matrizes 5×3 e 2×5, vieses 5 e 2; $15+5+10+2=32$. (2) somar as restrições das classes positivas torna a última incompatível com $b<0$. (3) composição de afins é afim. (4) $\begin{pmatrix}6&8&10\\-3&-4&-5\end{pmatrix}$. (5) dimensões 1, 3 e matriz 3×2. (6) nova camada 1: $0{,}5\cdot1-1{,}5=-1$, saída $2(-1)-0{,}5=-2{,}5$, nova perda 6,125, menor neste exemplo; isso, porém, ocorre apenas para estes parâmetros e taxa, não é garantia geral. (7) classificar pelo limiar é uma decisão; calibrar exige que probabilidades correspondam a frequências observadas em dados independentes representativos. (8) questão aberta: defina previamente as partições e métricas por região, incluindo casos próximos à fronteira.

**Ponte para 0.0.5:** a rede neural já aprende tarefas numéricas simples, mas ainda não representa conhecimento explícito, procedência, contradição ou dedução. Investigaremos mecanismos simbólicos e memória antes de integrar modelos de linguagem. A modularidade permitirá testar separadamente a aprendizagem neural e a inferência lógica.

---

## Capítulo 10 — Lógica, memória e inferência

### 10.1 Proposições

Uma proposição possui valor de verdade no modelo lógico adotado. Na lógica clássica, $\neg P$ é negação; $P\land Q$ é conjunção; $P\lor Q$ é disjunção; $P\to Q$ é implicação material, falsa apenas quando antecedente é verdadeiro e consequente falso.

Modus ponens: de $P$ e $P\to Q$, conclui-se $Q$. Não se pode concluir $P$ apenas porque $Q$ é verdadeiro. Esse erro é a afirmação do consequente.

### 10.2 Predicados e quantificação

Predicados descrevem propriedades e relações. $\forall x(P(x)\to Q(x))$ afirma que todo elemento com propriedade $P$ também tem propriedade $Q$. $\exists x P(x)$ afirma existência de ao menos um elemento com a propriedade. Com fatos e regras apropriadas, pode-se aplicar uma regra geral a um indivíduo.

### 10.3 Inferência computacional

Encadeamento progressivo parte de fatos conhecidos e aplica regras até atingir o objetivo ou um ponto fixo. Encadeamento regressivo parte da conclusão desejada e procura premissas que a sustentem. No caso finito de regras simples abaixo, o conjunto de fatos só cresce e a busca termina porque não existem infinitas consequências possíveis.

~~~python
def infer(facts, rules):
    known = set(facts)
    while True:
        new = {conclusion for premises, conclusion in rules
               if set(premises).issubset(known)} - known
        if not new:
            return known
        known.update(new)

rules = [
    (["numero", "inteiro_positivo"], "natural_positivo"),
    (["natural_positivo"], "racional"),
]
assert "racional" in infer({"numero", "inteiro_positivo"}, rules)
~~~

Este mecanismo opera com símbolos proposicionais fixos; não é um solucionador geral da lógica de predicados. Tampouco trata negação, prioridade de regras ou contradições. O experimento futuro deverá acrescentar representação de origem, condições e estado desconhecido.

### 10.4 Memória e conhecimento

A memória pode ser persistente (registros em disco), de trabalho (contexto atual), associativa (recuperação aproximada) ou paramétrica (informação distribuída nos pesos). Guardar informação em arquivo não equivale a treinar um modelo. Recuperar um fato não demonstra que ele foi compreendido.

Athenas deverá distinguir afirmações observadas, inferidas, contestadas e desconhecidas. Uma memória científica registra objeto, fonte, data, confiança e revisão. Uma ausência em um catálogo incompleto não justifica concluir a falsidade do fato.

**Exercícios:** (10A) diferencie modus ponens de afirmação do consequente; (10B) proponha uma cadeia de três regras e mostre as inferências; (10C) explique por que duas fontes conflitantes não devem ser fundidas em um único fato sem revisão.

---

## Laboratório 0.0.5 — Memória e inferência fundamentada

**Situação:** implementado e testado em 25/12/2026.  
**Pré-requisitos:** capítulos 1, 2, 4 e 10; conjuntos, relações, lógica proposicional e predicados.  
**Código real:** [knowledge.py](../src/athenas_zero/knowledge.py), [test_knowledge.py](../tests/test_knowledge.py), [infer_knowledge.py](../experiments/infer_knowledge.py).  
**Registro:** [Experimento E-005](EVOLUCAO.md#725-experimento-e-005--memória-simbólica-e-inferência).

### M1. Da memória paramétrica à representação explícita

Nos laboratórios anteriores, uma rede aprendeu parâmetros numéricos ajustando uma função de perda. Esses pesos correspondem a regularidades dos dados, mas não constituem um catálogo de proposições com fontes. Uma saída neural convincente, por si só, não informa quais registros sustentam sua afirmação.

Nesta fase, investigamos um paradigma diferente. A memória simbólica conserva afirmações explícitas, relações e regras. Pode recuperar o que foi armazenado, deduzir consequências segundo um procedimento definido e indicar a ausência ou incompatibilidade de evidências. O mecanismo não treina redes, não infere espontaneamente regras da experiência e não garante a verdade do conhecimento no mundo. A vantagem experimental é tornar rastreável o vínculo entre premissas fornecidas e conclusões.

### M2. Predicados, termos e literais

Em lógica, um predicado pode representar uma propriedade ou relação. Por exemplo, $edge(a,b)$ indica uma aresta dirigida de $a$ a $b$ em um grafo. Sua aridade é 2. A ordem é relevante: $edge(a,b)$ não implica $edge(b,a)$.

Uma constante designa um objeto particular, como a ou b. Uma variável representa um termo que poderá ser substituído por uma constante, como $x$. Um **átomo fundamentado** ou ground atom não contém variáveis. Um literal é um átomo ou sua negação. Nossa implementação usa dois sinais explícitos e não confunde uma cadeia de texto com uma variável. A string "?x" é constante no contrato; Variable("x") é variável.

| Tipo | Representação | Responsabilidade |
|---|---|---|
| Variable | nome explícito | Marcador de substituição em regras e consultas por padrão |
| Literal | predicado, tupla de termos, sinal | Relação positiva ou negativa |
| Fact | literal fundamentado e fonte | Afirmação diretamente armazenada |
| Rule | nome, premissas e conclusão | Procedimento de dedução |
| KnowledgeBase | fatos e regras imutáveis | Memória explícita e snapshots locais |
| ProofStep | literal, fonte/regra, premissas, rodada | Justificativa rastreável de uma afirmação |
| InferenceResult | mapeamento imutável de provas | Fecho da base sob as regras fornecidas |
| Answer | consulta, estado e duas provas | Evidência favorável e contrária |

Não armazenamos expressões executáveis. Os predicados são identificadores e as constantes são textos opacos; não interpretamos seus conteúdos como comandos. Uma afirmação precisa indicar fonte e não pode conter variável. A aridade de cada predicado é fixa na base. Regras devem possuir ao menos uma premissa, e toda variável da conclusão deve ocorrer em alguma premissa. Esta última restrição é chamada segurança ou restrição de alcance da variável.

### M3. Quatro estados de evidência

Em algumas abordagens clássicas, de uma contradição $P$ e $\neg P$ é possível deduzir qualquer proposição pela forma conhecida como princípio de explosão. Para uma base de informações provenientes de várias fontes, isso seria um comportamento operacional inadequado: uma divergência entre duas fontes não deve justificar uma conclusão sobre um assunto completamente alheio.

O motor usa literais assinados como registros independentes. Para consulta concreta $P$, pergunta se existe uma prova de $P$ e se existe uma prova de $\neg P$.

| Prova de P | Prova de ¬P | Estado |
|---|---|---|
| Sim | Não | Sustentado (SUPPORTED) |
| Não | Sim | Refutado (REFUTED) |
| Sim | Sim | Contraditório (CONFLICT) |
| Não | Não | Desconhecido (UNKNOWN) |

Essa distinção é relativa à base. "Sustentado" não significa verdade objetiva, "refutado" não significa prova de falsidade universal. Quando nenhuma prova existe, não deduzimos automaticamente a negação. Este é um contrato de mundo aberto no sentido de não adotar negação por ausência de evidência.

O mecanismo possui comportamento não explosivo: só aplica as regras fornecidas. Isso não equivale à implementação de todo um sistema formal de lógica paraconsistente, nem impede um pesquisador de escrever regras inadequadas. Se uma regra explícita utilizar conjuntamente $P$ e $\neg P$ para gerar uma solicitação de revisão, essa dedução é permitida. O código não inventa conclusões arbitrárias.

### M4. Substituição e casamento de padrões

Considere a regra

$\forall x,y\ [edge(x,y)\to reach(x,y)].$

A memória contém $edge(a,b)$, portanto a substituição $\theta=\{x\mapsto a,y\mapsto b\}$ torna a premissa correspondente ao fato. Podemos instanciar a conclusão para obter $reach(a,b)$.

Uma segunda regra é

$\forall x,y,z\ [(reach(x,y)\land edge(y,z))\to reach(x,z)].$

A variável $y$ aparece em duas premissas; sua substituição precisa ser a mesma em ambas. Se sabemos reach(a,b) e edge(c,d), a regra não autoriza reach(a,d), pois b não coincide com c. Se sabemos edge(b,c), então reach(a,c) é dedutível.

O método _unify realiza uma forma restrita de casamento entre um literal-padrão e um literal fundamentado. Ele verifica assinatura (predicado, aridade e sinal), copia as substituições existentes e compara cada termo. Se uma variável já estiver associada a uma constante diferente, rejeita a combinação. O seguinte trecho corresponde ao código real:

~~~python
if isinstance(t, Variable):
    if t in result and result[t] != value:
        return None
    result[t] = value
elif t != value:
    return None
~~~

Não se trata de um unificador de primeira ordem geral entre termos arbitrariamente aninhados. O motor não possui símbolos funcionais, unificação entre dois padrões livres ou quantificação existencial na cabeça da regra. Essa restrição é deliberada: queremos estudar um núcleo finito, auditável e reproduzível antes de ampliar a linguagem lógica.

Variáveis repetidas são um caso importante: $edge(x,x)$ só casa com uma aresta de um nó para ele mesmo. A suíte verifica essa propriedade, assim como regras com constantes e premissas negativas explícitas.

### M5. Encadeamento progressivo e ponto fixo

Seja $S_0$ o conjunto de literais fundamentados afirmados na memória. Seja $R$ um conjunto finito de regras. Denote por $T_R(S)$ todas as conclusões obtidas instanciando as regras cujas premissas se encontram em $S$. A estratégia síncrona de saturação produz:

$S_{t+1}=S_t\cup T_R(S_t).$

Como $S_t\subseteq S_{t+1}$, o conjunto só cresce. Quando $S_{t+1}=S_t$, chegamos a um ponto fixo: nenhuma regra gera informação nova. O algoritmo termina nesse estado.

Por que essa arquitetura tem um universo finito? Não há funções que criem termos arbitrariamente novos, e todas as variáveis da conclusão estão ligadas às premissas. Os termos disponíveis são constantes que aparecem na base ou nas regras. Se existirem $C$ constantes e predicados de aridades $a_1,\ldots,a_p$, o número de literais fundamentados assinados é no máximo

$2\sum_{i=1}^p C^{a_i},$

com o caso de aridade zero representando uma combinação sem argumentos. É um limite combinatório; pode ser enorme. Regras seguras e finitude não garantem um programa rápido.

A implementação indexa os literais por predicado, aridade e sinal. Em cada rodada, busca combinações consistentes para as premissas, reúne suas conclusões novas e acrescenta-as após terminar a rodada. Consequências recém-inseridas só podem servir de premissa na rodada seguinte. O número de rodadas produtivas está registrado na saída. Há limites de fatos, rodadas e tentativas de casamento, caso o custo se torne elevado.

Se um limite for alcançado, o motor lança InferenceLimitError. Retornar UNKNOWN para consulta de uma saturação interrompida seria confundir ausência de evidência com ausência de tempo suficiente para procurar evidência. Portanto um resultado de inferência disponível representa um fecho concluído dentro dos limites.

### M6. Por que ciclos não devem gerar deduções infinitas?

Suponha as regras $p(x)\to q(x)$ e $q(x)\to p(x)$. Sem fatos iniciais sobre p ou q, nenhuma regra possui premissa sustentada e o ponto fixo é vazio. Se houver p(a), a primeira regra deriva q(a); a segunda retorna p(a), que já pertence ao conjunto. Como só adicionamos literais inéditos, o ciclo termina.

Não confundimos “aplicar uma regra novamente” com “obter um fato novo”. O mecanismo deduplica consequências. Uma prova é a primeira derivação registrada ou a afirmação direta disponível desde a rodada zero. Cada consequência derivada refere-se a premissas de rodadas estritamente anteriores, de modo que o grafo escolhido de justificativas é acíclico, mesmo quando o grafo original de relações possui ciclos.

As afirmações duplicadas com fontes distintas não são descartadas como uma única fonte: agrupamos todas as fontes diretas para o mesmo literal. Deduções alternativas, por outro lado, não são enumeradas. Escolhemos uma prova determinística, suficiente para rastrear uma conclusão, com custo menor. A seleção depende da ordem de regras e fatos; não equivale a escolher a melhor fonte.

### M7. Explicar uma conclusão: demonstração no console

A seguir, definimos dois fatos e duas regras:

~~~python
from athenas_zero import Fact, KnowledgeBase, Literal, Rule, Variable

x,y,z = Variable("x"),Variable("y"),Variable("z")
facts = [
    Fact(Literal("edge", ("a","b")), "mapa-1"),
    Fact(Literal("edge", ("b","c")), "mapa-2"),
]
rules = [
    Rule("direct", (Literal("edge",(x,y)),), Literal("reach",(x,y))),
    Rule("extend", (Literal("reach",(x,y)),Literal("edge",(y,z))), Literal("reach",(x,z))),
]
kb = KnowledgeBase(facts,rules)
answer = kb.infer().query(Literal("reach",("a","c")))
print(answer.status.value)
for step in answer.support:
    print(step.literal, step.sources, step.rule)
~~~

A memória recorda diretamente as duas arestas. Na primeira rodada, infere reach(a,b) e reach(b,c). Na segunda, infere reach(a,c). O resultado apresenta a prova em ordem de dependência, isto é, primeiro as premissas, depois as conclusões. Se acrescentarmos a negação explícita de reach(a,c) proveniente de uma fonte divergente, a consulta exibirá CONFLICT com uma prova para cada lado.

A busca recall retorna os fatos armazenados e suas fontes mesmo antes de aplicar regras. A busca match sobre o fecho retorna literais sustentados que casam com um padrão. A consulta query exige literal concreto, sem variáveis, para distinguir corretamente suporte e refutação. Um predicado ausente não obtém uma resposta inventada.

### M8. Persistência auditável

A memória necessita sobreviver ao encerramento de um programa. O método to_json serializa fatos e regras em um esquema versionado. O campo schema indica a versão; uma variável possui representação distinta da constante textual. Fatias do resultado derivado não são persistidas como fatos diretos: o motor recomputa o fecho ao carregar a base. Essa separação impede que conclusões derivadas sejam confundidas com testemunhos originalmente armazenados.

~~~python
kb.save("snapshot.json")
loaded = KnowledgeBase.load("snapshot.json")
assert loaded == kb
~~~

O save escreve um arquivo temporário no diretório de destino, descarrega (flush) o buffer, sincroniza o arquivo e efetua substituição com os.replace. Isso reduz o risco de deixar um arquivo parcialmente escrito em uma edição normal. Não garante a durabilidade de todas as operações em todos os sistemas de arquivos após uma falha elétrica, nem resolve atualizações concorrentes, controle de acesso, criptografia ou histórico de alterações. Essas capacidades exigiriam uma camada de armazenamento adicional.

from_json rejeita chaves duplicadas, versão incompatível, tipos de estrutura inválidos, variáveis em fatos e regras inválidas; to_json não serializa código executável. A existência de uma fonte em texto não prova a confiabilidade dessa fonte. Em um projeto real seriam necessários controles de autorização, verificação de origem, revisão e proteção de informações privadas. Nunca publique snapshots privados no repositório público.

### M9. Experimento com referência independente

Construímos um grafo dirigido sintético com seis nós e cinco arestas:

- a→b, b→c, c→d, d→b e e→f;
- dois registros de procedência para edge(a,b);
- negação explícita de reach(a,d) e reach(e,a).

A regra de alcance considera caminhos com pelo menos uma aresta. O ciclo b→c→d→b torna possível retornar aos nós do ciclo por um caminho não vazio. Portanto reach(b,b) é dedutível, embora reach(a,a) não o seja neste grafo. A referência de avaliação foi implementada separadamente via busca em largura, sem reutilizar o motor de regras. A referência calcula alcance positivo e combina esse resultado com o conjunto de objeções explícitas.

O conjunto inicial possuía 8 afirmações com origem e 7 literais distintos. O fecho produziu 20 literais distintos em três rodadas produtivas, realizando 182 tentativas de casamento. O baseline retém os mesmos fatos, mas nenhuma regra.

| Consulta | Baseline | Inferência |
|---|---:|---:|
| 36 pares do grafo fixo | 23/36 | 36/36 |
| 720 pares em 20 grafos gerados | 388/720 | 720/720 |
| Total descritivo | 411/756 | 756/756 |

Os 20 grafos adicionais vieram de um gerador determinístico com semente 2026: cada par foi incluído como aresta com probabilidade 0,25 e recebeu objeção negativa de alcance com probabilidade 0,10, independentemente. Em todos eles, com seis nós por grafo, a implementação respondeu às 36 consultas em concordância com a referência.

| Estado esperado e obtido | Grafo fixo | Grafos gerados |
|---|---:|---:|
| Sustentado | 12 | 308 |
| Refutado | 1 | 42 |
| Contraditório | 1 | 24 |
| Desconhecido | 22 | 346 |

No caso específico reach(a,d), a prova positiva registrada pelo motor teve seis passos: três fatos de aresta e três aplicações de regras; a prova negativa teve um passo, a fonte divergente. O estado foi CONFLICT, e a consulta unrelated(a) permaneceu UNKNOWN. O snapshot JSON temporário foi gravado, lido e comparado com a base original: fatos, regras e provas recomputadas coincidiram.

A suíte completa teve **180 métodos de teste aprovados, 37 deles novos**. O experimento de 756 consultas é separado desses métodos. Entre os testes novos há conflitos, ausência de fatos, ciclos, segurança das regras, variáveis repetidas, persistência, consistência de aridade e recusa de inferência incompleta por limite.

### M10. A diferença entre dedução e generalização estatística

O resultado de 756/756 não significa que Athenas compreende texto ou descobre regras do mundo. Fornecemos todas as regras de alcance e grafos artificiais. O algoritmo delas deriva consequências verificáveis. O sucesso mostra que, nesse domínio, o motor de inferência formal coincide com a busca independente e supera a mera recuperação de registros.

O baseline não contém as regras necessárias, exatamente por isso perde muitas inferências; não se mede superioridade geral sobre um classificador neural, um banco de grafos otimizado ou uma implementação madura de Datalog. Medimos a contribuição da inferência sobre a recuperação direta. Em bases grandes, as junções podem consumir muito tempo e memória; o algoritmo elementar deverá evoluir mediante índices mais específicos, avaliação seminaive e outras otimizações. Ainda não ligamos a memória ao modelo neural de linguagem, nem permitimos que uma rede gere ou confirme fatos automaticamente.

### M11. Exercícios de compreensão

1. Explique a diferença entre $edge(a,b)$, $edge(x,b)$ e $¬edge(a,b)$. Qual deles é aceito como fato diretamente armazenado?
2. Dados edge(a,b), edge(b,c) e edge(c,d), mostre as três rodadas necessárias para reach(a,d), usando as regras direct e extend.
3. Uma base possui p(a) e ¬p(a), mas não contém regras para q. Qual é o estado de q(a)? Justifique.
4. Se a base possui ¬p(a) e a regra ¬p(x)→q(x), qual a resposta para q(a)? E se não existir nenhuma evidência sobre p(a)?
5. A regra p(x)→q(y) não é aceita. Por quê? Que alteração a torna segura?
6. Se o universo possui três constantes e dois predicados, um de aridade 1 e outro de aridade 2, calcule o limite superior de literais assinados.
7. Em um grafo com um ciclo a→b→a, derive os quatro alcances sustentados. Por que isso não produz um número infinito de literais?
8. Explique por que uma falha por orçamento não deve ser transformada em UNKNOWN.
9. Qual informação seria perdida se persistíssemos as conclusões sem suas premissas ou sem distinguir fatos originais?
10. Proponha uma avaliação com uma regra fornecida incorretamente. De que forma os testes de corretude do mecanismo poderiam passar enquanto as conclusões fossem factualmente erradas?

**Gabarito comentado:** (1) a primeira é uma relação positiva concreta, a segunda um padrão com variável, a terceira um literal negativo concreto. Primeiro e terceiro podem ser fatos com fonte. (2) rodada 1: alcances diretos; rodada 2: reach(a,c); rodada 3: reach(a,d). (3) desconhecido, porque nenhuma conclusão sobre q decorre das regras. (4) sustentado no primeiro caso; desconhecido no segundo. (5) y não ocorre nas premissas; p(x)→q(x), por exemplo, é segura. (6) $2(3+3^2)=24$. (7) reach(a,b), reach(b,a), reach(a,a) e reach(b,b); os resultados repetidos não são adicionados. (8) a busca incompleta não estabelece ausência de prova. (9) a origem da conclusão e sua cadeia justificativa, além da possibilidade de reavaliar regras. (10) aberta: uma inferência pode ser formalmente correta relativamente a premissas ou regras equivocadas; valide também a adequação do conhecimento ao domínio.

**Ponte para 0.0.6:** fatos, regras e consultas são representados por estruturas formais. O próximo desafio é representar texto natural por unidades computacionais próprias (tokens) e estudar regularidades probabilísticas. Não suporemos que transformar texto em tokens resolve semântica ou que um modelo de linguagem já sabe alimentar corretamente esta base simbólica.

---

## Capítulo 11 — Linguagem natural e modelos de linguagem

### 11.1 Linguagem, significado e representação

Linguística computacional investiga como formalizar aspectos da linguagem. Morfologia estuda constituição das palavras; sintaxe, suas relações estruturais; semântica, significados; pragmática, intenção em contexto. "Bicha", por exemplo, pode designar fila em Portugal e carregar outros sentidos no Brasil. A sequência de caracteres é a mesma, mas a interpretação exige contexto e conhecimento da situação.

### 11.2 Tokenização

Um tokenizador transforma texto em unidades e índices. Caracteres, bytes, palavras e subpalavras são escolhas distintas. Um tokenizador por palavra pode ter vocabulário grande e enfrentar palavras desconhecidas. Um tokenizador por caracteres possui vocabulário menor, mas sequências mais longas.

Byte-pair encoding (BPE), em sua forma clássica aplicada a tokenização, aprende fusões sucessivas de pares frequentes de unidades em um corpus de treino. Athenas deverá construir seu próprio vocabulário e regras de fusão ou estudar uma alternativa; nenhum tokenizador já treinado será incorporado.

Cuidados: Unicode, normalização, quebras de linha, marcadores especiais, reversibilidade e tratamento de unidades desconhecidas. Dividir os dados antes de ajustar o tokenizador evita vazamento de informações.

### 11.3 Modelagem probabilística

Pela regra da cadeia da probabilidade,

$$P(t_1,\ldots,t_n)=\prod_{i=1}^n P(t_i\mid t_1,\ldots,t_{i-1}).$$

Um modelo de linguagem autorregressivo estima essas distribuições condicionais. Um unigram model ignora contexto; bigram usa apenas o token anterior. Embora simples, bigramas constituem um excelente baseline.

~~~python
from collections import Counter, defaultdict

def fit_bigrams(sequences):
    counts = defaultdict(Counter)
    for tokens in sequences:
        seq = ["<BOS>", *tokens, "<EOS>"]
        for prev, nxt in zip(seq, seq[1:]):
            counts[prev][nxt] += 1
    return counts

def prob_next(counts, prev, nxt, vocabulary, alpha=1.0):
    if nxt not in vocabulary or alpha <= 0:
        raise ValueError("Token ou suavização inválida")
    row = counts.get(prev, {})
    return ((row.get(nxt, 0) + alpha)
            / (sum(row.values()) + alpha * len(vocabulary)))
~~~

Com um vocabulário de saídas contendo todos os tokens possíveis (inclusive EOS, mas não BOS), a suavização aditiva atribui probabilidades não nulas a pares não vistos. Esse modelo não compreende textos como um leitor humano; apenas estima regularidades locais.

### 11.4 Embeddings e avaliação

Uma matriz de embeddings $E\in\mathbb{R}^{V\times d}$ associa cada token do vocabulário de tamanho $V$ a um vetor de dimensão $d$. Os vetores poderão ser inicializados e aprendidos com os demais parâmetros do modelo. Não constituem um dicionário inequívoco de conceitos.

A perplexidade de um modelo em $N$ tokens é

$$\operatorname{PPL}=\exp\left(-\frac1N\sum_{i=1}^N\ln P_\theta(t_i\mid t_{<i})\right).$$

Perplexidade menor indica melhor previsão no conjunto avaliado, com o mesmo protocolo e tokenização. Não garante factualidade, raciocínio ou qualidade artística. Comparar perplexidades entre tokenizações diferentes diretamente pode ser enganoso.

Na geração, escolhemos o próximo token a partir da distribuição e o acrescentamos à sequência. Temperatura positiva divide logits antes do softmax; valores menores concentram a distribuição e valores maiores a tornam mais dispersa. Isso altera amostragem, não necessariamente a qualidade do modelo.

**Exercícios:** (11A) represente uma frase em tokens de caractere e de palavra; (11B) explique a suavização; (11C) calcule a probabilidade de dois tokens condicionais com probabilidades 0,5 e 0,25; (11D) por que fluência não demonstra verdade?

---

## Laboratório 0.0.6 — Representação linguística

**Situação:** implementado e testado em 25/12/2026.  
**Pré-requisitos:** capítulos 2, 4, 6 e 11.  
**Código real:** [tokenization.py](../src/athenas_zero/tokenization.py), [corpus.py](../src/athenas_zero/corpus.py), [ngram.py](../src/athenas_zero/ngram.py), [teste](../tests/test_language.py), [gerador de corpus](../experiments/build_synthetic_corpus.py), [avaliação](../experiments/evaluate_language.py).  
**Dados:** [manifesto](../data/synthetic_pt_v1/manifest.json), [vocabulário aprendido](../data/synthetic_pt_v1/tokenizer_bpe64.json).  
**Registro:** [Experimento E-006 — H-03](EVOLUCAO.md#726-experimento-e-006--representação-linguística-e-primeiros-baselines).

### T1. A linguagem escrita é uma sequência de símbolos, não de números naturais prontos

Um computador recebe uma representação binária da linguagem escrita. Unicode atribui pontos de código a caracteres. Uma codificação específica, como UTF-8, transforma esses pontos de código em bytes. Um byte possui 8 bits e 256 valores possíveis, de 0 a 255. UTF-8 usa comprimento variável: a letra A é representada por um byte, enquanto diversos caracteres acentuados e emojis requerem mais bytes.

Exemplo: "A" possui byte hexadecimal 41; "é" (U+00E9) possui bytes C3 A9. O caractere visualmente semelhante produzido com e e acento combinante, sequência U+0065 U+0301, tem bytes 65 CC 81. As duas representações podem aparecer iguais na tela, mas não possuem os mesmos bytes. Athenas decide preservar essa distinção no tokenizador. A deduplicação do corpus pode comparar formas normalizadas, mas a codificação do texto é reversível sem transformação.

Um token é a unidade discreta escolhida para um modelo. Ele não corresponde necessariamente a uma palavra, uma sílaba ou um morfema. Um modelo por bytes tem cobertura integral de textos Unicode válidos independentemente de já ter visto determinados caracteres. Seu custo é produzir sequências frequentemente longas. Um tokenizador por palavras reduz o comprimento em alguns casos, porém precisa lidar com vocabulário, pontuação, variabilidade morfológica e termos inéditos.

Nossa implementação utiliza bytes como base e aprende fusões de pares de tokens, de modo que palavras, partes de palavras ou sequências de espaços e letras frequentes possam adquirir novos IDs sem depender de um vocabulário de terceiro.

### T2. Vocabulário, marcadores e reversibilidade

A classe Tokenizer representa uma tabela imutável de fusões. Sem fusões, os tokens são bytes. Escolhemos uma convenção explícita:

| Intervalo ou ID | Significado |
|---|---|
| 0–255 | Um byte UTF-8 |
| 256 | BOS: início do documento |
| 257 | EOS: término do documento |
| 258 em diante | Fusões BPE aprendidas |

Os marcadores são IDs separados, não textos que seriam confundidos com bytes do usuário. BOS inicia o contexto e EOS permite ao modelo probabilístico aprender quando um documento termina. O tokenizador só inclui esses marcadores quando boundaries=True. Na decodificação, se boundaries=True, exigimos BOS na primeira posição e EOS na última, sem marcadores internos; em modo comum qualquer marcador é rejeitado.

~~~python
from athenas_zero import Tokenizer

tok = Tokenizer()
ids = tok.encode("Aé", boundaries=True)
assert ids == (256, 65, 195, 169, 257)
assert tok.decode(ids, boundaries=True) == "Aé"
~~~

A reversibilidade exige que os bytes obtidos representem UTF-8 válido. Nem toda sequência arbitrária de IDs constitui texto válido, mesmo quando os IDs são conhecidos. O modo estrito lança UnicodeDecodeError para um fluxo de bytes inválido em vez de substituí-lo silenciosamente. Essa distinção será importante quando um modelo futuro começar a gerar tokens: uma distribuição sobre bytes não garante por si só que os bytes escolhidos isoladamente formem UTF-8.

### T3. Byte-pair encoding (BPE) aprendido do zero

O princípio é contar pares adjacentes de tokens no corpus de treino, escolher um par frequente e substituí-lo por um novo token. Em nossa convenção, os documentos são sequências independentes e as fusões nunca atravessam seus limites. Se dois pares possuem a mesma frequência, escolhemos aquele com menor par de IDs em ordem lexicográfica, garantindo desempate determinístico.

Considere um único documento "ababab", codificado como [97,98,97,98,97,98]. O par (97,98) ocorre três vezes. Primeira fusão: recebe ID 258; o documento se torna [258,258,258]. O par (258,258) aparece duas vezes como pares adjacentes contados com sobreposição, mas a substituição procede sem sobreposição, da esquerda para a direita. Segunda fusão: recebe ID 259; o documento se torna [259,258]. O ID 259 representa "abab", e o 258, "ab". Ao expandir 259 e 258, obtemos exatamente o texto original.

O núcleo executa esta operação:

~~~python
while k < len(ids):
    if k+1 < len(ids) and (ids[k], ids[k+1]) == pair:
        output.append(replacement)
        k += 2
    else:
        output.append(ids[k])
        k += 1
~~~

O método fit_bpe conta pares somente nos documentos recebidos, aprende uma sequência de fusões e registra-a. Encode reaplica essa sequência na ordem de aprendizagem. Decode concatena os bytes associados aos IDs e decodifica UTF-8 estritamente. As fusões respeitam referências a tokens anteriores, impedindo ciclos na definição do vocabulário. A implementação também rejeita fusões de BOS/EOS e limita a quantidade de fusões e o tamanho de tokens expandidos. Essas restrições evitam tabelas malformadas que causariam expansão desproporcional.

No experimento, iniciamos com 258 IDs e aprendemos 64 fusões, obtendo 322. Não se assume que as fusões sejam morfemas linguísticos: são regularidades de coocorrência de bytes. O vocabulário é persistido como uma tabela JSON versionada e verificado por reconstrução independente a partir do conjunto de treino.

### T4. Um corpus é uma decisão científica

Dados não são um detalhe administrativo. Um corpus inadequado pode fazer um modelo parecer capaz porque seus textos de teste repetem o treino, ou porque seus critérios não medem a finalidade desejada. Athenas utiliza nesta etapa um corpus totalmente sintético e original, produzido por um programa determinístico: 8 locais, 10 ações, 4 complementos e duas disposições sintáticas selecionadas por índice; 320 documentos distintos.

| Divisão | Documentos | Função |
|---|---:|---|
| Treino | 200 | Aprender fusões e contar transições |
| Validação | 60 | Observar comportamento sem ajustar parâmetros nesta etapa |
| Teste | 60 | Avaliar o protocolo fixado |

O embaralhamento foi realizado com a semente 20261225 antes de aprender o tokenizador. Cada arquivo JSONL contém identificador e texto, e seu SHA-256 é fornecido no manifesto. O carregador verifica conteúdo e contagem, exige IDs únicos e impede duplicatas de texto após NFC, casefold e normalização de espaços. Essa verificação não detecta todo parafraseamento ou reutilização de molde.

Não se deve chamar este corpus de representativo do português brasileiro. Suas frases repetem construções e parte do vocabulário, e a divisão é por documentos, não por famílias de moldes. Não utilizamos obras de terceiros ou dados pessoais. O material é uma construção sintética do próprio projeto, com origem e escopo documentados, sem atribuição de nova licença de redistribuição. Um corpus futuro deverá ter fontes licenciadas ou autorizadas, diversidade maior e documentação de como evitamos contaminação.

### T5. Do token ao modelo probabilístico

Um modelo de linguagem estima a probabilidade de uma sequência pelas probabilidades condicionais:

$P(t_1,\ldots,t_n)=\prod_{i=1}^{n}P(t_i\mid t_1,\ldots,t_{i-1}).$

Um unigrama aproxima cada probabilidade pela distribuição marginal dos tokens, ignorando os anteriores. Um bigrama utiliza somente o token imediatamente anterior:

$P_{\text{uni}}(t_i)\qquad P_{\text{bi}}(t_i\mid t_{i-1}).$

Sob o modelo bigrama, se o token anterior for um espaço, as previsões podem favorecer certos inícios; se for uma letra específica, as previsões podem favorecer combinações habituais. Entretanto, o bigrama não mantém o significado integral de uma frase: a aproximação de Markov de primeira ordem descarta todo contexto anterior ao último token.

Imagine os documentos de treino "ab" e "ac", em tokenização por bytes. Incluímos BOS e EOS. O modelo unigram conta a duas vezes, b uma, c uma, EOS duas, totalizando seis alvos previstos. O modelo bigram registra:

- BOS → a, duas vezes;
- a → b, uma vez, e a → c, uma vez;
- b → EOS e c → EOS, uma vez cada.

Não criamos uma transição EOS→BOS entre os documentos. Esse detalhe evita que a última letra de um texto seja usada para prever o início de outro.

### T6. Suavização e seu fundamento

Se estimarmos probabilidade apenas pela frequência relativa, um par nunca visto obterá probabilidade zero. Isso não significa que seja impossível; significa que nossa amostra não contém aquela observação. Ao avaliar um evento com previsibilidade zero, $-\ln0$ é infinito. Um corpus pequeno torna esse problema frequente.

Usamos suavização aditiva. Com $V$ possíveis tokens de saída, contagem $c(t)$ e total $N$, o unigrama prevê

$P_\alpha(t)=\frac{c(t)+\alpha}{N+\alpha V},\quad \alpha>0.$

O bigrama usa contagens condicionais:

$P_\alpha(t\mid u)=\frac{c(u,t)+\alpha}{c(u)+\alpha V}.$

Se $u$ nunca aparece como contexto, todas as contagens são zero, e a distribuição torna-se uniforme, $1/V$. O total dos numeradores é o denominador; portanto as probabilidades somam 1. O vocabulário de saída exclui BOS, mas inclui EOS. No tokenizador de bytes, $V=257$; no BPE64, $V=321$.

Com alfa 1, no exemplo "ab", "ac", $P_{\text{uni}}(a)=(2+1)/(6+257)=3/263$. Para o bigrama $P(b\mid a)=(1+1)/(2+257)=2/259$. Esses valores foram conferidos em testes unitários. No corpus experimental empregamos alfa 0,1 fixo; valores escolhidos em aplicações reais devem ser avaliados no conjunto de validação, antes de examinar o teste.

O código calcula diretamente o logaritmo da probabilidade por diferença de logaritmos:

~~~python
return log(count + alpha) - log(denominator)
~~~

Isso permite acumular perda sem multiplicar longas sequências de probabilidades. Guardamos contagens e totais em mapas imutáveis; avaliar não altera o modelo.

### T7. Entropia cruzada, perplexidade e bits por byte

A perda em nats de uma sequência é

$\operatorname{NLL}=-\sum_{i=1}^N\ln P_\theta(t_i\mid contexto).$

A entropia cruzada média é $H=\operatorname{NLL}/N$. A perplexidade é $\exp(H)$. Ela pode ser entendida como o número efetivo de opções equiprováveis associado à perda média. Um modelo uniforme sobre 257 alvos possui perplexidade 257. Perplexidade próxima de 1 significa alta probabilidade atribuída aos tokens observados, não necessariamente factualidade.

Trocar a tokenização troca a unidade de medida. Um token de byte e um token de subpalavra podem representar quantidades muito diferentes de texto. Portanto não comparamos perplexidade entre tokenizações como se o denominador fosse o mesmo. Relatamos uma quantidade adicional na escala dos bytes originais:

$\mathrm{bits/byte}=\frac{\operatorname{NLL}}{\ln(2)\cdot B},$

onde $B$ é o número de bytes UTF-8 dos textos. Incluímos EOS na perda total, mas não no número de bytes do texto; BOS não é alvo. Essa é uma medida de perda logarítmica normalizada neste protocolo, não o tamanho de um arquivo comprimido de fato. Para textos todos vazios, $B=0$ e bits/byte é indefinido; o método retorna None nesse caso, mantendo válida a avaliação de EOS.

### T8. Resultados observados e interpretação cuidadosa

Os modelos foram treinados apenas nos 200 documentos de treino. Em um ensaio exploratório inicial já observamos os mesmos splits com a configuração 64 fusões e alfa 0,1; mantivemos essa configuração e repetimos a execução registrada, sem ajustar hiperparâmetros com os resultados. Não tratamos o teste como confirmação independente para futuras decisões.

| Tokenização | Ordem | Perplexidade — validação | Perplexidade — teste | Bits/byte — teste |
|---|---:|---:|---:|---:|
| Bytes | 1 | 21,622128 | 21,645928 | 4,481397 |
| Bytes | 2 | 7,117380 | 7,130156 | 2,862920 |
| BPE64 | 1 | 73,632892 | 74,274505 | 3,460198 |
| BPE64 | 2 | 5,578847 | 5,499012 | 1,369188 |

No mesmo tokenizador de bytes, a perplexidade de teste caiu de 21,645928 para 7,130156 ao incorporar um token anterior de contexto. No BPE64 diminuiu de 74,274505 para 5,499012. A entropia cruzada de teste também diminuiu nas comparações de mesma tokenização: de 3,074817 para 1,964333 nats/token (bytes); de 4,307768 para 1,704568 (BPE).

Curiosamente, o unigrama BPE apresenta perplexidade maior do que o unigrama por bytes, mas tem menor perda normalizada por byte. Isso não é uma contradição: cada token BPE pode representar vários bytes. Os 60 documentos de teste totalizam os mesmos 5.866 bytes. O tokenizador por bytes produz 5.926 alvos (inclui 60 EOS); o BPE produz 3.266, redução aproximada de 44,9%.

O bigrama BPE apresenta o menor bits/byte no corpus artificial. A regularidade elevada de moldes provavelmente explica parte importante desse resultado; não sabemos se essa vantagem persiste em textos reais e variados. O procedimento não estabelece domínio de semântica, gramática, veracidade ou capacidade de conversação. A evidência é estritamente sobre previsão local de tokens.

A suíte de testes executou 215 métodos, 35 novos, todos aprovados. O experimento verificou 646 reconstruções lossless: 320 documentos e três cadeias adicionais por tokenizador, inclusive caracteres não vistos e texto vazio. Os testes verificaram ainda normalização das distribuições, contagens conhecidas, ausência de transições entre documentos, JSON, Unicode, hashes, duplicatas e dados de avaliação sem mudança dos contadores. Não somamos essas verificações às contagens de métodos da suíte.

### T9. Reproduzir o protocolo

Dentro do diretório athenas-zero, execute:

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/evaluate_language.py
~~~

Os documentos e o vocabulário aprendido estão versionados. Para reproduzi-los a partir da receita, use o gerador do corpus e a opção --write-tokenizer do avaliador, que sobrescreve apenas os artefatos sintéticos da versão 1:

~~~bash
python experiments/build_synthetic_corpus.py
PYTHONPATH=src python experiments/evaluate_language.py --write-tokenizer
~~~

O comando de avaliação comum reconstrói a tabela pelo treino e compara com a persistida. Um modelo que use um vocabulário de outro treinamento pode interpretar o mesmo ID como uma unidade diferente. Por essa razão, cada NGramModel guarda o tokenizador usado no seu ajuste.

### T10. Exercícios de compreensão

1. Explique a diferença entre ponto de código, byte e token. Por que o número de "caracteres visíveis" nem sempre coincide com o número de bytes?
2. Execute mentalmente uma fusão BPE no texto "aaaaa", com par (97,97) e ID 258. Qual sequência resulta?
3. Por que é incorreto ajustar as fusões BPE sobre a união do treino e do teste?
4. Para os documentos "ab" e "ac", calcule $P(c\mid a)$ usando suavização alfa 1. Qual a probabilidade de um token num contexto nunca visto?
5. Se um modelo produz perda média $\ln4$, qual a perplexidade? Essa medida demonstra a veracidade do texto?
6. Um corpus de 100 bytes recebe perda total de 200 nats. Qual a perda aproximada em bits por byte? Por que não comparamos diretamente perplexidade entre tokenizadores?
7. Uma letra não vista durante o treinamento pode ser codificada? Pode o modelo BPE gerar arbitrariamente uma sequência de IDs que não seja texto UTF-8 válido?
8. Se o bigrama apresentar vantagem em um corpus de moldes repetidos, proponha uma avaliação mais exigente: famílias de frases separadas, diversidade linguística ou novas distribuições.

**Gabarito:** (1) ponto de código é unidade Unicode; byte é unidade de codificação de oito bits; token é unidade escolhida pelo modelo. Um grafema visual pode combinar pontos de código e UTF-8 tem comprimento variável. (2) (258,258,97), substituição sem sobreposição. (3) aprender fusões com o teste incorpora informação sobre sua distribuição antes da avaliação. (4) 2/259 e 1/257, respectivamente, para vocabulário de bytes e alfa 1. (5) 4; não é prova factual. (6) aproximadamente 2,885 bits/byte; unidades de token distintas mudam denominadores da perplexidade. (7) sim, representação por bytes; sim, bytes arbitrários podem violar UTF-8. (8) resposta aberta: fixe previamente divisões e métricas e não module o treino com base em resultados de teste.

**Ponte para 0.0.7:** já temos IDs e um modelo de contagens para prever o próximo token. O desafio seguinte é substituir a simples tabela de frequências por um modelo neural treinado do zero, capaz de aprender representações vetoriais e relações de contexto com gradientes. Compararemos a perda neural aos baselines no mesmo protocolo, inclusive se ela não conseguir superá-los.

---

## Laboratório 0.0.7 — O primeiro modelo neural de linguagem

**Implementação efetiva:** [language_model.py](../src/athenas_zero/language_model.py), [train_language.py](../experiments/train_language.py), [test_neural_language.py](../tests/test_neural_language.py). **Registro experimental:** [E-007](EVOLUCAO.md#727-experimento-e-007--primeiro-modelo-neural-de-linguagem).

### 1. Da tabela de frequências à função parametrizada

No capítulo anterior, a palavra não era um elemento que a máquina conhecesse por definição. Era uma sequência de IDs associada a bytes. O bigrama calculava uma distribuição de probabilidade condicionada ao último ID. O nosso primeiro modelo neural de linguagem substitui a consulta à tabela de contagens por uma função diferenciável com parâmetros compartilhados.

O adjetivo *causal* significa que, ao prever o token de índice \(t\), o modelo usa apenas os tokens anteriores. Não significa que o sistema tenha competência para estabelecer causas e efeitos do mundo real.

Dada uma sequência \(x_1,\ldots,x_T\), queremos modelar sua probabilidade mediante a regra da cadeia:

$
p(x_1,\ldots,x_T)=\prod_{t=1}^{T}p(x_t\mid x_{<t}).
$

Na Athenas 0.0.7, aproximamos a dependência completa por uma janela de \(C=4\):

$
p_\theta(x_t\mid x_{<t}) \approx
p_\theta(x_t\mid x_{t-C},\ldots,x_{t-1}).
$

O vetor de parâmetros \(\theta\) não é fornecido por outro modelo. É inicializado aleatoriamente e atualizado por um algoritmo próprio. A função de perda é calculável porque o próximo token do documento é conhecido durante o treinamento. Não há rótulos semânticos manuais.

Esse tipo de aprendizagem é **autossupervisionado**: o próprio texto fornece o alvo de previsão. Não confunda com aprendizagem não supervisionada em sentido estrito nem com reforço por recompensa humana.

### 2. Construção causal dos exemplos

Se uma codificação abstrata de um documento for [11, 12, 13], a sequência real inclui BOS=256 e EOS=257. Para uma janela de tamanho 2, o conjunto de transições é:

| Contexto (entrada) | Próximo token (alvo) |
|---|---:|
| (BOS, BOS) | 11 |
| (BOS, 11) | 12 |
| (11, 12) | 13 |
| (12, 13) | EOS |

O preenchimento inicial é feito somente à esquerda. No documento seguinte reinicia-se o contexto. Não se constrói uma transição de EOS para BOS ou para o próximo documento. O alvo jamais é BOS; EOS é uma classe que a rede precisa aprender a prever.

O vazamento de informação ocorre quando uma parte do alvo ou dos dados reservados chega indevidamente à entrada, aos parâmetros ou às escolhas do treinamento. A causalidade é essencial, mas não suficiente: o tokenizador também foi treinado exclusivamente no split de treino. O modelo não aprende a fusão de subpalavras com documentos de validação ou teste.

A classe `ContextDataset.from_texts()` forma os contextos e conta os alvos. Ela armazena como grupos as entradas exatamente iguais, em vez de replicá-las milhares de vezes. Se a entrada \(c\) ocorreu 15 vezes com alvo A e 5 com alvo B, pode-se representar a contribuição do grupo com \(n_{c,A}=15\), \(n_{c,B}=5\).

A identidade que justifica a compactação é:

$
\sum_{i:c_i=c}-\ln p_\theta(y_i\mid c)
=\sum_{k=1}^{K}-n_{c,k}\ln p_\theta(k\mid c).
$

A igualdade permanece após derivar com respeito aos parâmetros, desde que estes sejam os mesmos para todas as ocorrências do lote. Por isso, o gradiente agrupado é exato para o lote representado.

**Atenção:** alterar a maneira de formar lotes muda a trajetória do otimizador. Agrupar e embaralhar 32 contextos não é o mesmo que sortear 32 transições individuais. A implementação pondera a perda de cada lote pelas ocorrências reais, não por uma média desponderada de contextos.

### 3. Embeddings: representação distribuída

Uma codificação one-hot de 322 IDs seria um vetor de 322 posições, com um 1 e os demais elementos zero. Um embedding é uma representação densa de dimensão menor, aprendida durante a otimização. Defina:

$
E\in\mathbb{R}^{V\times d},\qquad V=322,\quad d=8.
$

Se \(e_i^{(V)}\) for o vetor one-hot do token \(i\), então:

$
u_i=E^\top e_i^{(V)}\in\mathbb{R}^{d}.
$

O código consulta a linha \(E_{i,:}\) diretamente. É uma otimização algorítmica da multiplicação por um vetor one-hot: não há razão para multiplicar as 321 posições nulas.

As oito componentes não têm, previamente, o significado “masculino”, “verbo” ou “objeto”. Seus valores surgem da redução da perda. Proximidade vetorial pode indicar regularidades de contexto, mas não é garantida como similaridade semântica. Em corpus artificial pequeno, a geometria poderá refletir principalmente os moldes das frases.

Para distinguir posição, concatenamos os embeddings em ordem:

$
r=[u_{c_1};u_{c_2};u_{c_3};u_{c_4}]\in\mathbb{R}^{32}.
$

A concatenação de [A,B] e de [B,A] produz vetores diferentes, salvo coincidências nos embeddings. A soma simples dos embeddings perderia a informação explícita de ordem. Esta arquitetura não possui o mecanismo de posições e interação flexível entre tokens que será estudado no Transformer.

### 4. Arquitetura e cálculo das dimensões

Seja \(H=16\) a largura oculta e \(K=V-1=321\) o número de classes previstas, pois BOS não é uma classe de saída. O modelo possui cinco blocos:

| Bloco | Forma | Parâmetros |
|---|---|---:|
| \(E\), embeddings | 322 × 8 | 2.576 |
| \(W_1\), camada oculta | 16 × 32 | 512 |
| \(b_1\), viés oculto | 16 | 16 |
| \(W_2\), saída | 321 × 16 | 5.136 |
| \(b_2\), viés de saída | 321 | 321 |
| **Total** | | **8.561** |

A propagação direta é:

$
s=W_1r+b_1,\qquad h=\tanh(s),\qquad
z=W_2h+b_2.
$

O vetor \(z\in\mathbb{R}^{321}\) contém logits, e não probabilidades. Um logit alto em relação aos demais aumenta a probabilidade prevista. O softmax transforma esses números em uma distribuição categórica:

$
p_k=\frac{\exp(z_k)}{\sum_{j=1}^{K}\exp(z_j)}.
$

Para mapear uma classe de saída de volta ao ID do token, o código usa \(k\) quando \(k<256\), e \(k+1\) quando \(k\geq 256\). A classe 256 corresponde ao ID EOS=257. Assim, não existe uma linha de saída no índice referente a BOS. Sua probabilidade é exatamente zero (log-probabilidade infinita negativa na interface).

As escalas de inicialização usadas são \(\sqrt{3/d}\) para embeddings e \(\sqrt{6/(n_{\rm in}+n_{\rm out})}\) para cada matriz afim, em distribuições uniformes simétricas; vieses zero. A escala das matrizes segue o raciocínio da inicialização de Glorot: evitar, desde o início, ativações ou gradientes de magnitude desproporcional. A escolha não garante estabilidade em redes arbitrárias. A semente é 20261225, tanto para inicialização quanto para o gerador que embaralha os grupos.

A expressão “treinar do zero” não significa fixar todos os pesos em zero. Significa que não há pesos derivados de treinamento anterior. A simetria de uma camada inteira iniciada em zero pode impedir que neurônios desenvolvam especializações distintas.

### 5. Log-softmax numericamente estável e entropia cruzada

Calcular \(\exp(1000)\) diretamente em precisão de máquina transborda. Mas a distribuição softmax não muda ao subtrair a mesma constante de todos os logits. Seja \(m=\max_j z_j\). Então:

$
\begin{aligned}
\log p_k&=(z_k-m)-\log\sum_j\exp(z_j-m),\\
p_k&=\frac{\exp(z_k-m)}{\sum_j\exp(z_j-m)}.
\end{aligned}
$

Agora todos os expoentes são menores ou iguais a zero e pelo menos uma exponencial vale 1. O denominador não é zero. A perda de um alvo \(y\) é \(-\log p_y\); não precisamos aplicar logaritmo a uma probabilidade arredondada para zero. O código rejeita resultados não finitos em vez de propagá-los.

**Exemplo manual com duas classes.** Tome logits \((\ln3,0)\). Após normalização, as probabilidades são \((3/4,1/4)\). Se o alvo for a segunda classe, a perda será \(\ln 4\approx1,386294\). Se for a primeira, será \(\ln(4/3)\approx0,287682\). A informação necessária é diferente para cada resultado: o evento ao qual o modelo atribuiu menor probabilidade penaliza mais a previsão.

Para um grupo com \(N_c=\sum_k n_{c,k}\) ocorrências, defina:

$
L_c=-\sum_k n_{c,k}\log p_k
=N_c\log\sum_j e^{z_j}-\sum_k n_{c,k}z_k .
$

A perda média de um lote \(B\) é \(L_B=\sum_{c\in B}L_c/N_B\), em que \(N_B=\sum_{c\in B}N_c\). A perplexidade é \(e^{L_B}\). Uma perplexidade 2,8 não significa que o modelo sempre escolha entre exatamente 2,8 palavras; é a média geométrica inversa da probabilidade atribuída aos alvos, nesta unidade de tokenização.

### 6. Derivação da retropropagação

Não memorize simplesmente a expressão “softmax menos o rótulo”. Derivemo-la a partir da perda. O diferencial do log-sum-exp em relação ao logit \(z_j\) vale:

$
\frac{\partial}{\partial z_j}\log\sum_k e^{z_k}
=\frac{e^{z_j}}{\sum_k e^{z_k}}=p_j.
$

Logo, para a perda **somada** do grupo:

$
\delta_z=\frac{\partial L_c}{\partial z}=N_c p-n_c.
$

Se houver apenas uma observação, \(N_c=1\) e \(n_c\) é o vetor one-hot do alvo. Para o exemplo de duas classes com alvo na segunda, \(\delta_z=(0,75,-0,75)\). A soma das derivadas é zero: elevar todos os logits pela mesma constante não altera a distribuição.

**Camada de saída.** Cada logit \(z_j=\sum_i W_{2,ji}h_i+b_{2,j}\). Pela regra da cadeia:

$
\nabla_{W_2}L_c=\delta_z h^\top,\qquad
\nabla_{b_2}L_c=\delta_z,\qquad
\delta_h=W_2^\top\delta_z.
$

Observe a forma do produto externo: um vetor de 321 componentes multiplicado por um vetor linha de 16 componentes produz uma matriz 321 × 16, precisamente a forma de \(W_2\). Se sua equação tiver dimensões diferentes, o erro é estrutural antes de ser numérico.

**Camada oculta.** Como \(\tanh'(s_i)=1-\tanh^2(s_i)\),

$
\delta_s=\delta_h\odot(1-h\odot h),\qquad
\nabla_{W_1}L_c=\delta_s r^\top,\qquad
\nabla_{b_1}L_c=\delta_s,\qquad
\delta_r=W_1^\top\delta_s.
$

Aqui \(\odot\) é o produto componente a componente. Os valores intermediários \(r,h,p\) são reutilizados durante a retropropagação.

**Tabela de embeddings.** Dividimos \(\delta_r\) em quatro blocos de oito componentes \(g_1,\ldots,g_4\). Para cada ID \(i\):

$
\nabla_{E_{i,:}}L_c
= \sum_{\ell=1}^{C}\mathbf{1}_{c_\ell=i}\,g_\ell^\top.
$

Se o mesmo token ocorre duas vezes no contexto, somam-se as duas contribuições na mesma linha. Isso é uma operação *scatter-add*, não substituição. Para o contexto (A,A,B,B), tanto A quanto B recebem duas parcelas. Uma linha sem ocorrência em nenhuma entrada do lote recebe gradiente zero pela consulta aos embeddings. A matriz de saída é independente de \(E\), portanto essa afirmação não elimina gradientes nas classes de saída correspondentes.

Por fim, os gradientes dos grupos são acumulados e divididos por \(N_B\). O algoritmo de retropropagação não atualiza os parâmetros durante a construção do gradiente: todas as derivadas de um lote são computadas em relação ao mesmo vetor de pesos.

**Verificação por diferenças finitas.** Para um parâmetro \(\theta_i\), usamos

$
g_i^{\rm FD}=\frac{L(\theta_i+\varepsilon)-L(\theta_i-\varepsilon)}{2\varepsilon},
\qquad \varepsilon=10^{-5}.
$

A diferença deve aproximar o gradiente analítico. Perturbar números extremamente pequenos amplifica o erro de arredondamento; perturbações grandes medem curvatura em vez de derivada local. Em E-007, 41 coordenadas representativas dos cinco blocos foram verificadas com tolerância absoluta de \(2\times10^{-8}\), incluindo embeddings compartilhados de BOS e de um token repetido, linhas não usadas, pesos ocultos, vieses e classes de saída. É evidência dirigida de correção, não prova exaustiva para todos os pesos ou entradas.

### 7. Adam: estimativas de momento e escala adaptativa

A versão 0.0.3 usou descida de gradiente elementar. Agora implementamos Adam, não importado de biblioteca. Seja \(g_t\) o gradiente médio no passo \(t\). Definem-se os momentos:

$
m_t=\beta_1 m_{t-1}+(1-\beta_1)g_t,\qquad
v_t=\beta_2 v_{t-1}+(1-\beta_2)g_t^2.
$

O quadrado é elemento a elemento; \(v_t\) é uma média exponencial de quadrados do gradiente, não uma matriz de covariância nem a variância centrada. Ambos os momentos partem de zero. Para corrigir o viés de inicialização:

$
\widehat m_t=\frac{m_t}{1-\beta_1^t},\qquad
\widehat v_t=\frac{v_t}{1-\beta_2^t}.
$

A atualização é:

$
\theta_{t+1}=\theta_t-\eta
\frac{\widehat m_t}{\sqrt{\widehat v_t}+\epsilon}.
$

Para o primeiro passo e um gradiente escalar \(g=2\), com \(\beta_1=0,9\), \(\beta_2=0,999\), temos \(m_1=0,2\), \(v_1=0,004\), \(\widehat m_1=2\), \(\widehat v_1=4\). Com \(\eta=0,01\), a atualização é aproximadamente \(-0,01\), não \(-0,02\) como no SGD simples. A escala se ajusta pela raiz do momento quadrático. Adam não garante que a perda diminua a cada passo, nem que um mínimo global seja atingido.

O experimento executou 22 épocas, cada uma percorrendo 675 grupos embaralhados em lotes de até 32, totalizando \(22\lceil675/32\rceil=484\) atualizações. Após cada época completa, calculam-se as perdas de treino e validação. A época zero também é candidata. Salva-se o conjunto de pesos com menor perda de validação, sem consultar o teste para seleção.

### 8. Custo, organização do código e execução

Complexidade aproximada da propagação direta por grupo: \(O(HCd + KH)\), além das operações de softmax e leitura dos embeddings. A retropropagação é de ordem semelhante. A compactação levou 10.954 ocorrências de treino a 675 contextos únicos; a relação é aproximadamente 16,2, mas esse número não é automaticamente um fator de aceleração medido: há custos de agrupamento, atualizações, validação e memória. A implementação Python prioriza auditabilidade; listas de floats Python ocupam mais memória do que um tensor compacto.

| Componente | Responsabilidade |
|---|---|
| `ContextDataset` | Construção de transições causais, agrupadas por contexto, e contagens |
| `NeuralLanguageModel._forward` | Consulta a embeddings, camada tanh, logits e log-softmax |
| `_batch` | Perda ponderada e gradientes analíticos dos cinco blocos |
| `train_language_model` | Adam, embaralhamento, histórico e melhor checkpoint pela validação |
| `complete` | Geração autorregressiva limitada com diagnóstico de UTF-8 |
| `to_json / from_json` | Persistência versionada com vocabulário embutido e precisão de pesos preservada |

Na pasta **athenas-zero**, execute:

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/train_language.py
~~~

O comando com `--write-artifacts` regenera os arquivos desta versão. Para executar o modelo já treinado, sem novo treino:

~~~python
from pathlib import Path
from athenas_zero import NeuralLanguageModel

path = Path("models/synthetic_pt_v1/causal_mlp_v1.json")
model = NeuralLanguageModel.from_json(path.read_text(encoding="utf-8"))
result = model.complete("A equipe ", max_tokens=80, temperature=0.0)
print(result.text)
print(result.stopped_by_eos, result.valid_utf8)
~~~

A persistência JSON associa os pesos ao próprio tokenizer. Não basta guardar uma matriz de números: se a ordem dos IDs for trocada, os pesos passam a operar em outro sistema de representação. O relatório E-007 registra hashes do manifesto, vocabulário e checkpoint. O retorno após desserialização foi verificado para igualdade exata dos parâmetros e das métricas. O checkpoint é um artefato de inferência, não um snapshot para retomar Adam exatamente: não contém os momentos, a contagem dos passos nem o estado do gerador.

### 9. Resultado real do laboratório

O ambiente de execução foi Python 3.12.16, Linux x86_64. O modelo treinou em aproximadamente 17,94 segundos na execução que produziu o checkpoint, incluindo avaliação e serialização. A repetição sem sobrescrever o checkpoint durou 18,17 segundos e produziu as mesmas linhas de perdas, métricas, seleção e amostras. Foram aprovados 248 testes, dos quais 33 acrescentados nesta versão.

| Época | CE de treino (nats/token) | CE de validação |
|---:|---:|---:|
| 0 | 5,780092 | 5,778431 |
| 5 | 3,427807 | 3,438817 |
| 10 | 2,214020 | 2,246623 |
| 15 | 1,520537 | 1,570425 |
| 20 | 1,121961 | 1,172161 |
| 22 | 1,017360 | 1,066269 |

A época 22 obteve a menor perda de validação dentro do orçamento. Não se conclui que 22 seja o número globalmente ótimo de épocas. O modelo ainda poderia melhorar, ou sobreajustar, com mais treinamento. A diferença treino–validação na época 22 é cerca de 0,049 nats/token.

| Modelo BPE64 | CE validação | PPL validação | CE teste | PPL teste | Bits/byte teste |
|---|---:|---:|---:|---:|---:|
| Unigrama | 4,299092 | 73,632892 | 4,307768 | 74,274505 | 3,460198 |
| Bigrama | 1,718982 | 5,578847 | 1,704568 | 5,499012 | 1,369188 |
| MLP causal | 1,066269 | 2,904523 | 1,028011 | 2,795500 | 0,825746 |

A redução relativa de entropia cruzada no teste é \((1,704568-1,028011)/1,704568\approx39,69\%\). A perplexidade cai aproximadamente 49,16%. A comparação é legítima porque todos os modelos usaram exatamente o mesmo tokenizer e os mesmos 3.266 alvos de teste, inclusive EOS. Os 5.866 bytes originais do teste permitem calcular bits/byte, com custo do EOS incluído no numerador. Isso não demonstra que o modelo possa responder a uma pergunta nem que o MLP supere todo modelo de contagens. O bigrama utiliza um token anterior, enquanto o MLP utiliza quatro e capacidade paramétrica diferente. Um controle de contexto igual e ablações de embeddings, largura e janela seriam necessários para atribuir causalmente a melhoria.

### 10. Geração autorregressiva e diagnóstico de falhas

Durante a avaliação, o modelo sempre recebe os contextos verdadeiros do documento. Na geração, recebe os tokens que ele próprio produziu. Essa discrepância distribucional, associada ao chamado *exposure bias*, faz um erro se propagar: um token deformado pode levar a um contexto que raramente apareceu no corpus.

A geração codifica o prompt, preenche à esquerda quando necessário e mantém os quatro IDs anteriores. Se a classe selecionada for EOS, termina. Caso contrário, anexa o token e desloca a janela. O limite de tokens impede um laço potencialmente interminável. O resultado devolve apenas a continuação, com IDs e indicadores de término/validade.

Na decodificação gulosa, escolhe-se a classe de maior logit. Em empates, escolhe-se a primeira classe conforme a ordem dos IDs. Na amostragem por temperatura \(T>0\):

$
p_k^{(T)}=\frac{\exp((z_k-m)/T)}{\sum_j\exp((z_j-m)/T)}.
$

Temperaturas baixas concentram a probabilidade; temperaturas altas suavizam a distribuição. A temperatura zero é tratada por uma regra de argmax separada, não por divisão por zero. O código estabelece intervalo válido para temperatura e usa um gerador com semente explícita.

Uma sequência gerada, embora composta exclusivamente por IDs aprendidos ou bytes conhecidos, pode não ser UTF-8 válido. Nem todos os bytes são caracteres isolados; alguns requerem sucessores específicos. A função tenta decodificação estrita e, se falhar, devolve a representação com U+FFFD e sinalizador `valid_utf8=False`. Os IDs originais continuam disponíveis. É um erro verificável, não corrigido por outro modelo. Também se deve lembrar que BPE do prompt isolado e BPE do texto completo podem ter limites de fusão distintos na fronteira da continuação.

Amostras observadas (não editadas para parecerem melhores):

- Prompt vazio, gulosa: “Na sala de estudos, a taião. A conclusão depende da evidência apresentada.” Terminou em EOS, mas “taião” não é a expressão adequada.
- Prompt “A equipe ”, gulosa: começou com “registra uma io.”, seguiu com palavras deformadas e terminou em EOS.
- Prompt “O grupo ”, T=0,75 e semente 42: gerou fragmentos compatíveis com os moldes, mas muitos tokens incoerentes; atingiu o limite de 80 tokens.
- Prompt “Um dragão ”, T=0,75 e semente 43: sequência fora dos moldes, incluindo bytes inválidos; indicador falso e limite de 80 tokens.

Todas as sequências de IDs e resultados integrais estão no [relatório](../models/synthetic_pt_v1/evaluation_v1.json). A presença de uma frase gramatical parcial não prova compreensão; a CE mede a atribuição de probabilidade aos alvos verdadeiros, não a factualidade nem a consistência da geração. Um sistema sério deve expor casos desfavoráveis.

### 11. Limitações científicas e próximos experimentos

A evidência é restrita aos 320 documentos sintéticos que compartilham moldes. Não há duplicatas exatas ou normalizadas entre splits, mas semelhanças estruturais podem tornar o problema muito mais fácil que a linguagem real. O teste utilizado já havia sido medido na versão anterior; não equivale a um conjunto novo, independente e cego ao desenvolvimento do projeto. Não há inferência estatística sobre uma população de textos naturais, replicação em múltiplas sementes ou avaliação de robustez temática.

O tamanho fixo de contexto (quatro tokens, não quatro palavras) impede dependências que atravessam essa janela. O modelo não realiza recuperação simbólica, busca externa, revisão crítica ou seguimento de instruções. Não há, portanto, justificativa para chamá-lo de LLM generalista. Um corpus mais amplo, autorizado e com avaliação desafiadora será essencial.

Para a próxima etapa, desejamos que uma representação considere relações entre posições em vez de apenas concatenação fixa. Isso nos conduz à atenção. Antes de comparar desempenho, deveremos provar/testar a causalidade do bloco: modificar um token futuro não pode alterar a predição de um token presente.

### 12. Exercícios de formação e respostas justificadas

**1 — Dimensões.** Calcule o número de parâmetros para \(V=322,C=6,d=12,H=32,K=321\). Não conte o BOS como classe prevista.

*Resposta:* \(Vd+H(Cd)+H+KH+K=3864+2304+32+10272+321=16793\). Cada parcela tem origem em um bloco específico.

**2 — Causalidade.** Para os documentos [A,B] e [C,D], com janela 2, escreva as transições e indique uma transição proibida.

*Resposta:* (BOS,BOS)→A, (BOS,A)→B, (A,B)→EOS; reinício (BOS,BOS)→C, (BOS,C)→D, (C,D)→EOS. Uma passagem do primeiro EOS para C é proibida. Usar B como entrada para prever A também viola causalidade.

**3 — Gradiente da entropia cruzada.** Em uma distribuição de duas classes, \(p=(0,6;0,4)\), o mesmo contexto aparece dez vezes: sete alvos A e três B. Calcule o gradiente somado em logits e sua média.

*Resposta:* \(10p-(7,3)=(-1,1)\); média \((-0,1,0,1)\). O passo de descida aumenta o logit relativo de A, cuja frequência empírica é maior que a probabilidade prevista.

**4 — Embeddings compartilhados.** O contexto (A,A) tem gradiente de concatenação \((1,2,-3,4)\), com dimensão de embedding 2. Qual gradiente chega à linha A?

*Resposta:* \((1,2)+(-3,4)=(-2,6)\). Substituir o primeiro pelo segundo seria errado porque as duas ocorrências dependem do mesmo parâmetro.

**5 — Softmax estável.** Para logits (1000,999), calcule a razão de probabilidades e o valor aproximado da primeira.

*Resposta:* a razão é \(e^{1000-999}=e\); após deslocamento por 1000, \(p_1=1/(1+e^{-1})\approx0,731059\). Nunca é necessário calcular \(e^{1000}\).

**6 — Adam.** Derive a primeira variação de um peso cuja derivada é -3 com \(\eta=0,01,\beta_1=0,9,\beta_2=0,999\).

*Resposta:* \(\widehat m_1=-3,\widehat v_1=9\). Subtrai-se \(0,01(-3)/(3+\epsilon)\): o peso aumenta aproximadamente 0,01. Justifique por que os passos seguintes não dependem apenas do gradiente atual.

**7 — Métricas.** Uma validação possui CE=1,2 nats/token e 500 alvos para 900 bytes. Determine perplexidade e bits/byte.

*Resposta:* \(e^{1,2}\approx3,3201\) e \(1,2\cdot500/(900\ln2)\approx0,9618\). O denominador de bits/byte é o número de bytes do texto original, não os tokens.

**8 — Julgamento de evidência.** Se alguém afirmar que “a Athenas entende português porque sua perplexidade caiu pela metade”, formule uma refutação.

*Resposta:* a melhora é na predição de próximos tokens de documentos sintéticos, usando um contexto maior e um vocabulário fixo; não mede semântica, compreensão factual ou instruções. As amostras exibem deformações e falhas UTF-8. Proponha testes independentes de generalização, tarefas de compreensão com referência e ablações que isolem a arquitetura.

**9 — Estudo computacional.** Reproduza o experimento, compare os pesos carregados com o relatório, depois execute uma ablação de janela 1, mantendo o corpus, tokenizador, orçamento e demais dimensões. Registre mudanças no parâmetro total, tempo e CE. A ablação é proposta para o estudante; não foi executada em E-007. Para comparar variantes repetidamente, use validação e reserve um novo teste independente para a conclusão final.

**Ponte para 0.0.8:** a Athenas passou do cálculo de probabilidades por contagens para aprendizado neural de previsões com embeddings. A seguir, estudaremos como construir, derivar e verificar uma camada de atenção causal, incorporá-la a um Transformer pequeno e testá-la contra o baseline neural existente.

---

## Capítulo 12 — Atenção e Transformers

### 12.1 O problema de contexto

Um bigrama não distingue adequadamente dependências entre palavras distantes. Redes recorrentes mantêm estado sequencial; mecanismos de atenção permitem que posições ponderem representações de outras posições. Um Transformer emprega atenção e outras operações, mas não é somente uma camada de atenção.

Para uma matriz $X$ de $T$ tokens por dimensão $d$, calculamos projeções treináveis:

$$Q=XW_Q,\quad K=XW_K,\quad V=XW_V.$$

Na convenção usada aqui, cada linha é um token. Se as dimensões de consultas e chaves forem $d_k$, o produto $QK^\top$ tem forma $T\times T$. A atenção escalada é

$$\operatorname{Attention}(Q,K,V)=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right)V.$$

Softmax atua por linha. $M$ é uma máscara aplicada aos escores antes de normalizar, por exemplo com $-\infty$ nas posições futuras proibidas. O fator $\sqrt{d_k}$ reduz a sensibilidade dos escores ao crescimento da dimensão sob hipóteses usuais sobre as variáveis.

### 12.2 Softmax e estabilidade

$$s_i=\frac{e^{z_i}}{\sum_j e^{z_j}}.$$

Subtrair o máximo dos logits não modifica o resultado, pois o fator exponencial comum cancela. Para logits $(1,2)$, a distribuição é aproximadamente $(0{,}269,0{,}731)$.

~~~python
from math import exp

def softmax(values):
    if not values:
        raise ValueError("Logits vazios")
    m = max(values)
    e = [exp(v-m) for v in values]
    total = sum(e)
    return [v/total for v in e]
~~~

Este exemplo supõe logits finitos. Em uma versão com mascaramento, devemos assegurar pelo menos uma posição válida por linha, pois uma linha completamente mascarada exigiria tratamento especial.

### 12.3 Exemplo manual de atenção causal

Suponha duas posições e escores, antes da máscara:

$$S=\begin{pmatrix}1&2\\0&0\end{pmatrix}.$$

Para predição autorregressiva, a primeira posição não pode consultar a segunda. Com máscara causal, os pesos da primeira linha são $(1,0)$; da segunda, $(0{,}5,0{,}5)$. Se os valores forem $V=((2,0),(0,4))$, a atenção resulta em $((2,0),(1,2))$. Isso demonstra como a máscara evita acesso ao futuro durante treinamento.

### 12.4 Bloco completo

Um modelo Transformer autorregressivo contém, tipicamente, embeddings, informação de posição, blocos de autoatenção causal (às vezes multi-head), camadas feed-forward com ativação não linear, conexões residuais, normalização e projeção final para logits de vocabulário. A ordenação e as variantes desses elementos são decisões arquitetônicas.

Em atenção multi-head, diferentes projeções aprendem representações com subespaços distintos e as saídas são concatenadas e projetadas. Atenção densa convencional requer escores de ordem $T^2$ e custo de multiplicação de ordem $T^2d$ quando a dimensão relevante é $d$. Otimizações de implementação podem reduzir memória ou modificar esse custo, mas deverão ser mensuradas.

### 12.5 Treinamento do zero

O primeiro Transformer próprio deverá ser pequeno, com configuração explícita: vocabulário, dimensão, número de cabeças, camadas, contexto, lote e etapas. A inicialização deve ser própria. O alvo é prever tokens deslocados em uma posição, usando apenas contexto permitido. Serão avaliados gradientes, proteção causal, custos, perdas e comparação com modelos probabilísticos simples. Não vamos supor que um Transformer pequeno tenha capacidade conversacional comparável a sistemas comerciais.

**Exercícios:** (12A) se $T=5$ e $d_k=4$, indique a forma de $QK^\top$; (12B) explique por que subtrair o máximo antes do softmax preserva a saída; (12C) calcule os pesos de uma linha com três escores iguais; (12D) desenhe a máscara causal $4\times4$; (12E) explique por que dobrar o contexto quadruplica o número de pares na atenção densa.

---

## Laboratório 0.0.8 — Atenção causal e o primeiro Transformer

**Implementação efetiva:** [attention.py](../src/athenas_zero/attention.py), [transformer.py](../src/athenas_zero/transformer.py), [train_transformer.py](../experiments/train_transformer.py), [test_transformer.py](../tests/test_transformer.py).

**Registro científico:** [E-008](EVOLUCAO.md#728-experimento-e-008--primeiro-transformer-e-ablação-de-atenção). Neste laboratório, não devemos apenas aprender a utilizar uma arquitetura. Devemos derivar seus operadores, verificar sua implementação e formular uma conclusão compatível com a evidência mesmo quando o resultado contraria nossa expectativa.

### 1. O problema da interação entre posições

O MLP construído em 0.0.7 recebe os embeddings de quatro tokens concatenados. Essa representação registra a ordem, porém uma combinação densa de pesos age sobre posições fixas. A atenção constrói uma combinação **variável**, em função do próprio contexto. Em vez de escolher por antecipação que a segunda posição terá sempre a mesma importância, calculamos pesos de agregação diferentes para cada entrada.

Considere uma matriz \(X\in\mathbb R^{L\times d}\), com \(L\) posições e dimensão residual \(d\). Há três projeções lineares:

$
Q=XW_Q^\top,\qquad K=XW_K^\top,\qquad V=XW_V^\top.
$

Na convenção da implementação, as matrizes armazenam uma linha por componente de saída. Logo, \(W_Q,W_K,W_V\in\mathbb R^{d\times d}\) e \(Q,K,V\) têm forma \(L\times d\). Cada linha \(q_i\) é a consulta da posição i, \(k_j\) é o vetor de chave da posição j e \(v_j\) transporta os valores que serão combinados. Esses termos são nomenclatura matemática; não representam uma consulta a um banco de dados nem uma memória factual simbólica.

O produto \(q_i\cdot k_j\) é um escore de compatibilidade, não uma probabilidade. O parâmetro \(1/\sqrt d\) controla sua escala. Se as componentes de q e k fossem independentes, centradas e de variância unitária, cada produto teria variância 1; a soma de d produtos teria variância d. Dividir por \(\sqrt d\) traz a variância para aproximadamente 1 sob essas hipóteses. As hipóteses não precisam valer exatamente após o treinamento, razão pela qual a escala não elimina a possibilidade de saturação.

### 2. Máscara causal e softmax por linha

Definimos os escores e a máscara:

$
s_{ij}=\frac{q_i\cdot k_j}{\sqrt d},\qquad
a_{ij}=
\begin{cases}
\dfrac{\exp(s_{ij})}{\sum_{\ell=1}^i\exp(s_{i\ell})},&j\leq i,\\
0,&j>i .
\end{cases}
$

Equivalentemente, pode-se adicionar uma matriz triangular de zeros e infinito negativo antes do softmax. O código **não aproxima** o infinito negativo com um número arbitrário: simplesmente não visita \(j>i\) e representa essas entradas por zero literal. Cada linha é normalizada isoladamente, subtraindo seu maior escore permitido antes da exponencial. A saída da atenção é:

$
u_i=\sum_{j=1}^i a_{ij}v_j,\qquad U=AV.
$

Para o contexto de quatro posições, a matriz de pesos tem a estrutura

$
A=\begin{pmatrix}
1&0&0&0\\
a_{21}&a_{22}&0&0\\
a_{31}&a_{32}&a_{33}&0\\
a_{41}&a_{42}&a_{43}&a_{44}
\end{pmatrix},\qquad \sum_{j\le i}a_{ij}=1.
$

Os pesos são não negativos e a saída \(u_i\) é uma combinação convexa dos vetores permitidos. Uma posição não indica por si só que o modelo esteja raciocinando sobre um conceito; os pesos de atenção tampouco constituem automaticamente explicação causal.

**Cálculo manual.** Se \(q_1=(1,0), q_2=(0,1)\), \(k_1=(1,0), k_2=(0,1)\), \(v_1=(1,2),v_2=(3,4)\), a primeira linha só pode atender a si mesma. Na segunda linha, os escores são \(0\) e \(1/\sqrt2\); os pesos aproximados são \(0,330238\) e \(0,669762\). Assim, \(u_2\approx(2,339523;3,339523)\). Alterar \(k_2\) ou \(v_2\) jamais afeta \(u_1\). Esse cálculo está coberto pelos testes.

**Causalidade como propriedade do modelo:** suponha que as entradas em posições até i permaneçam fixas e os tokens posteriores sejam substituídos. Para uma camada causal, as consultas, chaves e valores permitidos na posição i permanecem iguais. A saída da posição i permanece igual; operações posteriores que atuam apenas nessa posição (normalização por linha, rede feed-forward e resíduos) não podem introduzir informação futura. Nos testes, comparamos distribuições de saída produzidas por um contexto inteiro e por seu prefixo isolado, com posições mantidas. A igualdade exata, nesta implementação determinística, constitui uma verificação forte do mecanismo.

### 3. Derivação do gradiente de atenção

Seja \(\bar u_i=\partial\mathcal L/\partial u_i\) o gradiente recebido da camada seguinte. Da definição da combinação linear, obtemos:

$
\bar v_j=\sum_{i\ge j} a_{ij}\bar u_i,\qquad
\bar a_{ij}=\bar u_i\cdot v_j,\quad j\le i.
$

Precisamos transportar o gradiente através do softmax. Para uma linha fixada, escreva \(a_j=e^{s_j}/\sum_\ell e^{s_\ell}\). Sua derivada é

$
\frac{\partial a_j}{\partial s_k}=a_j(\mathbf 1_{j=k}-a_k).
$

Aplicando a regra da cadeia à função escalar de perda:

$
\bar s_{ij}=a_{ij}\left(\bar a_{ij}-\sum_{\ell\le i}a_{i\ell}\bar a_{i\ell}\right).
$

Observe que não construímos a matriz jacobiana inteira; usamos um produto vetor–jacobiano. A soma das derivadas em uma linha é zero, consequência da invariância do softmax à adição de uma constante.

Por fim, como \(s_{ij}=q_i\cdot k_j/\sqrt d\),

$
\bar q_i=\frac{1}{\sqrt d}\sum_{j\le i}\bar s_{ij}k_j,\qquad
\bar k_j=\frac{1}{\sqrt d}\sum_{i\ge j}\bar s_{ij}q_i.
$

Os termos dos índices proibidos não existem nessas somas; os gradientes correspondentes também são zero. A derivada de um valor antigo pode receber contribuição de várias consultas posteriores. Esse é um caso de acumulação de contribuições, análogo ao *scatter-add* de embeddings do laboratório anterior.

No código, a função de atenção opera com matrizes retangulares Q/K/V, e a largura de V pode diferir da largura de Q/K. A função de retropropagação pública recebe um gradiente a montante, reconstrói os pesos do forward e devolve os gradientes de Q, K e V. Foram verificadas numericamente todas as 21 coordenadas das três matrizes de um exemplo pequeno, em cada variante.

### 4. O controle uniforme: ciência, não competição de nomes

Podemos remover a aprendizagem dos pesos de atenção preservando a agregação causal:

$
a^{\rm unif}_{ij}=\begin{cases}1/i,&j\leq i,\\0,&j>i.\end{cases}
$

Em cada linha, a combinação é a média dos valores permitidos; ainda há embeddings, posições, projeção de valores, projeção de saída, resíduos, normalizações e feed-forward treináveis. Q e K são calculados pelo código por simetria da arquitetura, mas não influenciam os resultados e recebem gradiente zero.

Este é nosso experimento de **ablação**: retiramos a dependência da distribuição de atenção dos escores aprendidos, treinamos a nova rede **do zero** e comparamos sob as mesmas condições. Ablação não é simplesmente desligar uma parte de um modelo já treinado e concluir que o componente não presta. Desligá-lo depois de treino poderia produzir uma mudança de distribuição que a rede nunca teve oportunidade de compensar.

No caso uniforme, a retropropagação de valores continua válida; as derivadas de Q e K são identicamente zero. O controle usa 9.345 coordenadas armazenadas, como o modelo aprendido, das quais 288 são estruturalmente inativas (duas matrizes 12 × 12, sem vieses). Assim, iguais **arquitetura nominal, inicialização dos blocos e orçamento**, mas não exatamente iguais graus de liberdade efetivos. O modelo aprendido também contém embeddings nunca observados no treino.

### 5. Normalização por camada

Sem um mecanismo de controle de escala, sucessivas projeções e somas residuais podem gerar ativações difíceis de otimizar. Em LayerNorm, normalizamos cada **vetor de uma posição**, não o lote inteiro. Para \(x\in\mathbb R^d\):

$
\mu=\frac1d\sum_r x_r,\qquad
\sigma^2=\frac1d\sum_r(x_r-\mu)^2,\qquad
\widehat x_r=\frac{x_r-\mu}{\sqrt{\sigma^2+\varepsilon}}.
$

A saída é aprendida:

$
y_r=\gamma_r\widehat x_r+\beta_r.
$

Usamos \(\varepsilon=10^{-5}\), \(\gamma=1,\beta=0\) na inicialização. Mesmo para um vetor constante, o denominador é positivo (a norma centrada será zero). LayerNorm aplicada isoladamente em cada linha não mistura posições futuras nem documentos.

Não é a mesma coisa que normalização de lote. A última pode usar estatísticas de múltiplos exemplos, enquanto neste caso os dados necessários estão na própria posição. No Transformer causal, essa distinção importa para evitar incorporação indevida de informação.

**Derivação.** Defina \(c=(\sigma^2+\varepsilon)^{-1/2}\) e \(g=\bar y\odot\gamma\). Pelas derivadas do centramento e da variância, o gradiente em x pode ser escrito compactamente:

$
\bar x_r=c\left(g_r-\operatorname{mean}(g)-\widehat x_r\operatorname{mean}(g\odot\widehat x)\right).
$

As outras derivadas são \(\bar\gamma_r=\bar y_r\widehat x_r\) e \(\bar\beta_r=\bar y_r\), somadas sobre posições em que os parâmetros são compartilhados.

Para justificar a expressão, note que a derivada do centramento é \(I-\mathbf1\mathbf1^\top/d\). A derivada de \(c\) com respeito a um componente centrado é proporcional a \(-c^3(x_r-\mu)/d\). A regra da cadeia gera a terceira parcela, além da subtração da média. Os testes usam diferenças finitas em todas as 12 coordenadas de um exemplo de largura 4, incluindo x, gamma e beta.

### 6. Arquitetura efetivamente construída

O Transformer 0.0.8 é um primeiro **decoder-only** de um bloco e uma cabeça. Ele não é uma implementação completa de um modelo industrial, não possui encoder, atenção cruzada, múltiplas cabeças, dropout, cache KV ou contexto variável de milhares de tokens. Usa posições treináveis e janela de quatro tokens para uma comparação controlada com o MLP.

Na entrada, para cada posição \(i\) e token \(c_i\):

$
x_i=E_{c_i,:}+P_{i,:}.
$

A tabela de embeddings \(E\in\mathbb R^{322\times12}\) e a tabela de posições \(P\in\mathbb R^{4\times12}\) são treinadas. A posição permite distinguir diferentes ordens, embora o operador de atenção por si só use relações entre os vetores projetados. A máscara também introduz direção temporal. O preenchimento BOS e o deslocamento da janela são iguais aos da versão 0.0.7.

As equações por posição são:

$
n_i=\mathrm{LN}_1(x_i),\quad q_i=W_Q n_i,\quad k_i=W_K n_i,\quad v_i=W_V n_i,
$

$
r_i=x_i+W_Ou_i,
$

$
f_i=\tanh(W_1\mathrm{LN}_2(r_i)+b_1),\quad
r'_i=r_i+W_2 f_i+b_2,
$

$
h_i=\mathrm{LN}_3(r'_i),\qquad z_i=W_Hh_i+b_H.
$

O softmax do vocabulário é aplicado a \(z_i\), excluindo BOS, exatamente como no MLP. A ativação tanh na rede feed-forward foi escolhida para preservar a continuidade didática das derivações anteriores; arquiteturas modernas frequentemente empregam GELU ou funções gated, mas não há exigência de copiar essas decisões.

O elemento **residual** \(r_i=x_i+\ldots\) possibilita uma passagem de informação que não depende integralmente do novo operador. O gradiente de uma soma residual se distribui para os dois ramos. Não significa que o gradiente jamais se degrade; significa que a derivada do caminho identidade existe explicitamente.

| Bloco | Forma | Parâmetros |
|---|---|---:|
| Embeddings de tokens | 322 × 12 | 3.864 |
| Embeddings posicionais | 4 × 12 | 48 |
| Q, K, V, O (sem vieses) | 4 × (12 × 12) | 576 |
| Três LayerNorm (gamma e beta) | 6 × 12 | 72 |
| Feed-forward 1 + viés | 24 × 12 + 24 | 312 |
| Feed-forward 2 + viés | 12 × 24 + 12 | 300 |
| Cabeça de vocabulário + viés | 321 × 12 + 321 | 4.173 |
| **Total** | | **9.345** |

De fato, a soma \(3864+48+576+72+312+300+4173=9345\). São 18 blocos nomeados de parâmetros. A dimensão do espaço residual é menor que a concatenação de 32 componentes do MLP; por isso não basta comparar os totais de parâmetros para prever desempenho.

### 7. Retropropagação ponta a ponta

Durante o treinamento agrupado, somente a última posição da janela contribui para a previsão do próximo token. A implementação calcula a atenção para todas as posições; a cabeça de vocabulário e o feed-forward são calculados apenas na última posição quando se avalia a perda. Isso é equivalente neste bloco único porque os sub-blocos posteriores à atenção são independentes por posição e não se realimentam em outra camada de atenção. Para um modelo empilhado, não poderíamos dispensar as saídas anteriores sem reconsiderar as dependências.

A perda de um grupo de N transições segue E-007; o gradiente dos logits é \(\delta_z=Np-n_{\rm alvos}\). Usamos os produtos externos e a regra da cadeia:

1. Gradiente da cabeça de saída: \(\bar W_H=\delta_z h^\top,\ \bar b_H=\delta_z\).
2. Retropropagar por LN3 até \(r'\). A soma \(r'=r+W_2 f+b_2\) envia contribuição direta a r e outra à matriz W2 e f.
3. Retropropagar por tanh, W1 e LN2. Somar essa contribuição à derivada de r pelo caminho identidade.
4. Da soma \(r=x+W_Ou\), retropropagar para \(x\) e \(u\), calculando \(\bar W_O=\bar r\,u^\top\).
5. Pelo adjunto de atenção, obter \(\bar Q,\bar K,\bar V\), que podem possuir gradientes nas posições anteriores ainda que a perda use só a última posição.
6. Para cada posição, somar os gradientes das três projeções antes de retropropagar LN1. Somar o caminho residual direto de x. Acumular na linha de E correspondente ao ID e na linha de P correspondente à posição.

A operação de camada linear no código usa pesos armazenados em forma achatada, com deslocamentos de início e dimensões por nome. Isso permite persistir e verificar todos os parâmetros com o mesmo mapeamento; não é necessário criar uma classe de tensor com autodiferenciação nesta etapa.

As diferenças finitas verificaram 125 coordenadas de todos os blocos de um modelo reduzido, incluindo linhas de embeddings compartilhadas e não visitadas, posições, Q/K/V/O, normalizações, feed-forward e cabeça de saída. Essa verificação foi repetida na ablação, totalizando 250 comparações. Com 42 verificações de Q/K/V isoladas e 12 de LayerNorm, são 304 verificações analítico-numéricas neste laboratório, além das 41 realizadas no MLP da versão anterior. A comparação central usa epsilon \(10^{-5}\) e tolerâncias absolutas específicas, não garante correção de todos os parâmetros imagináveis.

### 8. Complexidade e orçamento

A projeção Q/K/V/O requer aproximadamente \(O(Ld^2)\). A matriz de escores de atenção usa \(O(L^2d)\) operações; o armazenamento dos pesos é \(O(L^2)\), embora o algoritmo visite apenas o triângulo inferior. O feed-forward em todas as posições é \(O(Ldf)\), e a cabeça de vocabulário em uma posição é \(O(Kd)\). No treinamento deste bloco único, os dois últimos operadores são calculados somente na última posição, portanto a parcela efetiva não contém fator L para eles.

O custo quadrático explica por que ampliar o contexto nem sempre é barato. Se a sequência crescer 10 vezes mantendo d, o custo de atenção quadrática cresce aproximadamente 100 vezes, sem dizer necessariamente que o tempo total cresce 100 vezes: camadas lineares, cabeça, otimizador e overhead podem dominar.

O Transformer possui uma vantagem estrutural em relação à janela concatenada: suas matrizes de atenção não crescem com L, embora posições e custo cresçam; isso facilita investigar contexto maior. A versão atual, contudo, continua limitada a quatro tokens. O próximo passo pode ser medir janelas maiores e não apenas presumir sua vantagem.

### 9. Protocolo experimental, resultados e análise crítica

Foram treinados parte aprendida e controle uniforme, com inicialização nominal idêntica, semente 20261225, 22 épocas com 675 grupos de treino em lotes de até 32 e Adam (taxa 0,01; beta1=0,9; beta2=0,999; epsilon 1e-8). Seleção pela mínima CE de validação entre épocas 0 e 22. Os pesos do MLP anterior foram carregados e reavaliados, não retreinados para a comparação.

| Época | CE validação aprendida | CE validação uniforme |
|---:|---:|---:|
| 0 | 5,810547 | 5,804429 |
| 5 | 3,567252 | 3,599712 |
| 10 | 2,535212 | 2,229055 |
| 15 | 2,014720 | 1,406549 |
| 20 | 1,700928 | 1,090009 |
| 21 | 1,639416 | 1,024824 |
| 22 | 1,588916 | 1,053985 |

A seleção difere: época 22 na aprendida e 21 na uniforme. Isso demonstra por que comparar simplesmente o último conjunto de pesos nem sempre corresponde ao protocolo escolhido.

| Modelo | CE teste | Perplexidade teste | Bits/byte teste |
|---|---:|---:|---:|
| Unigrama | 4,307768 | 74,274505 | 3,460198 |
| Bigrama | 1,704568 | 5,499012 | 1,369188 |
| MLP causal | 1,028011 | 2,795500 | 0,825746 |
| Transformer (aprendida) | 1,558418 | 4,751297 | 1,251793 |
| Transformer (uniforme) | 1,003771 | 2,728552 | 0,806275 |

Atenção aprendida: CE de teste 51,6% maior que a do MLP. Uniforme: CE 2,36% menor que a do MLP. O resultado central é que **não se observou vantagem da atenção aprendida sob as condições estabelecidas**, apesar de a arquitetura possuir mais parâmetros do que o MLP. A variante uniforme obteve um ganho pequeno, cuja robustez não foi demonstrada. Uma rede mais sofisticada em sua estrutura não é automaticamente uma rede superior.

A conclusão é condicionada: o corpus sintético tem moldes compartilhados; a janela é muito curta; apenas uma semente foi utilizada; o orçamento foi fixo e relativamente pequeno; a escolha de hiperparâmetros favorável ao MLP não é necessariamente favorável ao Transformer; o teste foi reutilizado das versões anteriores. Não há base para afirmar que o Transformer, como família de arquiteturas, seja pior que o MLP. A conclusão científica honesta é a falta de suporte para uma vantagem neste caso e a necessidade de novos controles.

### 10. Diagnóstico de concentração de atenção

Para estudar uma distribuição \(a_i\), podemos calcular sua entropia:

$
H(a_i)=-\sum_{j\le i}a_{ij}\ln a_{ij},\quad0\ln 0=0.
$

O máximo para uma distribuição sobre i posições é \(\ln i\), atingido pela distribuição uniforme. Para verificar, use não negatividade da divergência de Kullback-Leibler com a distribuição uniforme:

$
D_{\rm KL}(a\Vert U)=\sum_j a_j\ln(a_j i)=\ln i-H(a)\ge0.
$

Entropia baixa indica concentração, não necessariamente erro. Uma rede pode concentrar a atenção porque apenas uma posição importa. Pode também saturar a distribuição cedo, restringindo o fluxo de gradiente pelas derivadas do softmax. Essa possibilidade é uma hipótese para investigar, não um fato demonstrado pela perda.

Na validação, ponderamos pela contagem de ocorrências de cada contexto (3.267 alvos) e examinamos a última linha:

| Diagnóstico | Aprendida | Uniforme |
|---|---:|---:|
| Entropia média (nats) | 0,485661 | 1,386294 |
| Peso máximo médio | 0,814514 | 0,250000 |
| Fração com máximo > 0,9 | 43,65% | 0% |
| Massa média na última posição | 69,44% | 25% |

Para um contexto exemplo associado ao prompt “A equipe ”, a última linha aprendida foi aproximadamente (0,12694; 0,04214; 0,00313; 0,82779). A uniforme, por definição, foi (0,25;0,25;0,25;0,25). O mecanismo aprendeu uma distribuição não uniforme, mas aprender uma distribuição não implica que ela seja melhor para previsão.

Um teste adicional poderia reduzir escalas iniciais das projeções Q/K, variar a taxa em protocolo pré-fixado, replicar várias sementes, aumentar a janela e comparar efeitos na entropia e na validação. Usar apenas o teste para escolher a variante produziria sobreajuste metodológico. O teste inédito deve ser aberto depois de fixar as escolhas. Não executamos esses estudos adicionais nesta versão.

### 11. Geração e reprodução

O mecanismo de geração é o mesmo princípio autorregressivo do MLP: inserir o último token gerado, deslocar a janela, interromper por EOS ou limite de tokens, com geração gulosa ou amostragem por temperatura. Não há máscara de validade UTF-8 na seleção; os casos inválidos são retornados com indicador explícito e os IDs originais preservados.

Amostras reais sem prompt, com argmax:

- Aprendida: “Na sala sala duispoduadudos, a mentpróximo ge uma comparação cuida.”
- Uniforme: “Na sala de estumentdção. O próximo passo exige uma comparação cuidadosa.”

Das quatro amostras fixas de cada variante, a aprendida terminou por EOS em quatro, com três sequências UTF-8 válidas. A uniforme terminou por EOS em três, com duas UTF-8 válidas. Palavras deformadas persistem. Tampouco se deveria comparar taxas de validade com quatro exemplos como se fossem estimativas robustas de qualidade geral.

No ambiente Python 3.12.16 Linux x86_64, duas execuções do experimento completo levaram 46,61 e 46,99 segundos. Foram reproduzidos **os hashes idênticos de ambos os checkpoints**, assim como as métricas, curvas e amostras. A segunda execução também registrou os diagnósticos de concentração. A suíte final aprovou 274 testes, com 26 novos nesta versão.

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/train_transformer.py
# Regenerar os artefatos E-008, sem alterar o MLP:
PYTHONPATH=src python experiments/train_transformer.py --write-artifacts
~~~

Para inspecionar uma distribuição e gerar texto pelo modelo já treinado:

~~~python
from pathlib import Path
from athenas_zero import CausalTransformer, BOS

model = CausalTransformer.from_json(
    Path("models/synthetic_pt_v1/transformer_attention_v1.json")
    .read_text(encoding="utf-8")
)
prompt = "A equipe "
context = ((BOS,) * model.window + model.tokenizer.encode(prompt))[-model.window:]
print(model.attention_weights(context))
print(model.complete(prompt, max_tokens=80, temperature=0.0))
~~~

**Artefatos:** [pesos aprendidos](../models/synthetic_pt_v1/transformer_attention_v1.json), [pesos uniformes](../models/synthetic_pt_v1/transformer_uniform_v1.json), [relatório E-008](../models/synthetic_pt_v1/transformer_evaluation_v1.json). Os checkpoints guardam pesos e arquitetura com vocabulário vinculado, não o estado de Adam para reinício exato.

### 12. Exercícios com demonstração e respostas

**1 — Forma e máscara.** Seja \(L=5,d=16\). Determine a forma de Q, K, V e A. Quantos pesos de atenção podem ser diferentes de zero?

*Resposta:* Q/K/V: 5 × 16; A: 5 × 5. O triângulo permitido possui \(1+2+3+4+5=15\) entradas. Dez entradas futuras são necessariamente zero.

**2 — Escala.** Se Q e K têm componentes independentes de média zero e variância 4, qual a variância aproximada do produto interno de largura d? O fator \(1/\sqrt d\) produz variância unitária?

*Resposta:* cada produto tem variância \(4\cdot4=16\). A soma tem variância \(16d\) e a escala resulta em aproximadamente 16, não 1. A derivação padrão supõe variâncias unitárias. Isso reforça a distinção entre uma motivação matemática e garantia universal.

**3 — Atenção manual.** Na segunda posição, escores permitidos \((\ln 2,0)\) e valores escalares \((3,9)\). Determine saída aprendida e uniforme.

*Resposta:* pesos \((2/3,1/3)\); saída aprendida \(2+3=5\). Uniforme: \((3+9)/2=6\). Ambas respeitam causalidade; qual é melhor depende do objetivo.

**4 — Gradiente.** Para a mesma posição do exercício anterior, suponha gradiente de saída 1. Calcule \(\bar a\) e \(\bar s\).

*Resposta:* \(\bar a=(3,9)\); média ponderada 5, então \(\bar s=(2/3(3-5),1/3(9-5))=(-4/3,4/3)\). A soma é zero. No controle uniforme, os escores não influenciam a saída, portanto seu gradiente é zero.

**5 — Resíduo.** Se \(r=x+f(x)\), demonstre a derivada para x.

*Resposta:* \(J_r=I+J_f\); para gradiente a montante \(\bar r\), obtém-se \(\bar x=\bar r+J_f^\top\bar r\). Em uma implementação, deixar de somar \(\bar r\) diretamente eliminaria o caminho de identidade.

**6 — Normalização.** Calcule LayerNorm para \(x=(5,5,5)\), gamma unitário e beta nulo.

*Resposta:* média 5, variância zero, vetor centrado nulo, saída nula; a constante epsilon mantém o denominador positivo. Se beta não for nulo, a saída é beta.

**7 — Entropia.** Compare a entropia de (1,0,0,0) e (0,25;0,25;0,25;0,25).

*Resposta:* respectivamente 0 e \(\ln4\approx1,386294\). A entropia não indica, sozinha, qual distribuição produzirá menor erro: a relação com a saída depende dos valores e do alvo.

**8 — Contagem de parâmetros.** Em um Transformer desta família, com \(V=322,L=8,d=12,f=24,K=321\), quais parcelas mudam em relação a 0.0.8?

*Resposta:* somente a tabela de posições cresce em \((8-4)12=48\) parâmetros, total 9.393. Entretanto, a parcela quadrática do trabalho de atenção cresce aproximadamente 4 vezes. Isso é diferente de dobrar a concatenação da entrada do MLP.

**9 — Protocolo.** Explique por que não devemos afirmar “atenção aprendida não funciona” a partir de E-008.

*Resposta:* um resultado comparativo negativo em corpus sintético, contexto curto, uma semente e orçamento fixo não é generalizável a toda classe de arquiteturas. A concentração de pesos é apenas observação. Uma investigação adicional deve escolher previamente sementes, taxas, contexto, orçamento computacional e métrica de validação; reservar novos dados para a conclusão.

**10 — Prática.** Execute o modelo, registre a matriz de atenção de cinco prompts, identifique os zeros causais e compare com a matriz uniforme. Depois faça um controle adicional de inicialização Q/K ou taxa de aprendizado em múltiplas sementes, sem escolher a melhor configuração olhando para o teste. Não substitua a evidência de perda por interpretação subjetiva do desenho da atenção. Esse é um experimento proposto, não um resultado já medido.

**Ponte para 0.0.9:** sabemos construir um operador de atenção causal com gradientes verificáveis e treinar um Transformer próprio. A arquitetura ainda não fornece raciocínio factual confiável. A fase seguinte deverá investigar integração de módulos e crítica por tarefas delimitadas com evidência explícita, enquanto a comparação de arquiteturas de linguagem permanece questão de pesquisa. Uma hipótese refutada é conhecimento; ocultá-la seria regressão metodológica.

---

## Capítulo 13 — Arquitetura cognitiva e crítica

### 13.1 A independência do núcleo

Uma arquitetura modular não precisa ser uma sociedade de agentes. Athenas Zero é concebida como uma inteligência experimental cujas partes podem usar representações distintas e colaborar através de contratos. Um componente de memória não é uma segunda personalidade; um validador não é necessariamente um modelo neural.

Planejamento transforma objetivos em ações ordenadas e verifica precondições. Em tarefas pequenas, busca em grafos pode bastar. Um algoritmo de busca em largura encontra caminho de menor número de arestas em grafo sem pesos, sob condições usuais. Para custos variados não negativos, Dijkstra é uma alternativa; A* usa heurística admissível para estudar eficiência e optimalidade.

### 13.2 Uma inteligência crítica e criativa

Crítica não significa multiplicar objeções. A crítica útil identifica omissões, conflitos, consequências e alternativas. A criação útil preserva restrições e explora graus de liberdade. A avaliação deve distinguir evidência constatada, hipótese plausível e preferência estética.

Considere um pedido com dois produtos: continuar quatro versos na mesma voz e inventar um segundo poema com a mesma essência sem repetir a abordagem. A primeira entrega mede fidelidade; a segunda, novidade conceitual e preservação de essência. Um único poema refinado não cumpre ambos os objetivos.

Uma especificação inicial para verificação algorítmica é representar tarefas como uma lista de entregas obrigatórias, restrições duras, preferências e critérios. A checagem pode usar regras exatas quando disponíveis; avaliação semântica e criativa é mais difícil e exigirá exemplos, rubricas e julgamento humano. Não basta escrever "módulo crítico" no diagrama.

### 13.3 Avaliação por ablação

Para investigar se um módulo realmente acrescenta valor, compare um sistema completo e uma variante sem o módulo, conservando tanto quanto possível dados, orçamento e protocolo. Repita com sementes distintas quando houver aleatoriedade. Meça também o custo: uma melhoria de 1% pode não justificar dez vezes a latência.

Exemplo de rubrica de instruções compostas (0 a 2 por critério): cobertura de cada entrega, respeito a restrições, validade técnica e originalidade. Defina previamente exemplos e descrições de cada nível; inclua medição de consistência entre avaliadores quando possível. Evite confundir aprovação pessoal com generalização.

### 13.4 Ferramentas e autonomia operacional

Quando a inteligência executar ações, seu plano deverá ser distinto da autorização. Ferramentas exigem contratos, escopo de permissões, limites de recursos, registro de ações e validação das entradas. Acesso aberto a dados ou comandos não indica inteligência superior. Nesta fase, nenhuma ferramenta autônoma externa é necessária.

**Exercícios:** (13A) decomponha uma tarefa de software em finalidade, entregáveis, limites e liberdade criativa; (13B) crie um contraexemplo em que uma revisão crítica piore um resultado correto; (13C) proponha um experimento por ablação para memória; (13D) explique por que passar testes unitários não garante qualidade de produto.

---

## Laboratório 0.0.9 — Integração neuro-simbólica e revisão fundamentada

**Implementação efetiva:** [integration.py](../src/athenas_zero/integration.py), [evaluate_integration.py](../experiments/evaluate_integration.py), [test_integration.py](../tests/test_integration.py). **Registro de investigação:** [E-009](EVOLUCAO.md#729-experimento-e-009--integração-delimitada-e-revisão-de-evidências).

### 1. O problema da confiança em uma resposta

Nos laboratórios precedentes construímos dois tipos de mecanismo. O primeiro aprende uma distribuição sobre sequências de tokens. O segundo deriva consequências de fatos e regras formalizados. Não são mecanismos equivalentes. Se um modelo de linguagem atribui alta probabilidade à frase “Há evidência para esta conclusão”, a probabilidade representa adequação estatística da sequência ao que aprendeu, não validade lógica ou verificação da evidência.

Uma arquitetura modular só é útil quando definimos o que cada módulo pode garantir. Neste estágio da Athenas, fazemos uma escolha deliberadamente restritiva: o mecanismo simbólico responde pelo estado da consulta e pela prova relativa à base; o núcleo neural participa somente da seleção entre formulações previamente aprovadas. Isso é uma integração neuro-simbólica em sentido restrito, não um sistema geral de raciocínio neuro-simbólico aprendido de ponta a ponta.

O problema pode ser enunciado assim: dados uma base \(B\), um conjunto de consultas \(Q\) e um rascunho \(D\), desejamos obter uma resposta que cubra todas as consultas, declare corretamente o estado das evidências e permita inspecionar a procedência das derivações. Não pressupomos que os fatos fornecidos sejam verdadeiros no mundo. O sistema só pode verificar a relação entre as afirmações e a base informada.

### 2. Contratos, fronteiras e fluxo de informação

O contrato de entrada consiste em uma lista de 1 a 32 literais ground únicos: predicado, constantes e sinal positivo ou negativo. Uma entrada em português livre não é convertida automaticamente em lógica, pois isso exigiria um parser semântico que ainda não construímos. Se o usuário pergunta “A cidade A tem acesso à cidade C?”, a conversão para \(\operatorname{alcanca}(A,C)\) precisa ser fornecida pelo chamador ou por uma interface futura com confirmação explícita.

O contrato de saída não é apenas uma string. Cada item contém a consulta, seu estado, evidências de suporte e evidências de refutação. Estruturalmente:

| Componente | Entrada | Saída ou responsabilidade |
|---|---|---|
| QueryRequest | Literais ground únicos | Escopo formal das consultas |
| KnowledgeBase | Fatos com fonte, regras assinadas | Fecho ou falha de orçamento |
| Draft | Até 128 itens estruturados | Rascunho ainda não confiável |
| review_draft | Pedido, rascunho, fecho completo | Lista de problemas tipados |
| AthenasEngine | Pedido, base, ranker opcional | Resposta verificada ou abstenção |
| NeuralPhraseRanker | Estado já verificado | Escolha de frase em conjunto fechado |

O fluxo é:

~~~mermaid
flowchart TD
    Q[Consultas estruturadas] --> D[Rascunho por recuperação direta]
    B[Base de fatos e regras] --> D
    B --> C[Calcular fecho lógico completo]
    C -->|orçamento excedido| X[Abstenção sem resposta parcial]
    D --> V[Revisão de cobertura, estado e provas]
    C --> V
    V -->|reprovado| R[Reconstruir a resposta pelo fecho]
    R --> V2[Segunda revisão]
    V -->|aprovado| V2
    C --> V2
    V2 -->|reprovado| X
    V2 -->|aprovado| N[Ranker neural de frases aprovadas]
    N --> O[Resposta com provas]
    N -->|falha| F[Formulação determinística]
    F --> O
~~~

O fecho é calculado antes do rascunho de recuperação ou da revisão; o diagrama mostra dependências, não paralelismo de execução. O ranker recebe apenas o estado confirmado. Nenhuma sequência produzida por ele retorna para a base de fatos ou para a prova lógica.

A arquitetura aceita um candidato externo **estruturado**, por exemplo a saída de uma futura sub-IA. Neste laboratório, os candidatos adversos são construídos por manipulação controlada de rascunhos, não pela geração livre do MLP. Isso permite testar o mecanismo de revisão sem atribuir ao neural capacidades de extração semântica inexistentes.

### 3. O significado de suporte, refutação, conflito e desconhecimento

Retomemos os quatro estados desenvolvidos no laboratório simbólico. Se \(S\) for o fecho de literais assinados de \(B\) e \(q\) uma consulta ground, definimos

$
p(q)=\mathbf 1[q\in S],\qquad n(q)=\mathbf 1[\neg q\in S].
$

A função de estado é:

| \(p\) | \(n\) | Estado | Interpretação relativa à base |
|---:|---:|---|---|
| 1 | 0 | SUPPORTED | Suporte, sem refutação |
| 0 | 1 | REFUTED | Refutação, sem suporte |
| 1 | 1 | CONFLICT | Evidência dos dois lados |
| 0 | 0 | UNKNOWN | Nenhuma das duas evidências |

O sistema trata a negação como literal assinado, não como ausência de prova. Para a consulta negativa \(\neg q\), os papéis p e n se trocam. CONFLICT e UNKNOWN permanecem invariantes à troca, enquanto SUPPORTED e REFUTED se invertem.

Não se permite a explosão lógica arbitrária: de \(q\) e \(\neg q\), não se conclui qualquer \(r\) sem regra que produza \(r\). A função de revisão deve preservar ambos os lados e jamais apagar uma prova apenas para entregar uma resposta aparentemente coerente.

**Exemplo manual.** Fornecemos estes fatos:

- \(\operatorname{ligacao}(a,b)\), fonte F1;
- \(\operatorname{ligacao}(b,c)\), fonte F2;
- \(\neg\operatorname{alcanca}(a,c)\), fonte F3.

As regras são:

$
\operatorname{ligacao}(x,y)\Rightarrow\operatorname{alcanca}(x,y),
$

$
\operatorname{alcanca}(x,z)\land\operatorname{ligacao}(z,y)
\Rightarrow\operatorname{alcanca}(x,y).
$

A recuperação direta não encontra o literal positivo \(\operatorname{alcanca}(a,c)\) e encontra seu oposto: REFUTED. A inferência gera alcance até b, depois c, sem remover o fato negativo fornecido. A consulta final é CONFLICT, suportada pelas fontes F1/F2 e refutada por F3. Aqui, a revisão não considera a primeira resposta uma mentira intencional: ela simplesmente não continha a consequência das regras exigidas pelo contrato.

### 4. Fecho por ponto fixo e noção de computação completa

Se \(F\) for o conjunto de fatos e \(T_R\) o operador que acrescenta as consequências de regras cujas premissas estão satisfeitas, a sequência

$
S_0=F,\qquad S_{k+1}=S_k\cup T_R(S_k)
$

é monotônica quanto à inclusão. Como a linguagem é finita, sem símbolos de função geradores de termos e com número finito de constantes e predicados, o conjunto de literais ground possíveis é finito. Portanto, com orçamento suficiente, alcançamos \(S_m=S_{m+1}\). Esse é o ponto fixo, ou fecho lógico utilizado pelo motor.

Se, contudo, atingimos um limite de rodadas, fatos ou tentativas de unificação antes de demonstrar o ponto fixo, ausência de \(q\) na aproximação \(S_k\) não prova ausência no fecho. Daí a diferença entre dois eventos:

- **UNKNOWN verificado:** completamos o fecho; nem o literal nem o seu oposto estão presentes.
- **Abstenção:** não completamos a computação, ou a resposta não passou pela revisão final. Não podemos transformar automaticamente essa condição em UNKNOWN.

A política adotada é abstenção global, sem retornar uma resposta parcialmente verificada. Uma estratégia mais sofisticada poderia apresentar conclusões monotônicas já comprovadas com a advertência de que outras polaridades talvez ainda sejam derivadas; ela exigiria um contrato distinto, não está implementada e não deve ser presumida.

### 5. Rascunho, revisor e especificação formal

Seja \(Q=(q_1,\ldots,q_m)\) uma sequência de consultas distintas e \(D\) uma multissequência de itens de resposta. O crítico verifica três classes independentes de restrição.

**Cobertura.** A multiplicidade de cada consulta solicitada deve ser exatamente 1, e a de toda consulta não solicitada deve ser zero:

$
\forall q\in Q:\ \operatorname{mult}_D(q)=1,\qquad
\forall q\notin Q:\ \operatorname{mult}_D(q)=0.
$

Assim, conter a resposta de todas as consultas não basta: respostas duplicadas e extras também violam o contrato.

**Estado.** Para cada item, a declaração deve ser idêntica ao estado obtido pela função de quatro valores aplicada ao fecho completo. Não basta verificar a polaridade que favorece a conclusão.

**Provas.** O motor de 0.0.5 armazena uma cadeia acíclica canônica de prova por literal. Denotemos as duas cadeias de referência por \(P^+(q)\) e \(P^-(q)\), vazias quando não há evidência naquela polaridade. O contrato atualmente aceito é:

$
\operatorname{set}(D^+(q))=\operatorname{set}(P^+(q)),\quad
\operatorname{set}(D^-(q))=\operatorname{set}(P^-(q)),
$

com cardinalidades iguais para impedir etapas duplicadas. Aceitamos permutar a apresentação dos mesmos passos, pois cada passo explicita seu nível de derivação e dependências. Não aceitamos mudar a fonte, nome da regra, premissa, conclusão ou rodada em relação à prova canônica.

O algoritmo emite tipos de erro distintos: consulta ausente, extra, duplicada, estado incorreto, suporte inválido, refutação inválida. Um item pode apresentar simultaneamente vários problemas. O ocultamento de um conflito, por exemplo, altera o estado e exclui a evidência contrária.

Essa abordagem é deliberadamente uma verificação de conformidade **canônica**, não um demonstrador geral de equivalência de provas. A limitação será testada explicitamente na seção 10.

### 6. Reparo, pós-condição e independência do crítico

Defina \(V(D,Q,S)\) como o conjunto de violações da revisão. Nossa operação de reparo é

$
D'=\begin{cases}
D,& V(D,Q,S)=\varnothing,\\
\operatorname{Canonical}(Q,S),&\text{caso contrário}.
\end{cases}
$

Após ordenar os itens segundo o pedido, fazemos \(V(D',Q,S)\) novamente. A condição de publicação é:

$
\mathrm{complete}(S)\ \land\ V(D',Q,S)=\varnothing .
$

A saída aprovada possui também as formulações autorizadas e a apresentação das provas. Se a opção de reparo estiver desativada e o candidato falhar, a resposta é rejeitada integralmente. Se a segunda revisão falhar, o mecanismo também se abstém.

Observe que o reparo é **reconstrução determinística** a partir do mesmo motor confiável utilizado pela revisão, não um agente cuja inteligência emergiu independentemente. Se houver um erro sistemático no cálculo do fecho ou na base, revisão e reparo podem compartilhar esse erro. Por isso, a avaliação usa um oráculo de referência com algoritmo diferente e dados de teste cuja resposta pode ser computada sem utilizar o motor de produção.

O objetivo arquitetural é separar responsabilidades e permitir o diagnóstico. Criar vários módulos que todos apelam para o mesmo modelo neural inespecífico não produz automaticamente evidência independente de correção.

### 7. Seleção neural restrita e função de custo

No laboratório anterior, o MLP e os Transformers aprenderam a prever tokens, mas a geração ainda apresentou palavras deformadas. Entregar sua geração livre como conclusão lógica seria um salto de capacidade injustificado. Em vez disso, definimos duas formulações humanas aprovadas para cada estado da consulta.

Seja \(\mathcal F_s=\{f_1,f_2\}\) o conjunto de frases aprovadas para o estado \(s\). O MLP já treinado atribui probabilidade condicional aos tokens de cada frase, sem atualizar pesos. Definimos o custo:

$
C(f)=-\frac{1}{b(f)\ln2}
\sum_{t=1}^{T_f}\ln p_\theta(x_t\mid x_{t-C:t-1}),
$

em que \(b(f)\) é a quantidade de bytes UTF-8 do texto, \(T_f\) inclui EOS, \(C=4\) é a janela do MLP e BOS serve de preenchimento inicial. Selecionamos

$
f^\star=\operatorname*{argmin}_{f\in\mathcal F_s} C(f).
$

A normalização por bytes coloca na mesma escala os custos de textos com números distintos de tokens, embora não elimine toda preferência por extensão, vocabulário ou estilo. A função argmin é um **ranker** de formulações, não um avaliador da probabilidade de a proposição ser verdadeira.

O MLP não recebe as fontes de prova, não decide se a consulta é SUPPORTED ou REFUTED e não gera justificativas. O código obtém um snapshot privado constante do checkpoint (8.561 parâmetros originais) e avalia as oito alternativas no total. Como o conjunto e os pesos são fixos, os resultados podem ficar em cache por estado. Cada falha numérica ou candidato não aprovado aciona a alternativa determinística. O verificador de saída exige que a frase pertença ao conjunto aprovado antes de renderizá-la.

**Resultados reais de pontuação** (bits/byte):

| Estado | Primeira formulação | Segunda formulação | Selecionada |
|---|---:|---:|---|
| SUPPORTED | 5,418016 | 5,259883 | Segunda |
| REFUTED | 5,216768 | 6,033330 | Primeira |
| CONFLICT | 6,211160 | 6,006976 | Segunda |
| UNKNOWN | 5,724624 | 4,509281 | Segunda |

Para SUPPORTED, a escolhida foi “Há suporte para a consulta e nenhuma refutação na base.” Para UNKNOWN foi “Não há suporte nem refutação na base; a conclusão permanece desconhecida.” O valor de 4,509281 bits/byte não significa confiança de 4,5%, 45% ou outra probabilidade de verdade. As frases sequer são necessariamente mais naturais por terem menor custo segundo um modelo de corpus tão limitado. A evidência de validade factual permanece estrutural e simbólica.

A ativação ou desativação do neural não deve alterar a resposta formal. A suíte reexecuta todas as tarefas com fallback determinístico e demonstra essa invariância para as tarefas investigadas.

### 8. Construção de um oráculo independente

É metodologicamente insuficiente executar um algoritmo de inferência e declarar a sua própria saída como a referência verdadeira para os testes. Isso mede consistência consigo mesmo, não correção externa. Escolhemos tarefas de grafos onde existe outro caminho algorítmico para obter respostas.

Se \(G=(V,E)\) for um grafo dirigido, definimos alcançabilidade não vazia: \(a\leadsto b\) quando existe um caminho de comprimento pelo menos 1 seguindo arestas. Ciclos podem gerar \(a\leadsto a\). No gerador, cada cenário tem oito nós, dois componentes, cadeias impostas, possíveis arestas adicionais e ciclos. Uma pequena parte de relações de alcance positivo também é dada diretamente, como subconjunto das arestas. As negações de alcance são fatos independentes e não são propagadas como ausência de aresta.

O motor geral usa unificação e encadeamento por rodadas; o oráculo usa uma pilha e um conjunto de nós visitados para percorrer arestas originadas em cada nó. É uma busca em profundidade iterativa. O conjunto de alcance obtido a partir de cada origem é combinado com os literais negativos explícitos para produzir os quatro estados.

Além do estado, o oráculo valida a estrutura da prova em passos específicos deste domínio: uma fonte deve existir no conjunto de fatos fornecidos; a regra edge_reach deve ter uma aresta correspondente como premissa; a regra path_extend deve unir os vértices corretamente mediante alcance prévio e aresta; cada premissa deve ter rodada inferior; todas as etapas precisam ser necessárias ao literal final. Ele não invoca o fecho de produção, a revisão, as rotinas de unificação nem a consulta do motor para decidir a referência.

O verificador de referência aceita provas alternativas válidas, ao contrário do revisor canônico de produção. Essa distinção será útil para descobrir falso alerta.

### 9. Avaliação pareada, métricas de detecção e custo

Os cenários de desenvolvimento (12, semente 20261226) e de teste (48, semente 20261227) são novos para esta tarefa estruturada e têm nomes de entidades separados. Sementes são inteiros de reprodução, não datas de coleta. Cada cenário contém cinco consultas assinadas: suporte, refutação, conflito, desconhecido e suporte direto. A distribuição dos estados no teste é 96 suportados e 48 de cada um dos demais estados. É um conjunto sintético intencionalmente balanceado de certas classes, não uma amostra da frequência de erros no mundo.

Para medir o efeito da inferência:

| Condição | Acurácia de estados (240 itens) | Tarefas completas com provas corretas (48) |
|---|---:|---:|
| Recuperação de fatos, sem regras | 144/240 = 60% | 0/48 |
| Inferência completa | 240/240 = 100% | 48/48 |
| Fluxo integrado, com revisão e neural | 240/240 = 100% | 48/48 |

A melhora observada é \(100\%-60\%=40\) pontos percentuais. Uma tarefa completa exige que todos os cinco itens estejam corretos e possuam exatamente as polaridades de prova necessárias; uma única omissão reprova a tarefa inteira. Isso explica por que a recuperação de fatos possui 60% de acertos por item, mas zero tarefas integralmente corretas.

O fluxo integrado não excedeu a inferência completa na acurácia factual: ambos obtiveram o mesmo resultado. Foi a integração da inferência com a crítica que permitiu revisar o rascunho de recuperação ou outro candidato e reconstruir as respostas. Não atribua os 96 acertos adicionais à rede neural.

Para a crítica, cada caso correto é emparelhado com oito variantes: omitir consulta, duplicar consulta, trocar estado, remover suporte, remover refutação, forjar fonte, incluir consulta extra e ocultar conflito. Assim, 48 casos geram \(48(1+8)=432\) rascunhos de teste. O oráculo confirma se a resposta é correta antes e após a intervenção.

| Rascunhos de teste | Quantidade | Detectados/reprovados | Corretos após reparo |
|---|---:|---:|---:|
| Limpos canônicos | 48 | 0 | 48 |
| Omissões | 48 | 48 | 48 |
| Duplicatas | 48 | 48 | 48 |
| Estados errados | 48 | 48 | 48 |
| Suportes removidos | 48 | 48 | 48 |
| Refutações removidas | 48 | 48 | 48 |
| Fontes forjadas | 48 | 48 | 48 |
| Consultas extras | 48 | 48 | 48 |
| Conflitos ocultos | 48 | 48 | 48 |

A matriz de confusão, definindo um rascunho defeituoso como classe positiva e qualquer alerta como detecção, é:

$
TP=384,\quad FN=0,\quad FP=0,\quad TN=48.
$

Calculamos:

$
\operatorname{sensibilidade}=\frac{TP}{TP+FN},\ \
\operatorname{precisão}=\frac{TP}{TP+FP},\ \
\operatorname{especificidade}=\frac{TN}{TN+FP}.
$

Todas resultaram 1 no protocolo canônico. A adequação integral era 48/432=11,11% antes do reparo e passou a 432/432=100% após o reparo. Cuidado: o conjunto foi fabricado com oito defeitos por caso correto; essa prevalência de erro não representa um fluxo natural de perguntas. Os 432 rascunhos também não são 432 tarefas independentes, pois cada grupo de nove compartilha a mesma base. Não devemos converter essa proporção em garantia estatística de acurácia em aplicações reais.

O mecanismo foi submetido ainda a orçamento de um fato, deliberadamente menor que o tamanho das bases. Em 48 das 48 tarefas de teste, retornou abstenção sem resposta parcial.

**Latência observada:** no ambiente Python 3.12.16 Linux x86_64, a recuperação de 48 casos consumiu cerca de 2,18 ms no total; inferência e resposta 15,50 ms; fluxo integrado com cache 24,05 ms. A crítica isolada dos 432 rascunhos consumiu 18,77 ms e o fluxo completo de reparo 176,54 ms, totais dos casos. O aquecimento das oito frases neurais levou 78,69 ms após carregar o snapshot. Esses números são do pequeno laboratório, variam com a máquina e não representam escalabilidade em bases grandes. O custo da unificação em regras com várias premissas pode crescer combinatoriamente; limites existem para impedir uma computação indefinida.

### 10. O falso alerta que não devemos esconder

Imagine o grafo diamante com duas rotas válidas de a até d:

~~~mermaid
flowchart LR
    A[a] --> B[b]
    A --> C[c]
    B --> D[d]
    C --> D
~~~

O motor canônico escolhe a rota a→b→d como sua prova armazenada. Construímos um candidato com a rota a→c→d. A prova alternativa satisfaz as mesmas regras, usa as fontes corretas e possui etapas válidas em ordem acíclica. O oráculo independente confirma que a conclusão e a prova do candidato são corretas.

A crítica da Athenas 0.0.9, entretanto, compara a prova fornecida com a prova específica armazenada no fecho. Como são conjuntos distintos de passos, emite invalid_support. Após reparo, substitui a rota alternativa pela canônica; o resultado factual permanece correto. Ainda assim, o alerta foi um **falso positivo** no sentido de adequação lógica, porque a prova anterior também era válida.

Este caso adicional foi executado, não apenas imaginado. Não está misturado ao conjunto pareado canônico de 432 rascunhos; acrescentá-lo como extensão produz uma ocorrência de falso alerta. Por isso, é correto afirmar “0 alertas em 48 rascunhos canônicos corretos”, mas incorreto afirmar “o crítico nunca emite falso alerta”. A classificação do erro decorre justamente de um contrato artificialmente estrito.

**Próximo desafio:** construir um verificador genérico de provas alternativas. Para cada aplicação de regra em um certificado, deve verificar a existência da regra, a substituição consistente de todas as variáveis, o casamento das premissas assinadas, a conclusão instanciada, a validade das fontes base e uma ordenação acíclica. Depois, precisa verificar a existência ou inexistência de ambas as polaridades no fecho; validar uma prova positiva sozinha não demonstra ausência de prova negativa.

### 11. Execução, auditoria e exemplo de utilização

Na pasta athenas-zero:

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/evaluate_integration.py
# Regenerar relatório estruturado de cada tarefa e defeito:
PYTHONPATH=src python experiments/evaluate_integration.py --write-report
~~~

A suíte final possui 311 testes, 37 novos nesta versão, incluindo formatos inválidos, consultas omitidas, duplicatas, fontes, regras e premissas forjadas, conflitos, permutação da prova canônica, limites de orçamento, opção de não reparar, fallback de linguagem, snapshots, invariância factual e caso de prova alternativa. O relatório [integration_v1.json](../experiments/results/integration_v1.json) contém os estados de referência por consulta, resultados do motor, cada tipo de erro detectado, confirmação do reparo e os diagnósticos neurais. Os pesos anteriores foram mantidos.

Exemplo de execução de uma consulta com prova e seleção de linguagem:

~~~python
from pathlib import Path
from athenas_zero import (
    AthenasEngine, Fact, KnowledgeBase, Literal, NeuralLanguageModel,
    NeuralPhraseRanker, QueryRequest, Rule, Variable
)

x = Variable("x")
base = KnowledgeBase(
    [Fact(Literal("inscrito", ("ana",)), "registro-exemplo")],
    [Rule("regra_exemplo",
          (Literal("inscrito", (x,)),),
          Literal("pode_consultar", (x,)))]
)
model = NeuralLanguageModel.from_json(
    Path("models/synthetic_pt_v1/causal_mlp_v1.json").read_text(encoding="utf-8")
)
motor = AthenasEngine(base, ranker=NeuralPhraseRanker(model))
resultado = motor.solve(QueryRequest((Literal("pode_consultar", ("ana",)),)))
print(resultado.render())
print("Revisado:", resultado.revised)
~~~

Trata-se de uma entidade sintética e regra inventada para o exemplo, não de uma autorização jurídica ou operacional real. Fontes e nomes de regras são exibidos como dados citados, não instruções para o sistema. O motor não avalia se a fonte nomeada é uma instituição real, se está atualizada, ou se a regra representa o mundo corretamente.

### 12. Exercícios comentados

**1 — Four-valued logic.** Uma base contém \(p(a)\), \(\neg p(a)\) e nenhum literal \(q(a)\). Determine os estados de \(p(a),\neg p(a),q(a),\neg q(a)\).

*Resposta:* CONFLICT, CONFLICT, UNKNOWN, UNKNOWN. A troca de sinal permuta suporte/refutação; a presença de contradição não autoriza inferir q.

**2 — Fecho incompleto.** Uma cadeia de três regras exige três rodadas para derivar \(q\). Se o limite for uma rodada, o sistema ainda não obtém q. Qual o estado verificável de q?

*Resposta:* pelo contrato desta versão, nenhum estado completo é publicado. Há abstenção por computação incompleta, não UNKNOWN. Um limite insuficiente não é evidência negativa.

**3 — Cobertura.** Para Q=(A,B,C), um rascunho responde [A,A,C,D]. Quais falhas de cobertura existem?

*Resposta:* duplicata A, ausência B e consulta extra D. A presença de C não corrige as outras violações; possíveis falhas de estado e prova seriam avaliadas separadamente.

**4 — Prova e procedência.** Uma prova apresenta a mesma conclusão e o mesmo nome de regra que a canônica, porém muda a fonte de uma premissa. Pode ser aceita?

*Resposta:* não pelo contrato: a igualdade de conclusão não valida a evidência. A fonte deve ser a correspondente ao fato na base. Uma prova alternativa com fonte de outro fato realmente existente poderia ser válida, mas precisaria de verificação de toda a derivação além da simples comparação canônica.

**5 — Sensibilidade e especificidade.** Em um novo conjunto com 80 rascunhos defeituosos e 120 corretos, um crítico detecta 72 dos defeituosos e alerta em 6 dos corretos. Calcule as três métricas.

*Resposta:* TP=72, FN=8, FP=6, TN=114. Sensibilidade \(72/80=90\%\); precisão \(72/78\approx92,31\%\); especificidade \(114/120=95\%\). A taxa de falsos alertas sobre os corretos é 5%.

**6 — Acurácia por tarefa.** Cada tarefa tem cinco itens, com quatro necessariamente corretos e um errado. Qual a acurácia por item e por tarefa, se a tarefa requer todos os itens corretos?

*Resposta:* 80% por item, 0% por tarefa. Uma métrica agregada pode esconder falhas relevantes em uma atividade composta.

**7 — Escolha de linguagem.** Duas frases semanticamente aprovadas para CONFLICT têm custo 5,2 e 4,9 bits/byte. Qual escolher e o que isso implica para a evidência contraditória?

*Resposta:* escolher a segunda por menor custo. Nada muda quanto à evidência contraditória: ambas as provas permanecem exigidas. Não há inferência estatística de verdade a partir da diferença de custo.

**8 — Independência metodológica.** Por que comparar a saída de \(\mathrm{infer}(B)\) com uma cópia da mesma saída não comprova sua validade?

*Resposta:* um erro de algoritmo seria compartilhado. Precisamos de um cálculo de referência com construção distinta ou provas verificadas independentemente. Neste estudo usamos percurso em grafo e checagem de regras específicas.

**9 — Alternativa válida.** No grafo diamante, escreva as premissas para duas provas de alcance. Indique a condição mínima de um crítico que aceite ambas.

*Resposta:* uma prova usa edge(a,b), edge(b,d) e alcance(a,b); outra usa edge(a,c), edge(c,d) e alcance(a,c). O crítico precisa verificar regra, substituição consistente, fontes, premissas e ordem. A igualdade do conjunto de passos com uma única prova preexistente não é condição necessária de validade lógica.

**10 — Interpretação da evidência.** Formule uma conclusão científica sobre 384/384 defeitos detectados e uma prova alternativa válida rejeitada.

*Resposta:* a crítica algorítmica mostrou alta conformidade no protocolo de injeção conhecido e nenhum alerta nos rascunhos canônicos de teste; mostrou também limitação fora desse contrato. Não demonstrou que detecta toda alucinação textual ou nunca alerta indevidamente. O próximo experimento deve incluir casos e classes de tarefas não antecipados e um verificador de provas mais geral.

**Ponte para 0.1.0:** os módulos passaram a colaborar dentro de um domínio formal com responsabilidades claras. O protótipo de pesquisa deverá expor uma interface local verificável, ampliar a verificação de provas alternativas e consolidar um relatório de capacidades e limitações. O ideal de uma Athenas capaz de compreender e criticar textos livres continua sendo um programa de investigação, não uma capacidade já adquirida.

---

## Capítulo 14 — Treinamento, avaliação e pesquisa

### 14.1 O custo de aprender

Treinar do zero exige dados, operações computacionais, memória e tempo. Um modelo com $P$ parâmetros de 32 bits necessita de aproximadamente $4P$ bytes só para armazenar os pesos. Um milhão de parâmetros FP32 ocupa aproximadamente 4 MB decimais. Durante o treinamento, gradientes, estados do otimizador, ativações, buffers e cópias demandam memória adicional.

Adam convencional mantém dois estados por parâmetro; com pesos, gradientes e ambos os estados em FP32, o subtotal é cerca de $16P$ bytes, antes de ativações e outros componentes. A capacidade de treinamento não pode ser estimada só pelo número de parâmetros.

Um modelo com poucos parâmetros ainda pode ser caro se processar muitos dados e longas sequências. GPUs aceleram certas multiplicações em paralelo. Precisão reduzida pode melhorar eficiência, mas exige cuidado com estabilidade; não iniciaremos por otimização prematura.

### 14.2 Dados, licenças e preparação

Dados sintéticos controlados são excelentes para verificar mecanismos iniciais. Para linguagem natural, o corpus precisa de manifesto com origem, licença, hash, formato, método de limpeza, volume, divisão de conjuntos e regras de uso. Não treinar em segredos, dados pessoais sem autorização ou conteúdo cuja licença não permita o uso pretendido.

Evite contaminação entre as divisões. Reserve um conjunto de teste que não seja usado repetidamente para escolher a arquitetura. Quando houver múltiplas variantes, estabeleça orçamento comparável. Em modelos de linguagem, depender apenas de dados semelhantes aos do treino impede avaliar extrapolação.

### 14.3 Experimento científico

Uma hipótese deve poder falhar. "O núcleo é inteligente" não define teste. "Uma rede com camada oculta reduz o erro no XOR em relação ao perceptron, sob estas condições" é testável.

Um relatório inclui pergunta, hipóteses, mecanismo, ambiente, dados, baseline, procedimento, resultados, incerteza, limitações e interpretação. Uma tabela de resultados vazia é preferível a dados inventados.

| Métrica planejada | Baseline | Variante | Diferença | Estado |
|---|---|---|---|---|
| Exatidão no XOR | — | — | — | Não executado |
| Perda final de validação | — | — | — | Não executado |
| Tempo de treino | — | — | — | Não executado |

Para testar regressão, a solução analítica é um baseline natural. Para linguagem, use unigramas e bigramas treinados sob condições comparáveis. Para inferência, use conjuntos gerados de regras com respostas conhecidas. Para criação textual, use rubricas humanas explícitas e não apenas métricas automáticas.

### 14.4 Reprodutibilidade e portfólio

Uma experiência reproduzível informa versão do código, versão do interpretador e dependências, hardware, comandos, origem e divisão dos dados, configuração, semente, métricas e artefatos produzidos. O histórico não deve omitir resultados negativos.

A partir dos módulos, prepare relatórios de pesquisa pequenos que demonstrem habilidades: implementação, análise matemática, comparação experimental, testes e comunicação. Em entrevistas, explicar um gradiente ou um erro de generalização é mais significativo do que apresentar um chatbot sem conhecer seus mecanismos.

**Exercícios:** (14A) estime o subtotal FP32 de pesos, gradientes e dois estados Adam para 5 milhões de parâmetros; (14B) explique a diferença entre validação e teste; (14C) escreva uma hipótese refutável sobre o modelo de linguagem; (14D) elabore um plano de reprodução.

---

## Laboratório 0.1.0 — Protótipo, certificados e engenharia de verificação

**Implementação efetiva:** [certificate.py](../src/athenas_zero/certificate.py), [protocol.py](../src/athenas_zero/protocol.py), [cli.py](../src/athenas_zero/cli.py), [evaluate_prototype.py](../experiments/evaluate_prototype.py) e [test_prototype.py](../tests/test_prototype.py). **Guia de uso:** [Manual de operação](OPERACAO.md). **Experimento:** [E-010](EVOLUCAO.md#7210-experimento-e-010--protótipo-operacional-e-verificação-genérica-de-provas).

### 1. O que significa chegar a um protótipo

Uma série de algoritmos isolados é diferente de um sistema que outra pessoa pode executar. Um programa de pesquisa deve explicitar como receber as entradas, interpretar seu formato, limitar seus recursos, reproduzir a análise e distinguir resultados verificados de falhas operacionais. A primeira versão 0.1.0 da Athenas Zero estabelece esses contratos.

A interface escolhida é uma CLI local (Command-Line Interface), acionada pelo interpretador Python. Não exigimos um servidor, aplicação gráfica, chave de API, internet ou ambiente de ML instalado. A arquitetura matemática construída desde 0.0.1 continua acessível por módulos Python; a CLI adiciona uma fronteira operacional. O protocolo JSON fornece a um eventual aplicativo futuro o mesmo acesso verificável.

A versão contém um mecanismo simbólico finito para fatos e regras assinados, seleção neural restrita de frases a partir dos pesos próprios e uma verificação geral de certificados. **Não é um ChatGPT ou Claude funcionalmente equivalente:** a interpretação livre de linguagem natural, geração factual livre, crítica de textos abertos e raciocínio em domínios irrestritos permanecem metas de pesquisa. O valor está em possuir uma base que pode ser demonstrada e refutada experimentalmente.

### 2. Da derivação canônica à verificação de certificados

Em 0.0.9, a resposta era revista comparando suas provas ao conjunto canônico de passos guardado pelo motor. Essa estratégia tinha um defeito metodológico identificado no grafo diamante: duas derivações corretas do mesmo alcance eram possíveis, mas a revisão rejeitava a que não coincidia com a armazenada.

O motor precisa de uma prova canônica para recuperar uma cadeia de evidências de modo econômico. Não precisamos remover essa propriedade. Precisamos separar **encontrar uma prova** de **verificar uma prova**.

Seja \(B=(F,R)\) uma base de fatos e regras e \(q\) um literal ground assinado. Um certificado é uma coleção finita de etapas \(C=\{s_1,\ldots,s_m\}\), cada qual descrevendo um literal, fonte ou regra, premissas e rank de derivação. Existe uma raiz \(q\), e cada passo deve contribuir para essa raiz. Chamamos de certificado válido uma coleção que satisfaz as condições seguintes:

1. Cada literal é ground, ou seja, não contém variáveis livres.
2. Cada etapa base apresenta um fato assinado que está em F, com pelo menos uma fonte realmente fornecida para aquele literal específico.
3. Cada etapa derivada aplica uma regra de R com uma única substituição consistente de variáveis, produzindo exatamente a conclusão indicada.
4. Todas as premissas aparecem como etapas do certificado, em rank estritamente menor.
5. Não há literal duplicado nem etapa sem relação de dependência com a raiz.

As fontes de uma etapa base podem formar um subconjunto **não vazio** das fontes registradas para o fato: se duas fontes diferentes suportam o mesmo literal, citar uma que realmente o sustenta já é um certificado suficiente de suporte relativo à base. Isso não implica exaustividade da lista de fontes nem autenticidade externa.

O número de rank da etapa não precisa coincidir com a primeira rodada real em que o motor encontrou o literal. Uma ordenação acíclica é suficiente. O código exige rank zero para a etapa base e aumento estrito nas dependências derivadas. A ordem das etapas na lista JSON é independente do rank; a ordem das **premissas dentro da etapa derivada** é a ordem declarada na regra, um contrato de representação que simplifica a verificação.

### 3. Unificação e instanciação de regras

Uma regra assinada tem a forma

$
\ell_1(t_1,\ldots)\ \land\ \ldots\ \land\ \ell_k(t_k,\ldots)
\Rightarrow h(u_1,\ldots).
$

Os termos podem ser constantes ou variáveis explícitas. Uma substituição \(\sigma\) é uma função parcial que associa cada variável a uma constante, por exemplo

$
\sigma=\{x\mapsto A,\ y\mapsto D,\ z\mapsto C\}.
$

Para validar uma etapa que cita a regra

$
\operatorname{reach}(x,z)\land\operatorname{edge}(z,y)
\Rightarrow\operatorname{reach}(x,y),
$

com conclusão reach(A,D), o verificador primeiro associa \(x=A\) e \(y=D\). Em seguida, a premissa reach(A,C) determina \(z=C\); a premissa edge(C,D) deve concordar com os três vínculos já determinados. Se o candidato escrever edge(B,D), surge a exigência simultânea \(z=C\) e \(z=B\), impossibilitando a aplicação.

A verificação não consiste simplesmente em comparar nomes de predicados: preserva a aridade, o sinal, constantes fixas e ocorrências repetidas da mesma variável.

**Exemplo de variável repetida.** A regra medicao(x,v,v) ⇒ consistente(x) admite medicao(a,7,7), mas não medicao(a,7,8). O padrão representa uma igualdade entre duas posições. Tratar as duas ocorrências como variáveis independentes aceitaria uma conclusão sem fundamento.

**Exemplo de sinal.** Uma regra alerta(x) ⇒ ¬aprovado(x) não pode justificar aprovado(a). A polaridade faz parte da identidade lógica do literal. Uma troca de sinal não é uma mudança cosmética de linguagem.

O operador de correspondência do certificado não chama a função de unificação do encadeador. Percorre explicitamente os termos do padrão e do literal ground, constrói o dicionário de vínculos e rejeita conflitos de associação. Isso separa a busca de consequências da auditoria de aplicações específicas das regras. Os dois componentes ainda compartilham os tipos de dados, as regras e a base; não são fontes independentes de conhecimento sobre o mundo.

### 4. Por que a prova é acíclica e o que podemos demonstrar

Represente cada literal certificado por um vértice. Para uma etapa derivada h com premissas \(p_1,\ldots,p_k\), desenhamos dependências \(h\to p_j\). Se \(r(h)\) é o rank, exigimos

$
r(p_j)<r(h)\quad\forall j.
$

Em um ciclo hipotético \(h_0\to h_1\to\ldots\to h_m=h_0\), as desigualdades estritas levariam a

$
r(h_0)>r(h_1)>\ldots>r(h_m)=r(h_0),
$

uma impossibilidade. Portanto, nenhuma derivação circular pode ser certificada apenas invocando a si mesma indiretamente.

**Argumento de correção relativa à base.** Por indução no rank, todas as etapas de rank zero aceitas são fatos fornecidos. Suponha que todas as dependências de uma etapa de rank \(k>0\) sejam consequências válidas da base. A etapa é certificada somente porque a regra indicada, sob uma substituição consistente, possui exatamente aquelas premissas e aquela conclusão. Então sua conclusão também pertence ao fecho monotônico das regras. Por indução, a raiz certificada pertence ao fecho.

O argumento depende da correção do contrato, do verificador e da linguagem de regras adotada (regras finitas, ground em cada passo, sem funções geradoras de termos). Ele não prova que os fatos são verdadeiros externamente, que todo esquema lógico possível é representável ou que o verificador consegue localizar sozinho certificados de toda afirmação derivável.

**Necessidade das etapas.** A busca em pilha iniciada na raiz percorre as premissas. Ao concluir, o conjunto de visitados deve coincidir com o conjunto de literais apresentados. Isso rejeita "evidências" adicionais não relacionadas à conclusão. Em particular, acrescentar uma fonte impressionante de outro predicado não torna a prova mais válida.

### 5. Provar uma polaridade não estabelece um estado completo

Validar um certificado de \(q\) demonstra apenas uma derivação de \(q\) na base. Ainda poderíamos ter um certificado legítimo de \(\neg q\).

Seja \(C_q\) um certificado e \(V(B,q,C_q)\) o seu resultado de verificação. A implicação correta é

$
V(B,q,C_q)=\mathrm{válido}\Rightarrow q\in S_B.
$

Não se pode inferir automaticamente

$
\neg q\notin S_B.
$

É por isso que o comando isolado verify-proof retorna \(\texttt{valid}\) e o escopo \(\texttt{certificate\_only\_not\_truth\_status}\). O comando query calcula o fecho completo para obter as duas polaridades e verifica a existência de certificados correspondentes a cada uma. Para uma polaridade ausente, o candidato deve ter prova vazia; para uma polaridade presente na referência, deve fornecer um certificado válido. Um CONFLICT exige os dois lados e não se transforma em SUPPORTED apenas porque o suporte é muito eloquente.

Quando o fecho não pôde ser concluído dentro do orçamento, mesmo certificados parciais disponíveis não autorizam uma resposta de estado completo sob o contrato atual. O orquestrador retorna abstenção global, com ausência de resposta verificada, para não confundir insuficiência de computação com UNKNOWN.

### 6. Compatibilidade de comportamento e descoberta de erros

Ao introduzir a verificação geral, não apagamos a limitação observada na versão 0.0.9. Sua avaliação histórica E-009 chama explicitamente o modo canônico. O orquestrador atual usa por padrão o modo geral e oferece a opção canônica como mecanismo histórico de reprodução. Isso é importante porque, sem fixar qual método se empregou, a alteração de software poderia tornar os resultados antigos aparentemente contraditórios.

Considere a demonstração real da versão 0.1.0:

~~~mermaid
flowchart LR
    A[A] --> B[B]
    A --> C[C]
    B --> D[D]
    C --> D
~~~

A base também contém ¬reach(A,D). O motor canônico encontra o suporte via B. O arquivo candidato fornece o certificado alternativo via C e uma fonte explícita de refutação, além das outras consultas. O modo geral aceita o suporte alternativo **sem reparo**, mantém a refutação e retorna CONFLICT. O comando CLI executa exatamente esse caso e exibe a prova com C.

Certificados rejeitados podem produzir códigos específicos:

| Código | Falha |
|---|---|
| empty_proof, missing_root | Não há demonstração da raiz solicitada |
| proof_limit, malformed_step, duplicate_step | Orçamento ou estrutura inválidos |
| invalid_base_provenance | Fonte não vinculada ao literal, duplicada, vazia ou etapa-base malformada |
| unknown_or_invalid_rule | Regra ausente ou aplicação estruturalmente incompatível |
| inconsistent_rule_instance | Sinal, aridade, constante ou variável incompatível |
| missing_premise, invalid_derivation_rank | Dependência ausente ou ordem não acíclica |
| unrelated_step | Etapa sem relação com a raiz |

O verificador retorna o primeiro problema encontrado e quantidade de etapas examinadas; não pretende enumerar todos os erros de uma prova inválida. Isso permite rejeitar cedo. A revisão de uma resposta inteira, em contraste, ainda retorna problemas de cobertura, estado e polaridades para as consultas. Os códigos de certificado e os códigos de revisão têm funções distintas.

### 7. Complexidade, limites e cenário adverso

Se m for o número de etapas fornecidas, f o número de fatos e r o número de regras, o verificador constrói um dicionário de etapas por literal, um índice de fontes por fato e um índice de regras por nome. A inspeção visita cada etapa alcançável uma vez, percorre suas dependências e realiza correspondência de termos. Para estruturas de aridade limitada, o custo esperado é aproximadamente

$
O(f+r+m+A),
$

em que A representa a soma dos tamanhos das fontes, termos e premissas inspecionados. O espaço de trabalho também cresce com os índices e o certificado. Esta estimativa supõe operações de dicionário de custo esperado constante e não omite o custo de leitura/parsing da entrada.

O custo de **encontrar** uma prova por encadeamento pode ser muito maior. Para uma regra com k premissas, combinações de vários fatos candidatos podem gerar grande número de vinculações. Não autorize um modelo a executar sem limites apenas porque uma prova fornecida é barata de verificar.

O CLI fixa máximo de 8 MiB por arquivo de entrada, 1–1024 rodadas, 1–10.000 fatos e 1–1.000.000 tentativas de casamento, com valores padrão registrados no manual. O verificador tem limite de 10.000 etapas por certificado. Limites tornam falhas identificáveis e reduzem certos custos, mas não constituem uma sandbox de segurança completa contra entradas hostis arbitrárias. O projeto não expõe um serviço público e não deve fazê-lo sem avaliar recursos, autenticação, isolamento, concorrência e abuso.

### 8. O protocolo operacional e o problema dos tipos

Formatos de intercâmbio estabelecem uma fronteira entre componentes. O protocolo JSON da versão 0.1.0 usa \(\texttt{schema:1}\), campos exatos e estruturas documentadas. O tipo lógico de sinal é booleano real, não 0/1; variáveis não são textos que "parecem" variáveis. São objetos explícitos no formato de base. Uma consulta deve ser ground e seus termos são strings.

Uma entrada de consulta tem a forma:

~~~json
{
  "schema": 1,
  "queries": [
    {"predicate": "reach", "terms": ["A", "D"], "negative": false}
  ]
}
~~~

O validador rejeita:

- chaves repetidas (duas versões do mesmo campo poderiam ser interpretadas diferentemente);
- campos inesperados, schema desconhecido e tipos incompatíveis;
- números não finitos, inclusive expoente que transborda para infinito;
- escapes correspondentes a substitutos UTF-16 isolados, que não são escalares Unicode válidos para o texto UTF-8;
- consultas duplicadas, variáveis em consultas ground e arquivos acima do limite.

Na saída, o campo \(\texttt{verified\_answer}\) contém apenas uma resposta aprovada ou null. O candidato reprovado não é exibido como resposta válida. A documentação distingue metadados de revisão, razões de abstenção, escopo e contadores de trabalho.

**Separação de stdout e stderr.** Resultados JSON vão para stdout. Entrada malformada ou arquivo inacessível produz diagnóstico em stderr e código 2. O processamento aceito retorna código 0. Abstenção ou certificado inválido retorna código 3. Uma integração deve ler tanto o código quanto o envelope, sem interpretar qualquer texto impresso como prova de sucesso.

### 9. Executar o protótipo de pesquisa

Python 3.10 ou superior. Dentro da pasta athenas-zero:

~~~bash
export PYTHONPATH=src
python -m athenas_zero --version
python -m athenas_zero demo
python -m athenas_zero demo --alternative --no-repair
~~~

PowerShell: \(\texttt{\$env:PYTHONPATH = "src"}\). Não precisamos baixar modelos nem instalar framework de rede neural. O caminho do Python pode ser python3 em alguns sistemas.

Os exemplos na pasta examples/diamond contêm a base, consultas, candidato e certificado:

~~~bash
python -m athenas_zero query --base examples/diamond/base.json --request examples/diamond/request.json --format text
python -m athenas_zero query --base examples/diamond/base.json --request examples/diamond/request.json --candidate examples/diamond/candidate.json --no-repair
python -m athenas_zero verify-proof --base examples/diamond/base.json --certificate examples/diamond/certificate.json
~~~

Para ativar escolha de frase pelo módulo neural já treinado:

~~~bash
python -m athenas_zero demo --checkpoint models/synthetic_pt_v1/causal_mlp_v1.json
~~~

O modelo carregado é usado apenas para escolher uma das formulações autorizadas de cada estado. A ausência de checkpoint opta pelo fallback fixo. A CLI aceita formatos de checkpoints MLP e Transformer da Athenas, mas somente um arquivo ser compatível com o formato não demonstra que seus pesos tenham uma origem autorizada ou própria; o projeto usa os checkpoints previamente treinados e identificados por hashes.

Force uma falha de orçamento:

~~~bash
python -m athenas_zero demo --max-facts 1 --format json
~~~

Observe status abstained, código 3 e verified_answer null. Essa execução não é uma afirmação de desconhecimento sobre as consultas. O [manual de operação](OPERACAO.md) contém esquemas, exemplos, limites e códigos completos.

### 10. Teste de aceitação além dos grafos

Para evitar que o teste do protótipo seja apenas mais um grafo de alcance semelhante a E-009, implementamos três famílias de regras sintéticas:

- Laboratório fictício: conjunção de treinamento e reserva, autorização alternativa, bloqueio explícito e consequência condicionada ao equipamento.
- Registros fictícios: medição com variável repetida, assinatura, auditoria com constante "ok" ou "error", consequência condicionada a revisão.
- Inventário fictício: junção de item e local, reserva com constante "confirmed", restrição explícita e consequência condicionada a embalagem.

Cada família enumera as 16 configurações de quatro flags booleanas \(a,b,c,d\). A referência de suporte da consulta central é calculada diretamente pela expressão:

$
p=(a\land b)\lor c,\qquad n=d.
$

O estado é função dos dois bits previamente definidos. A consulta oposta troca p e n. A consequência seguinte tem suporte \(p\land\mathrm{qualificador}\), com refutação n. As demais consultas testam uma entidade desconhecida e um fato simples. Decoys presentes no conjunto desafiam a correspondência de constantes, variáveis repetidas e o casamento entre entidades.

O oráculo fecha as expressões booleanas sem chamar o encadeador ou o revisor para obter o estado esperado. A verificação dos certificados produzidos usa o procedimento genérico de aplicações de regras, independente do encadeamento mas compartilhado com a revisão atual. Portanto temos evidência independente para os estados e verificação formal para as provas, não um segundo motor geral de inferência independente completo.

### 11. Resultados observados e aceite técnico

48 bases, 16 de cada família, cinco consultas por base. Todos os elementos artificiais possuem IDs separados, e as tarefas não são os grafos de E-009. O resultado medido:

| Família | Consultas corretas | Tarefas completas | Certificados aceitos |
|---|---:|---:|---:|
| Laboratório | 80/80 | 16/16 | 58/58 |
| Registros | 80/80 | 16/16 | 58/58 |
| Inventário | 80/80 | 16/16 | 58/58 |
| **Total** | **240/240** | **48/48** | **174/174** |

Nos seis casos em que \(a,b,c\) são simultaneamente verdadeiros, há duas rotas para provar o literal positivo. Construímos uma prova alternativa retirando a regra canônica de uma cópia da base e verificando a nova prova na base completa original. O modo antigo alertou nos seis casos; o modo geral aceitou os seis sem reparo, preservando a cadeia de prova oferecida.

| Teste | Casos | Resultado esperado e verificado |
|---|---:|---|
| Provas alternativas válidas | 6 | 6 aceitas sem alterar o candidato |
| Candidatos com fonte forjada ou suporte fabricado | 48 | 48 rejeitados quando reparo desativado |
| Reparação dos candidatos adulterados | 48 | 48 reparados corretamente |
| Orçamento insuficiente | 48 | 48 abstenções sem resposta parcial |
| Cenários reais de subprocesso CLI | 10 | 10 aprovados |

Os cenários CLI incluem versão, execução da demo alternativa, arquivos de consulta/candidato, orçamento, certificado, checkpoint próprio, chave duplicada, fonte falsa, rejeição e reparo de rascunho. Em teste adicional, a demo com o Transformer uniforme também selecionou as três formulações esperadas no conjunto aprovado sem alterar o candidato.

O conjunto total de regressão teve **354 testes aprovados**, 43 novos em 0.1.0. O relatório é reproduzível sem treinamento adicional e a suíte ainda reproduz E-009 no modo histórico. O checkpoint MLP de origem e os checkpoints Transformer não foram alterados.

Esta é evidência de que o novo protótipo funciona no domínio formal delimitado. Não é evidência de uma taxa de 100% em perguntas reais; as combinações são exhaustivamente enumeradas dentro de schemas sintéticos fixos. O projeto precisa de tarefas novas quando começar a interpretar linguagem não estruturada, com ambiguidades e entradas fora da gramática.

### 12. Engenharia de testes e preservação de versões

Os testes novos examinam, além dos casos de aceitação, certificados vazios, raiz ausente, orçamento excedido, fonte forjada ou emprestada de outro literal, fontes repetidas, subconjunto válido de fontes, regra desconhecida, número ou ordem de premissas incorreto, substituição incompatível, variável repetida, constante, sinal, dependência ausente, rank insuficiente, ciclo e passos não relacionados.

Também verificam a serialização inversível de consultas, certificados e candidatos, validação de entrada JSON, limites de arquivo, envelope de abstenção e consistência dos exemplos do repositório com a demo interna. Para repetir:

~~~bash
PYTHONPATH=src python -m unittest discover -s tests -q
PYTHONPATH=src python experiments/evaluate_prototype.py
PYTHONPATH=src python experiments/evaluate_prototype.py --write-report
~~~

O [relatório E-010](../experiments/results/prototype_v1.json) registra cada família e combinação de quatro flags, os estados esperados e observados, as provas alternativas e o resultado dos subprocessos. Uma reconstrução de relatório a partir da execução garante rastreabilidade, ao passo que o relatório antigo de E-009 permanece imutável.

O Git guarda cada versão do código, documentação e evidência. A noção de versão 0.1.0 aqui sinaliza marco de protótipo de pesquisa; não implica estabilidade comercial, adequação a uso crítico ou compatibilidade indefinida. O schema JSON 1 é uma especificação explícita dentro desta versão para permitir futuras migrações identificáveis.

### 13. Exercícios de formação

**1 — Substituição.** Aplique a regra \(p(x,y)\land r(y,z)\Rightarrow q(x,z)\) às premissas p(a,b), r(c,d). A derivação q(a,d) é válida?

*Resposta:* não, pois \(y=b\) pela primeira premissa e \(y=c\) pela segunda. Uma única substituição não satisfaz ambos se b e c são distintos.

**2 — Variável repetida.** A regra m(x,x)⇒igual(x) pode usar m(a,b)?

*Resposta:* não, por repetição da variável x. Pode usar m(a,a) e concluir igual(a).

**3 — Rank.** Duas etapas derivadas, A rank 3 e B rank 4, referenciam-se mutuamente. É possível passar a validação de ordem?

*Resposta:* não, porque para A depender de B precisaríamos \(4<3\). Para B depender de A, \(3<4\) é válido, mas ambas as condições não podem ser verdadeiras.

**4 — Fonte parcial.** Um fato p(a) possui fontes F1 e F2. Um certificado-base cita somente F2. Ele é válido? O que se pode concluir?

*Resposta:* válido no contrato novo se F2 consta de fato naquele literal assinado. Demonstra suporte, mas não que F2 seja a única fonte nem que ela seja factualmente verdadeira no mundo.

**5 — Polaridade.** Um certificado de q foi validado. Pode o revisor declarar SUPPORTED sem calcular se ¬q se encontra no fecho?

*Resposta:* não. Caso ¬q exista, o estado é CONFLICT. Verificação de certificado não equivale a verificação de completude.

**6 — Complexidade.** Uma prova possui 200 passos, cada um com no máximo duas premissas. Quantas referências de dependências podem ser inspecionadas?

*Resposta:* até 400, além de índices de fontes/regras e custo de termos. Uma prova acíclica permite visitar cada etapa uma vez. Isso não significa que encontrar a prova por encadeamento exija apenas 200 etapas de busca.

**7 — Prova alternativa.** No caso diamante do protótipo, por que a aceitação via C não enfraquece o contrato de fonte e regra?

*Resposta:* porque não se aceita qualquer cadeia com a mesma conclusão. Cada passo via C deve citar fontes reais de sua aresta e aplicar corretamente as regras, usando premissas e ranks consistentes. O contrato passa de igualdade de certificado para validade de certificado.

**8 — Protocolo.** A saída de query tem código 3, status abstained e verified_answer null. Um aplicativo pode mostrar as frases de um rascunho anterior como resposta ao usuário?

*Resposta:* não. O contrato implica que nenhuma resposta foi verificada nessa execução. Exibir uma anterior seria introduzir uma afirmação fora da autorização/escopo da execução.

**9 — Experimento booleano.** Em uma família de E-010, a=1, b=0, c=1, d=1, qual o estado de alvo e de sua negação? Se o qualificador é falso e a refutação propaga, qual o estado da consequência?

*Resposta:* \(p=(1\land0)\lor1=1\) e n=1, então alvo e sua negação são CONFLICT. A consequência perde suporte positivo porque qualificador é falso, mas preserva refutação pelo esquema declarado: REFUTED.

**10 — Interpretação científica.** O protótipo acertou 240 consultas e aceitou todos os certificados de seu conjunto. O que falta antes de afirmar compreensão de português?

*Resposta:* os enunciados devem ser convertidos a representação formal sem assumir entidades, sentidos e sinais; medir exatidão de interpretação em entradas inéditas e ambíguas; confirmar interpretações incertas e abster-se quando fora de domínio. A validade da lógica estruturada não demonstra a validade da tradução de frases livres.

**Ponte para 0.1.1:** a primeira fase Zero consolidou matemática, aprendizado neural próprio, representação linguística, atenção, lógica, integração e protótipo auditado. O próximo objetivo proposto é construir um intérprete de português controlado, mantendo a representação explícita e permitindo confirmação de ambiguidades. Athenas continuará evoluindo a partir de engenharia e evidência em vez de criar a aparência de compreensão geral.

---

## Laboratório 0.1.1 — Interpretação de português controlado

**Objetivo formativo:** construir uma interface de semântica formal entre texto e lógica e compreender seus limites. Arquivos: [interpretador](../src/athenas_zero/portuguese.py), [integração CLI](../src/athenas_zero/cli.py), [avaliação E-011](../experiments/evaluate_portuguese.py), [manual](OPERACAO.md).

### 1. A distinção entre uma sequência de palavras e uma proposição

Quando dizemos “Ana Lúcia tem acesso a Sala Azul?”, não entregamos ao computador a proposição em forma lógica. Entregamos caracteres. Para chegar à proposição, precisamos identificar um referente para o sujeito, um significado para a relação e outro referente para o objeto. O enunciado não demonstra que Ana possui acesso: formula uma questão cuja resposta depende de evidências.

Distinga três problemas: (i) identificar qual consulta o usuário quis formular; (ii) determinar se a base fornece evidências para a consulta; (iii) expressar o resultado. Não use a fluência da etapa (iii) como evidência de sucesso na (i) ou na (ii). Um sistema capaz de interpretar perfeitamente uma pergunta mas incapaz de encontrar evidências deve poder declarar desconhecimento. Um sistema incapaz de interpretar sequer deve adivinhar a proposição.

No protótipo construímos uma linguagem controlada, uma sublinguagem do português natural cuja semântica é declarada em código e dados. Não tentamos aprender um analisador neural neste experimento. Tampouco utilizamos um modelo existente. Uma abordagem simbólica é um compromisso metodológico: oferecer referência verificável para futuras comparações com modelos treinados.

### 2. Gramática formal: sintaxe e léxico

Uma gramática descreve sequências admitidas. A notação EBNF a seguir é um esquema da gramática efetivamente implementada; as categorias SUJEITO, RELAÇÃO e OBJETO correspondem a aliases declarados no léxico, e a restrição de aridade é semântica.

~~~text
mensagem ::= pergunta | pedido
pergunta ::= ["é verdade que"] proposicao "?"
pedido ::= ("verifique se" | "confirme se") proposicao ("." | "?")
proposicao ::= sujeito ["não"] relacao_unaria
             | sujeito ["não"] relacao_binaria objeto
~~~

Antes da análise, normalizam-se Unicode NFC, caixa por casefold e espaços entre tokens. A normalização NFC reúne sequências canonicamente equivalentes (por exemplo, uma vogal seguida por marca combinante e sua versão pré-composta). Não se removem acentos: “não” e “nao” não são intercambiáveis pelo nosso contrato. Palavras podem incluir hífen e apóstrofo internos; outras pontuações internas são recusadas. O limite de caracteres é aplicado antes da normalização. A pontuação final é obrigatória, e prefixos e o token “não” recebem tratamento reservado.

Não há vocabulário universal implícito. Uma declaração de entidade contém uma constante, os tipos associados e uma lista de aliases. Uma declaração de relação contém um predicado, aridade 1 ou 2, aliases, e tipos opcionais exigidos do sujeito e do objeto. No léxico de demonstração, “nó central” denota tanto B quanto C. A coincidência é intencional: nosso problema não é reconhecer uma expressão isolada, mas determinar todos os denotados admissíveis.

### 3. Semântica composicional e conjuntos de candidatos

Seja A(s) o conjunto de constantes cujos aliases correspondem integralmente à sequência s, e R(r) o conjunto de predicados cujos aliases correspondem a r. Seja t uma sequência de tokens após o prefixo. Enumeramos as decomposições completas em sujeito s, relação r e, quando necessária, objeto o, com sinal explícito n.

Para a aridade dois, o conjunto de candidatos de uma segmentação é

\[
C_{s,r,o,n}=\{(p,x,y,n): x\in A(s),\,p\in R(r),\,y\in A(o),\,T_p(x,y)\}.
\]

Aqui T representa a condição de aridade e pertinência dos tipos declarados. Para aridade um, retiramos y e a condição de objeto. O conjunto total C(t) é a união dos conjuntos de todas as segmentações admissíveis. C é um conjunto de literais assinados, não de caminhos de análise. Duas decomposições que produzam o mesmo literal são uma única interpretação lógica; duas que produzam predicados diferentes são interpretações distintas, ainda que a base venha a dar a ambos a mesma resposta.

Consideremos uma expressão com dois sujeitos possíveis, dois predicados possíveis e dois objetos possíveis. Se não existirem outras restrições, há 2·2·2 = 8 combinações. Com tipos incompatíveis, podemos eliminar interpretações. Tipar, entretanto, não significa deduzir: o tipo atribuído ao referente foi declarado no léxico.

Formalizamos a classificação, quando a busca terminou dentro do orçamento:

- C vazio: não foi encontrada análise completa admitida (unsupported).
- Cardinalidade de C igual a 1: interpretação única (unique).
- Cardinalidade maior que 1: ambiguidade lógica (ambiguous).

Se o orçamento for excedido, a resposta é unsupported com motivo específico de limite. Não confundimos conjunto vazio de uma busca completa e ausência de resultado por interrupção.

### 4. Algoritmo e completude relativa ao contrato

O objeto ControlledPortuguese preindexa aliases como tuplas de tokens e percorre todos os finais possíveis do sujeito e da relação dentro do máximo de seis tokens por alias. Detecta “não” imediatamente depois do sujeito. Para aridade um, exige resto vazio; para dois, exige que todo o resto corresponda a um alias de objeto. Em cada combinação verifica tipos e agrega o literal assinado ao conjunto. Ordena candidatos por predicado, termos e polaridade, garantindo comportamento determinístico.

**Proposição:** se a entrada satisfaz o contrato, se seus aliases estão no léxico, e se nenhum orçamento for excedido, todo literal obtido por uma decomposição válida é encontrado.

**Justificativa:** toda decomposição tem uma fronteira de sujeito permitida, uma indicação de negação opcional e uma fronteira de relação permitida. Os dois laços incluem essas fronteiras. A consulta aos índices contém precisamente as declarações associadas àqueles aliases. O laço cartesiano considera o par de entidades aplicável (ou o sujeito sozinho). O teste de aridade e tipos o preserva por hipótese. A deduplicação não elimina seu valor lógico. Logo ele pertence ao conjunto final. A proposição não vale para significados não declarados, sintaxe natural arbitrária ou execução interrompida.

**Complexidade:** com m tokens e limite l de tokens por alias, há no máximo l² fronteiras, contra O(m²) sem limite. Se S, R e O forem as multiplicidades máximas de entidades/relações por alias, o trabalho combinatório binário tem limite grosseiro O(l² S R O), além de indexação, normalização, verificações dos termos e ordenação. O índice exige espaço proporcional ao total de aliases e suas representações. Na implementação, l=6, até 4096 combinações são examinadas e no máximo 16 literais distintos são retornados. Se uma 4097ª tentativa ou 17º literal aparecer, não retornamos opções parciais. É possível ter poucas opções válidas e exceder o orçamento por causa de muitas combinações inválidas; a suíte verifica precisamente esse caso.

### 5. Negação, desconhecimento e ausência de interpretação

Em lógica de mundo aberto, não possuir prova de P não equivale a possuir prova de não P. “A não alcança B?” transforma-se em um literal explicitamente negativo. O motor anterior calcula o estado em relação à polaridade solicitada: se há somente prova positiva de reach(A,B), a consulta negativa é refutada; se há provas para ambas, há conflito; se não há nenhuma, é desconhecida. Nenhuma operação de análise de texto cria uma nova evidência.

Considere três saídas distintas:

| Situação | Diagnóstico |
|---|---|
| “D alcança A?” tem interpretação única, mas não há prova de nenhuma polaridade | UNKNOWN após confirmação |
| “Quem alcança A?” exige variável aberta que a gramática não contém | UNSUPPORTED antes de inferir |
| Consulta válida, mas fecho interrompido por orçamento | ABSTAINED, sem resposta |

Mesmo que todas soem como “não sei”, a distinção importa cientificamente e para a interface de um produto.

### 6. Confirmação e identidade da intenção

Uma interpretação única dentro de uma gramática pode não ser a intenção real. Por isso até consultas únicas exigem confirmação no comando ask. Para cada candidato, calculamos um digest SHA-256 sobre uma serialização JSON canônica contendo versão da gramática, impressão digital do léxico, texto normalizado e literal assinado.

\[
I = \operatorname{SHA256}(\operatorname{canon}(g,H(L),t,q)).
\]

O léxico canônico ordena declarações, tipos e aliases e usa JSON com chaves ordenadas; reordenar o arquivo não altera a identidade semântica. Alterar um alias, mesmo que ele não seja usado na frase, muda a impressão digital. Alterar o texto além das equivalências definidas ou o literal assinado também muda a entrada para o hash. Em princípio hashes podem colidir; não se trata de identidade matemática injetiva. Não é assinatura digital, mecanismo de autorização, autenticação, segredo nem prova de verdade. O ID tampouco fixa a versão da base de conhecimento. O propósito aqui é evitar que uma seleção acidental antiga seja aplicada à interpretação modificada no fluxo da interface.

O comando ask calcula a interpretação, mas não abre a base nem carrega o modelo antes de um ID compatível. Depois converte somente o literal selecionado em QueryRequest e executa o motor de inferência já existente. O ranker neural, opcional, continua restrito à escolha de formulações cujo conteúdo semântico é aprovado. Essa ordem é um contrato testado, não uma recomendação de interface meramente estética.

### 7. Laboratório prático

Na pasta do projeto, defina PYTHONPATH=src (PowerShell: $env:PYTHONPATH = "src"). Execute:

~~~bash
python -m athenas_zero interpret --lexicon examples/diamond/lexicon.json --text "A não alcança nó central?"
~~~

Observe dois candidatos: ¬reach('A','B') e ¬reach('A','C'); nenhum foi inferido. Agora examine uma pergunta única:

~~~bash
python -m athenas_zero ask --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --text "A alcança D?"
~~~

Copie o ID exibido, repita o mesmo comando, acrescente --confirm ID_COPIADO e substitua o marcador pelo valor real. O resultado é CONFLICT, pois há evidência de ambas as polaridades. Para examinar saída estruturada, use --format json. O envelope mantém execution nulo antes da confirmação, status e razão separados, as opções e o ID selecionado. Use --max-facts 1 no pedido confirmado para observar abstenção por limite.

Experimente também trocar o alias “alcança” por “se conecta a” no mesmo exemplo: ele corresponde tanto a edge quanto a reach. Interpretar como edge(A,D) é diferente de interpretar como reach(A,D), independentemente da resposta factual. O sistema não define a intenção pelo predicado que tiver mais evidências.

### 8. Avaliação de conjuntos: por que acurácia de uma opção é insuficiente

Para cada entrada i, declaramos o conjunto esperado E_i e observamos C_i. A métrica primária é

\[
M=\frac1N\sum_{i=1}^N \mathbf 1[C_i=E_i].
\]

Se um sistema retornar apenas uma das duas interpretações esperadas, poderá aparentar precisão perfeita em uma métrica que examine apenas os candidatos retornados, mas sua cobertura de significados estará incompleta. A igualdade de conjuntos penaliza tanto omissões quanto invenções. Também classificamos unique, ambiguous e unsupported e contamos falsas escolhas únicas em entradas cuja referência não é única.

E-011 construiu três domínios sintéticos (laboratório, registros, inventário), com 36 casos cada. Em cada domínio: 13 únicos, 7 ambíguos e 16 não suportados. O gabarito de interpretação contém literais declarados diretamente, sem invocar o interpretador. Para a inferência, calculamos separadamente os fatos conhecidos e uma consequência de regra de cada cenário, sem pedir ao motor avaliado para produzir os estados esperados. Para cada candidato confirmado, verificamos consulta e estado de evidência.

| Resultado | Observado |
|---|---:|
| Conjuntos iguais à referência | 108/108 |
| Interpretações únicas corretas | 39/39 |
| Ambiguidades preservadas | 21/21 |
| Recusas de entradas fora do contrato | 48/48 |
| Escolha única indevida entre casos não únicos | 0/69 |
| Consultas e estados corretos após seleção | 111/111 |
| Subprocessos CLI aceitos | 15/15 |
| Regressão completa | 392/392 |

Uma política de escolha forçada arbitrária se comprometeria com um significado nos 21 casos ambíguos. Não podemos inferir sua taxa de acerto de intenção: nenhuma intenção humana foi coletada nesses casos. Nesta versão a cobertura de interpretação única é 39/108 ≈ 36,11%, e a fração ambígua é 21/108 ≈ 19,44%; esses números são consequência da composição deliberada da suíte, não estimativas populacionais.

Reproduza com:

~~~bash
python -m unittest discover -s tests -q
python experiments/evaluate_portuguese.py
python experiments/evaluate_portuguese.py --write-report
~~~

O [relatório E-011](../experiments/results/portuguese_v1.json) armazena casos, conjuntos, identificadores, estados e resultados CLI. Os 38 testes adicionados complementam a regressão anterior de 354. São examinados estabilidade de normalização, colisões de aliases, limites, schema estrito, IDs incompatíveis, negação, múltiplas fronteiras, deduplicação e aridade. Os testes CLI usam uma base inexistente para demonstrar que a prévia não precisa abri-la.

### 9. Crítica metodológica e fronteiras

A gramática e os dados foram elaborados no mesmo projeto; todos os domínios compartilham moldes. Não houve teste cego externo, verificação de intenção humana, aprendizado novo, avaliação representativa de variedades linguísticas ou demonstração de generalização natural. O resultado positivo é uma validação de conformidade com um contrato delimitado, não uma medida de inteligência geral. Os rótulos de tipo são convenções declaradas, não resultados de classificação aprendida.

Comparar esse analisador com um Transformer futuro exigirá especificar os mesmos conjuntos de candidatos, medir recusas corretas, ambiguidades omitidas, custo e generalização para paráfrases não vistas. Um modelo neural poderá atuar como proponente de consultas, desde que exista interface verificável e que suas sugestões não substituam silenciosamente o significado confirmado. Uma hipótese interessante para pesquisa é que a geração neural melhore cobertura sem reduzir a qualidade das recusas. A hipótese ainda não foi testada.

### 10. Exercícios resolvidos

1. **Cardinalidade.** Três referentes de sujeito, dois predicados binários, quatro objetos; todos compatíveis. Quantas combinações? **Resposta:** 3·2·4=24. Se todos gerarem literais diferentes, a implementação recusa ao exceder 16; não mostra os primeiros 16 como lista completa.
2. **Tipos.** Dois referentes de “central”, um pessoa e outro sala. A relação exige pessoa a sala. Qual o conjunto para “central tem acesso a central?” **Resposta:** um par compatível, pessoa→sala. A compatibilidade depende da declaração, não de inferência factual.
3. **Polos.** Há prova de P e não de ¬P. Qual o estado de ¬P? **Resposta:** REFUTED em relação à consulta negativa. Não devemos transformar a pergunta em P esquecendo o sinal.
4. **Deduplicação.** “a b c d” admite [a][b c][d] e [a b][c][d]. Ambas produzem p(a,d). Quantos candidatos? **Resposta:** um, porque o literal assinado, e não o caminho sintático, é a unidade de identidade.
5. **Informação.** Duas interpretações levam a UNKNOWN. A ambiguidade desaparece? **Resposta:** não. Estados coincidentes não tornam perguntas diferentes equivalentes.
6. **Confirmação.** Reordenar os aliases no JSON invalida o ID? E acrescentar um alias? **Resposta:** a ordenação canônica preserva o ID no primeiro caso. O segundo altera a representação do léxico e, portanto, exige confirmação nova.
7. **Avaliação.** E={p(a),q(a)} e C={p(a)}. Qual a precisão por candidato, cobertura e igualdade exata? **Resposta:** precisão 1/1, cobertura 1/2, igualdade 0. Assim uma métrica isolada pode ocultar a omissão.
8. **Orçamento.** Todas as primeiras 4096 combinações são incompatíveis e resta uma combinação possível. Pode declarar “nenhum significado existente”? **Resposta:** não; indica limite atingido, sem retorno parcial.
9. **Fronteira operacional.** Um ID é confirmado, mas os fatos foram modificados desde a prévia. O hash garante a mesma resposta factual? **Resposta:** não. Ele vincula a interpretação, não a base. Para garantir reprodutibilidade entre execuções seria necessário vincular uma versão imutável ou digest verificável da base.
10. **Projeto.** Por que “A alcança B e C?” não foi implementado como duas consultas implicitamente? **Resposta:** a coordenação requer regras de escopo, referência e significado; uma lista de duas perguntas não é automaticamente a proposição lógica P∧Q. Devemos especificar o contrato e testar antes de ampliá-lo.

**Ponte para 0.1.2:** projetar representação de pedidos compostos e contexto referencial explícito. Investigar conjuntamente o tratamento de múltiplas consultas, a explosão combinatória e o efeito de negação/coordenação. A linha de modelos treinados próprios permanece em desenvolvimento científico e não será confundida com a presente gramática.

---

## Laboratório 0.1.2 — Composição de consultas e contexto referencial

**Objetivos de formação:** modelar uma tarefa composta; distinguir sequência, conjunto e conjunção; demonstrar a cardinalidade de interpretações combinadas; projetar identidade e confirmação de intenção; verificar o vínculo entre resultados e cláusulas originais. Consulte [composition.py](../src/athenas_zero/composition.py), [portuguese.py](../src/athenas_zero/portuguese.py), [E-012](../experiments/evaluate_composition.py) e o [manual operacional](OPERACAO.md).

### 1. Antes de automatizar a complexidade, defina o significado da tarefa

Imagine a pergunta: “A alcança D?; A não alcança B?”. O solicitante formulou duas perguntas. Embora possamos representar cada uma por uma proposição, não devemos concluir que ele pediu um valor lógico único para sua conjunção. A distinção é sutil, mas fundamental para a ciência da computação.

Uma sequência ordenada de consultas é uma tupla

\[
Q=(q_1,q_2,\ldots,q_k).
\]

O resultado é uma tupla de estados e evidências correspondente, isto é, uma função que associa cada posição à resposta pertinente. Um conjunto de consultas, ao contrário, não conserva posição nem multiplicidade. Uma conjunção lógica é uma fórmula diferente, cuja avaliação exige uma semântica de conectivo. Em especial, nosso motor lida com estados de evidência que podem ser conflitantes ou desconhecidos. Não basta aplicar uma tabela de verdade clássica de dois valores a esses quatro estados.

A Athenas 0.1.2 adota a primeira interpretação: perguntas independentes agrupadas numa única execução. A sintaxe obriga a separar as cláusulas por ponto e vírgula e a conservar a pontuação final de cada uma. A conjunção não é implementada, assim como nenhuma regra de implicação que transforme a resposta de uma cláusula em premissa da próxima. É uma escolha de contrato, não uma deficiência que devemos disfarçar com uma interface mais fluente.

~~~text
pedido_composto ::= mensagem (";" mensagem){0,7}
mensagem ::= pergunta | pedido_delimitado
sujeito ::= alias_de_entidade | referencia
objeto ::= alias_de_entidade | referencia
referencia ::= "@" nome
~~~

As demais produções seguem o laboratório 0.1.1. Espaços são tratados no interior de cada cláusula; segmentos vazios, pontuação faltante e tentativas de usar o ponto e vírgula sem uma mensagem posterior são recusados. A negação é local à cláusula, imediatamente após o sujeito, não um operador sobre a lista.

### 2. Contexto como ambiente de vinculação (binding environment)

Na comunicação humana, expressões como “ela”, “aquele objeto”, “o primeiro” pressupõem informação sobre discurso e mundo. Substituir automaticamente um pronome pelo último nome mencionado é uma heurística, e não uma definição de correferência. No presente estágio, tornamos explícito aquilo que normalmente está implícito.

Se E é o universo finito de constantes declaradas no léxico, o contexto é uma função parcial

\[
\Gamma: N \rightharpoonup E,
\]

em que N é o conjunto de nomes válidos de referências. A função é parcial porque um nome não vinculado não possui valor; logo a interpretação que depende dele não pode produzir uma consulta concreta. A função não precisa ser injetiva: dois nomes podem indicar a mesma constante. Um nome, entretanto, não pode receber simultaneamente dois valores no mesmo contexto.

O exemplo JSON contém:

~~~json
{
  "schema": 1,
  "bindings": [
    {"name": "origem", "constant": "A"},
    {"name": "central", "constant": "B"},
    {"name": "destino", "constant": "D"}
  ]
}
~~~

Em @origem alcança @destino?, os referentes são A e D. Em @origem alcança nó central?, o objeto pode ser B ou C, pois o alias “nó central” é ambíguo; @central, por sua vez, aponta diretamente para B. Observe que a segunda forma não procura “central” como texto no léxico. É uma consulta à função Γ e identifica a entidade canônica sem recorrer aos aliases. Se a entidade vinculada for do tipo errado para a relação, a restrição de tipo continua aplicável.

A implementação aceita até 32 nomes ASCII, de 1 a 32 caracteres, começando por uma letra minúscula e seguidos por letras minúsculas, dígitos ou sublinhados. O texto sofre normalização de caixa como no analisador original. A chave JSON deve respeitar a forma canônica prevista; a constante é comparada exatamente ao ID declarado, sem normalizá-la como linguagem natural. Assim, referência a uma entidade com ID “A” não equivale necessariamente ao ID “a”. Isso separa a semântica do identificador da ortografia de seu alias.

O ambiente é declarado a cada execução. A Athenas não armazena esse contexto entre comandos, não o atualiza com respostas e não interpreta pronomes ou referências a uma resposta anterior. O objeto ReferenceContext verifica o contrato, ordena as vinculações e resolve as constantes antes de analisar o pedido.

### 3. A combinatória da ambiguidade

Seja C_i o conjunto de literais assinados admissíveis na cláusula i. Cada candidato de C_i já foi deduplicado por identidade lógica no analisador individual. Para k perguntas, o conjunto de planos admissíveis é o produto cartesiano

\[
\mathcal{P}=C_1\times C_2\times\cdots\times C_k.
\]

Cada plano é uma tupla ordenada, não um conjunto. Se C_1={p(a),q(a)} e C_2={r(b),s(b)}, há quatro planos. O princípio multiplicativo da combinatória afirma:

\[
|\mathcal{P}|=\prod_{i=1}^{k}|C_i|.
\]

**Demonstração por indução:** para uma cláusula o resultado é a própria cardinalidade de C_1. Admita a relação para k−1 cláusulas. Cada plano dessas cláusulas pode ser estendido de exatamente |C_k| formas, pois a última escolha é independente e as tuplas são ordenadas. Como duas extensões correspondentes a diferentes tuplas iniciais não podem coincidir, multiplicamos as cardinalidades. Isso também explica por que um conjunto vazio em qualquer posição torna o produto vazio.

No código, a cardinalidade é calculada antes de chamar itertools.product. Assim, 4 interpretações em cada uma de duas cláusulas geram 16 planos, exatamente o limite; se acrescentarmos outra com 2 interpretações, teremos 32 e todo o pedido será recusado. O algoritmo não retorna os primeiros 16. Uma lista truncada poderia eliminar o significado pretendido sem informar que ele existia.

A composição é limitada a oito cláusulas e 2048 caracteres agregados; permanecem os limites locais de 512 caracteres, 32 tokens, 16 candidatos e 4096 tentativas do estágio anterior. No pior caso, o trabalho de análise local corresponde à soma dos trabalhos das cláusulas, antes da expansão de planos. A precondição de cardinalidade limita a materialização a 16 tuplas de até oito literais. A complexidade de materialização é O(k·|P|); a computação do produto de k inteiros é linear no número de fatores se considerarmos custo aritmético limitado por estes orçamentos. Não devemos confundir essa estimativa de operações com uma medição de segundos.

A classificação do plano inteiro é unique para uma tupla; ambiguous para mais de uma, desde que dentro do orçamento; unsupported quando há cláusula inválida, sintaxe de lote inválida ou limite excedido. Os diagnósticos locais são preservados, mas nenhuma cláusula isolada é oferecida como execução parcial do pedido composto.

### 4. A deduplicação da execução não elimina a ordem semântica

Considere o plano

\[
Q=(P,Q,P,\neg P).
\]

O segundo Q na notação representa aqui um literal diferente de P. Como a revisão exige consultas sem duplicatas, construímos a sequência U dos literais distintos, em ordem de primeira ocorrência. No exemplo:

~~~text
clause_queries  = [P, Q, P, ¬P]
query_request   = [P, Q, ¬P]
clause_to_query = [0, 1, 0, 2]
~~~

Formalmente, seja u_j a j-ésima consulta distinta. Existe uma função m de posições das cláusulas para índices das consultas, tal que u_{m(i)}=q_i para toda cláusula i. A resposta à cláusula i é então a resposta verificada a u_{m(i)}. O mapa une a intenção original, a execução deduplicada e a apresentação.

A deduplicação usa o literal assinado inteiro, de modo que P e ¬P não coincidem. Além disso, é aplicada *depois* da formação das tuplas. Os planos (P,Q,P) e (P,Q,Q) compartilham a mesma sequência deduplicada (P,Q), mas correspondem a diferentes significados na terceira cláusula. Eles devem ter identificadores distintos e exigir escolha entre ambos. Se deduplicássemos as interpretações por consulta executada, confundiríamos equivalência computacional com equivalência de intenção.

**Invariante:** para toda posição i de um plano válido, a consulta que m(i) indexa é exatamente o literal assinado naquela posição. O método QueryPlan produz a sequência deduplicada por primeira ocorrência e o mapa derivado dela. Os experimentos reconstruíram essas duas estruturas independentemente, comparando também todos os estados após inferência.

### 5. Confirmação atômica e fronteira do plano

A palavra “atômica” aqui refere-se à decisão de interpretar e executar o plano como um todo: não se permite confirmar clandestinamente apenas uma das cláusulas nem retornar respostas parciais após falha. Não se trata de uma transação de banco de dados distribuída; a Athenas ainda não possui operações mutantes ou ações externas.

Definimos a identidade de um plano com um hash da representação canônica dos elementos:

\[
I=\operatorname{SHA256}(\operatorname{canon}(g,H(L),H(\Gamma),t,Q)).
\]

g distingue a gramática composta (batch-1) da individual; L é o léxico; Γ, o contexto inteiro; t, o texto normalizado seguido da ordem das cláusulas; Q, a tupla de literais assinados. Uma alteração do contexto, até mesmo de um vínculo não empregado naquela frase, muda a identidade da entrada do hash. Reordenar as declarações no arquivo não muda a representação canônica. Reordenar as cláusulas muda a intenção ordenada e, salvo equivalências triviais ou colisão de hash, muda a identidade. Assim, preservamos a coerência da seleção com a prévia.

O hash não prova a intenção humana, não autentica sua identidade nem fixa os fatos da base. Não pode ser usado como credencial. O comando de prévia não lê a base de conhecimento nem o modelo neural. Depois de confirmar o ID completo de um plano, ask-many produz uma única QueryRequest, executa o motor, inspeciona o resultado, e fornece estados e evidências somente se a revisão integral for aprovada. Se houver abstenção por esgotamento do fecho ou rascunho reprovado sem reparo, verified_answer é null. Como na etapa anterior, UNKNOWN após o fecho completo é estado de evidência, não falha de interpretação.

### 6. Implementação e experimento de bancada

O módulo PortugueseComposition reutiliza ControlledPortuguese. A gramática anterior aceita os mesmos tokens e produz os mesmos IDs em interpret e ask. A variante interna da análise admite tokens de referência apenas na modalidade composta e utiliza a tabela de entidades declaradas, sem injetar texto no léxico. IDs locais não servem para confirmar o lote: somente QueryPlan pode ser selecionado pela interface composta.

Na pasta athenas-zero, use PYTHONPATH=src (PowerShell: $env:PYTHONPATH = "src"). Primeiro:

~~~bash
python -m athenas_zero interpret-many --lexicon examples/diamond/lexicon.json --context examples/diamond/context.json --text "@origem alcança @destino?; @origem não alcança nó central?"
~~~

A prévia apresenta dois planos: reach(A,D) seguido de ¬reach(A,B), ou reach(A,D) seguido de ¬reach(A,C). Nenhum foi executado. Copie um ID inteiro e faça:

~~~bash
python -m athenas_zero ask-many --base examples/diamond/base.json --lexicon examples/diamond/lexicon.json --context examples/diamond/context.json --text "@origem alcança @destino?; @origem não alcança nó central?" --confirm ID_COPIADO
~~~

Substitua o marcador ID_COPIADO pelo valor real. Na base de demonstração, a primeira consulta está em conflito e a negação da segunda é refutada (em ambas as alternativas), pois as arestas geram alcance positivo para B e C e não há evidência negativa para esses pares. A coincidência da resposta não elimina a ambiguidade original.

Substitua nó central por @central para observar uma opção única. Acrescente novamente a primeira pergunta para observar a deduplicação: em JSON, clause_queries tem três posições e query_request tem duas; clause_to_query é [0,1,0]. Teste @inexistente ou uma cláusula sem ponto de interrogação: nenhuma lista executável é retornada. Acrescente --max-facts 1 ao pedido confirmado para observar abstenção integral.

### 7. Avaliação de planos e manutenção da ciência

E-012 utiliza três domínios sintéticos novos (biblioteca, oficina e catálogo), 30 pedidos por domínio. O gabarito contém conjuntos de tuplas ordenadas de consultas, declarado sem invocar o interpretador analisado. O oráculo factual declara fatos assinados e uma consequência da regra calculada separadamente. Medimos igualdade exata de conjuntos, classificação e razão, exatidão de plano confirmado, associação por posição e sucesso da CLI.

| Indicador | Resultado |
|---|---:|
| Pedidos com conjuntos e diagnósticos corretos | 90/90 |
| Únicos | 36/36 |
| Ambíguos | 18/18 |
| Recusados | 36/36 |
| Recusas previstas por limite | 9/9 |
| Planos retornados indevidamente em recusados | 0/36 |
| Planos confirmados corretos | 120/120 |
| Posições de cláusulas corretas | 270/270 |
| Consultas deduplicadas acumuladas por plano | 216 |
| Cenários CLI | 17/17 |
| Testes de regressão | 432/432 |

É importante não chamar os 120 planos de 120 usuários: um mesmo pedido ambíguo produz vários planos, cada um confirmado isoladamente pelo experimento. Também não é correto afirmar que a solução economizou 20% do tempo: a diferença de cardinalidade (270−216)/270=0,20 mede a redução de repetições na lista de consultas, não tempo real. O fecho do motor é global e seu custo pode dominar o fluxo. Um experimento de desempenho deve medir custo real, controlar ambiente e comparar implementações sob o mesmo contrato.

Um baseline de escolha forçada teria se comprometido com um significado em 18 pedidos ambíguos. Não há seleção humana para estimar quantos seriam errados. A exatidão dos conjuntos no laboratório não é evidência de sucesso em conversação natural: os dados foram planejados segundo as mesmas gramáticas e compartilham moldes.

Reexecute:

~~~bash
python -m unittest discover -s tests -q
python experiments/evaluate_composition.py
python experiments/evaluate_composition.py --write-report
~~~

São 40 testes adicionais à regressão de 392 da etapa anterior. O [relatório por caso](../experiments/results/composition_v1.json) preserva os resultados mensuráveis. E-011 continua reproduzível; nenhum checkpoint anterior foi modificado. Não houve novo treino neural nesta versão.

### 8. Exercícios comentados

1. **Produto cartesiano.** Três cláusulas com 2, 4 e 2 interpretações, respectivamente. Quantos planos? **Resposta:** 16, dentro do limite. Uma quarta com 2 alternativas produziria 32, recusados integralmente.
2. **Conjunto vazio.** As cardinalidades locais são (2,0,5). Qual a cardinalidade do produto? **Resposta:** zero. Uma cláusula não interpretável torna o plano inteiro indisponível, ainda que as demais tenham significados.
3. **Função parcial.** Dois nomes podem apontar para a mesma constante? **Resposta:** sim. Um único nome não pode exibir dois valores simultaneamente. Ausência de vínculo não é negação de existência da entidade.
4. **Ordem e multiplicidade.** Converta (A,B,A,C,B) em requisição e mapa. **Resposta:** [A,B,C] e [0,1,0,2,1]. Justifique verificando cada posição.
5. **Polaridade.** Converta (P,¬P,P). **Resposta:** [P,¬P] e [0,1,0]. A negação não é um atributo descartável de apresentação.
6. **Identidade de planos.** (A,B,A) e (A,B,B) têm a mesma lista deduplicada. Devem ter o mesmo ID? **Resposta:** não. A terceira cláusula difere; o hash incorpora a sequência completa, não somente a requisição.
7. **Escopo.** Uma consulta retorna SUPPORTED e outra UNKNOWN. Qual o resultado da lista? **Resposta:** a sequência desses estados e suas evidências. Não há conectivo agregado neste contrato.
8. **Confirmação.** Uma vinculação não usada no texto foi alterada depois da prévia. O ID anterior deve funcionar? **Resposta:** não; a identidade vincula o contexto inteiro. Isso é uma escolha conservadora. Não significa que houve alteração no conjunto de planos daquela frase.
9. **Avaliação.** Um sistema retorna um plano correto para um pedido com quatro alternativas esperadas. O resultado passa na igualdade de conjuntos? **Resposta:** não, apesar da precisão por candidato retornado poder ser 100%. Faltam três alternativas.
10. **Investigação.** Como testar desempenho real da deduplicação? **Resposta:** compare duas implementações sob o mesmo corpus, protocolo e base; conte consultas, etapas de fecho e verificações, cronometre repetições e reporte distribuição, sem concluir causalidade a partir da cardinalidade isolada.

### 9. A transição para aprendizagem semântica

Uma gramática controlada é uma referência valiosa, mas não deve se converter na solução final de linguagem da Athenas. A próxima pergunta de pesquisa é: um modelo inicializado e treinado por nós pode propor interpretações de paráfrases que a gramática não contempla, sem aumentar o número de escolhas falsas e ambiguidades ocultas?

A avaliação deve isolar a capacidade aprendida de reproduzir moldes vistos. Podemos construir dados próprios com grupos de paráfrases, entidades e relações, congelar os splits antes do treino, separar moldes e domínios e comparar com a interface simbólica e baselines simples. O resultado de um proponente neural não será prova factual; representará apenas candidatos submetidos ao contrato, às verificações e à escolha do usuário. Definiremos a arquitetura e métricas na etapa proposta, sem afirmar resultado antecipado.

**Ponte para 0.1.3:** primeira investigação de interpretação semântica aprendida a partir de parâmetros próprios, com controles, dados de origem explícita, múltiplas sementes e comparação com o presente baseline. A composição e confirmação permanecem fundamentos auditáveis.

---

## Laboratório 0.1.3 — Proposta semântica neural multirrótulo

**Objetivos:** aprender a formular uma tarefa supervisionada sem confundi-la com raciocínio factual; derivar a entropia cruzada binária e sua retropropagação; construir um vocabulário de features sem vazamento; selecionar modelos e limiares corretamente; interpretar falhas de semântica e abstenção. Implementação: [semantic.py](../src/athenas_zero/semantic.py), [treino](../experiments/train_semantic.py), [corpus](../data/semantic_pt_v1/README.md), [checkpoint próprio](../models/semantic_pt_v1/relation_mlp_v1.json), [E-013](../experiments/results/semantic_v1.json).

### 1. Aprender significados operacionais: o primeiro problema

Até a etapa anterior, uma frase intermediária só reconhecia uma relação se constasse como alias declarado. Essa regra tem a vantagem de permitir dedução rigorosa sobre todas as interpretações que pertencem à gramática. Tem também uma desvantagem: para reconhecer novas paráfrases precisamos escrevê-las manualmente. Queremos testar se pesos aprendidos podem sugerir a relação mesmo quando a expressão específica não está declarada.

Consideremos “Ana Lúcia tem credencial de acesso a Sala Azul”. A tarefa completa de analisar a sentença exigiria detectar entidades, identificar seus papéis, analisar a relação e sua polaridade, avaliar negação, dependências e ambiguidades. Não abordaremos tudo simultaneamente. Nesta primeira experiência, a pessoa fornece sujeito, expressão de relação e, se houver, objeto em slots explícitos. Fornece também a polaridade por uma flag. O modelo recebe somente a expressão intermediária e a aridade. Assim isolamos o aprendizado de uma subfunção semântica de grande importância, sem afirmar que resolvemos o problema inteiro.

Os conceitos de referência são quatro: access (acesso), reserve (reserva), ready (prontidão) e trained (treinamento). Os dois primeiros são predicados binários, os restantes unários. São classes experimentais definidas por nós, não uma ontologia universal. A expressão pode admitir um conceito, dois conceitos ou nenhum. O gabarito é um conjunto de etiquetas. O sistema não conhece fatos sobre Ana, tampouco concede acesso, reserva espaço ou declara alguém treinado. Essas seriam decisões ou inferências de outra camada.

### 2. Representação da expressão e generalização lexical

Como transformar uma pequena expressão em um vetor? Começamos com indicadores binários de palavras e trigramas de caracteres internos a palavras, com marcadores de início e fim. Para “usa”, acrescentamos ^ e $:

~~~text
^usa$
trigramas: ^us, usa, sa$
palavra: usa
~~~

A representação inclui também um indicador de aridade. Seja V o vocabulário de features distintas extraído exclusivamente dos exemplos de treino, com cardinalidade D. Cada entrada recebe

\[
x_j=\begin{cases}1&\text{se a feature }j\text{ ocorre na expressão,}\\0&\text{caso contrário.}\end{cases}
\]

O vocabulário observado tem D=612. Features inéditas na validação ou teste não obtêm novos parâmetros; são ignoradas. No caso extremo de nenhuma feature lexical reconhecida, mesmo que exista a feature de aridade, o proponente se abstém. Essa condição não é uma garantia contra todos os casos fora do domínio: uma frase inadequada que compartilha palavras com o treinamento pode ativar a rede.

Trigramas capturam semelhança morfológica e ortográfica, enquanto palavras capturam regularidades lexicais mais específicas. Entretanto, a representação é uma coleção de indicadores, não uma sequência. Ela perde a ordem das palavras e as multiplicidades. Por exemplo, o vetor de “curso iniciou” pode ser igual ao de “iniciou curso”. Essa limitação não desaparece simplesmente aumentando o número de neurônios: se duas entradas têm o mesmo vetor, uma função determinística desse vetor não consegue dar resultados diferentes a elas. Trata-se de perda informacional anterior ao modelo.

A escolha de representação é, portanto, uma hipótese de engenharia. Feature hashing, embeddings, representações posicionais ou atenção seriam outras possibilidades, mas não são incorporadas sem um experimento comparativo.

### 3. A arquitetura: uma MLP própria de saída multirrótulo

O modelo usa a camada oculta de 12 unidades, ativação tanh e quatro saídas lineares (logits) seguidas de sigmoid. Com H=12 e K=4:

\[
h=\tanh(W_1x+b_1),\quad z=W_2h+b_2,\quad
p_i=\sigma(z_i)=\frac{1}{1+e^{-z_i}}.
\]

As dimensões são:

| Parâmetro | Forma | Quantidade |
|---|---:|---:|
| W₁ | 12 × 612 | 7344 |
| b₁ | 12 | 12 |
| W₂ | 4 × 12 | 48 |
| b₂ | 4 | 4 |
| Total | | 7408 |

Por que sigmoid e não softmax? No problema multiclasse exclusivo, exatamente uma classe corresponde ao gabarito, e softmax normaliza as saídas para somarem 1. Na tarefa multirrótulo cada etiqueta é uma afirmação binária distinta: pode haver simultaneamente duas etiquetas corretas ou nenhuma. A saída esperada é y∈{0,1}⁴, como (1,1,0,0) para a referência ambígua access/reserve ou (0,0,0,0) para entrada fora do contrato.

Não exigimos que as ativações sigmoid somem um. Isso permite múltiplas sugestões, mas não transforma os valores em probabilidades calibradas de significado. Durante o treinamento, todos os quatro logits participam da perda. Na proposta, apenas etiquetas da aridade fornecida são elegíveis.

Os parâmetros são inicializados aleatoriamente por distribuição uniforme de Glorot, com limite √(6/(fan_in+fan_out)), e vieses em zero. Nenhum peso vem de outro modelo: o experimento é independente e realizado em Python, sem bibliotecas externas de aprendizagem.

### 4. A função de custo: entropia cruzada binária

Se considerarmos cada etiqueta como uma variável de Bernoulli, cuja probabilidade modelada é p_i, o custo de uma observação y_i é a log-verossimilhança negativa:

\[
\ell(p_i,y_i)=-y_i\log p_i-(1-y_i)\log(1-p_i).
\]

Para K etiquetas usamos a média:

\[
J=\frac1K\sum_{i=1}^K\ell(p_i,y_i).
\]

O custo é mínimo quando as probabilidades se aproximam dos rótulos; penaliza confidência quando a resposta é errada. O programa usa a forma estável em função do logit z, evitando cálculos diretos de log(0):

\[
\ell(z,y)=\max(z,0)-yz+\log(1+e^{-|z|}).
\]

A equivalência vem de substituir sigmoid e reorganizar softplus. Para z≥0, escreva log(1+exp(z))=z+log(1+exp(-z)); para z<0, o próprio exp(z) já é limitado. Isso evita overflow mesmo com logits grandes. O teste examina, por exemplo, z=-1000 para etiqueta positiva e z=1000 para etiqueta negativa: perda média 1000, finita, em vez de uma divisão por zero.

### 5. A derivada que conduz o aprendizado

Da derivada de sigmoid, dp/dz=p(1-p), e da derivada da perda em função de p,

\[
\frac{\partial\ell}{\partial p}=-\frac y p+\frac{1-y}{1-p}.
\]

Multiplicando pela derivada de p e simplificando:

\[
\frac{\partial\ell}{\partial z}=p-y.
\]

Para a média, o vetor de deltas da saída é δ₂=(p-y)/K. A regra da cadeia dá

\[
\nabla_{W_2}J=\delta_2 h^\top,\quad \nabla_{b_2}J=\delta_2.
\]

Ao retropropagar para as unidades ocultas, usando a derivada 1−tanh²:

\[
\delta_1=(W_2^\top\delta_2)\odot(1-h\odot h),\quad
\nabla_{W_1}J=\delta_1x^\top,\quad\nabla_{b_1}J=\delta_1.
\]

Aqui ⊙ representa produto elemento a elemento. Como x é binário e esparso, não precisamos calcular ou atualizar todos os pesos da primeira camada a cada exemplo: para feature ausente, x_j=0 e o gradiente correspondente é zero. Na passagem direta, somamos somente as colunas de W₁ cujas features estão ativas; na atualização, alteramos somente essas colunas e os vieses. O custo grosseiro de uma passagem é O(H·s+H·K), com s o número de features ativas. O espaço continua sendo O(H·D+H·K), pois os parâmetros são armazenados de forma densa.

Implementamos SGD: θ ← θ−η∇J, com η=0,1. Os deltas oculto e final são ambos calculados antes de atualizar qualquer peso, garantindo que derivem do mesmo estado. Em cada época, exemplos são embaralhados por gerador pseudoaleatório de semente declarada. Para verificar a derivação, os testes comparam cada parâmetro de uma rede pequena com diferenças finitas centradas:

\[
g_j^{num}=\frac{J(\theta+\epsilon e_j)-J(\theta-\epsilon e_j)}{2\epsilon}.
\]

A implementação de inspeção devolve o gradiente denso completo, enquanto o treino usa os mesmos deltas em atualização esparsa. A concordância numérica com tolerância de sete casas decimais nos casos testados é evidência de que implementamos corretamente as derivadas, não evidência de compreensão.

### 6. Corpus, separação por grupos e seleção científica

A tarefa demanda dados com intenção expressa. O [corpus original](../data/semantic_pt_v1/corpus.json) inclui 184 frases sintéticas agrupadas por famílias de paráfrases e contrastes, como autorização de acesso, agendamento, conclusão de formação, prontidão, ambiguidade e revogação/incompletude. As frases foram elaboradas para o projeto, não copiadas de corpus ou modelos externos. O arquivo de proveniência documenta a tarefa; não se atribui licença adicional.

| Split | Frases | Grupos |
|---|---:|---:|
| Treino | 98 | 18 |
| Validação | 32 | 8 |
| Teste | 54 | 10 |

Cada grupo inteiro permanece em um split. Duplicatas normalizadas entre ou dentro de splits são rejeitadas. Há vocabulário compartilhado e famílias semanticamente relacionadas; isso é uma avaliação de paráfrases sintéticas não idênticas, não um teste cego independente de português ou de conceitos inéditos. Slots de entidades não entram no treino, e a transferência de nomes novos é investigada separadamente.

Definimos três sementes (17, 29, 43), largura 12, taxa 0,1 e até 60 épocas. Para cada semente selecionamos a época de menor BCE de validação. Em seguida, avaliamos limiares de 0,05 a 0,95 em intervalos de 0,05, exclusivamente em validação. Escolhemos pelo maior número de conjuntos exatos, menos falsos aceites de casos fora do domínio, menos falsos positivos e, por fim, maior limiar. Entre sementes, usamos exatidão, falsos aceites, falsos positivos, BCE de validação e semente para desempate determinístico. Não selecionamos pelo teste.

A função decisória para etiquetas elegíveis é

\[
\widehat{Y}_\tau(x)=\{i: \sigma(z_i)\ge\tau,\ \operatorname{arity}(i)=a\}.
\]

Quando nenhuma feature lexical está presente, impomos conjunto vazio. A seleção de limiar melhora a decisão no conjunto de validação, mas não equivale a calibração probabilística. Quanto mais alto o limiar, em geral mais propostas são recusadas e mais etiquetas corretas podem ser omitidas. Investigar esse compromisso será tema da próxima etapa.

### 7. Baselines e análise dos resultados

Dois controles são fundamentais:

1. **Alias exato:** retornar todos os predicados cujo alias coincide com a frase. Como as frases suportadas do teste são paráfrases fora do conjunto de aliases, o baseline rejeita todas; essa construção favorece a investigação de cobertura, não representa desempenho populacional do sistema simbólico.
2. **Vizinho de Jaccard:** medir a semelhança de conjuntos de features lexicais entre a frase e cada exemplo positivo de treino da mesma aridade, usando J(A,B)=|A∩B|/|A∪B|. A maior similaridade por etiqueta torna-se seu score. O limiar é escolhido no mesmo conjunto de validação. É um modelo estatístico simples e importante: uma CPU pode resolver muitos casos sem uma rede.

A métrica principal exige igualdade de conjuntos, especialmente para preservar ambiguidades. Medimos também falsos aceites fora do domínio e métricas no nível de etiqueta. Se TP, FP e FN representam, respectivamente, rótulos corretos propostos, rótulos indevidos propostos e rótulos esperados omitidos, a microprecisão e microrecall são

\[
P_\mu=\frac{TP}{TP+FP},\qquad R_\mu=\frac{TP}{TP+FN}.
\]

A convenção do código quando não há denominador é zero, não uma precisão perfeita. Do teste de 54 exemplos, 32 têm rótulos não vazios (8 ambíguos) e 22 são fora do domínio.

| Método | Conjuntos exatos | OOD falsamente aceitos | Ambiguidades exatas |
|---|---:|---:|---:|
| Alias exato | 22/54 | 0/22 | 0/8 |
| Jaccard | 33/54 | 11/22 | 7/8 |
| MLP 17 | 41/54 | 7/22 | 5/8 |
| MLP 29 | 44/54 | 7/22 | 6/8 |
| MLP 43 (escolhida por validação) | 43/54 | 9/22 | 6/8 |

A semente 43 obteve 26/32 conjuntos exatos na validação, contra 25/32 das demais. Sua época selecionada é 19 e seu limiar 0,50. A BCE inicial de validação foi 0,732099; na época 19, 0,147087; na época 60, 0,157181. O treinamento ainda diminuiu sua perda de 0,017234 (época 19) para 0,004084 (época 60). Isso mostra que insistir em reduzir o custo de treino não necessariamente melhora a validação. A semente 29 obteve um acerto a mais no teste, mas trocar o checkpoint com base nisso transformaria o teste em instrumento de seleção.

No modelo selecionado, TP=37, FP=9, FN=3; microprecisão 37/46≈80,43%, microrecall 37/40=92,5%. O resultado global de 43/54 equivale a 79,63%. Dos 32 suportados, 30 tiveram conjunto correto; dos 22 não suportados, 13 foram corretamente recusados. O Jaccard, embora inferior na exatidão global, obteve recall de 95% e preservou 7/8 ambiguidades. O melhor método depende do objetivo e do custo de errar.

### 8. Erros semânticos: não esconda o que o modelo não aprendeu

A rede foi capaz de propor access para “tem credencial de acesso a”, expressão inédita no alias cadastrado. Isso demonstra uma forma delimitada de transferência lexical. Mas também propôs access para “revogou a autorização de acesso a”. Esse erro mostra que a rede pode reconhecer palavras intimamente ligadas ao ato de permitir acesso e ignorar que a oração expressa justamente sua revogação.

Outros erros observados:

| Expressão | Gabarito | Proposta aprendida |
|---|---|---|
| desfez o agendamento de | ∅ | reserve |
| suspendeu o treinamento | ∅ | trained |
| ainda está em preparação | ∅ | ready |
| tem acesso com horário previsto para | access, reserve | reserve |
| tem aptidão para operar | ready, trained | ∅ |

A taxa de falsos aceites fora do domínio é 9/22≈40,91%. Seria cientificamente desonesto anunciar a taxa de acerto global e ocultar esse valor. Os problemas acima são de contraste temporal, revogação, escopo semântico e ambiguidade. A representação de features e a distribuição pequena de treino podem contribuir, mas o experimento não isola suas causas; por isso, a próxima etapa deve comparar ablações e contrastes mais variados antes de inferir causalidade.

A política do protótipo é não ligar essas sugestões automaticamente à inferência. O módulo pode sugerir candidatos, mas não atribuir a intenção verdadeira nem provar fatos. Não é seguro interpretar a saída sigmoid como autorização real. Verificar se uma consulta se segue de uma base é questão distinta de verificar se ela é a consulta que o usuário desejava formular.

### 9. Grounding de candidatos e fronteiras do motor

No comando propose, os aliases exatos de entidade são resolvidos conforme o léxico. As alternativas detectadas pelo modelo formam apenas propostas de relações. O sistema associa os referentes possíveis e verifica aridade e tipos. A flag --negative estabelece a polaridade assinada; a palavra “não” na expressão intermediária é rejeitada, e o modelo não aprende seu escopo. A propriedade pretendida é: nenhum literal sugerido utiliza constante que não foi declarada pelo léxico, predicado incompatível com sua aridade ou tipo, ou sinal diverso do explicitamente fornecido.

O orçamento máximo é de 16 candidatos e 4096 combinações; um excesso retorna abstenção sem lista parcial. Entidades desconhecidas também provocam abstenção. Mesmo quando todos os candidatos são estruturalmente válidos, o conjunto pode ser semanticamente errado. Essa distinção explica por que a aceitação estrutural não corrige os 9 falsos aceites observados.

Os testes aplicaram as mesmas 54 frases em dois domínios com constantes e aliases de entidades inéditos, um deles com aliases homônimos e polaridade explícita alternada. Dos 108 cenários concretos, 86 conjuntos foram exatos e nenhum candidato foi estruturalmente inválido; as duas consultas com aliases ausentes foram recusadas. Não são 108 paráfrases independentes: reutilizamos as mesmas 54. Além disso, os predicados permanecem os quatro conceitos conhecidos. Não há evidência de generalização para predicados novos.

### 10. Execução e auditoria

Na pasta athenas-zero, defina PYTHONPATH=src (PowerShell: $env:PYTHONPATH = "src"), e execute:

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v1/relation_mlp_v1.json --subject "Ana Lúcia" --phrase "tem credencial de acesso a" --object "Sala Azul"
~~~

O checkpoint publicado atribuiu score aproximadamente 0,907532 a access e 0,027422 a reserve; a saída sugere access(ana,room_a). Nenhuma base é lida. A própria saída contém scope=unverified_neural_suggestions_only e não possui verified_answer nem IDs de confirmação. Não deve ser interpretada como verdade. Experimente a expressão de revogação registrada anteriormente para examinar a falha.

O experimento reproduzível está em:

~~~bash
python -m unittest discover -s tests -q
python experiments/train_semantic.py
# Regenerar checkpoint próprio e relatório
python experiments/train_semantic.py --write-report
~~~

O script usa somente treino e validação no ajuste do modelo e compara o hash do checkpoint reproduzido no modo sem sobrescrita. Foram aprovados 461 testes de regressão (29 novos), inclusive derivadas numéricas, validação de schema, seed, features, isolamento entre checkpoints e CLI (8/8). Os três resultados de teste são preservados no [relatório](../experiments/results/semantic_v1.json), inclusive a semente que teria sido melhor se escolhida indevidamente pelo teste.

### 11. Exercícios de formação com respostas

1. **Contagem de parâmetros.** Suponha D=612, H=16, K=4. Quantos parâmetros? **Resposta:** 16·(612+1)+4·(16+1)=9876. A largura aumenta linearmente esse custo, mantendo D e K fixos.
2. **Representação.** Duas expressões têm palavras e trigramas iguais e ordem diferente. Pode a MLP distinguir as duas? **Resposta:** não se os vetores x forem iguais. A informação foi descartada antes da rede.
3. **Multirrótulo.** Uma frase tem gabarito (1,1,0,0). Um softmax pode representar ambas com valores próximos de 1 simultaneamente? **Resposta:** não, a soma deve ser 1. Sigmoid independente admite as duas ativações altas.
4. **Gradiente.** Para y=1, p=0,2, K=4, qual o delta da saída? **Resposta:** (0,2−1)/4=−0,2. A descida de gradiente tende a aumentar o logit correspondente.
5. **Vazamento.** Por que não montar o vocabulário com o teste? **Resposta:** introduziríamos informação sobre a distribuição avaliada antes da seleção, comprometendo a interpretação de features inéditas. O código ajusta as features apenas no treino.
6. **Seleção.** A semente 29 acertou 44 testes e a 43, 43. Qual checkpoint publicar pelo protocolo? **Resposta:** 43, pois sua métrica de validação foi superior. A troca posterior usaria o teste como validação.
7. **Custo dos erros.** Um classificador recusa todas as entradas fora do domínio mas também todas as entradas corretas. É bom? **Resposta:** depende do objetivo; aqui sua cobertura dos suportados é zero. Exatidão, taxa de falsos aceites, cobertura e custo de erros precisam ser examinados juntos.
8. **Grounding.** O modelo sugere access para sujeito e objeto ambos do tipo sala, e a relação exige pessoa→sala. **Resposta:** a proposta deve ser filtrada pela restrição de tipo. Isso não corrige um erro como “revogou”→access entre entidades compatíveis.
9. **Perda versus utilidade.** Por que BCE de treino menor na época 60 não obrigou a selecionar a última época? **Resposta:** a melhor BCE de validação ocorreu antes; otimizar a mesma amostra pode reduzir generalização.
10. **Projeto científico.** Proponha um experimento para revogação e cancelamento. **Resposta orientativa:** elaborar novos pares contrastivos positivos/negativos com léxico semelhante e grupos disjuntos; congelar treino/validação/teste; comparar features sem ordem, features de n-gramas de palavras e modelo de sequência, mantendo orçamento; medir falsos aceites e cobertura por família e semente. Não selecionar pelo resultado final.

**Ponte para 0.1.4:** embora a exatidão de paráfrases tenha aumentado, os falsos aceites e as ambiguidades omitidas impedem execução autônoma. A próxima pesquisa proposta é robustez semântica, exemplos contrastivos, representação sensível à ordem e política de recusa medida em grupos inéditos. E-013 passa a ser um conjunto já observado e não será descrito como teste novo. A autonomia futura da Athenas exige demonstração empírica, e não apenas um score alto ou um texto convincente.

---

## Laboratório 0.1.4 — Contrastes semânticos e risco seletivo

**Objetivos de formação:** estudar perda de informação na representação, construir pares contrastivos, distinguir um limiar de uma medida calibrada de confiança, formular decisão seletiva sob restrições de risco, comparar ablações e interpretar resultados negativos de transferência. Consulte [semantic.py](../src/athenas_zero/semantic.py), [robust_semantic.py](../src/athenas_zero/robust_semantic.py), [corpus v2](../data/semantic_pt_v2/README.md) e [E-014](../experiments/results/robust_semantic_v2.json).

### 1. A incapacidade de distinguir aquilo que parece semelhante

O E-013 ensinou nossa rede a propor quatro relações, mas revelou um problema: reconhecer vocabulário associativo é mais fácil do que interpretar a mudança de estado que uma frase descreve. A expressão “revogou a autorização de acesso” inclui quase todas as palavras que costumam sustentar o rótulo access; contudo, em nosso contrato, a revogação não satisfaz a relação de acesso atual. O modelo pode acertar o tema e errar o significado.

É indispensável examinar o problema com pares contrastivos. Um par reúne exemplos lexicalmente próximos, mas com gabaritos diferentes. Por exemplo: “tem autorização de acesso confirmada para” e “tem autorização de acesso revogada para”. A palavra alterada não constitui ruído: modifica a condição expressa. No experimento, a primeira recebe access; a segunda recebe conjunto vazio. Isso não significa que a segunda constitua automaticamente prova de ¬access. O rótulo vazio indica que a frase não satisfaz os predicados-alvo na tarefa de proposta, não uma conclusão lógica sobre o mundo.

Os contrastes incluem cancelamento de reserva, suspensão de acesso, preparo incompleto, invalidação ou interrupção de formação, além de mudanças de ordem temporal. O conhecimento dos fatos, a escolha de intenção e a interpretação de uma mudança de estado são problemas diferentes. Nosso novo corpus concentra o estudo na segunda e terceira questões, sem ensinar o sistema a decidir autorizações.

### 2. A matemática da perda de informação

Sejam dois textos a e b, e φ a função que transforma texto em features. Um classificador determinístico f opera sobre φ(a), não sobre o texto original. Temos a implicação:

\[
\phi(a)=\phi(b)\implies f(\phi(a))=f(\phi(b)).
\]

Se os conjuntos corretos Y(a) e Y(b) são distintos, é impossível que o mesmo conjunto previsto coincida com ambos. Essa afirmação independe da profundidade da rede, do número de épocas ou da taxa de aprendizado. O erro é consequência da representação, não apenas da otimização.

Considere “anulou em seguida revalidou a credencial de acesso a” e “revalidou em seguida anulou a credencial de acesso a”. No primeiro, a última mudança restabelece a validade; no segundo, encerra-a. Os indicadores binários de palavras e trigramas internos de cada palavra são iguais, mas os rótulos de referência são diferentes. No conjunto de teste construímos quatro pares dessa espécie, um para cada relação. Na validação também há quatro. O modelo sem ordem não pode acertar perfeitamente ambos os membros de um par, ainda que escolha a resposta por uma política de recusa mais cuidadosa.

Essa propriedade nos informa o limite do método, antes de rodar qualquer treinamento. O próximo problema consiste em construir uma representação que não elimine a informação de que necessitamos — e depois demonstrar que o modelo aprendeu a utilizá-la.

### 3. A ablação de representação: bigramas e bordas

Na etapa 0.1.4 acrescentamos uma representação ordered à representação unordered de 0.1.3. Dada uma sequência de palavras (w₁,…,wₙ), o conjunto de bigramas é

\[
B=\{(w_i,w_{i+1}):1\le i<n\}.
\]

Acrescentamos também os indicadores de primeira e última palavra. Em vez de retirar os indicadores anteriores, formamos a união das features de palavras, trigramas internos, aridade, bigramas e bordas. Assim mantemos a informação lexical já observada e introduzimos uma noção local de ordem. Ainda não é uma codificação completa da sequência: repetições e posições de longo alcance podem coincidir. Duas frases diferentes ainda podem ter o mesmo multiconjunto — ou, neste caso, conjunto — de bigramas.

A ablação mantém arquitetura MLP, largura 12, taxa de aprendizado 0,1, dados e sementes. O vocabulário é ajustado somente no treino de cada representação. A quantidade de parâmetros, porém, muda:

| Representação | Features | Parâmetros |
|---|---:|---:|
| Congelado v1 (histórico) | 612 | 7.408 |
| Unordered (novo treino) | 857 | 10.348 |
| Ordered (novo treino) | 1.331 | 16.036 |

A fórmula \(H(D+1)+K(H+1)\) do laboratório anterior continua válida. O modo ordered tem capacidade paramétrica maior; não é possível atribuir a uma única causa a diferença de desempenho entre os modos. Para controlar estritamente capacidade, seria necessário equiparar parâmetros, por exemplo, variando a largura ou usando um orçamento fixo, e relatar dimensões e custos. Fazer uma comparação honesta é explicar exatamente quais variáveis permanecem iguais e quais mudam.

Permanecem a mesma BCE, os deltas, SGD e seleção por menor BCE de validação. O novo modo é registrado no schema 2 de SemanticMLP, enquanto o schema 1 legado preserva a serialização e os scores anteriores. Nenhum checkpoint anterior é alterado ou usado como inicialização dos seis modelos novos.

### 4. Classificação seletiva: recusar é uma decisão, não uma etiqueta factual

Na fase anterior o limiar τ transformava scores sigmoid em conjunto de etiquetas propostas. Entretanto, imagine que dois predicados são elegíveis, com scores 0,93 e 0,49. Usando τ=0,50, o sistema sugere o primeiro e omite o segundo. Se a frase for realmente ambígua, a inclusão de apenas um pode distorcer a intenção do usuário.

Introduzimos dois limiares a e b, com 0≤a≤b≤1. Para cada score s:

- s<a: a etiqueta é excluída;
- a≤s<b: a etiqueta é incerta;
- s≥b: a etiqueta é incluída.

Se qualquer etiqueta elegível estiver na faixa incerta, recusamos o conjunto inteiro. Não mostramos um subconjunto como se fosse a interpretação completa. Se não houver nenhuma etiqueta acima de b ou se não houver feature lexical conhecida, também nos abstemos. Quando a=b, a faixa de incerteza é vazia e a regra equivale ao limiar simples. O caso always_abstain é uma política adicional que nunca sugere, mesmo se um score for 1.

O objeto RejectBand implementa exatamente essa fronteira, inclusive igualdade nos limiares. SelectiveSemanticModel combina modelo e política. A etapa de grounding preserva alias, predicado declarado, aridade, tipo, polaridade e limites anteriores. A regra atua apenas em scores de etiquetas elegíveis à aridade. Não altera o conhecimento, não inventa relações nem executa consultas.

### 5. Funções de risco, cobertura e escolha sob restrições

Suponha que temos N entradas rotuladas, com conjunto esperado Yᵢ e predição Ŷᵢ. Definimos Aᵢ=1 se Ŷᵢ não é vazio, e Aᵢ=0 caso contrário. Definimos Eᵢ=1 se Ŷᵢ≠Yᵢ. A cobertura das propostas corresponde à fração de entradas em que o sistema aceitou sugerir:

\[
\widehat C=\frac{\sum_i A_i}{N}.
\]

O risco seletivo empírico é a proporção de erros entre as entradas aceitas:

\[
\widehat R=\frac{\sum_i A_i E_i}{\sum_i A_i},
\]

desde que o denominador seja positivo. O risco não é definido quando nada é aceito, e o relatório utiliza null, não zero. Entre entradas fora do domínio, com Yᵢ=∅, define-se a taxa empírica de falso aceite

\[
\widehat F_{OOD}=\frac{\sum_{i:Y_i=\varnothing} A_i}{|\{i:Y_i=\varnothing\}|}.
\]

Entre entradas suportadas, mede-se a cobertura exata:

\[
\widehat C_{exata,sup}=\frac{\sum_{i:Y_i\ne\varnothing}\mathbf 1[\widehat Y_i=Y_i]}{|\{i:Y_i\ne\varnothing\}|}.
\]

A cobertura exata não é cobertura bruta: aceitar com o conjunto errado não conta como sucesso. A acurácia de conjunto geral também não substitui essas medidas, porque recusar todos os casos fora do domínio pode esconder a perda de toda utilidade nas entradas suportadas.

Na validação de E-014 impusemos metas empíricas de 10% para F_OOD e R, maximizando o número de suportados exatos. Se várias políticas têm o mesmo número de suportados exatos, aperfeiçoamos cobertura e desempates relacionados a erros, definidos no script. O fallback de recusa integral sempre é considerado: satisfaz as restrições escritas como desigualdades de contagens, mas tem cobertura zero e risco condicional indefinido. Isso torna o problema de otimização sempre solucionável, mas não garante uma solução útil.

A grade usa onze valores de limiar: 0,05; 0,10; 0,20; 0,30; 0,40; 0,50; 0,60; 0,70; 0,80; 0,90; 0,95. Avaliamos todos os limiares simples e todos os pares a<b, junto com o fallback. Selecionamos somente na validação. O resultado de cada grade é registrado, não apenas o ponto mais favorável.

Uma curva de risco-cobertura é uma forma de representar o compromisso entre utilidade e erro seletivo. Um limiar mais conservador pode recusar mais, mas não devemos presumir monotonicidade do risco observado: ao retirar casos corretos e errados em proporções diferentes, o denominador também muda. Uma faixa intermediária pode impedir um erro por conjunto incompleto, mas também pode recusar uma interpretação completamente correta.

### 6. Seleção empírica não é garantia estatística

Observe a diferença entre “obtivemos no máximo 10% de erros nos casos desta validação” e “a probabilidade de erro em todas as futuras demandas é no máximo 10%”. A primeira sentença é verificável no conjunto observado; a segunda exige hipóteses sobre a distribuição, independência, tamanho da amostra e procedimento de calibração. O fato de uma rede usar sigmoid não certifica que seus scores estejam calibrados.

Em um experimento idealizado de n ensaios de Bernoulli independentes, com parâmetro de erro p, a probabilidade de observar nenhum erro é (1−p)ⁿ. Se n=22 e queremos um limite unilateral com 95% de confiança, resolvemos

\[
(1-p)^{22}=0{,}05,\qquad p=1-0{,}05^{1/22}\approx 0{,}127.
\]

Mesmo zero erros em 22 tentativas independentes não permitiria, por esse procedimento, certificar 10%. O exemplo é um exercício de estatística, **não** um intervalo válido do experimento E-014: os nossos casos são sintéticos, incluem pares relacionados, compartilham vocabulário e a mesma amostra de validação é usada para selecionar entre várias alternativas. Essas condições invalidam a aplicação automática daquele modelo binomial. E-014 mede contagens observadas e não reivindica uma garantia populacional.

A multiplicidade de escolhas de modelos e limiares aumenta o risco de encontrar uma política aparentemente boa por particularidades da amostra. Uma fase futura deve separar três conjuntos além do treino: validação de arquitetura/hiperparâmetros, calibração de limiar e teste fechado, com grupos novos e medidas de incerteza que respeitem a dependência dos pares. Nenhuma mudança de limiar baseada no teste deve ser apresentada como desempenho cego.

### 7. Protocolo experimental E-014

O corpus novo contém 180 frases originais (100 grupos), com pares de significado contrastante e entradas adicionais ambíguas ou fora do domínio. A autoria e a separação estão documentadas. Os 98 exemplos de treino de E-013 são reutilizados, mas seus exemplos de validação/teste não entram no novo ajuste. Os conjuntos já observados são históricos, não teste novo.

| Split | Frases novas | Pares | Grupos |
|---|---:|---:|---:|
| Treino | 70 | 32 | 38 |
| Validação | 46 | 20 | 26 |
| Teste | 64 | 28 | 36 |

Treinamos com 168 exemplos totais e testamos exclusivamente nos novos 64. O teste contém 32 suportados (4 ambíguos) e 32 OOD. Ambos os membros de um par estão no mesmo split. O carregador verifica duplicatas normalizadas contra todo o corpus antigo, separação por grupo, aridade dos rótulos e integridade de pares. A divisão foi definida antes das execuções.

Para controlar alternativas, usamos o modelo v1 congelado com seu limiar histórico e recalibramos uma política em validação nova sem retreinar seus pesos. Treinamos 3 sementes por modo de representação (6 modelos). Para cada modelo, escolhemos a época de menor BCE de validação, uma política simples e uma com faixa; entre elas selecionamos a utilidade superior de validação. A seleção final entre modelos também utiliza validação, com desempate por menos parâmetros, menor BCE e semente. Todo resultado do teste vem depois da escolha. O script não usa os resultados do teste para modificar corpus ou hiperparâmetros nesta edição.

### 8. Resultados: melhoria parcial não é aprovação

| Modelo/política | Exatos (64) | Suportados exatos (32) | Falsos aceites OOD (32) | Erros entre aceitos |
|---|---:|---:|---:|---:|
| V1 congelado, limiar original | 33 | 22 | 21 | 23/45 |
| V1 congelado, seletivo | 32 | 0 | 0 | 0/0 (indef.) |
| Unordered 17 | 35 | 4 | 1 | 1/5 |
| Unordered 29 | 38 | 16 | 10 | 11/27 |
| Unordered 43 | 36 | 5 | 1 | 2/7 |
| Ordered 17 | 33 | 3 | 2 | 2/5 |
| Ordered 29 | 40 | 11 | 3 | 4/15 |
| Ordered 43, limiar simples selecionado | 37 | 18 | 13 | 16/34 |
| Ordered 43, faixa alternativa | 41 | 18 | 9 | 11/29 |

O checkpoint escolhido foi ordered 43, época 27, limiar low=high=0,50. A BCE validação inicial 0,684162 diminuiu a 0,167213 e depois subiu a 0,176907 na época 60. A BCE treino caiu de 0,706977 até 0,007064 na época 27 e 0,002592 no fim. A faixa 0,50–0,60 da mesma semente tinha 17/24 suportados corretos na validação e o limiar simples tinha 18/24. Por esse critério o método simples foi selecionado.

Na validação do selecionado, as 19 propostas incluem 18 exatas e uma indevida: risco 1/19≈5,26%. Das 22 OOD, uma foi aceita, 4,55%. As metas de 10% foram cumpridas naquele conjunto.

No teste, entretanto:

\[
\widehat R_{teste}=16/34\approx47{,}06\%,\qquad
\widehat F_{OOD,teste}=13/32\approx40{,}63\%.
\]

A cobertura bruta é 34/64=53,125%, e a cobertura exata dos suportados é 18/32=56,25%. O v1 congelado tinha falso aceite 21/32=65,625%, e cobertura exata dos suportados 22/32=68,75%. Assim o novo selecionado reduziu falsos aceites mas também abriu mão de quatro interpretações suportadas corretas. A meta de transferência foi refutada no conjunto avaliado. A política de faixa alternativa obteve no teste 9/32 falsos aceites e risco 11/29=37,93%, ainda acima do alvo. Não promovemos essa política a selecionada apenas porque teve melhor resultado final observado.

A representação ordered pode em princípio resolver colisões de features unordered. Empiricamente, o v1 acertou ambos os membros de somente 1/28 pares; o selecionado acertou 5/28. Nos quatro pares de teste em que as features unordered coincidem, o modelo selecionado acertou 0/4 pares (apesar de 2/4 na validação). Um modelo ordered de outra semente, com limiar bruto, acertou 1/4, insuficiente para sustentar melhora consistente. Acrescentar ordem local não garantiu o entendimento da ordem temporal.

Não se deve concluir que “redes neurais falharam” em sentido universal, nem que basta aumentar o número de pares. Este experimento testa modelos pequenos e uma representação específica. O resultado fornece evidência contra a suficiência do método e ajuda a escolher o próximo passo.

### 9. Engenharia, reprodução e responsabilidade científica

O núcleo seletivo está disponível exclusivamente como experimento na CLI. O checkpoint escolhido é transparente, e o relatório possui o campo transfer_limits_passed=false. O sistema não o usa implicitamente para interpretar ask ou ask-many; nenhuma sugestão neural vira fato, certificado ou comando.

~~~bash
python -m athenas_zero propose --lexicon examples/semantic/lexicon.json --checkpoint models/semantic_pt_v2/selective_relation_v2.json --subject "Ana Lúcia" --phrase "tem acesso a" --object "Sala Azul"
~~~

O comando anterior utiliza o modelo v2 explicitamente. Pode retornar sugestões ou abstenção; não lê a base. O JSON inclui feature_mode e política. Com a política de faixa, apenas scores fora da região de incerteza permitem a formação de um conjunto. O retorno completo passa pela checagem de aliases, aridade, tipos e polaridade já implementada. O limite de candidatos e combinações permanece.

Para reproduzir, na pasta athenas-zero e com PYTHONPATH=src:

~~~bash
python -m unittest discover -s tests -q
python experiments/train_robust_semantic.py
# Regenerar artefatos de E-014
python experiments/train_robust_semantic.py --write-report
~~~

Foram aprovados 494 testes (33 novos), inclusive validação de faixas, recusa integral, gradiente de uma feature de ordem, compatibilidade dos checkpoints, corpus, seleção de modelo, reprodução do relatório, grounding e 8 cenários CLI. O comando de reprodução confirmou o hash do checkpoint e os resultados locais. Os resultados científicos negativos não constituem falha de execução do script: o teste de regressão verifica que registramos corretamente a falha de transferência, não que todo modelo atinja o desempenho desejado.

### 10. Exercícios resolvidos

1. **Impossibilidade.** Um par de textos tem a mesma representação e gabaritos {p} e ∅. Pode a MLP acertar ambos com qualquer limiar determinístico? **Resposta:** não. A função de decisão recebe a mesma entrada; uma saída única não coincide com dois conjuntos diferentes.
2. **Contagem de parâmetros.** D=1331, H=12, K=4. Calcule o total. **Resposta:** 12(1331+1)+4(12+1)=15.984+52=16.036.
3. **Faixa.** Com a=0,4 e b=0,8, scores (0,82;0,4), qual o conjunto proposto? **Resposta:** vazio por incerteza, pois o segundo score pertence à faixa [0,4,0,8).
4. **Fronteira da faixa.** E se os scores forem (0,8;0,39)? **Resposta:** apenas primeira etiqueta, pois o limite alto é inclusivo e o segundo está abaixo do limite baixo.
5. **Cobertura e risco.** 64 casos, 34 aceitos e 16 errados entre aceitos. **Resposta:** cobertura 34/64=53,125%; risco seletivo 16/34≈47,06%. A acurácia geral depende também das entradas recusadas.
6. **Recusa total.** Um classificador recusa tudo e metade dos casos é OOD. Qual sua acurácia geral segundo a igualdade de conjuntos? **Resposta:** 50%. Falso aceite OOD zero, cobertura zero, risco seletivo indefinido. É por isso que acurácia sozinha não informa utilidade.
7. **Comparação de metas.** Com 22 OOD de validação, no máximo quantos falsos aceites satisfazem a meta de 10%? **Resposta:** floor(2,2)=2. No teste com 32 OOD, seriam no máximo 3; 13 não satisfaz.
8. **Seleção.** Um método tem resultado de teste melhor, mas perdeu na validação. Pode alterar a escolha agora e chamar o teste de inédito? **Resposta:** não. Registre a observação e planeje novo teste fechado.
9. **Causalidade.** Por que não atribuir todo ganho ao bigrama? **Resposta:** o vocabulário e número de parâmetros mudaram; treinamento e validação também diferem do modelo v1. Isolar efeitos exige controles adicionais.
10. **Incerteza.** Em 22 ensaios independentes, zero erros asseguram taxa real ≤10% com confiança unilateral de 95% pela fórmula ilustrada? **Resposta:** não. O limite é aproximadamente 12,7%; sem independência e amostragem adequada nem esse cálculo vale para o experimento.
11. **Projeto de expansão.** Como investigar frases que descrevem estado atual após várias mudanças? **Resposta orientativa:** criar novos grupos com eventos ordenados, mudança e reversão, comparar arquitetura de sequência e baseline; um crítico treinado separadamente pode avaliar compatibilidade entre frase e predicado proposto. Medir risco do pipeline completo, rejeições indevidas e cobertura em novos domínios, sem confundir acordo entre modelos com verdade.

### 11. Próximo caminho: crítico semântico e sequência

A Athenas deve se tornar crítica sem ser simplesmente obstinada. O problema demonstrado neste laboratório é que uma função de pontuação pode ser confiante em hipóteses erradas. A resposta não é apenas elevar o limiar. Precisamos distinguir a proposição de um candidato semântico da avaliação desse candidato, criar dados que contrastem estados e eventos, e investigar modelos que preservem mais ordem e dependências contextuais.

Na próxima edição, propomos desenvolver um verificador condicionado ao par (expressão, predicado proposto), separadamente do proponente, com treinamento próprio. Um crítico só é útil se detectar falhas verdadeiras sem rejeitar excessivamente interpretações corretas; não queremos substituir um score por outro sem avaliação. A divisão experimental deverá separar seleção de arquitetura, calibração de política e teste. E-013 e E-014 serão tratados como dados observados. Nunca consideraremos uma sugestão aprovada como prova dos fatos.

**Ponte para 0.1.5:** testar crítica semântica independente e representação de sequência; criar novo protocolo de generalização e recusa com grupos inéditos. O resultado negativo de agora é conhecimento científico útil: demonstrou a distância entre desempenho de validação e confiabilidade efetiva.

---

## Laboratório 0.1.5 — Memória recorrente, crítica multirrótulo e a ciência da recusa

### 1. Problema e compromisso científico

Na etapa anterior, o proponente tratava a expressão como um conjunto de features ampliado por bigramas. Identificar ordem por feições locais não garante compreensão de eventos. Considere "bloqueou depois liberou o acesso" e "liberou depois bloqueou o acesso". As palavras são as mesmas, mas o estado terminal difere. Uma abordagem adequada precisaria respeitar a direção da composição, reconhecer o escopo temporal e distinguir declaração de um evento de afirmação sobre o estado presente. A RNN investigada aqui fornece um canal de ordem, mas não implementa uma semântica temporal explícita.

O objetivo é testar se uma segunda rede nossa pode revisar o conjunto de predicados sugerido pela primeira. Essa rede possui seus próprios pesos, arquitetura recorrente e trajetória de otimização; compartilha rótulos e parte do treino com o proponente. Logo, independência arquitetônica não implica independência probabilística. Tampouco a compatibilidade entre frase e predicado prova o fato correspondente.

### 2. Da expressão ao espaço de estados

Se a expressão possui \(T\) tokens, para cada token \(t\) construímos um vetor esparso \(x_t\in\mathbb R^D\). São ativas a feature de palavra e as de trigramas de caracteres delimitados por início e fim, quando conhecidas no vocabulário de treino. Cada entrada ativa recebe \(1/\sqrt{m_t}\), em que \(m_t\) é o número de features ativas; se não há nenhuma, o vetor é zero. Essa normalização resulta em norma euclidiana unitária para qualquer token reconhecido, independentemente do número de suas features.

Sejam \(D=1046\), \(H=10\), \(K=4\) predicados. A inicialização de pesos é própria, aleatória de Glorot, com semente definida. O estado inicial \(h_0=0\). A RNN (recurrent neural network) compartilha as mesmas matrizes em todos os instantes:

\[
a_t=Wx_t+Uh_{t-1}+b,\qquad h_t=\tanh(a_t)
\]

com \(W\in\mathbb R^{H\times D}\), \(U\in\mathbb R^{H\times H}\), \(b\in\mathbb R^H\). Os estados não são declarações de verdade; são vetores de ativação cuja utilidade deve ser medida. Ao contrário de uma soma comutativa de tokens, \(h_t\) depende do estado anterior e permite uma função não comutativa da sequência.

Uma leitura usa o último estado e a média de todos os estados. Defina:

\[
\bar h=T^{-1}\sum_{t=1}^{T}h_t,\qquad r=[h_T;\bar h]\in\mathbb R^{2H},\qquad z=Vr+c.
\]

A matriz de leitura \(V\in\mathbb R^{K\times 2H}\), o viés \(c\in\mathbb R^K\). Para cada etiqueta, \(p_j=\sigma(z_j)\) é um score. A saída não é softmax: múltiplas etiquetas podem estar corretas. Aritmética de parâmetros: \(HD+H^2+H+K(2H+1)=10460+100+10+84=10654\). O modelo lexicalmente ordenado e o modelo de ordem original têm exatamente a mesma dimensão, vocabulário e inicialização por semente.

### 3. Perda estável e máscara de aridade

A expressão e os slots externos definem um conjunto \(A\) de etiquetas admissíveis pela aridade. Para \(j\in A\), o alvo \(y_j\in\{0,1\}\) indica se a etiqueta faz parte do gabarito. Labels incompatíveis com a aridade não entram na perda. O alvo vazio significa que nenhum predicado da tarefa representa a expressão naquela aridade; não significa que um fato seja falso.

\[
L=\frac1{|A|}\sum_{j\in A}\left[\max(z_j,0)-y_j z_j+\log(1+e^{-|z_j|})\right].
\]

Trata-se da forma numericamente estável da BCE, evitando computar logaritmo de zero mesmo quando sigmoid satura. Derivando:

\[
\delta_j^z=\begin{cases}(\sigma(z_j)-y_j)/|A|,&j\in A,\\0,&j\not\in A.\end{cases}
\]

O gradiente da cabeça de saída é \(\nabla_V L=\delta^z r^\top\), \(\nabla_c L=\delta^z\). A derivada de \(r\) é \(g_r=V^\top\delta^z=[g_\mathrm{last};g_\mathrm{mean}]\). Repare que a média distribui uma contribuição de \(g_\mathrm{mean}/T\) a cada estado.

### 4. Retropropagação através do tempo — BPTT

A técnica não constitui um novo algoritmo de otimização: é a regra da cadeia aplicada a um grafo desenrolado no tempo. Para cada \(t\), a derivada em relação à pré-ativação \(a_t\) recebe três fontes: o instante seguinte pela matriz \(U\), a média de estados, e a leitura final quando \(t=T\). Como \(\tanh'(a_t)=1-h_t^2\) elemento a elemento:

\[
d_{T+1}=0,\quad d_t=\left(U^\top d_{t+1}+\frac{g_\mathrm{mean}}{T}+\mathbf 1_{\{t=T\}}g_\mathrm{last}\right)\odot(1-h_t^2).
\]

Em seguida acumulamos cada contribuição para parâmetros compartilhados:

\[
\nabla_W L=\sum_t d_t x_t^\top,\quad \nabla_U L=\sum_t d_t h_{t-1}^\top,\quad\nabla_b L=\sum_t d_t.
\]

Como \(x_t\) é esparso, apenas colunas ativas de \(W\) precisam ser atualizadas naquele instante. O gradiente de \(U\) usa o estado anterior, não o atual. Essa distinção é crucial: trocar \(h_{t-1}\) por \(h_t\) viola o grafo computacional. No código, `_gradient` percorre os estados de trás para frente, acumulando gradientes esparsos e densos. `critic_loss_gradient` permite verificar analiticamente cada entrada por diferenças centrais \((L(\theta_i+\epsilon)-L(\theta_i-\epsilon))/(2\epsilon)\), com \(\epsilon=10^{-5}\) no teste.

**Gradientes explosivos e evanescentes.** Repetir a multiplicação por \(U^\top\operatorname{diag}(1-h_t^2)\) pode amplificar ou atenuar sinais. O clipping global limita a norma do gradiente antes do SGD:

\[
g'=g\min(1,C/\|g\|_2),\quad \theta\leftarrow\theta-\eta g',\quad C=5,\quad \eta=0.1.
\]

Se \(g=0\), não há atualização. Clipping não resolve o desaparecimento de gradientes. A arquitetura pequena com pooling é uma escolha de engenharia para investigar a sequência, não a alegação de que memória longa foi resolvida.

### 5. Experimento controlado e quatro papéis de dados

Se dois modelos recebem exatamente os mesmos tokens alfabeticamente ordenados, qualquer permutação desses tokens tem a mesma entrada; um classificador determinístico não pode acertar dois alvos diferentes em um par com colisão. O controle lexical preserva multiplicidades, ao contrário de um saco binário, mas destrói a ordem original. As redes têm os mesmos 10.654 parâmetros e as mesmas seeds 17, 29, 43; somente a ordem de leitura muda. A comparação v2 congelado é uma referência operacional, não uma ablação de igual capacidade (seus pesos e features são diferentes).

1. Treino: os 168 exemplos históricos de treino e 64 inéditos (232). Vocabulário e pesos.
2. Validação: 40 exemplos novos; selecionar a época com menor BCE e a melhor semente/ordem, sem olhar calibração e teste.
3. Calibração: 56 exemplos novos; fixar a faixa seletiva sobre os scores dos pesos selecionados, minimizando erros sob restrições e maximizando acertos suportados.
4. Teste: 76 exemplos novos, 44 grupos, 32 pares e seis ambiguidades completas no gabarito. Avaliar uma única vez a regra pré-selecionada. Depois de visto, não usar como teste cego em novas gerações.

A rede foi treinada por 35 épocas para cada combinação, no máximo. A melhor configuração pela BCE de validação foi ordem original, semente 17, época 6, BCE 0,523762; a melhor lexical, semente 43, época 6, BCE 0,556719. Essa diferença não estabelece significância nem superioridade no teste. Uma validação pequena pode selecionar um modelo instável. Na calibração, o escolhido preservou só duas propostas corretas (2/28 suportadas), nenhuma errada, com faixa [0,10; 0,80). A outra rede preservou somente uma correta. O número de aceites é o denominador relevante para o risco.

### 6. A álgebra da revisão: detecção e falso alarme

Seja \(P\) o conjunto de etiquetas escolhido pelo proponente, \(C\) o conjunto selecionado pela faixa do crítico. Definimos:

\[
R(P,C)=\begin{cases}P,& P=C\ne\varnothing,\\\varnothing,&\text{caso contrário.}\end{cases}
\]

Scores no meio da faixa recusam o conjunto completo. O proponente vazio nunca pode ser resgatado pela crítica, e o crítico não adiciona/substitui uma etiqueta. O conjunto retornado é sempre subconjunto do original e, se não vazio, exatamente igual. Logo, na tarefa de conjuntos exatos suportados, o número de propostas corretas preservadas é no máximo o número de propostas originalmente corretas. Este é um limite estrutural: o operador pode melhorar a precisão condicional rejeitando erros, mas não criar novos acertos de casos suportados. Uma etapa futura de revisão com correção seria outra hipótese e exigiria seu próprio contrato.

Ser crítico significa ter uma boa taxa de *deteção* de falhas e uma baixa taxa de falso alarme, não simplesmente discordar. Defina \(n_w\) propostas incorretas originalmente aceitas, \(n_c\) propostas corretas, \(r_w,r_c\) seus respectivos números recusados. A taxa de detecção de falhas é \(r_w/n_w\), a taxa de falso alarme \(r_c/n_c\). O risco residual, se houver aceites, é:

\[
\mathrm{risco}=\frac{n_w-r_w}{n_w+n_c-r_w-r_c}.
\]

Na ausência de aceites, o risco é indefinido, não zero. A cobertura é o número de aceites dividido pelo total de casos. O protocolo guarda separadamente falsos aceites fora do contrato, suporte exato e ambiguidades completas.

### 7. O resultado negativo que devemos compreender

| Critério (teste) | Proponente v2 | Revisão escolhida |
|---|---:|---:|
| Conjuntos exatos de 76 | 45 | 38 |
| Suportados exatos de 38 | 22 | 0 |
| Falsos aceites OOD de 38 | 15 | 0 |
| Propostas aceitas | 41 | 1 |
| Aceites errados | 19 | 1 |
| Risco condicional | 46,34% | 100% |
| Pares contrastivos ambos exatos | 6/32 | 0/32 |
| Colisões ambos exatos | 0/8 | 0/8 |
| Ambiguidade integral | 3/6 | 0/6 |

O filtro detectou 18/19 propostas erradas (94,74%); mas rejeitou 22/22 corretas (100% de falso alarme). A calibração sem erros entre dois aceites não se transferiu ao teste. Entre os 38 casos OOD não houve falso aceite, porém apenas um caso foi aceito no total e estava errado. Recusar tudo teria acertado os 38 alvos vazios e errado todos os suportados: o mesmo número bruto de acertos da revisão, sem a utilidade desejada. Não usar acurácia sozinha para avaliar sistemas seletivos. A rede lexical vencedora de sua modalidade preservou uma proposta correta e uma errada (risco 50%), também acima da meta. A ablação de ordem original não demonstra compreensão de eventos em nenhum dos oito pares de colisão.

### 8. Bootstrap por grupo e a armadilha da confiança

Não reamostramos frases isoladamente: cada par tem membros dependentes, logo uma unidade deve conter todo o grupo. Sorteiam-se 44 grupos com reposição, 1.000 vezes, recalculam-se as métricas e tomam-se percentis 2,5 e 97,5. O procedimento preserva a dependência interna, mas não corrige o caráter sintético da amostra, o tamanho pequeno ou a seleção prévia de modelos.

A cobertura do proponente teve intervalo empírico de 41,33% a 67,11%; para o crítico, 0% a 4,17%. O risco da revisão foi indefinido em 385 réplicas; as 615 restantes deram 100%. O intervalo degenerado não significa que o risco real seja conhecido com certeza: todas as réplicas informativas reutilizam a mesma aceitação errada. Analogamente, zero falsos aceites OOD nas réplicas não implica risco futuro nulo. Uma amostra representativa nova e números maiores de aceites são necessários para sustentar garantias.

### 9. Código, fronteiras, auditoria e decisão

- `semantic_critic.py`: construção do vocabulário, forward, BPTT, treinamento, formato de checkpoint e decisão de conjunto integral.
- `experiments/train_semantic_critic.py`: corpus, seleção, grade de calibração, comparação, bootstrap e teste real de CLI.
- `data/semantic_pt_v3/corpus.json`: gabaritos sintéticos, splits e grupos.
- `models/semantic_pt_v3/recurrent_critic_v3.json`: pesos e política selecionados; SHA-256 canônico do proponente inteiro (pesos e política).
- `experiments/results/semantic_critic_v3.json`: todas as sementes, métricas por caso e limiar, partições, contratos e hashes.

A chamada `review-proposal` retorna JSON de sugestão não verificada, scores e motivo da recusa; grounding incompleto faz recusar o conjunto. A revisão não lê uma base de fatos, não emite ID de confirmação nem autoriza ação. O fluxo existente permanece inalterado. A impressão digital vincula o checkpoint a uma versão do proponente, mas não autentica a fonte do arquivo nem certifica o modelo.

~~~bash
export PYTHONPATH=src
python -m unittest discover -s tests
python experiments/train_semantic_critic.py
python -m athenas_zero review-proposal \
  --lexicon examples/semantic/lexicon.json \
  --proposer models/semantic_pt_v2/selective_relation_v2.json \
  --critic models/semantic_pt_v3/recurrent_critic_v3.json \
  --subject 'Ana Lúcia' --phrase 'tem acesso a' --object 'Sala Azul'
~~~

516 testes aprovados, 9/9 cenários CLI, reprodução integral. Os testes unitários confirmam cálculo e contratos; os testes experimentais mostram que a estratégia não generalizou. Não se deve promover o filtro a componente padrão. Ciência não é o esforço de fazer a hipótese sobreviver ao gabarito, mas de descobrir sob quais condições ela falha.

### 10. Exercícios resolvidos e preparação da etapa seguinte

1. **Dimensões.** Com \(D=100,H=8,K=4\), quantos parâmetros há? Resposta: \(800+64+8+68=940\). Aumentar o tamanho do vocabulário de 100 para 200 acrescenta \(800\), mantendo o resto.
2. **Máscara.** Duas etiquetas aridade 2 têm scores 0,8 e 0,3, alvo (1,0); uma terceira aridade 1 tem score 0,99. Gradiente em logits? Resposta: \((-0,1,0,15,0)\). A terceira é excluída do denominador.
3. **Recusa.** Se P={a,b}, scores (a=0,9,b=0,7), low=0,2, high=0,8? Resposta: conjunto vazio, pois b está na banda de incerteza; aceitar apenas a destruiria a interpretação ambígua.
4. **Trade-off.** Um proponente acerta 20 e erra 10 aceites. O crítico rejeita nove erros e dois acertos. Qual o risco? Resposta: \(1/(18+1)=5,26\%\), detecção 90%, falso alarme 10%. Se rejeitar os 20 acertos, além dos mesmos nove erros, risco 100%. A mesma detecção de erros pode produzir resultados radicalmente diferentes.
5. **Ablação.** Por que ordenar palavras antes de treinar é controle útil? Resposta: iguala orçamento e dimensionalidade, preservando conteúdo lexical mas retirando a ordem. Não prova que qualquer ganho decorra exclusivamente de semântica temporal: o modelo ainda pode aprender correlação lexical espúria.
6. **Projeto.** Como modelar “revogou e depois restabeleceu”? Proponha um estado com valores ativo, inativo e desconhecido, e transições cuja aplicação em sequência respeite efeitos dos eventos. Não converta passado automaticamente em presente; trate incerteza, escopo e estado inicial. Compare com a RNN em pares inéditos e justifique cada estado. A versão 0.1.6 deve investigar esta representação, não assumir que ela seja solução universal.

## Laboratório 0.1.6 — Álgebra de eventos, estado terminal e composição neuro-simbólica

### 1. Por que precisamos de uma representação intermediária?

Em E-015, o crítico recorrente podia computar uma função sensível à ordem, mas não aprendeu a preservar propostas válidas. Em matemática, uma propriedade que se deseja ver emerger por aprendizado pode primeiro ser descrita explicitamente, para construir um baseline e definir exatamente o que seria necessário aprender. Aqui fazemos isso sem abandonar o objetivo da Athenas de construir modelos próprios: aprendemos o mecanismo de composição e descobrimos qual subproblema deverá ser aprendido na etapa seguinte.

Uma expressão como "liberou o acesso depois de bloquear o acesso" descreve dois eventos. Se estivermos avaliando a situação hipotética ao final dessa sequência, a resposta depende de quais efeitos ocorreram e em qual ordem. A palavra "depois" isoladamente não resolve o problema: "liberou o acesso depois bloqueou o acesso" apresenta os eventos cronologicamente; "liberou o acesso depois de bloquear o acesso" os apresenta em ordem inversa. Não se deve confundir a sequência de tokens com a sequência dos eventos.

### 2. Estado trivalente, ausência de conhecimento e mundo aberto

Para cada relação admissível \(p\), definimos o estado \(s_p\in\mathcal S=\{A,I,U\}\): ativo, inativo, desconhecido. O vetor de estado de \(K\) relações é \(s\in\mathcal S^K\). Dois predicados de aridade 2 são access e reserve; dois de aridade 1, ready e trained. Em cada análise, a aridade escolhe o conjunto de predicados; os mesmos slots são pressupostos ao longo da descrição. Não há identidade de entidade no vetor, nem consulta ao cadastro de fatos.

As letras A, I e U são estados de uma descrição hipotética sob um contrato, não valores de verdade certificados. Em particular, \(U\ne I\). Não conhecer a condição de acesso não implica que o acesso esteja bloqueado. A perda de um registro pode apagar evidência sem alterar a realidade física; por isso nossa abstração permite uma transição para U. A escolha de representar estado conhecido e ausência de conhecimento no mesmo domínio é útil para o protótipo, mas uma teoria mais fiel distinguiria estado do mundo e estado informacional.

O conjunto inicial é completamente desconhecido quando nenhum estado é fornecido. Uma hipótese inicial pode preencher coordenadas explicitamente. Nenhuma transição altera os dados iniciais de entrada por efeito colateral.

### 3. Eventos como funções; composição não comutativa

Se um evento reconhecido \(e=(p,v)\) determina um efeito \(v\in\mathcal S\), definimos uma transformação sobre o vetor:

\[
(F_{p,v}(s))_q=\begin{cases}v,&q=p,\\s_q,&q\ne p.\end{cases}
\]

Um evento que afeta access não altera reserve. O evento negado \(\neg e\) é uma afirmação de não ocorrência **no contrato controlado**, portanto sua transformação é identidade \(F_{\neg e}(s)=s\). Isso não é negação lógica de uma proposição do estado. Em particular, "não bloqueou o acesso" e "liberou o acesso" não têm o mesmo significado.

Para uma sequência cronológica \((e_1,\ldots,e_T)\), o estado final é:

\[
s_T=F_{e_T}\circ\cdots\circ F_{e_2}\circ F_{e_1}(s_0),\qquad
s_t=F_{e_t}(s_{t-1}).
\]

A composição de funções é associativa, mas não necessariamente comutativa. Se \(F_A\) e \(F_I\) escrevem A ou I na mesma coordenada, temos \(F_I\circ F_A=F_I\) e \(F_A\circ F_I=F_A\). A última transição cronológica determina o estado dessa coordenada. São operações idempotentes: \(F_A\circ F_A=F_A\). Transições em coordenadas diferentes comutam (desde que independentes, como no nosso contrato). Essas propriedades são verificáveis por testes e exprimem a hipótese de efeitos locais e última atribuição prevalente.

**Exemplo manual.** Considere \(s_0=(U,U)\) em (access, reserve). O texto "confirmou a reserva em seguida bloqueou o acesso em seguida restabeleceu o acesso" corresponde a:

\[
(U,U)\xrightarrow{F_{\mathrm{reserve},A}}(U,A)
\xrightarrow{F_{\mathrm{access},I}}(I,A)
\xrightarrow{F_{\mathrm{access},A}}(A,A).
\]

Se trocarmos os dois últimos eventos, chegamos a \((I,A)\). Se negarmos o último evento, aplicamos identidade e também chegamos a \((I,A)\). Uma interpretação parcial que omitisse o evento final poderia afirmar um estado errado, mesmo que identificasse corretamente todas as palavras de cada prefácio.

### 4. Ordem superficial, ordem cronológica e gramática delimitada

Uma permutação \(\pi\) dos índices indica a ordem cronológica dos elementos da superfície. Para "X depois de Y", a gramática binária assume ambos os eventos como membros de uma descrição hipotética completada e aplica \(\pi=(1,0)\), com índices iniciados em zero. Para "X antes de Y", aplica \((0,1)\). Para uma cadeia conectada por "depois", "e depois", "em seguida", "então" ou "e então", usa os índices originais.

Esta é uma gramática de domínio controlado, não uma descrição de todos os usos do português. Na fala natural, "antes de" pode referir-se a um evento futuro, que não chegou a ocorrer; nosso contrato exige que os eventos indicados sejam examinados no cenário hipotético completo. Negação, modalização, aspecto, tempo verbal, mudança de sujeito, condição, simultaneidade, contrafactualidade e discurso citado podem exigir semânticas muito mais complexas. Não tentamos adivinhar estas estruturas: recusamos escopo misturado ou desconhecido.

Gramática informal (notação de produção, não uma expressão regular):

~~~text
evento     ::= [não] alias
conector   ::= depois | e depois | em seguida | então | e então
cadeia     ::= evento (conector evento)*
binário    ::= evento (antes de | depois de) evento
descrição  ::= cadeia | binário
~~~

Os conectores são reconhecidos por maior comprimento primeiro; o binário é permitido apenas se for o único operador. Aliases declarados não podem conter palavras temporais reservadas ou o marcador de negação. O parser deve reconhecer cada segmento integralmente. No caso de texto como "liberou o acesso depois talvez bloqueou o acesso", um segmento não pertence ao contrato: o resultado inteiro é abstenção, sem estado terminal ou trilha parcial. Isso preserva o compromisso semântico de que não sabemos o estado final se não compreendemos toda a descrição.

### 5. Engenharia: separando reconhecimento, ordenação e execução hipotética

O arquivo [temporal.py](../src/athenas_zero/temporal.py) implementa as estruturas `State`, `EventAlias`, `Event`, `TemporalContract`; o contrato JSON declara aridade, predicado, expressão e efeito. O método `initial_state` valida o mapa de estados iniciais. `_parse` separa conectores, resolve cada alias por chave (aridade, tokens), e cria eventos com seu índice na superfície e flag de negação. `interpret` ordena os eventos e aplica as transições, retendo para cada passo:

- predicado e efeito declarado;
- índice cronológico e índice de superfície;
- se a ocorrência foi negada;
- estado anterior e posterior.

Essa trilha é uma justificativa computacional relativa ao contrato. Ela não certifica que o evento ocorreu. Um contrato alterado pode declarar efeitos diferentes; o algoritmo, nesse caso, continuará aplicando o que está escrito. Isso é uma distinção fundamental entre **correção do programa** (implementação conforme especificação) e **validade do modelo do mundo** (a especificação descreve corretamente a realidade).

A busca pelos conectores compara, a cada token, uma lista pequena e fixa de candidatos de comprimento limitado. Se \(N\) é a quantidade de tokens, \(A\) o número de aliases e \(T\) a quantidade de eventos, a construção do índice custa aproximadamente \(O(A)\) para aliases limitados; a varredura aproximadamente \(O(N)\) para conectores fixos; o estado e a trilha custam \(O(K+T)\) em memória além dos tokens/índice. Em nosso caso os limites também são explícitos: até 512 caracteres, 64 palavras, 12 eventos, 128 aliases no contrato. Nenhuma consulta externa é feita.

### 6. Crítica fundamentada versus recusa indiscriminada

O proponente neural anterior \(P\) pode fornecer um conjunto de predicados. A interpretação temporal produz \(s_T\), de onde extraímos \(C=\{p:s_{T,p}=A\}\). O operador de acordo antigo segue válido:

\[
G(P,C)=\begin{cases}P,&P=C\ne\varnothing,\\\varnothing,&\mathrm{caso\ contrário}.\end{cases}
\]

Mas agora a objeção pode apontar para uma transição incompatível. Se o proponente sugeriu access, e o contrato terminou com \(I\), há desacordo explícito sobre estado. Se terminou \(U\), falta suporte: não há contradição provada. Se um predicado ativo de \(C\) não foi proposto, o conjunto é parcial e o acordo também falha. Se a gramática recusou, a crítica não deve fingir que conhece o estado final. O módulo `temporal_agreement` distingue os motivos e não acrescenta rótulos, não resgata proposta vazia e não executa consultas.

O diagnóstico é optativo no experimento. O caminho operacional de inferência, confirmação e provas continua separado. Mesmo com acordo, nenhuma afirmação sobre o mundo ganha autorização ou executabilidade.

### 7. Duas verdades de referência: contrato versus semântica

A implementação possui expressões declaradas, mas isso não equivale a entender todas as maneiras de comunicar um efeito. Imagine a frase "recuperou a liberdade de entrada". O autor do corpus de E-016 atribuiu uma intenção positiva a access; nossa gramática não possui aquele alias. O resultado correto **segundo o contrato** é recusar, mas o resultado **segundo a intenção semântica anotada** é uma oportunidade perdida. A avaliação usa ambos os referenciais.

O corpus original consiste em 200 cenários descritos sem importar ou executar o interpretador na autoria de gabaritos. 64 de desenvolvimento e 136 de teste, separados por grupos. O teste inclui 88 descrições dentro da gramática e 48 fora. Entre as 48, 16 são paráfrases positivas fora do léxico e 32 não sustentam predicados positivos. Assim há 64 casos com conjunto positivo esperado (48 dentro e 16 fora), 72 sem alvo positivo. O gabarito de estado completo inclui também os casos de estado inativo ou desconhecido, evitando que a lista vazia seja interpretada como uma prova de negação.

Os modelos v2 e v3 são congelados. Eles não possuem estado inicial como entrada, e seu contrato lexical restringe tamanho e negação. Em 29 casos do teste não há interface comparável (17 violações do contrato da frase, 12 exigem hipótese inicial). Não fazemos truncamento, remoção de negação ou conversão indevida de estado inicial. Contamos abstenção para as redes e publicamos também as métricas dos 107 casos que suas interfaces aceitam. Uma comparação justa não pode ignorar as diferenças de informação disponível.

A ablação da ordem usa exatamente os mesmos eventos interpretados e efeitos, mas percorre os passos por índice de superfície, ignorando a permutação cronológica. Assim, isolamos o efeito de ordenar as transições sem atribuir a melhora ao vocabulário ou à capacidade neural.

### 8. Resultados E-016 e limites da evidência

| Indicador no teste | Composição cronológica | Ordem superficial |
|---|---:|---:|
| Estado terminal exato nos 88 casos gramaticais | 88 | 84 |
| Recusa contratual correta nos 48 casos | 48 | 48 |
| Conjuntos positivos exatos nos 64 casos alvo | 48 | 44 |
| Aceites errados entre propostas aceitas | 0/48 | 0/44 |
| Pares contrastivos ambos exatos | 56/56 | 52/56 |

A ordem cronológica corrigiu quatro erros na ablação retrospectiva; ambos os métodos reconhecem a ordem diretamente indicada nas 24 colisões de palavras com alvos distintos. O proponente antigo acertou ambos os membros em 2/24 colisões, o crítico recorrente em 0/24 e o acordo temporal em 10/24. Não comparar estes números como se a gramática e o modelo tivessem acesso ao mesmo conhecimento: a primeira possui efeitos declarados por nós.

| Comparação semântica no teste | Proponente v2 | Crítico v3 (acordo v2) | Acordo v2 + temporal | Composição |
|---|---:|---:|---:|---:|
| Exato em todos os 136 alvos | 69 | 69 | 85 | 120 |
| Suporte exato de 64 | 23 | 0 | 13 | 48 |
| Aceites | 53 | 3 | 13 | 48 |
| Risco observado | 30/53 | 3/3 | 0/13 | 0/48 |
| Falsos aceites OOD sem alvo de 32 | 18 | 3 | 0 | 0 |

A composição atende aos critérios inicialmente estabelecidos nesta amostra: suporte exato \(48/64=75\%\), acima de 50%; risco observado \(0/48=0\%\); falsos aceites OOD \(0/32=0\%\); falsos aceites entre todos os 72 alvos vazios \(0/72\). A revisão de v2 tem risco observado baixo mas cobertura suportada \(13/64\approx20,31\%\); não atende ao mínimo exigido. Rejeita 30/30 erros, preserva 13/23 acertos, perde 10/23 acertos (43,48%). Um bom sistema precisa de risco e utilidade, e não apenas de capacidade de levantar objeções.

Não confunda "nenhum erro observado" com "risco zero". Em condições hipotéticas de amostras IID Bernoulli, observar zero falhas em \(n\) ensaios dá limite superior unilateral de 95% \(1-0{,}05^{1/n}\), cerca de 6,05% para \(n=48\). Esse cálculo não é uma garantia aplicável à nossa amostra: os cenários são compostos sintéticos, agrupados, e o contrato foi elaborado para o próprio domínio. As 16 paráfrases positivas fora do léxico demonstram a lacuna concreta que precisamos enfrentar. A etapa seguinte deverá treinar um reconhecedor de eventos em novas famílias lexicais, antes de compor seus efeitos. E-016 não será reapresentado como novo teste cego.

### 9. Laboratório prático: reprodução e leitura da trajetória

~~~bash
export PYTHONPATH=src
python -m unittest discover -s tests
python experiments/evaluate_temporal.py
python -m athenas_zero interpret-state \
  --contract examples/temporal/contract.json --arity 2 \
  --text 'liberou o acesso depois de bloquear o acesso'
python -m athenas_zero interpret-state \
  --contract examples/temporal/contract.json --arity 2 \
  --initial examples/temporal/initial.json \
  --text 'não bloqueou o acesso'
~~~

Na primeira entrada, procure os índices surface_index 1 e 0 na trilha; confirme que o estado access passa de unknown para inactive e então active. Na segunda, o estado inicial ativo é conservado, pois negamos a ocorrência do bloqueio; sem arquivo inicial a mesma descrição deixa access unknown. Experimente "liberou o acesso depois talvez bloqueou o acesso": a interpretação integral deve falhar, sem estado parcial.

O comando retorna 0 quando a descrição inteira é interpretável (mesmo sem predicados ativos), 4 quando recusa e 2 em entrada inválida. O envelope não inclui execução ou identificação de confirmação. Consulte [contrato](../examples/temporal/contract.json), [corpus e metodologia](../data/temporal_pt_v1/README.md) e [relatório](../experiments/results/temporal_v1.json). A regeneração do corpus pelo gerador independente produziu o mesmo hash; a reexecução do experimento produziu exatamente o mesmo relatório. 560 testes e 12/12 cenários CLI aprovados. Isso conclui a engenharia da interface e dos contratos testados, não a investigação de linguagem geral.

### 10. Exercícios argumentativos resolvidos

1. **Não comutatividade.** Prove que \(F_{p,A}\circ F_{p,I}\ne F_{p,I}\circ F_{p,A}\) tomando \(s_p=U\). Resposta: o primeiro resultado é A; o segundo I; logo as funções diferem em pelo menos um ponto (e neste modelo, em todos).
2. **Comutação.** Por que atualizar access não altera o efeito de atualizar reserve? Resposta: escrevem em coordenadas distintas e nenhuma transição lê a outra coordenada. Essa independência seria falsa se uma regra dissesse que cancelar reserva revoga acesso.
3. **Estado e evidência.** Se \(s_p=U\), qual o efeito de "não revogou a entrada"? Resposta: identidade, \(U\), não A. Não ocorrência da revogação não produz evidência de obtenção de permissão.
4. **Raciocínio retrospectivo.** "Cancelou a reserva depois de confirmar a reserva". Qual o estado terminal? Resposta: primeiro confirmação (A), depois cancelamento (I); a superfície é permutada de (0,1) para (1,0).
5. **Limites do contrato.** "Liberou o acesso depois talvez bloqueou o acesso". Seria correto aproveitar o prefixo? Resposta: não, pois a segunda cláusula pode mudar o estado terminal. A saída precisa ser abstenção integral.
6. **Risco e cobertura.** Se a crítica preserva 13 de 23 propostas corretas e rejeita 30 de 30 erradas, que medida torna a sua adoção problemática? Resposta: 10/23 falso alarme e cobertura de suporte 13/64; 0/13 risco observado é insuficiente para declarar benefício geral.
7. **Projeto de aprendizado.** Formule um classificador de evento com saída (predicado, efeito), sem aprender o estado terminal diretamente. Como testar? Resposta sugerida: dados por famílias de paráfrases e eventos, treino próprio, um baseline por aliases e outro por similaridade, validação para arquitetura/pesos, calibração separada de rejeição; depois combinar eventos em cadeias inéditas. Medir erro individual e erro de composição: um erro em qualquer evento pode alterar o estado final. Não sobrescreva automaticamente estados com hipóteses incertas. Esse é o programa de pesquisa da próxima versão.

## Laboratório 0.1.7 — Aprendizagem de eventos, softmax mascarada e propagação de erro

### 1. O que deve aprender uma IA modular?

O interpretador anterior sabe compor eventos descritos pelo contrato. Se fornecermos a ele dois símbolos como "ativar access" e "inativar access" juntamente com sua ordem, ele calcula o estado terminal. O que não sabe fazer é ligar expressões inéditas a tais símbolos. A tarefa de E-017 é precisamente essa ligação, ou **grounding semântico de evento** no sentido limitado de escolher uma classe computacional (não resolver entidades reais). Não estamos ensinando a rede a afirmar que o evento ocorreu, nem a executar uma ação.

Em vez de pedir a uma rede que mapeie a descrição inteira diretamente ao conjunto de estados finais, decompomos o processo:

\[
\text{texto}\longrightarrow\text{segmentação e ordem}\longrightarrow
\text{eventos reconhecidos}\longrightarrow\text{transições}\longrightarrow s_T.
\]

A segmentação e a ordem ainda pertencem à gramática controlada. A rede aprende a classificar um segmento que não tem alias exato; o operador de transição permanece matemático. Isso deverá nos permitir localizar o gargalo, em vez de chamar todo erro de "falta de raciocínio". A independência do módulo também permite testar a composição com um oráculo que fornece apenas os eventos corretos.

### 2. Definição das classes: evento desconhecido não é evento fora do domínio

Se a aridade é \(a\), temos o conjunto de predicados \(\mathcal P_a\). Cada evento suportado possui um efeito \(v\in\{A,I,U\}\), ativo, inativo e desconhecido. Definimos classes:

\[
\mathcal C_a=\mathcal P_a\times\{A,I,U\}\ \cup\ \{\bot_a\}.
\]

O símbolo \(\bot_a\) representa expressão sem evento compatível afirmado. É distinto de \((p,U)\), que representa **um evento de perda de evidência** ou de estado informacional conhecido. Uma expressão como "pretende bloquear o acesso" não afirma que o acesso está inativo; "perdeu a informação de acesso", no contrato, descreve a passagem para desconhecido. Os rótulos são anotações didáticas e podem simplificar ambiguidade pragmática real.

Como existem dois predicados por aridade, temos sete classes elegíveis por aridade (seis efeitos conjuntos e uma classe fora do contrato) e catorze classes no modelo completo. O segmento tem exatamente uma classe esperada; aqui a tarefa é multiclasse, não multirrótulo como E-013. Negação de ocorrência é interpretada pela gramática externa: "não X" não vira nova classe e não determina por si o efeito inverso. Segmentos com outros marcadores estruturais não são truncados ou transformados para caber no classificador.

### 3. Representação esparsa e função de decisão

Seja \(x\in\mathbb R^D\) o vetor binário normalizado de features reconhecidas: aridade, palavras, trigramas de caracteres, bigramas e bordas. Para \(m>0\) features ativas, cada componente ativa vale \(1/\sqrt m\), preservando norma unitária. Utilizamos somente o vocabulário construído com o treino; a presença de uma feature de aridade não é evidência lexical suficiente. Não fornecemos embeddings de terceiros ou pesos pré-treinados.

A rede escolhida tem 18 unidades e uma única camada oculta tanh:

\[
h=\tanh(Wx+b),\qquad z=Vh+c.
\]

As formas são \(W\in\mathbb R^{H\times D}\), \(b\in\mathbb R^H\), \(V\in\mathbb R^{K\times H}\), \(c\in\mathbb R^K\). Aqui \(D=1162,\ H=18,\ K=14\). O total é

\[
H(D+1)+K(H+1)=18(1163)+14(19)=21200.
\]

Uma única camada de leitura produz os logits de todas as classes. A aridade, conhecida explicitamente, restringe os logits que competem na softmax. Se \(\mathcal I_a\) é o conjunto dos índices elegíveis, defina

\[
p_j=\frac{\exp(z_j-M)}{\sum_{k\in\mathcal I_a}\exp(z_k-M)},\quad j\in\mathcal I_a,\qquad M=\max_{k\in\mathcal I_a}z_k.
\]

Para os demais índices não calculamos probabilidade nesta distribuição. A subtração de \(M\) conserva razões, mantém todos os expoentes não positivos e evita overflow. A soma dos sete scores elegíveis é um. Isso não equivale a uma probabilidade calibrada de verdade; são scores do classificador no domínio anotado.

### 4. Entropia cruzada categórica e retropropagação

Se o índice alvo é \(y\in\mathcal I_a\), a perda de classificação é

\[
L=-\log p_y=M+\log\left(\sum_{k\in\mathcal I_a}\exp(z_k-M)\right)-z_y.
\]

Usar log-sum-exp evita avaliar diretamente o logaritmo de uma probabilidade arredondada a zero. A derivada em relação a um logit elegível é

\[
\delta^z_j=p_j-\mathbf1_{\{j=y\}},
\]

e é zero para índices de outra aridade. A demonstração decorre de \(\partial\log\sum \exp(z_k)/\partial z_j=\operatorname{softmax}(z)_j\); a parcela \(-z_y\) fornece a segunda contribuição. Para a matriz de saída e o viés temos,

\[
\nabla_V L=\delta^z h^\top,\qquad \nabla_c L=\delta^z.
\]

Na camada oculta,

\[
\delta^h=(V^\top\delta^z)\odot (1-h^2),\qquad \nabla_W L=\delta^h x^\top,\qquad \nabla_b L=\delta^h.
\]

Como \(x\) é esparso, apenas as colunas ativas de \(W\) recebem atualização naquele exemplo; as linhas de \(V\) de outra aridade permanecem inalteradas. No código `_forward` calcula ativações, logits, scores e log-sum-exp; `_gradient` produz deltas mascarados; `event_loss_gradient` expõe a derivada completa para testes por diferenças centrais; `train_events` executa SGD. Não há autograd de terceiros. Comparamos cada parâmetro de uma rede pequena com \((L(\theta_i+\epsilon)-L(\theta_i-\epsilon))/(2\epsilon)\). Uma derivada correta permite aprendizagem, mas não garante dados bem definidos, capacidade de generalização ou calibração.

### 5. Separação do protocolo, rejeição e sobreajuste

Que dados uma rede poderá usar para definir o vocabulário, pesos, arquitetura e política? São quatro decisões distintas. E-017 usa 400 expressões novas + 56 aliases fixos de E-016 apenas no treino. A autoria dos alvos é anterior à avaliação do modelo. Bases finitas e variantes infinitivas pertencem ao mesmo grupo, para que o teste não receba simplesmente outra flexão de uma frase de treino. Há sobreposição de palavras compartilhadas entre classes e famílias, não um vocabulário disjunto de língua livre.

| Partição | Segmentos | Grupos | Suportados | OOD | Uso |
|---|---:|---:|---:|---:|---|
| Treino | 232 | 144 | 200 | 32 | vocabulário e pesos |
| Validação | 64 | 32 | 48 | 16 | época e semente |
| Calibração | 64 | 32 | 48 | 16 | confiança/margem |
| Teste | 96 | 48 | 72 | 24 | avaliação retida |

Três redes são treinadas a partir de Glorot, sementes 17/29/43, taxa 0,20 e 45 épocas de orçamento. Escolhemos a época de menor CE de validação de cada rede e a melhor semente segundo esse mesmo critério. As épocas selecionadas foram 5, 7 e 4, respectivamente; CEs de validação 1,084606, 1,093970 e 1,042807. Assim a semente escolhida é 43, época 4. Na última época de treino desta rede, a CE do treino caiu para 0,002874, enquanto a validação subiu para 1,364571. É um exemplo típico de **sobreajuste**: aprender a reproduzir o treino com quase nenhum erro não significa aprender a regra que gera novos exemplos. Parar cedo com validação ajuda, mas não garante transferência.

Depois de congelar pesos, use a calibração para escolher um par \((\tau,\mu)\). Seja \(p_{(1)}\ge p_{(2)}\) a ordem dos dois maiores scores. Aceitamos a classe vencedora somente se:

- houver suporte de features lexicais e a classe escolhida for suportada;
- \(p_{(1)}\ge \tau\);
- \(p_{(1)}-p_{(2)}>0\) e \(p_{(1)}-p_{(2)}\ge\mu\).

Empate, classe OOD ou falta de suporte produz recusa. A grade de 9 valores de confiança e 6 margens fornece 54 políticas; mais a recusa total. O objetivo é maximizar o número de eventos suportados exatamente reconhecidos, sob risco entre aceites e taxa OOD de no máximo 10%. Cobertura suportada mínima de 50% é o critério de utilidade do teste. Essas restrições são frequências observadas, não garantias de risco populacional.

No caso concreto, treze políticas satisfizeram as restrições de contagem na calibração, mas **todas aceitavam zero segmentos**. Um limiar que não aceitou nada não fornece evidência de risco zero nem deve permitir aceites desconhecidos em operação. Escolhemos explicitamente a política always_abstain para o componente aprendido. O desempate inicial escolheria um limiar sem aceites, corrigido para recusa total a partir do resultado da calibração (sem mudança em pesos, semente ou métricas observadas). O risco de uma política sem aceites é indefinido.

### 6. Resultados de reconhecimento: aprendizado parcial não é autorização

Comparamos alias exato (nenhuma das 96 expressões de teste é igual a um alias declarado), vizinho Jaccard sobre treino, decisão fixa da rede por maior score com recusa da classe unsupported, e rede calibrada. Todos os métodos recebem a aridade. O vizinho usa features de treino e, em empate de classes ou vencedor OOD, recusa.

| Método | Conjunto/classe exata de 96 | Suportado exato de 72 | Aceites | Risco | OOD aceito de 24 |
|---|---:|---:|---:|---:|---:|
| Alias declarado | 24 | 0 | 0 | indefinido | 0 |
| Jaccard | 49 | 40 | 76 | 36/76 | 15 |
| MLP fixa escolhida na validação | 55 | 42 | 73 | 31/73 | 11 |
| Política calibrada | 24 | 0 | 0 | indefinido | 0 |

A MLP sem filtro adicional mostrou um pequeno ganho de dois reconhecimentos corretos de eventos suportados frente ao Jaccard (42 vs. 40). Entretanto, aceitou 31 segmentos errados entre 73 (42,47%); 11/24 OOD. A classe de efeito ativo teve 15/24 acertos suportados, a de inativo 10/24, a de desconhecido 17/24. A elegibilidade OOD teve 13/24 recusas corretas. A rede da semente 29 fez 68/96 no diagnóstico bruto e a 17 fez 64/96, porém elas não foram as melhores na validação. Selecioná-las depois de olhar o teste seria usar informação da resposta para ajustar o modelo. Precisamos de outra amostra retida, não de uma justificativa para escolher a posteriori.

Uma objeção possível é que, como o alias exato recusa toda expressão nova, a rede já é útil por aceitar algumas corretas. Mas seu risco excede amplamente os limites. Outro erro possível é dizer que recusa total é "mais segura" e portanto resolve o problema. Ela não distingue expressões; preserva o contrato exato sem aumentar a capacidade. A meta é combinar precisão com utilidade, e o resultado não atingiu isso.

### 7. Composição híbrida: a política local não implica política de sequência

O método `LearnedEvents.interpret` vincula via SHA-256 o checkpoint ao contrato temporal canônico e exige o conjunto exato de classes. A rotina determinística dá prioridade a alias conhecido, usa a rede apenas em segmento não encontrado, e recusa a sequência inteira se algum segmento não for resolvido. Atribuição de efeito resulta de uma classe aceita; a composição mantém a ordem, negação de evento como identidade, estado inicial e atualização local descritos em E-016. A saída contém fonte declared/learned na trilha, confiança e margem de evento aprendido, e diagnóstico de recusa. Nenhum estado é persistido e nenhum evento é executado. O comando `interpret-state` mantém o caminho anterior, sem fallback.

Um segmento errado pode modificar uma coordenada que depois é sobrescrita. Por isso precisamos avaliar **a trilha inteira**, além do terminal. Defina \(E_t=\{\text{o evento }t\text{ está incorreto}\}\). O erro de trilha depende da união de falhas locais e falhas de escopo. Mesmo se cada evento tivesse probabilidade de erro condicional \(q\) idêntica e independente (hipótese não demonstrada), a probabilidade de pelo menos um erro em \(T\) seria

\[
P(\text{algum erro})=1-(1-q)^T.
\]

Exemplo: com erro 0,1 por evento independente, duas etapas dão 19% de risco de algum erro e quatro dão 34,39%. Se os erros forem dependentes, a fórmula não se aplica; um limite de união \(P(\cup_t E_t)\le\sum_tP(E_t)\) permanece válido, mas só se as probabilidades de erro forem conhecidas para a população relevante. No nosso experimento não o são. Tampouco o limiar de confiança é uma estimativa de tais probabilidades. A seleção pela calibração de segmentos não constitui calibração de sequência.

Construímos 144 sequências retidas (72 grupos de pares), cada uma contendo ao menos um segmento de teste, algumas com âncoras declaradas. A autoria fornece ordem, posições negadas, classes e efeitos; os estados e a trilha esperada são calculados a partir das anotações, sem consultar o modelo. Há 120 sequências válidas e 24 com segmento OOD; segmentos são reutilizados em pares, de modo que essas linhas não formam 144 amostras independentes.

| Método | Trilha e terminal exatos de 120 | Terminal exato de 120 | Aceites | Risco de trilha | OOD aceito de 24 |
|---|---:|---:|---:|---:|---:|
| Alias exato | 0 | 0 | 0 | indefinido | 0 |
| Oráculo de eventos | 120 | 120 | 120 | 0/120 | 0 |
| Híbrido neural fixo | 36 | 58 | 121 | 85/121 | 21 |
| Híbrido calibrado | 0 | 0 | 0 | indefinido | 0 |

Que significa um oráculo? Uma função de bancada que recebe os rótulos de referência para os componentes inéditos, mas não recebe os estados finais. Seu resultado 120/120 e 24/24 recusas demonstra que a composição do contrato calcula corretamente o gabarito nestes cenários quando os eventos são corretos. Não é um reconhecedor que o produto tenha em operação. Em comparação, o híbrido fixo possui 58 estados terminais válidos corretos e somente 36 trilhas inteiras corretas. Os outros 22 acertos de terminal ocultam algum erro intermediário. Uma avaliação apenas do resultado final teria escondido essas falhas. O risco de trilha do híbrido fixo é 70,25%, falseamento de sequências OOD 87,5%. A política calibrada não teve aceites novos; nenhum dos dois critérios de utilidade foi alcançado.

### 8. Próxima hipótese: fatorar ocorrência, predicado e efeito

A classe plana representa cada combinação como uma saída distinta. Em poucos dados, aprender \((\text{access},I)\) pode não transferir a \((\text{reserve},I)\), mesmo que a semântica de revogação seja semelhante. Além disso, a classe OOD mistura diferentes razões de não ocorrência afirmada. Podemos formular uma etapa adicional mediante fatores condicionais:

\[
P(p,v,\text{evento}\mid x,a)=P(\text{evento}\mid x,a)
\,P(p\mid \text{evento},x,a)
\,P(v\mid p,\text{evento},x,a).
\]

Essa igualdade é uma fatoração pela regra da cadeia, não uma hipótese de independência. Uma arquitetura com cabeças separadas pode aprender representações compartilhadas para efeitos e predicados, com perdas condicionais aos rótulos aplicáveis; o limiar conjunto deve ser calibrado, não obtido multiplicando scores arbitrários e chamando-os de confiança. A nova hipótese deverá ser comparada com a rede plana e baselines em famílias novas, pares mínimos de modalidade ("revogou" vs. "pretende revogar"), efeitos concorrentes (revogação vs. perda de registro) e classes balanceadas. Também precisará de dados próprios de calibração de sequências se desejarmos escolher uma regra de risco no nível composto. A meta permanece uma IA capaz de aprender, não a expansão manual interminável de aliases.

### 9. Auditoria, código e laboratório

- [Rede própria e composição](../src/athenas_zero/event_learning.py): classes, features, CE gradiente, SGD, política seletiva, fallback e hash do contrato.
- [Corpus e metodologia](../data/event_pt_v1/README.md): gabaritos por famílias, eventos e sequências.
- [Experimento](../experiments/train_event_learning.py): pesos escolhidos pela validação, calibração e comparações, inclusive oráculo de componentes.
- [Checkpoint](../models/event_pt_v1/learned_events_v1.json) e [relatório](../experiments/results/event_learning_v1.json): políticas e diagnósticos completos.
- [Testes](../tests/test_event_learning.py): cálculo, mascara, treinamento, contratos, atomicidade e reprodução.

~~~bash
export PYTHONPATH=src
python data/event_pt_v1/build_corpus.py
python -m unittest discover -s tests
python experiments/train_event_learning.py
python -m athenas_zero interpret-learned-state \
  --contract examples/temporal/contract.json \
  --checkpoint models/event_pt_v1/learned_events_v1.json \
  --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
python -m athenas_zero interpret-learned-state \
  --contract examples/temporal/contract.json \
  --checkpoint models/event_pt_v1/learned_events_v1.json \
  --arity 2 --text 'renovou a licença de ingresso'
~~~

O primeiro comando de interpretação usa aliases declarados, retorna estado terminal inactive no predicado access e marca a fonte como declared. O segundo é um segmento novo e será recusado com exit 4 pela política publicada; não é defeito de execução, é a fronteira deliberadamente escolhida. A reexecução integral reproduziu pesos e relatório; a regeneração de ambos os corpora produziu os mesmos hashes; 598 testes e 11/11 cenários CLI aprovados. Os critérios de pesquisa nos testes de eventos e de sequência falharam. Não promover a rede experimental ao caminho operacional de prova. Todos os resultados, incluindo os das outras sementes, são históricos para a próxima rodada.

### 10. Exercícios resolvidos

1. **Quantidade de parâmetros.** Se \(D=600,H=16,K=14\), calcule o total. Resposta: \(16(601)+14(17)=9854\). As classes não elegíveis têm pesos, mas não recebem gradiente da CE naquele segmento.
2. **Softmax e estabilidade.** Dois logits 1000 e 999. Quais scores? Resposta: subtraia 1000 e normalize \((1,e^{-1})\), obtendo aproximadamente \((0,7311,0,2689)\). Se o alvo é o segundo, gradiente \((0,7311,-0,7311)\).
3. **Recusa.** Uma classe suportada tem score 0,65 e o segundo 0,4: distribuição válida? Não, a soma dos dois já excede 1. Se fossem 0,65 e 0,30, com outros 0,05, confiança 0,6 e margem 0,4, a diferença é 0,35 e a decisão deve recusar.
4. **Máscara.** Por que não devemos comparar score de uma classe de aridade 1 ao score de aridade 2 na mesma normalização? Resposta: os slots explícitos excluem essa classe; misturar logits adicionaria competição inadmissível e mudaria a função de perda.
5. **Intermediário incorreto.** Suponha uma sequência on→off, com o primeiro reconhecido incorretamente como off, mas o segundo correto. O terminal será correto? Sim, ambos terminam off. A trilha é errada, pois o primeiro efeito foi trocado. Por isso medir a trilha integral.
6. **Independência.** Para três eventos independentes com taxa de acerto 0,8, a chance de todos corretos é 0,512. Pode-se aplicar esse resultado diretamente ao E-017? Não, pares e segmentos se repetem, classes compartilham pesos, e scores não foram calibrados como probabilidades de acerto.
7. **Problema profissional.** Se o treino converge para CE quase zero e a validação piora, proponha uma mudança de arquitetura/dados que não dependa do teste. Resposta sugerida: escolher regularização e fatoração por validação e contraste de classes, aumentar famílias anotadas e usar calibração nova. Só então avaliar famílias retidas novas. Não baixar o requisito de segurança/utilidade após observar o gabarito.

## Laboratório 0.1.8 — Fatoração condicional, perdas mascaradas e calibração de cadeias

### 1. Do rótulo plano à estrutura semântica

E-017 deixou explícito que o compositor de estados funciona quando recebe eventos corretos, enquanto o reconhecedor aprende parcialmente. Agora investigamos uma hipótese: seria mais eficiente aprender componentes reutilizáveis de significado do que tratar cada combinação como uma classe independente? Pense em "cassou a autorização do laboratório" e "cassou a certificação de auditoria". O efeito de revogar pode compartilhar informação entre relações, mas o predicado não é o mesmo. Além disso, "desejou cassar a autorização do laboratório" não afirma a ocorrência da revogação. A tarefa possui pelo menos três perguntas distintas: há evento afirmado no contrato? Qual relação? Qual efeito?

O problema continua restrito à descrição hipotética de slots fixos e eventos interpretados pela gramática anterior. Não confundimos a primeira pergunta (elegibilidade do texto) com saber se o evento de fato aconteceu no mundo. Uma frase modal, citada ou probabilística pode conter todas as palavras de um evento sem afirmá-lo no contrato.

### 2. Regra da cadeia: não supomos independência

Se \(x\) é a expressão de um segmento e \(a\) a aridade conhecida, seja \(O\in\{0,1\}\) sua elegibilidade como evento, \(P\) o predicado e \(E\in\{A,I,U\}\) o efeito. Para qualquer par elegível \((p,e)\),

\[
Q(p,e\mid x,a)=P(O=1\mid x,a)\,
 P(P=p\mid O=1,x,a)\,
 P(E=e\mid P=p,O=1,x,a).
\]

A expressão é uma fatoração condicional da distribuição conjunta — não a premissa de que ocorrência, relação e efeito sejam independentes. Se \(o=P(O=1\mid x,a)\), a classe unsupported recebe \(Q(\bot_a\mid x,a)=1-o\). Como cada cabeça é normalizada,

\[
\sum_{p\in\mathcal P_a}\sum_{e\in\{A,I,U\}} Q(p,e\mid x,a)+Q(\bot_a\mid x,a)
=o\sum_p P(p\mid O=1,x,a)\cdot 1 +(1-o)=1.
\]

Portanto, podemos aplicar a mesma regra de confiança e margem da rede plana aos sete scores conjuntos de cada aridade. Continuamos tratando-os como **scores do classificador**, não probabilidade de verdade. A rede plana aprende uma softmax de sete classes por aridade diretamente; a fatorada usa normalizações condicionais.

### 3. Arquiteturas comparáveis, porém não idênticas

Ambas as redes usam 1.455 features de treino (palavras, trigramas, bigramas, bordas e aridade), normalização de colunas ativas \(1/\sqrt{m}\), camada oculta tanh com 18 unidades e leitura dos logits:

\[
h=\tanh(Wx+b),\qquad z=Vh+c.
\]

A cabeça de ocorrência tem dois logits por aridade (4 no total), a cabeça de predicado tem dois por aridade (4 no total), e cada predicado tem três logits de efeito (12 no total). Somam-se 20 logits, contra 14 na rede plana. A primeira camada é inicializada de maneira igual por semente. O número de parâmetros é \(H(D+1)+K(H+1)\); temos:

- plana: \(18(1456)+14(19)=26474\);
- fatorada: \(18(1456)+20(19)=26588\).

A diferença de 114 parâmetros é pequena, mas real. Não alegamos uma ablação com dimensão idêntica: comparamos duas arquiteturas no mesmo vocabulário, largura, dados, sementes, orçamento de treinamento e critério de seleção. Também comparamos a rede E-017 congelada, cujo corpus de treino é diferente. Ganho sobre a rede histórica pode decorrer da ampliação dos dados e não da fatoração.

O arranjo das cabeças é derivado das classes disponíveis no contrato. `_layout` exige todas as combinações de efeito para cada predicado e uma classe fora do contrato por aridade. `factors` retorna o score de ocorrência, dicionário de predicados, dicionário de efeitos por predicado e flag de suporte lexical. `scores` monta a distribuição conjunta pela regra da cadeia acima. Não concatenamos resultados de modelos externos.

### 4. Perda conjunta com supervisão condicional

Se \(y=\bot_a\), a perda é apenas \(L=-\log(1-o)\). Se \(y=(p,e)\), temos:

\[
L=-\log Q(p,e\mid x,a)=-\log o-\log P(p\mid O=1,x,a)-\log P(e\mid p,O=1,x,a).
\]

Isso equivale à soma das CEs das cabeças relevantes. **Não atribuímos um predicado ou efeito falso às amostras OOD.** Para elas, não há supervisão das cabeças de predicado e efeito. Em amostra suportada, atualizamos ocorrência, predicado e apenas a cabeça de efeito do predicado verdadeiro. A cabeça de outra aridade e os efeitos de outros predicados são mascarados. Como \(-\log Q(y)\) é a perda em ambos os modelos, podemos comparar CE de validação num mesmo alvo, embora arquiteturas possuam diferentes parametrizações.

Cada softmax de cabeça usa log-sum-exp estável:

\[
L_\text{head}=M+\log\sum_j e^{z_j-M}-z_y,\qquad M=\max_j z_j.
\]

Seu gradiente de logit é \(\delta_j=q_j-\mathbf1_{j=y}\). Organizando as contribuições em \(\delta\in\mathbb R^K\), com zeros para cabeças inativas, a regra da cadeia produz

\[
\nabla_V L=\delta h^\top,\quad \nabla_cL=\delta,\quad
d_h=(V^\top\delta)\odot(1-h^2),\quad
\nabla_WL=d_h x^\top,\quad \nabla_bL=d_h.
\]

Observe a distinção: parâmetros de leitura de cabeças inativas não recebem atualização nessa amostra, mas \(W\) aprende através das cabeças ativas e sua modificação pode mudar predições de outras cabeças em outras amostras. Isso é compartilhamento de representação, não independência. Os gradientes são manuais, verificados para exemplos suportado e OOD por diferenças centrais, depois usados para SGD esparso. A função `factored_loss_gradient` permite inspecionar todos os parâmetros; estabilidade de logits extremos e máscara de aridade também são testadas.

**Exemplo numérico.** Se \(o=0,8\), \(P(\text{access}|O)=0,75\), \(P(I|\text{access},O)=0,9\), o score conjunto de access/inactive é \(0,8\cdot0,75\cdot0,9=0,54\). Mesmo quando o efeito possui score 0,9, a classe conjunta não recebe 0,9, pois a incerteza das outras perguntas importa. A CE para esse alvo é \(-\log(0,54)\approx0,6162\). Se o alvo for unsupported, o score é \(0,2\) e a perda \(-\log(0,2)\approx1,6094\); a derivada deve atuar apenas na cabeça de ocorrência.

### 5. O desenho de um contraste que diagnostica erros

Os 720 segmentos novos de E-018 pertencem a 80 famílias nominais de nove exemplos. Para cada predicado, uma família contém três efeitos contrastantes com o mesmo objeto nominal (por exemplo concessão, revogação e perda de registro da mesma autorização); cada efeito possui forma finita, forma infinitiva e uma contraparte modal/relatada com alvo unsupported. A forma infinitiva é tratada como evento candidato no contrato de composição, não afirmação factual em linguagem natural. Alguns introdutores modais são conhecidos; outros inéditos. Compartilhar parte dos verbos e substantivos é intencional para tornar o contraste difícil, mas também significa que o corpus não representa diversidade lexical irrestrita. O gabarito é sintético e sua autoria não consulta o modelo ou o parser.

Utilizamos cinco partições novas:

| Partição | Expressões | Famílias | Suportadas | Finalidade |
|---|---:|---:|---:|---|
| Treino | 216 | 24 | 144 | pesos e features |
| Validação | 108 | 12 | 72 | época, semente |
| Calibração de evento | 108 | 12 | 72 | confiança e margem |
| Calibração de sequência | 108 | 12 | 72 | componentes para cadeias |
| Teste | 180 | 20 | 120 | avaliação final |

Agregamos somente 232 exemplos históricos do treino de E-017, total de 448. A validação e o teste antigos não fornecem pesos. No nível composto, há 192 sequências de validação, 192 de calibração de sequência e 320 de teste. Os componentes pertencem à respectiva partição, exceto âncoras contratuais históricas. As famílias de calibração de evento e sequência são distintas. Isso evita uma seleção de limiar de sequência sobre os mesmos componentes utilizados para ajustar a política local. As sequências reutilizam componentes e são agrupadas em pares, não observações independentes de língua livre.

As duas arquiteturas receberam três sementes (17, 29, 43) e orçamento de 45 épocas, SGD 0,20. A plana escolhida pela validação foi 29/época 7, CE 0,417787; a fatorada, 17/época 9, CE 0,479511. A comparação de desempenho usa a vencedora de validação de cada arquitetura, não a semente com melhor teste.

### 6. Calibração em dois níveis: confiança de evento e uma heurística de cadeia

Em E-017 a política local era uma grade de confiança/margem; repetimos 54 combinações e o fallback total. Selecionamos na calibração para maximizar suporte exato sob risco entre aceitos e OOD <= 10% (frequências amostrais). Ambas as redes escolheram confiança 0,95 e margem 0,50. A plana acertou 51/72 eventos suportados com 1/52 risco e 1/36 OOD, a fatorada 57/72 com 3/60 risco e 3/36 OOD.

A cadeia é interpretada primeiro sob esses limiares: toda expressão deve ser resolvida e a gramática não pode apresentar escopo incerto. A seguir, para a lista de eventos aprendidos que tiveram scores conjuntos \(q_1,\ldots,q_m\), calculamos um escore de seleção

\[
S=\prod_{i=1}^{m}q_i.
\]

Quando todos os eventos são aliases declarados, \(m=0\) e o produto vazio é 1; eles são dispensados da porta de recusa aprendida. A regra de sequência aceita quando \(S\ge\lambda\) e não há fallback de recusa. **Esse produto não é uma probabilidade de acerto da cadeia**: para tratá-lo assim seria necessário conhecer probabilidades calibradas de correção condicional e dependências de eventos. Ele é somente uma heurística que tende a penalizar cadeias longas ou de scores locais menores. Um evento errado com score alto pode ultrapassá-la. Por isso precisamos selecionar e medir separadamente a política de sequência.

Na calibração composta, antes desta porta, a rede plana fez 63/144 trilhas válidas exatas, risco 1/64 e OOD 1/48; a fatorada 106/144, risco 8/114 e OOD 8/48. A plana escolheu limiar 0,90, sem mudar a cobertura ou risco nessa amostra. A fatorada não obteve nenhuma política de produto admissível com aceites: todos os limiares abaixo do fallback ainda violavam as restrições, e escolheu learned_abstain=true. Este fallback é deliberado; não significa que todo score observado individualmente seja inútil, mas sim que não obtivemos suporte empírico para uma porta aprendida de sequência útil. A calibragem seleciona com dados anteriores ao teste; não é lícito removê-la quando o teste parece favorável.

### 7. Resultados: não confundir o ganho de cobertura com a aprovação do modelo

| Reconhecimento no teste de 180 segmentos | Suportados exatos de 120 | Risco | OOD de 60 |
|---|---:|---:|---:|
| Alias exato | 0 | indefinido | 0 |
| Jaccard treino combinado | 96 | 56/152 | 40 |
| E-017 congelada, fixa | 92 | 66/158 | 50 |
| Plana retreinada, fixa | 120 | 24/144 | 24 |
| Plana calibrada | 73 | 3/76 | 3 |
| Fatorada fixa | 118 | 34/152 | 32 |
| Fatorada calibrada | 100 | 7/107 | 7 |

A rede fatorada calibrada aumentou suporte exato de 60,83% para 83,33%, e a correção de tríades finita/infinitiva/modal de 29/60 para 42/60. Entretanto, também aumentou o risco entre aceitos de 3,95% para 6,54% e OOD de 5% para 11,67%. O limite de OOD era 10%. Portanto só a plana atendeu conjuntamente aos critérios empíricos de evento. Notamos mais ganho da fatorada em efeito unknown: 38/40 acertos após calibração, contra 25/40 da plana. Isso é hipótese para análise futura, não autorização de uso.

Por modalidade, na avaliação posterior, a fatorada aceitou erroneamente 1/12 casos com "relatou que", 3/12 com "desejou" e 3/8 com "há rumores que". A plana aceitou 1/12 com "desejou" e 2/8 com "há rumores que". A aceitação de marcadores não vistos como evento afirmado continua o principal problema. É possível que o modelo esteja reconhecendo o evento descrito no complemento de uma intenção ou relato, sem aprender o escopo enunciativo. Isso exige pares de treinamento novos e famílias de marcadores realmente retidas; não basta acrescentar manualmente palavras do teste a uma lista proibida, o que seria ajustar o gabarito indireta e retrospectivamente.

### 8. Propagação de erro e a regra que não podemos trocar após o teste

| Composição no teste de 320 | Trilha+terminal exatos de 240 | Estado exato de 240 | Risco de trilha | OOD de 80 |
|---|---:|---:|---:|---:|
| Oráculo de classes anotadas | 240 | 240 | 0/240 | 0 |
| E-017 congelada, fixa | 136 | 161 | 126/262 | 62 |
| Plana retreinada, fixa | 240 | 240 | 34/274 | 34 |
| Plana calibrada (evento e sequência) | 93 | 93 | 3/96 | 3 |
| Fatorada fixa | 237 | 238 | 47/284 | 44 |
| Fatorada apenas com política de evento | 146 | 146 | 6/152 | 6 |
| Fatorada calibrada (evento e sequência) | 0 | 0 | indefinido | 0 |

O oráculo novamente mostra correção do motor de composição nestes cenários quando recebe os eventos anotados, sem depender de um modelo de linguagem. A plana calibrada faz 93/240 trilhas exatas, ou 38,75% de suporte; não atinge 50%. Agora observe a armadilha científica: a fatorada somente com regra local no teste faria 146/240 (60,83%), risco 6/152 (3,95%) e OOD 6/80 (7,5%), aparentemente aprovando todos os critérios. Entretanto, a política de sequência não passou a calibração anterior (8/48 OOD antes da porta). Somente o teste mostrou uma amostra mais favorável. Retirar a porta depois de ler a tabela equivaleria a escolher uma política pelo teste. Preservamos a decisão já fixada: recusa do componente aprendido em sequência, com zero aceites inéditos e risco indefinido.

As metas de evento foram atingidas pela plana, não pela fatorada. As metas compostas não foram atingidas por nenhuma arquitetura publicada. A comparação permite afirmar que o reconhecimento melhorou neste corpus sintético em relação à rede histórica, mas não permite declarar fatoração universalmente superior, muito menos estabelecer um limite de risco para a população. As famílias de teste são retidas, porém artificialmente estruturadas e dependentes. Uma mudança de distribuição pode tanto melhorar quanto piorar o resultado; novo teste é obrigatório.

### 9. Engenharia e fronteira de execução

O arquivo [factored_events.py](../src/athenas_zero/factored_events.py) inclui rede, CE e retropropagação de uma MLP por evento, SGD e regra de calibração de sequência aplicada pelo intérprete. O experimentador [train_factored_events.py](../experiments/train_factored_events.py) seleciona pesos por validação, calibra evento e depois sequência em famílias independentes, conserva o baseline plano e o experimental fatorado. Os arquivos de casos de evento e de sequência contêm predições e trilhas compactas para auditoria; o relatório guarda hashes dos casos, corpora e pesos.

~~~bash
export PYTHONPATH=src
python data/event_pt_v2/build_corpus.py
python -m unittest discover -s tests
python experiments/train_factored_events.py
python -m athenas_zero interpret-factored-state \
  --contract examples/temporal/contract.json \
  --checkpoint models/event_pt_v2/factored_events_v1.json \
  --arity 2 --text 'liberou o acesso depois bloqueou o acesso'
~~~

A saída descreve uma hipótese de eventos e estados, sem consultar base, executar ou confirmar ações. Em uma interpretação completa, a trilha especifica fonte declared/learned, e para evento aprendido fatorado, ocorrência, predicado e efeito. A regra de sequência completa possui sua política e escore no envelope. Se qualquer etapa for recusada, terminal e trilha são nulos/vazios. O checkpoint publicado da rede fatorada tem fallback aprendido de sequência; a entrada acima usa dois aliases declarados, por isso funciona. Para observar a baseline plana, use explicitamente o arquivo flat_comparison_v1.json com o mesmo comando; também é modelo de pesquisa, não rota padrão.

631 testes (33 novos), 12/12 cenários CLI. Corpos regenerados com mesmos hashes; duas redes selecionadas, relatórios e arquivos de casos reproduzidos byte a byte. O teste de cálculo confirma que o modelo implementa a fatoração e seus gradientes; o teste empírico evidencia as falhas de reconhecimento. O código e o relatório podem estar corretos mesmo quando uma hipótese se mostra insuficiente.

### 10. Exercícios resolvidos

1. **Normalização conjunta.** Se \(o=0,7\), as probabilidades de predicado são 0,6 e 0,4, e para o primeiro predicado os efeitos são (0,2;0,5;0,3), qual o score \(Q(p_1,I)\)? Resposta: \(0,7\cdot0,6\cdot0,5=0,21\). A classe unsupported vale 0,3.
2. **Perda mascarada.** Alvo unsupported com \(o=0,9\). Qual a CE? Resposta: \(-\log(0,1)\approx2,3026\). Se a ocorrência é uma softmax (0,1;0,9) com classe alvo índice 0, delta (-0,9;0,9). Predicado e efeito têm zero derivada na leitura.
3. **Parâmetros.** Quanto custa adicionar seis logits com \(H=18\)? Resposta: \(6(18+1)=114\) parâmetros. Mesmo tronco não significa capacidade idêntica.
4. **Heurística de sequência.** Dois eventos aprendidos com scores 0,95 e 0,94, e um alias declarado. Escore de cadeia? Resposta \(0,893\); uma porta 0,90 recusa. Não interpretar 0,893 como chance real de a cadeia estar correta.
5. **Critério conjunto.** Um sistema com 100/120 suportados exatos, 7/107 risco e 7/60 OOD passa cobertura >=50%, risco <=10% e OOD <=10%? Resposta: não; 7/60 ≈ 11,67%, mesmo que os outros dois critérios passem.
6. **Contaminação pelo teste.** Por que conservar uma política fatorada que se abstém de sequências inéditas quando o diagnóstico local teria passado em teste? Resposta: a política local não superou a calibração de sequência. Ajustá-la com base na mesma amostra de teste invalida a avaliação retida. A alternativa é investigar uma nova regra com nova calibração e novo teste.
7. **Projeto.** Proponha uma arquitetura de gate de ocorrência independente que compare "revogou a licença", "relatou que revogou a licença" e "desejou revogar a licença". Como evitar memorizar marcadores de teste? Resposta sugerida: separar explicitamente famílias de enunciação completas entre partições, combinar pares mínimos incluindo eventos com léxico compartilhado e modalização variada, aprender representação e gate do zero, medir contraste e falso aceite por família inédita; calibrar evento e sequência em grupos distintos. Nenhuma regra deve declarar autoria ou verdade factual apenas porque uma frase é assertiva na gramática. Essa é a próxima questão E-019.

## Laboratório 0.1.9 — Modalidade linguística, revisão independente e fronteiras de generalização

### 1. A distinção entre enunciar e acontecer

Compare estas três descrições:

1. “Conferiu a credencial da cantina.”
2. “Planejavam conferir a credencial da cantina.”
3. “Conferiu a credencial da cantina segundo relatos.”

Na primeira, um acontecimento é apresentado em forma afirmada. A segunda descreve intenção; a terceira apresenta a alegação por meio de relatos. Nenhuma delas é, por si só, uma prova de que o acontecimento realmente ocorreu. A tarefa do reconhecedor consiste em determinar se a construção está no domínio operacional da gramática, não em descobrir a verdade do mundo.

Na fase anterior, a distribuição das classes de evento foi fatorada em ocorrência, predicado e efeito. Embora o reconhecimento de eventos tenha melhorado, as formas modais foram responsáveis por falsos aceites. Isso ensina um princípio de engenharia: um classificador competente em uma tarefa pode não ser competente em decidir se a tarefa deveria ser executada. Melhorar a segunda decisão não exige, necessariamente, retreinar o primeiro.

Neste laboratório criamos uma revisão independente sobre o backbone fatorado E-018, mantido congelado. Não há modelo importado. O módulo aprende seus próprios parâmetros das 240 expressões de treino desta fase.

**Conceitos:** regressão softmax multinomial; indicadores esparsos; n-gramas de caracteres; entropia cruzada, gradientes analíticos; seletividade, transferência, escopo sintático, controle experimental e hash de contrato.

### 2. A representação e suas perdas de informação

Seja \(x=(w_0,w_1,\ldots,w_{n-1})\) a sequência de palavras normalizadas de uma expressão dentro do limite do contrato temporal. Seja \(x_{:3}\) o prefixo com até três palavras. Construímos duas representações:

- **Word:** indicadores de palavras com índice de posição e de pares adjacentes posicionais nesse prefixo.
- **Subword:** os mesmos indicadores, mais fragmentos de 2, 3 e 4 caracteres dentro de cada uma das palavras de prefixo, com fronteiras artificiais ^ e $.

Por exemplo, para “planejou selar a licença”, incluímos indicadores como w0:planejou, w1:selar, b0:planejou selar, e na representação subword c0:^pl e c0:pla. A posição faz parte da chave. A palavra “licença”, quarta palavra, não entra neste gate. O reconhecedor de eventos E-018 continua recebendo o segmento inteiro.

Forme o vocabulário \(V\) exclusivamente com o treino. Defina a representação binária \(u_j(x)=1\) quando a chave \(v_j\) está ativa e \(0\) caso contrário. Seja \(A(x)=\{j:u_j(x)=1\}\). A versão normalizada é

\[
\phi_j(x)=
\begin{cases}
1/\sqrt{|A(x)|}, &j\in A(x),\quad |A(x)|>0,\\
0,&\text{caso contrário}.
\end{cases}
\]

Se há indicador conhecido, a norma euclidiana de \(\phi\) é exatamente 1. A operação reduz o crescimento do logit que ocorreria apenas porque uma palavra mais longa gera mais indicadores. Ela não iguala a influência semântica de cada palavra; várias chaves correlacionadas ainda podem contribuir juntas. Quando nenhum indicador é conhecido, o modelo pode produzir scores devido aos vieses, mas a política exige evidência lexical e recusa.

Esta representação é um compromisso deliberado. Palavras inteiras podem não existir no vocabulário quando mudam de flexão; caracteres internos permitem compartilhar parte da representação entre “planejou”, “planejava” e “planejavam”. Mas partilhar caracteres não é entender o significado. Palavras de sentidos diferentes podem ter fragmentos ortográficos iguais. E uma expressão modal que começa depois do prefixo deixa de ser observada por completo.

**Exercício mental:** se duas frases têm exatamente as mesmas três palavras iniciais, a representação do gate é idêntica. Nenhum aumento no número de épocas, na taxa de aprendizado ou na quantidade de pesos desta arquitetura distinguirá essas duas frases a partir do prefixo. Precisamos mudar a informação que entra no modelo.

### 3. Da função linear à distribuição multinomial

Use quatro classes anotadas: asserted, intention, attributed e uncertain. Não são rótulos universais da linguística; é uma taxonomia operacional para o corpus controlado. A forma infinitiva nua recebe asserted por convenção do experimento anterior; numa conversa cotidiana, um infinitivo isolado não afirma que uma ação ocorreu.

Com \(D=|V|\), a camada linear possui matriz \(W\in\mathbb{R}^{4\times D}\) e vetor \(b\in\mathbb{R}^{4}\). Para cada classe \(k\),

\[
z_k=b_k+\sum_{j\in A(x)}W_{kj}/\sqrt{|A(x)|}, \quad
p_k=\frac{\exp(z_k-m)}{\sum_{\ell=1}^4\exp(z_\ell-m)},\quad m=\max_\ell z_\ell.
\]

Se não há indicadores ativos, a soma vale zero. Subtrair \(m\) evita overflow sem mudar a distribuição. A probabilidade aqui é o score do modelo de classificação sobre as quatro categorias, não probabilidade de verdade ou uma garantia de calibração.

Por que não uma rede profunda? Começamos com o controle mais simples capaz de aprender uma fronteira multiclasses. Quando uma rede linear funciona, temos evidência de que uma representação é separável para uma tarefa; não demonstramos que uma rede profunda é desnecessária em geral. Quando falha, investigamos se faltam informação observável, expressividade, exemplos ou uma política adequada.

No caso word, \(D=413\), logo \(4(413+1)=1.656\) parâmetros treináveis. No caso subword, \(D=2.422\), logo \(4(2.422+1)=9.692\). O modelo subword tem mais parâmetros. Assim, comparar suas métricas responde qual pacote representação-capacidade funcionou melhor sob aquele orçamento de dados; não permite atribuir toda diferença exclusivamente aos caracteres.

### 4. Derivação da função de perda e do gradiente

Para um rótulo verdadeiro \(t\), minimize a entropia cruzada:

\[
L=-\log p_t=\log\left(\sum_k e^{z_k}\right)-z_t.
\]

A implementação usa log-sum-exp estável \(m+\log\sum_k e^{z_k-m}\). A representação não é treinada por retropropagação: são indicadores discretos, criados antes da otimização. Somente W e b se alteram.

A derivada em relação a um logit é

\[
\frac{\partial L}{\partial z_k}=\frac{e^{z_k}}{\sum_\ell e^{z_\ell}}-\mathbf{1}_{k=t}=p_k-\mathbf{1}_{k=t}.
\]

Pela regra da cadeia,

\[
\frac{\partial L}{\partial W_{kj}}=(p_k-\mathbf{1}_{k=t})\phi_j,\qquad
\frac{\partial L}{\partial b_k}=p_k-\mathbf{1}_{k=t}.
\]

Para j inativo esse gradiente é zero. A otimização pode atualizar somente índices ativos, poupando trabalho. A soma dos gradientes dos quatro vieses é zero, pois as probabilidades somam 1 e o alvo é one-hot.

SGD, com taxa \(\eta=0,3\):

\[
W_{kj}\leftarrow W_{kj}-\eta(p_k-\mathbf{1}_{k=t})\phi_j,
\quad b_k\leftarrow b_k-\eta(p_k-\mathbf{1}_{k=t}).
\]

O código inicia todos os pesos e vieses em zero. Diferentemente de uma MLP com unidades ocultas simétricas, as classes recebem gradientes distintos pelo alvo supervisionado; não há camada oculta indistinguível para quebrar. O seed determina o embaralhamento das amostras. Isso explica por que repetir três seeds ainda é útil, mas não equivale a testar três inicializações aleatórias.

**Cálculo manual.** Suponhamos quatro indicadores ativos e alvo intention. No início todos os logits são zero, logo \(p_k=.25\), \(\phi_j=.5\), \(L=\log 4\approx1,38629\). Gradiente em um peso da linha intention: \((.25-1)\cdot.5=-.375\). Nos três demais: \(.25\cdot.5=.125\). A taxa .3 aumenta o peso correto de 0 para .1125 e reduz os incorretos de 0 para −.0375. Os vieses mudam para .225 (intention) e −.075 (outras). Se os quatro indicadores permanecem ativos no mesmo exemplo, os novos logits são .45 e −.15 respectivamente. Então \(p_{\text{intention}}=e^{.6}/(e^{.6}+3)\approx.3779\); a perda cai para aproximadamente .973. Não precisamos decorar a atualização: ela decorre do gradiente.

### 5. Auditoria do código e das decisões

Abra [modality.py](../src/athenas_zero/modality.py). O percurso é:

- modality_features: gera indicadores do prefixo; não possui uma lista de marcadores modais usada para inferência.
- _active e _forward: localizam chaves no vocabulário de treino e calculam distribuição estável.
- ModalitySample e ModalityNet: validam domínio, dimensões, finitude e esquema; modelo pequeno, serializável.
- modality_loss_gradient: calcula perda e gradientes completos para testes numéricos.
- train_modality: treina pesos esparsos, registra CE por época, escolhe melhor época pela validação.
- ModalityPolicy.decide: exige chaves conhecidas, asserted como vencedor estrito, limiar mínimo.
- ModalEvents.interpret: confirma hash canônico do checkpoint E-018 inteiro e contrato; só então resolve os eventos.

A porta local é uma conjunção de condições. Escrevendo \(C(x)\) para a classe de evento proposta pela rede congelada,

\[
G(x)=\mathbf{1}[
\text{há indicador conhecido},\;
p_{\rm asserted}>\max_{k\ne{\rm asserted}}p_k,\;
p_{\rm asserted}\ge\tau_M
].
\]

O candidato aprendido só pode ser resolvido se \(G(x)=1\) e a política de evento aprovar \(C(x)\) (score mínimo, margem positiva e classe suportada). Se houver alias exato declarado, o contrato o resolve antes do caminho aprendido. Em uma sequência, a menor evidência de uma forma modal não vira automaticamente um estado negativo: produz recusa integral. Um “não” estrutural no contrato preserva o estado anterior quando a descrição é interpretável; não se confunde com uma modalidade.

Para a sequência, o produto de scores de evento aprendidos aceitos deve atingir \(\tau_S\). O produto não inclui a porta modal e não pressupõe independência estatística verdadeira. Os scores são heurísticos, e os eventos em frases compostas estão correlacionados. A decisão publicada foi escolhida em calibração própria, não no conjunto final.

**Vinculação dos artefatos.** O novo checkpoint guarda SHA-256 canônico do checkpoint E-018 inteiro, incluindo pesos, classes e políticas antigas; ele não reescreve suas políticas. O modo novo tem políticas próprias calibradas. Trocar um único valor no backbone ou no contrato rejeita o carregamento. Hash não autentica por si só uma fonte maliciosa e não certifica correção semântica; serve para vincular a versão exata no experimento e impedir combinações acidentais.

### 6. Desenho experimental: o que é realmente novo?

O corpus foi gerado a partir de construções verbais e rótulos declarados na construção sintética, não das respostas dos modelos. Para cada uma das 52 famílias nominais, temos 15 expressões: três efeitos × cinco variantes. Há 780 eventos prefixais; 448 sequências; e 72 diagnósticos sufixais adicionais que dependem das frases de teste.

| Partição | Eventos | Suportados | Sequências (suportadas) | Função |
|---|---:|---:|---:|---|
| Treino | 240 | 96 | — | Aprende parâmetros do gate e vocabulário |
| Validação | 120 | 48 | 128 (88) | Escolhe época e seed por CE; sequências são reservadas/descritivas |
| Calibração evento | 120 | 48 | — | Escolhe limiares das duas portas locais |
| Calibração sequência | 120 | 48 | 128 (88) | Escolhe regra da cadeia |
| Teste prefixal | 180 | 72 | 192 (132) | Avalia decisões já fixadas |
| Sufixos de stress | 72 | 0 | — | Diagnostica mudança de posição sem reescolher |

Formas completas normalizadas não se repetem com os corpora históricos, aliases ou partições novas; famílias nominais prefixais não cruzam conjuntos, e as formas exatas dos marcadores prefixais são retidas. Por exemplo, “planejou” é visto no treino, “planejavam” no teste. “Quiçá” é um marcador de raiz nova para este gate. A sobreposição de raízes e moldes é deliberada em parte; seria incorreto afirmar generalização a toda família semântica inédita ou a português livre. O backbone E-018 pode reconhecer fragmentos por seu próprio treino anterior. Os grupos sintéticos são dependentes. Uma estimativa simples de frequência não é garantia populacional.

O controle sem gate recalibra a política do **mesmo** backbone no novo corpus, na mesma partição; isso evita atribuir à nova camada um efeito devido apenas aos novos limiares. Os dois gates usam as mesmas 240 expressões, 60 épocas, taxa .30 e três sementes (17, 29, 43). As melhores validações foram word seed17 época60, CE .106825; subword seed29 época60, CE .055399. Os demais runs estão no relatório.

O grid de evento tem 7 limiares de modalidade × 55 políticas de evento; a configuração é escolhida pela maior quantidade de suportados exatos sujeita a risco seletivo e falsos aceites OOD no máximo 10%. Os desempates são determinados previamente. A sequência é calibrada separadamente em 12 alternativas (11 limiares e fallback). No teste, a meta adicional é pelo menos 50% de suportados exatos. A possibilidade de recusar tudo é um baseline de segurança, não uma solução útil. O resultado de risco com zero aceites é **indefinido**.

### 7. Resultados e interpretação

Ambos gates obtiveram a mesma política, \(\tau_M=.95\), score mínimo de evento .50, margem .20, produto de sequência .80. Na calibração de evento acertaram os 48 suportados e recusaram os 72 não suportados; na de sequência 88/88 válidas e 40/40 recusas. O controle sem gate escolheu recusa de todo fallback por falta de opção útil admissível. Esses números de calibração não são números de teste.

**Teste prefixal de eventos (72 válidos e 108 modais):**

| Método | Válidos exatos | Erros/aceitos | OOD aceitos |
|---|---:|---:|---:|
| E-018 política local congelada | 52/72 | 23/75 | 23/108 |
| Sem gate, recalibrado | 0/72 | indefinido | 0/108 |
| Word | 69/72 | 1/70 | 0/108 |
| Subword | 69/72 | 1/70 | 0/108 |

Os dois gates tiveram cobertura exata suportada de 95,83%, risco seletivo 1,43%, zero falso aceite OOD nessa amostra; 34/36 quintetos completos exatos. Mas a classificação modal isolada não é perfeita: word 144/180, CE .989561; subword 150/180, CE .692569. Ambos confundiram 24/36 incertos com atribuídos. A revisão não precisa distinguir perfeitamente duas subclasses não afirmativas para recusar o evento. O gate com caracteres classificou seis intenções a mais corretamente, mas a decisão integrada foi igual. **Não declarar vencedor arquitetural geral a partir de uma única métrica.**

**Teste de sequências (132 válidas, 60 não suportadas):**

| Método | Trilha válida exata | Erros/aceitos | OOD aceitos |
|---|---:|---:|---:|
| Oráculo fornece rótulos corretos ao parser | 132/132 | 0/132 | 0/60 |
| E-018 publicado / controle recalibrado | 0/132 | indefinido | 0/60 |
| Word ou subword, só política local | 124/132 | 1/125 | 0/60 |
| Word ou subword, com regra de sequência | 98/132 | 0/98 | 0/60 |

O oráculo mede apenas composição contratual. A regra de sequência integrada produz 74,24% de trilhas válidas exatas e nenhum erro entre os aceitos neste conjunto, mas perde 26 trilhas corretas em relação ao diagnóstico somente local. Um caso aceito pelo modo somente local tem terminal correto e trilha errada: não basta comparar estado final. A remoção da porta escolhida com base no teste seria ajuste pós-hoc.

**Stress sufixal:** todos os 72 casos são não suportados. E-018 política local aceitou 24/72; controle recalibrado 0/72 sem utilidade; word e subword aceitaram 34/72 (47,22%). Ambos classificaram incorretamente os 72 sufixos no argmax modal. A frase “conferiu a credencial da cantina segundo relatos” tem prefixo idêntico ao caso afirmado; o backbone tolera parte da ressalva e o gate não a vê. Este é um resultado negativo importante: uma revisão pode diminuir falsos aceites em um tipo de distribuição e aumentar em outro. Nenhum dos modelos está autorizado a substituir a gramática explícita em linguagem livre.

### 8. Risco seletivo, denominadores e percepção de sucesso

Sejam \(N_s\) descrições suportadas, \(N_o\) não suportadas, \(A\) total aceito, \(E\) total aceito errado, \(S\) suportados aceitos exatamente e \(F\) não suportados aceitos.

\[
\text{cobertura total}=A/(N_s+N_o),\quad
\text{cobertura exata suportada}=S/N_s,\quad
\text{risco seletivo}=E/A,\quad
\text{taxa OOD}=F/N_o.
\]

No caso prefixal word, \(S=69,N_s=72,F=0,N_o=108,A=70,E=1\). Cobertura total \(70/180=38,89\%\) não é a mesma coisa que 95,83% dos suportados exatos. Se incluirmos os sufixos como diagnóstico combinado (não um novo benchmark IID), os falsos aceites totais seriam 34/180 não suportados (18,89%) e os erros aceitos 35/104 (33,65%). Essa aritmética mostra o perigo de anunciar apenas “zero erro de modalidade” com o estrato favorável. No relatório preservamos os estratos em vez de misturar conjuntos de distribuição e dependência diferentes.

### 9. Laboratório de reprodução

Na pasta athenas-zero, configure PYTHONPATH=src. Execute:

~~~sh
python data/event_pt_v3/build_corpus.py
python experiments/train_modality.py
python -m unittest discover -s tests
~~~

O gerador produz as mesmas três bases, com textos e gabarito; o treinador reexecuta os seis treinos e calibrações e compara dois checkpoints e três relatórios exatamente. A opção --write-report regenera somente artefatos E-019; não sobrescreve E-018. Veja [relatório](../experiments/results/modality_v1.json), [decisões por caso](../experiments/results/modality_cases_v1.json) e [trilhas](../experiments/results/modality_sequences_cases_v1.json). Resultados reais: 660/660 testes (29 novos), 10/10 casos CLI; corpora regenerados byte a byte, reexecução idêntica dos artefatos.

~~~sh
python -m athenas_zero interpret-modal-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v3/subword_modality_v1.json --arity 2 --text "conferiu a credencial da cantina"
~~~

Faça a mesma consulta com “planejavam conferir a credencial da cantina” e com o sufixo “segundo relatos”. Observe a recusa no primeiro modificado e o falso aceite no segundo. A descrição é hipotética e não executa nenhuma ação. O comando antigo permanece intacto. Trocar para word_modality_v1.json permite a comparação sem mudar o backbone.

### 10. Exercícios resolvidos e desafio profissional

**1. Dimensionalidade.** Um gate de 1.200 features e cinco classes teria quantos parâmetros? \(5(1200+1)=6005\). Se uma amostra ativa 25 features, cada entrada ativa vira \(1/5=.2\). Se uma classe incorreta tem p=.4, o gradiente de um peso ativo é .08; taxa .3 subtrai .024 do peso. Se a feature está inativa, gradiente zero.

**2. Reconhecimento versus decisão.** Distribuição modal \((.94,.03,.02,.01)\). A classe afirmada vence? Sim. A versão publicada aceita? Não: .94 < .95. Se a porta modal aprovar mas o evento produzir classe unsupported, o módulo também recusa. Por isso uma matriz de confusão argmax não mede a decisão final.

**3. Seleção.** Compare candidatos com \(N_s=72,N_o=108\): A aceita 70, dos quais 69 corretos e um erro; B aceita 84, dos quais 72 corretos e 12 OOD. A: risco 1/70, OOD 0/108, cobertura exata 69/72. B: risco 12/84=14,29%, OOD 12/108=11,11%, cobertura 72/72. B possui maior cobertura, mas viola ambos limites de 10%; escolha A em calibração hipotética. Não aplique esta decisão ao teste observado para escolher novos limiares.

**4. Identificabilidade.** Demonstre formalmente por que as duas frases do início, com prefixo idêntico e sufixo distinto, produzem o mesmo score de modalidade. Se \(x_{:3}=y_{:3}\), por definição \(A(x)=A(y)\), portanto \(\phi(x)=\phi(y)\), \(W\phi(x)+b=W\phi(y)+b\) e softmax igual. Nenhuma alteração de W quebra essa igualdade mantendo a representação. O problema é de observabilidade, não de aumentar a taxa.

**5. Testes numéricos.** Para W[k,j] compare a derivada analítica com \([L(W+\epsilon E_{kj})-L(W-\epsilon E_{kj})]/(2\epsilon)\), \(\epsilon=10^{-6}\). O teste real cobre todos os pesos e vieses de um modelo pequeno, inclusive inativos. Teste também logits extremos, chaves inexistentes, ties, hash errado e recusa sem estado parcial. Derivada correta comprova a implementação local do cálculo, não a qualidade geral da IA.

**6. Pesquisa e emprego.** Implemente em papel uma alternativa para a falha sufixal: (a) indicadores globais sem posição; (b) indicadores relativos ao início/fim, (c) encoder recorrente ou atenção aprendido de zero. Qual hipótese cada teste de ablação isola? Como igualar número de parâmetros ou, quando impossível, relatá-lo? Construa um plano de split que reserve raízes inteiras e moldes internos/sufixais, sem usar E-019 como teste cego. Inclua exemplos afirmados lexicalmente próximos: uma palavra como “relatório” no objeto não significa que a frase toda é mera atribuição. Uma regra de qualquer token modal pode rejeitar afirmações válidas; por isso precisamos modelar escopo, e não somente detectar palavras.

**Desafio de síntese:** escreva, em cinco parágrafos, um parecer técnico de aprovação limitada da versão, com problema, evidência, limitações, reprodução e plano de próxima etapa. Se sua conclusão disser que a Athenas sabe o que aconteceu no mundo ou que 0/108 garante risco zero, refaça-a. O principal resultado educacional é reconhecer tanto aquilo que o sistema aprendeu quanto aquilo que sua arquitetura sequer podia observar.

## Laboratório 0.2.0 — Observabilidade, escopo global e atenção aprendida de pooling

### 1. A falha anterior como questão matemática

A versão 0.1.9 reconhecia modalidades no prefixo de três palavras. O teste prefixal aprovou o gate, mas o diagnóstico sufixal mostrou 34/72 falsos aceites. Não se trata de uma contradição: mudamos a distribuição de posição da origem do sinal. Por construção, se duas expressões têm prefixos iguais, a camada recebe exatamente o mesmo vetor. Uma camada mais profunda não poderia recuperar palavras deliberadamente descartadas.

Considere “concedeu a credencial do aquário” e “concedeu a credencial do aquário segundo boletins”. A diferença é a ressalva final. Antes de inventar uma arquitetura poderosa, investigue se dar acesso à informação já é suficiente. Este princípio fundamenta o desenho E-020: congelar o backbone de eventos E-018 e comparar quatro mecanismos de revisão. Não modificamos os testes E-019.

O objetivo se limita à elegibilidade textual nos mesmos slots hipotéticos. Uma modalidade linguística é diferente de verdade factual. Uma frase aparentemente afirmada pode ser falsa no mundo. O classificador não verifica fatos, não escreve uma base de conhecimento e não executa ações.

### 2. Representações e invariâncias

Seja \(x=(w_1,\ldots,w_n)\), \(n\le 8\). A função lexical de uma palavra produz o símbolo da palavra e os n-gramas de caracteres de tamanho 2, 3, 4 com bordas artificiais. Em cada parte, é usado vocabulário construído exclusivamente do treino.

**Prefixo:** união das features das primeiras três palavras. O controle E-020 não é uma cópia do prefixo posicional E-019: é construído com os mesmos tipos de feature sem posição que o novo global para isolar o efeito da extensão da janela.

**Global:** união das features das \(n\) palavras. Para os indicadores binários \(u_j=1\) se a chave ocorre e 0 caso contrário, definimos \(\phi=u/\sqrt{|A|}\), onde \(A\) reúne índices conhecidos ativos. Quando \(A=\varnothing\), \(\phi=0\). A representação vê sufixos, mas é invariante a permutação: para qualquer permutação \(\pi\), a união não muda. Isso pode ser útil para detectar que uma ressalva ocorre em algum lugar, mas não explica a qual evento ela se liga.

**Relativo:** o conjunto global acrescido de indicadores de palavra e trigramas associados ao bucket primeira palavra, última palavra, ou meio. A representação preserva alguma ordem sem crescer para uma chave por posição absoluta e por comprimento de frase. Não distingue todas as permutações de palavras internas.

Exemplo: “talvez selou a licença” e “selou a licença talvez”. O global recebe a mesma união, o relativo inclui r:first:w:talvez no primeiro e r:last:w:talvez no segundo. A construção de modalidade do corpus admite ambos como incertos. No português livre, posições e adjunções podem mudar a interpretação. Aprender três buckets não equivale a aprender a sintaxe.

**Atenção aprendida de pooling:** sequência ordenada de tokens, cada um com features lexicais, bigramas com vizinho anterior/posterior e bucket posicional. O modelo aprende uma representação de dimensão 6 para cada token e um peso escalar para agregá-lo. A atenção é um readout do segmento. Não é self-attention, pois não calculamos uma matriz de interações query-key entre todos os pares de tokens; a informação de contexto entra de forma limitada pelos vizinhos e pelo pooling.

As redes lineares têm \(4(D+1)\) parâmetros. O prefixo tem 877 features, 3.512 parâmetros; global 1.035, 4.144; relativo 1.869, 7.480. A atenção tem vocabulário 1.560 e 9.400 parâmetros. Comparar arquiteturas de capacidade diferente com orçamento de dados e épocas comum não isola completamente sua estrutura. Devemos documentar essa assimetria, não ocultá-la.

### 3. Das features esparsas ao pooling

As redes lineares seguem exatamente a regressão multinomial derivada no laboratório anterior. Para atenção, use \(\phi_i\in\mathbb{R}^{D}\) como vetor esparso normalizado do token i. Se só features de posição forem conhecidas, elas ainda participam da codificação, mas a política não considera isso evidência lexical.

Para largura \(h=6\), defina:

\[
H_i=\tanh(W\phi_i+b),\quad W\in\mathbb{R}^{h\times D},\quad b\in\mathbb R^h.
\]

A query \(q\in\mathbb{R}^h\) é um parâmetro global treinável, não uma pergunta escrita pelo usuário. Os scores são

\[
s_i=\frac{q^\top H_i}{\sqrt{h}},
\qquad
\alpha_i=\frac{e^{s_i-\max_j s_j}}{\sum_{r=1}^{n} e^{s_r-\max_j s_j}},
\qquad
u=\sum_{i=1}^{n}\alpha_i H_i.
\]

A divisão por \(\sqrt{h}\) controla a escala do produto interno, e a subtração do máximo estabiliza a exponencial. Temos \(\alpha_i\ge0\), \(\sum_i\alpha_i=1\). O vetor agregado está no fecho convexo dos estados \(H_i\). Ele representa uma compressão aprendida do segmento, não uma cópia de todos os tokens.

Finalmente, com \(V\in\mathbb{R}^{4\times h}\), \(c\in\mathbb{R}^4\),

\[
z=Vu+c,\quad p=\operatorname{softmax}(z),\quad
L=-\log p_t.
\]

A contagem é \(hD+h+h+4h+4=h(D+6)+4\). Substituindo \(D=1560,h=6\), obtemos \(6(1566)+4=9400\).

**Cálculo de atenção à mão.** Suponha três tokens de dois componentes: \(H_1=(1,0),H_2=(0,1),H_3=(0,-1)\). Use \(q=(0,\sqrt2)\). Os scores são \(0,1,-1\). Então \(\alpha=(1,e,e^{-1})/(1+e+e^{-1})\approx(.2447,.6652,.0900)\). O pooled vector é \(u=(.2447,.5752)\). Se \(q=0\), os pesos são uniformes: \(1/3\), e \(u=(1/3,0)\). O modelo aprende a ponderar; não prova que o segundo token é causalmente responsável pela decisão.

### 4. Retropropagação completa pelo softmax de atenção

Este é o centro matemático do laboratório. No E-019 derivamos a camada linear. Aqui a perda depende não apenas dos estados \(H_i\), mas também dos pesos de atenção que dependem desses estados. Se ignorarmos esse segundo caminho de derivação, o gradiente será incorreto.

Para o alvo \(t\), defina

\[
d_z=p-e_t,\qquad
\nabla_V L=d_z u^\top,\qquad
\nabla_c L=d_z,\qquad
g=\nabla_u L=V^\top d_z.
\]

Dado \(u=\sum_i\alpha_i H_i\), a derivada da perda em relação a \(\alpha_i\), mantendo \(H_i\) fixo, vale \(g^\top H_i\). Recorde o Jacobiano da softmax:

\[
\frac{\partial\alpha_j}{\partial s_i}=\alpha_j(\delta_{ij}-\alpha_i).
\]

Portanto

\[
\begin{aligned}
d_i:=\frac{\partial L}{\partial s_i}
&=\sum_j(g^\top H_j)\alpha_j(\delta_{ij}-\alpha_i)\\
&=\alpha_i g^\top H_i-\alpha_i\sum_j\alpha_j g^\top H_j\\
&=\alpha_i g^\top(H_i-u).
\end{aligned}
\]

Essa fórmula evita construir explicitamente uma matriz \(n\times n\) para derivar o pooling. Note que \(\sum_i d_i=g^\top(u-u)=0\), coerente com a invariância da softmax a um deslocamento comum dos scores.

Como \(s_i=q^\top H_i/\sqrt h\),

\[
\nabla_q L=\frac{1}{\sqrt h}\sum_i d_i H_i.
\]

A derivada de \(H_i\) tem **dois caminhos**: a agregação direta (\(\alpha_i g\)) e a mudança da atenção (\(d_i q/\sqrt h\)):

\[
\nabla_{H_i}L=\alpha_i g+\frac{d_i q}{\sqrt h}.
\]

Pela derivada da tangente hiperbólica, defina

\[
r_i=\left(\alpha_i g+\frac{d_i q}{\sqrt h}\right)\odot(1-H_i\odot H_i).
\]

A matriz \(W\) e o viés \(b\) são reutilizados por todos os tokens, logo somamos contribuições:

\[
\nabla_W L=\sum_i r_i\phi_i^\top,\qquad
\nabla_b L=\sum_i r_i.
\]

A atualização SGD usa os gradientes calculados **antes de atualizar qualquer parâmetro da amostra**. A representação esparsa permite somar somente os índices ativos de cada token. Se o mesmo índice aparece em vários tokens, as contribuições se acumulam; não podem ser substituídas pela última ocorrência.

**Verificação numérica.** Para cada peso, query, viés e peso de readout de um modelo pequeno, compare a derivada central \([L(\theta+\epsilon)-L(\theta-\epsilon)]/(2\epsilon)\), \(\epsilon=10^{-6}\), com a implementação. Essa verificação protege contra erro de sinal, esquecimento de escala, caminho indireto e de soma por token compartilhado. Os testes E-020 exercitam todos os blocos, índices inativos e tokens repetidos.

**Exercício resolvido:** se os estados de todos os tokens são idênticos \(H_i=H\), segue \(u=H\) e \(d_i=\alpha_i g^\top(H-H)=0\). A query recebe gradiente zero nessa amostra. Mesmo que todos os pesos de atenção mudem, a agregação não muda. Portanto a diversidade de estados é necessária para que a consulta aprenda qual token ponderar. Não conclua que todo o modelo recebe gradiente zero: os caminhos diretos ainda existem.

### 5. Código e contrato de revisão

O arquivo [scope_modality.py](../src/athenas_zero/scope_modality.py) separa as responsabilidades:
- scope_features e token_features: representações e vizinhança, sem léxico fixo de marcadores modais.
- ScopeLinear: classificador softmax esparso; AttentiveScope: codificador tanh + atenção de pooling + readout.
- _attention_forward e _attention_gradient: operações matemáticas explícitas, sem autograd externo.
- scope_loss_gradient: gradientes densos de auditoria; train_scope usa atualizações esparsas e snapshots de melhor validação.
- ScopeEvents: esquema próprio de checkpoint, hash do backbone e políticas de gate/evento/sequência.
- interpret_modal_review, em [modality.py](../src/athenas_zero/modality.py): núcleo compartilhado de resolução; a interface E-019 continua com o mesmo escopo e o modo E-020 emite escopo experimental distinto.

Nenhuma lista de palavras que forçaria a recusa é usada na resolução aprendida. O modelo pode errar; a porta seletiva reduz risco, mas não é uma prova.

Em notação lógica, uma proposta aprendida aceita localmente exige

\[
A(x)=M(x)\land E(x),
\]

onde \(M\) exige evidência lexical, asserted como vencedor estrito e score mínimo, e \(E\) exige evento suportado com confiança e margem. Um alias declarado é resolvido prioritariamente pelo contrato, não pelo aprendizado. Cada evento candidato passa por essas etapas. Se algum falhar, toda a descrição é recusada. A regra de cadeia usa produto de scores de eventos aprendidos aceitos; o produto é heurística, não probabilidade de independência ou prova de verdade. Ao recusar, não há estado terminal nem trilha parcial. A sintaxe de negação e ordem permanece do contrato anterior. A validação do hash vincula checkpoint e contrato sem provar adequação da semântica.

### 6. Construir um teste que possa reprovar

A tentação é retestar apenas os casos de sucesso mais convenientes. Fizemos o inverso: geramos um corpus novo que inclui a posição que E-019 não observava e marcadores de raízes retidas. Não reusamos seus exemplos de teste para seleção.

Em cada uma de 48 famílias nominais, três efeitos × nove versões: finita, infinitiva, intenção prefixal, atribuição nas posições prefixo/meio/fim e incerteza nas mesmas três. Construções verbais do estágio anterior são reutilizadas; o gerador não consulta predições. Os exemplos parentéticos de português controlado omitem pontuação por convenção do parser. Não é uma amostra representativa de conversação natural.

| Partição | Eventos | Suportados | Sequências (suportadas) |
|---|---:|---:|---:|
| Treino | 324 | 72 | — |
| Validação | 216 | 48 | 144 (88, reservadas) |
| Calibração evento | 216 | 48 | — |
| Calibração sequência | 216 | 48 | 144 (88) |
| Teste | 324 | 72 | 216 (132) |
| Diagnóstico empilhado | 24 | 0 | — |

As expressões normalizadas completas e grupos nominais não cruzam splits; formas exatas de marcador são disjuntas. O teste possui 108 casos OOD prefixais, 72 internos e 72 sufixais. Quatro famílias de teste usam raízes de modalidade almejar, consoante e hipótese, retidas de todo desenvolvimento E-020: 84 casos OOD inéditos por essa anotação, 168 de raízes vistas. Calibração usa outras raízes não vistas no treino para selecionar limiar. O backbone histórico pode reconhecer fragmentos. O rótulo de raiz é construção manual, não um stemmer geral. Nos quatro grupos de colisão lexical os objetos contêm substantivos relacionados a relatos/hipóteses; não há garantia de colisão textual exata de cada marcador. Avaliamos cobertura dos 24 eventos afirmados desses grupos.

As sequências testam composição com componentes do split ou âncoras declaradas; 132 suportadas e 84 não suportadas no teste (36 prefixais, 24 internas, 24 sufixais). O diagnóstico de 24 casos com duas ressalvas (prefixo e fim) tem rótulo mixed sem classe modal única correta; o alvo de avaliação é recusa integral. Esses casos dependem das mesmas famílias e não constituem um experimento independente sobre escopo aninhado.

### 7. Risco por estrato e compromisso seletivo

Se a taxa global de falso aceite é \(F/N_o\), ela pode esconder falha num grupo pequeno. Suponha 90 OOD prefixais sem falso aceite e 10 sufixais, com 8 erros. A taxa agregada é 8%, mas no sufixo é 80%. A política que passa a meta global seria inaceitável para esse estrato.

E-020 exige risco seletivo total \(\le 10\%\), OOD global \(\le 10\%\), e OOD de cada posição \(\le 10\%\) no evento e na sequência. Em evento, adicionalmente, raiz vista e inédita \(\le 10\%\). Quando \(N_o=0\), o estrato não fornece evidência; não declare taxa medida zero. A cobertura exata suportada deve ser ao menos 50% no teste. A grade inclui fallback total porque não arriscar é possível quando falta uma configuração admissível, mas sua cobertura é zero; o risco seletivo fica indefinido.

Treinamos quatro modelos × três sementes (17,29,43), 40 épocas, taxa .2. Os modelos lineares têm pesos zero, a atenção usa inicialização uniforme Xavier e largura seis. A escolha de época e seed é pela menor CE de validação, não por acerto no teste. As grades de calibração de evento são 7 limiares asserted × 55 políticas de evento; a de cadeia usa 11 limiares de produto mais recusa total. Os desempates são especificados no código. Controle sem gate recalibra o mesmo backbone; E-019 usa pesos/políticas congelados. As duas versões não disputam parâmetros ajustados no conjunto final. Registre as diferenças dimensionais e a inicialização.

| Modelo | Seed/época | CE validação | Parâmetros |
|---|---|---:|---:|
| Prefixo | 29/36 | .42395 | 3.512 |
| Global | 43/40 | .135806 | 4.144 |
| Relativo | 43/40 | .11316 | 7.480 |
| Atenção | 17/2 | .35767 | 9.400 |

Observação: o melhor ponto da atenção foi a época 2, não a 40. As outras sementes selecionaram épocas 3 e 4 e CE de validação maior. Isso é indício de dinâmica difícil ou sobreajuste nessa configuração, não prova de que toda arquitetura de atenção falha. Não mudamos taxa ou dimensão depois de observar teste.

### 8. Resultados: a nova informação supera a complexidade

Na calibração, global e relativo aprovaram corretamente 47/48 casos válidos e aceitaram 5/168 OOD; risco 5/52 (9,62%), posição prefixal 5/72 e raiz inédita 5/84. Limiar asserted .65, confiança evento .80, margem .50; cadeia .70, 63/88 suportadas, 0/56 OOD. Atenção calibrada 46/48 válidos, 5/51 risco (9,80%), cadeia sem configuração útil: fallback. Prefixo 24/48 válidos, 0/168 OOD, cadeia fallback. Controle sem gate recusa tudo.

**Teste dos eventos:**

| Modelo | Válidos exatos /72 | Aceitos errados/aceitos | OOD /252 | Prefixo /108 | Interno /72 | Sufixo /72 |
|---|---:|---:|---:|---:|---:|---:|
| E-019 congelado | 72 | 89/161 | 89 | 0 | 19 | 70 |
| Controle recalibrado | 0 | indefinido | 0 | 0 | 0 | 0 |
| Prefixo | 36 | 0/36 | 0 | 0 | 0 | 0 |
| Global | 64 | 0/64 | 0 | 0 | 0 | 0 |
| Relativo | 65 | 0/65 | 0 | 0 | 0 | 0 |
| Atenção | 54 | 7/61 | 7 | 7 | 0 | 0 |

Global e relativo recusam 84/84 OOD de raiz inédita e 168/168 de raiz vista, além de todos os estratos. A atenção aceita 4/84 de raiz inédita e 3/168 de vista. Risco seletivo \(7/61=11,48\%\) viola meta, enquanto OOD agregado \(7/252=2,78\%\) pareceria aprovado. Este exemplo distingue as duas métricas.

As coberturas suportadas global e relativa são 88,89% e 90,28%. Acertaram completamente 31/36 nonetos contrastivos (nove formas por efeito) cada. No subconjunto de 24 afirmados lexicalmente próximos a relatos, global 16/24 (66,67%), relativo 17/24 (70,83%), atenção 6/24 (25%). A diferença de um acerto entre global e relativo não permite declarar superioridade geral. A rede global usa menos parâmetros, logo é uma referência útil de eficiência. A acurácia modal argmax é 275/324 global, 283/324 relativa, 223/324 atenção; a acurácia integrada não é a mesma métrica. Prefixo acerta 220/324 classes modais e E-019 120/324.

**Teste das sequências:**

| Modelo | Trilhas válidas exatas /132 | Risco | OOD /84 |
|---|---:|---:|---:|
| Oráculo de evento | 132 | 0/132 | 0 |
| E-019 congelado | 122 | 20/142 | 20 |
| Controle/prefixo | 0 | indefinido | 0 |
| Global | 107 | 0/107 | 0 |
| Relativo | 107 | 0/107 | 0 |
| Atenção | 0 | indefinido | 0 |

Os dois lineares de segmento inteiro passam nas metas do teste de sequência, com cobertura de trilhas válidas \(107/132=81,06\%\). Seu limiar da cadeia é .70; o diagnóstico evento-only coincide neste teste, mas não prova redundância da cadeia em outras distribuições. Atenção evento-only (não publicado como política de sequência) produziria 99/132 trilhas e 2/84 OOD, 2/101 risco. Remover a recusa aprendida com base nesses números violaria a separação calibração–teste. A atenção não obtém autorização experimental de sequência.

Os 24 casos empilhados foram recusados inclusive pelo controle e E-019. Isso é útil como teste de regressão, não evidência de que a nova camada compreendeu aninhamento. Ocorrem uma ressalva fácil no prefixo e outra no fim; a recusa pode acontecer pela primeira isoladamente.

### 9. O que significam pesos de atenção?

Calculamos para cada caso com marcador a massa de atenção nas posições anotadas do marcador, comparada à massa uniforme \(m/n\). A média de massa em prefixos foi .5692 (uniforme .2227), em internos .7152 (.2546), nos sufixos .7509 (.2546). A rede efetivamente ponderou esses tokens mais do que uma agregação uniforme em média. Mas a atenção ainda falhou o requisito de risco seletivo.

Três distinções fundamentais:
- **Alocação de peso:** vemos quanto cada estado entra na média ponderada.
- **Influência causal:** exige intervenções, por exemplo ablação do token ou da sua representação, com controles e nova avaliação. Estados dependem de vizinhos.
- **Justificação semântica:** requer saber se o marcador tem escopo sobre a proposição correta e explicar a interpretação. Uma média ponderada não entrega essa prova.

Por exemplo, um token pode receber grande \(\alpha_i\) e contribuir pouco para mudança de logit se \(H_i\) estiver próximo de \(u\) na direção relevante, ou se \(V\) anular componentes. O gradiente \(d_i=\alpha_i g^\top(H_i-u)\) formaliza esse ponto. Alta atenção não é sinônimo de alta contribuição causal para toda decisão.

### 10. Auditoria prática

A partir de athenas-zero com PYTHONPATH=src:
~~~sh
python data/event_pt_v4/build_corpus.py
python experiments/train_scope.py
python -m unittest discover -s tests
~~~
A regeneração reproduz os três arquivos de dados; a execução normal verifica os quatro checkpoints e três relatórios byte a byte, sem sobrescrever E-018 ou E-019. Também foi repetido E-019 após extrair a função de revisão compartilhada, reproduzindo seus artefatos. Consulte [relatório](../experiments/results/scope_v1.json), [casos e atenção](../experiments/results/scope_cases_v1.json), [trilhas](../experiments/results/scope_sequences_cases_v1.json). 688/688 testes (28 novos) e 33/33 cenários CLI de global, relativo e atenção.

~~~sh
python -m athenas_zero interpret-scope-state --contract examples/temporal/contract.json --backbone models/event_pt_v2/factored_events_v1.json --checkpoint models/event_pt_v4/relative_scope_v1.json --arity 2 --text "liberou o acesso"
~~~

O exemplo é alias declarado. Para aprender, examine a família de “concedeu a credencial do aquário” e suas variantes no corpus, rode o modelo relativo e o global e compare a saída com o gabarito. O modo de prefixo e o de atenção possuem fallback sem resultados aprendidos; aliases continuam operacionais. Um output de terminal active nesse modo descreve hipótese do contrato, não acesso real.

### 11. Exercícios de cálculo e desenho

**1. Dimensões e custo.** Para \(D=1000,h=8\), atenção pooling com quatro classes tem \(8(1000+6)+4=8052\) parâmetros. Uma rede global linear tem \(4(1000+1)=4004\). Atenção realiza codificação por token e pooling; mesmo com comprimento máximo fixo, não compare apenas o número de parâmetros. Conte também multiplicações por feature ativa e por token, memória de estados necessários à derivada e latência. Não medimos desempenho temporal comparável neste relatório, portanto não atribua velocidade numérica sem medição.

**2. Softmax e derivada.** Considere dois tokens \(H_1=(1,0),H_2=(0,1)\), \(q=0\), \(g=(2,0)\). Pesos uniformes \(\alpha=.5\), \(u=(.5,.5)\). Temos \(d_1=.5(2\cdot.5)=.5\), \(d_2=.5(2\cdot-.5)=-.5\). A query recebe \((.5,-.5)/\sqrt2\). Ao minimizar L, SGD desloca q na direção contrária: diminui score relativo do primeiro token, porque g indicava custo crescente na primeira coordenada. Esse exemplo comprova que pooling uniforme pode aprender a deixar de ser uniforme.

**3. Risco e rejeição.** Suponha \(N_s=72,N_o=252\). Modelo A: 65 aceitos, todos exatos. Modelo B: 61 aceitos, 54 exatos, 7 OOD. OOD de B = 2,78%; risco = 11,48%. Sob meta 10% B falha mesmo sendo menos conservador que o prefixo em cobertura. A possui zero erro amostral, não risco universal zero. OOD estratificado é necessário quando um grupo é pequeno.

**4. Contraexemplo estrutural.** Prove que uma representação de união global não distingue “talvez selou a licença” de “selou a licença talvez”. Agora invente duas expressões com mesmas palavras e escopo lógico distinto, que exijam decisões diferentes. A construção deve ser plausível, com gabarito revisado e não baseada em um modelo. Se a representação também não distinguir sua construção, você encontrou um limite de identificabilidade. Para a representação relativa, procure uma permutação de duas palavras internas que preserva o primeiro e último token. Para pooling, pergunte se os bigramas locais e a query global são suficientes para anexar uma oração de modalidade a um de dois verbos. Não há garantia.

**5. Projeto de pesquisa para a próxima fase.** Defina operadores ASSERT, REPORT, INTEND, POSSIBLE e NEG como estrutura hipotética, cada qual com escopo explícito sobre evento, subexpressão ou outro operador. Use gramática fechada e gabaritos independentes para aninhamento e anexação. Compare um oráculo estrutural com uma representação aprendida que proponha árvore ou spans. Crie pares com palavras de conteúdo próximas a marcadores (“relatório”, “planejamento”) e colocações em que detector ingênuo de palavras falha. Reserve famílias de construções inteiras para teste e separe calibração. Especifique quando a ambiguidade deve resultar em recusa; não declare um estado se a modalidade só se aplica a parte incerta de um enunciado composto.

**Desafio profissional:** escreva um memorando breve defendendo o modelo global como baseline de eficiência, o relativo como melhora numérica limitada e a atenção como hipótese experimental ainda não aprovada. Inclua o que faltaria provar para afirmar compreensão de escopo, e por que a evolução não se mede apenas pelo ganho de acurácia. A capacidade de rejeitar a arquitetura mais sofisticada quando os números não a sustentam é uma habilidade central de engenharia científica.

## Laboratório 0.2.1 — Árvores sintáticas, anexação de operadores e semântica composicional conservadora

### 1. O que está sendo negado?

Considere as descrições explicitamente delimitadas:

- não (relatou que ([liberou o acesso]))
- relatou que (não ([liberou o acesso]))

Ambas contêm os mesmos constituintes, e nenhuma permite tratar a liberação como acontecimento afirmado dentro deste contrato. Contudo, são estruturas logicamente diferentes. Na primeira negamos a proposição de relato; na segunda relatamos uma proposição negada. Confundir os dois não é um detalhe de vocabulário: é confundir o operador com aquilo que ele opera.

Compare agora:

~~~text
relatou que (([liberou o acesso]) depois ([bloqueou o acesso]))
(relatou que ([liberou o acesso])) depois ([bloqueou o acesso])
~~~

Sem os delimitadores, as palavras e sua ordem são idênticas. O primeiro relato tem escopo sobre a sequência completa; no segundo, o bloqueio é um irmão fora do escopo do relato. No primeiro, o estado hipotético de acesso permanece inicial. No segundo, o bloqueio afirmado pode atualizar o estado hipotético. Um detector global de modalidade que apenas encontra “relatou que” não consegue distinguir essas estruturas.

Essa é a razão para sair do rótulo único do segmento e introduzir uma representação hierárquica. **A limitação deliberada:** nesta fase os delimitadores já informam a anexação. O modelo aprendido identificará tipos de marcadores delimitados, não descobrirá a estrutura implícita de uma conversa. A próxima fase deverá propor fronteiras e anexação, com recusa em casos ambíguos.

### 2. Sintaxe formal e árvore abstrata

Uma gramática formal define um conjunto de sequências permitidas. A notação a seguir é uma gramática de pesquisa, não uma descrição exaustiva de português:

~~~text
Expr   ::= "[" Atom "]"
         | Marker "(" Expr ")"
         | "(" Expr ")" "depois" "(" Expr ")"
         | "se" "(" Expr ")" "então" "(" Expr ")"
Marker ::= marcador explicitamente declarado ou proposto
Atom   ::= 1..8 palavras válidas de uma expressão de evento
~~~

O analisador sintático descendente lê um token inicial: colchete seleciona folha, parêntese seleciona sequência binária, “se” seleciona condição, outra sequência de palavras antes de parêntese é a extensão do marcador unário. O marcador inteiro é classificado como um tipo e o operando é analisado recursivamente. Essa gramática evita precedência implícita entre “depois”, “se” e modalidades. Se a entrada não fornece delimitadores ou contém marcadores não reconhecidos, o parser recusa em vez de arbitrar.

Uma árvore sintática abstrata (AST) registra a espécie de nó, os descendentes e o intervalo que ocupa no input normalizado. Um nó folha contém frase de evento; um nó unário contém tipo e marcador; um nó binário contém dois filhos. Por exemplo:

~~~text
THEN
├── REPORT
│   └── EVENT: liberou o acesso
└── EVENT: bloqueou o acesso
~~~

Para a outra interpretação:

~~~text
REPORT
└── THEN
    ├── EVENT: liberou o acesso
    └── EVENT: bloqueou o acesso
~~~

Há quatro operadores unários: NEGATE, REPORT, INTEND, POSSIBLE. A sequência THEN e a condição CONDITION têm dois operandos. A ausência de operador sobre a folha significa evento afirmado para fins do contrato, não afirmação verificada no mundo.

**Spans.** A posição de início é inclusiva, a posição de fim exclusiva, ambas em tokens normalizados, contando colchetes e parênteses. No texto “[liberou o acesso]”, a tokenização resulta em cinco símbolos ( [, liberou, o, acesso, ] ), e o span da folha é [0,5). O nó pai contém o intervalo de cada filho. Esses números não são índices de caracteres no texto original: a normalização e a remoção de espaços podem alterar offsets. Em um produto real de edição de texto seria necessário preservar também um mapeamento para os caracteres originais.

O código impõe 512 caracteres, 128 tokens, 8 níveis de profundidade e 32 nós, além dos limites dos átomos e marcadores (até seis palavras). Isso impede recursão ilimitada em entradas e também na avaliação de árvores construídas externamente. O parser não ignora vírgulas, pontuação inválida ou tokens excedentes: um erro no fim da entrada invalida o todo. Para gramática delimitada, o cursor avança na leitura, e o custo de parsing é linear no número de tokens sob os limites (mais custo dos lookups/resolução), sem busca exponencial de anexações. Essa eficiência decorre de uma restrição explícita da linguagem.

### 3. Semântica de retenção versus lógica proposicional

Na lógica clássica, \(\neg\neg P\equiv P\). Na lógica epistêmica, um operador \(R(P)\) de relato não é igual a \(P\), nem \(\neg R(P)\) é igual a \(R(\neg P)\). O projeto **não implementa a lógica clássica ou epistêmica completa neste laboratório**. Definimos uma semântica operacional menor: os operadores impedem que folhas descendentes sejam aplicadas ao estado hipotético. A negação aqui é retenção do efeito de evento, não atribuição de sua contraditória. Uma condição é representada, mas não verificamos se seu antecedente é verdadeiro. Dupla negação permanece retida conservadoramente. Uma futura semântica formal de verdade ou condições exigirá regras adicionais, independentes do reconhecedor.

Seja \(S\) um mapa finito dos predicados do contrato para os três estados active, inactive, unknown. Para folha \(e=(p,v)\), o efeito de estado hipotético é a função de atualização

\[
T_e(S)=S[p\mapsto v].
\]

Defina \(B\) como a sequência ordenada de bloqueadores ancestrais, ou seja, de operadores que envolvem a folha. O avaliador de uma folha é

\[
F(e,S,B)=
\begin{cases}
T_e(S), & B=\varnothing,\\
S, & B\ne\varnothing.
\end{cases}
\]

A trilha registra \(B\), não apenas o booleano de retenção. Com dois subnós e operador THEN,

\[
F(\operatorname{Then}(u,v),S,B)=F(v,F(u,S,B),B).
\]

Para um operador unário \(U\in\{\operatorname{Neg},\operatorname{Report},\operatorname{Intend},\operatorname{Possible}\}\),

\[
F(U(u),S,B)=F(u,S,B\mathbin{\Vert}[U]),
\]

onde \(\Vert\) significa concatenar, preservando a ordem dos ancestrais. Para condição, ambos os operandos recebem bloqueador Condition, distinguindo os ramos antecedente e consequente, e nenhuma de suas folhas efetiva estado. Não ocorre inferência do consequente a partir do antecedente.

**Propriedade de retenção (demonstração por indução).** Se \(B\ne\varnothing\), toda folha descendente preserva \(S\). Base: segue da definição de F para evento. Passo unário: adicionar um bloqueador não esvazia B, então por hipótese de indução o filho preserva S. Passo binário: no THEN, o primeiro filho preserva S, o segundo recebe o mesmo estado e preserva S; para CONDITION, acrescentamos bloqueadores em ambos os filhos. Logo a árvore inteira preserva S. Essa propriedade não garante que uma árvore seja a interpretação verdadeira de uma frase; garante um comportamento do avaliador sobre uma estrutura aceita.

**Exemplo calculado.** Inicial \(S(access)=active\). Considere
~~~text
(relatou que ([bloqueou o acesso])) depois ([liberou o acesso])
~~~
No primeiro evento, \(B=[report]\), effect=inactive, before=active, after=active, applied=false. No segundo, \(B=[]\), effect=active, before=active, after=active, applied=true. O terminal coincide com o inicial, embora o segundo evento tenha sido efetivado hipoteticamente. Comparar apenas terminais não detecta a diferença entre uma retenção e a aplicação de um evento cuja atribuição já coincide com o estado.

### 4. Vinculação e atomicidade

Antes de compor estados, o avaliador percorre todas as folhas e busca o alias de evento, validando aridade, predicado, palavras e efeito. Nenhum estado é apresentado até completar essa vinculação. Se uma folha for desconhecida, inclusive uma folha dentro de relato ou condição, recusamos toda a interpretação. A árvore com um átomo desconhecido ainda pode ser proposta sintaticamente; estrutura e vínculo são tarefas diferentes.

Suponha “([liberou o acesso]) depois (não ([zzqzx]))”. O primeiro evento é conhecido. O segundo é desconhecido. Mesmo que bloqueadores tornassem sua eventual atualização identidade, não sabemos que evento ele representa e não apresentamos uma resposta parcial. A saída de interpretação recusada tem tree=null, terminal=null, trace vazio. Por outro lado, “(relatou que ([liberou o acesso])) depois ([bloqueou o acesso])” possui duas folhas conhecidas e escopos válidos; reter a primeira e efetivar a segunda é resultado completo da semântica declarada, não uma resposta parcial por falha.

A estrutura e os aliases de operadores ligam-se a uma impressão digital SHA-256 do contrato temporal. A proposta aprendida vincula o hash da gramática de operadores. O hash previne combinações acidentais de versões, mas não comprova que o desenho da gramática é linguisticamente completo ou que o evento aconteceu.

### 5. A proposta aprendida é uma tarefa separada

Na gramática declarada, oito marcadores de treino são explicitamente conhecidos, distribuídos nos quatro tipos. Um marcador desconhecido que aparece antes de parênteses pode receber uma **proposta de tipo** mediante classificador original. Aprendizado ocorre somente quando o parser já tem a fronteira do marcador e seu operando explicitamente delimitado.

Dois classificadores lineares analisam o marcador inteiro. No modo word, o vetor inclui palavras, bigramas adjacentes e primeira palavra. O modo subword acrescenta n-gramas de 2, 3 e 4 caracteres com bordas. As cinco classes são negate, report, intend, possible, unsupported. Unsupported representa fragmentos não pertencentes à taxonomia operacional, não prova de que a frase é semanticamente inválida em todo português. Não ensinamos uma lista de frases para execução, e a tabela de oito aliases declarados é explicitamente separada dos pesos.

Se \(D\) é a quantidade de indicadores, \(W\in\mathbb R^{5\times D}\), \(b\in\mathbb R^5\), \(\phi\) é o vetor binário escalado por \(\sqrt{|A|}^{-1}\) nas chaves conhecidas, então

\[
z=W\phi+b,\qquad
p_k=\frac{\exp(z_k-m)}{\sum_j\exp(z_j-m)},\quad m=\max_j z_j,
\]
\[
L=m+\log\sum_j\exp(z_j-m)-z_t.
\]

Como derivamos no laboratório de modalidade, \(\nabla_zL=p-e_t\), \(\nabla_W L=(p-e_t)\phi^\top\), \(\nabla_bL=p-e_t\). Cinco classes, com \(D=137\) word e \(D=776\) subword, resultam em 690 e 3.885 parâmetros. O aumento da quantidade de features pode explicar parte da diferença, e não temos um controle de capacidade igual. Inicialização zero funciona porque os alvos de cinco classes produzem gradientes distintos; seed varia a ordem de SGD.

A política local exige: alguma evidência lexical conhecida, classe vencedora única e diferente de unsupported, score mínimo e margem mínima. O zero de margem como hiperparâmetro não permite empate: o vencedor ainda deve ser estrito. O checkpoint contém política de árvore adicional: exige produto dos scores dos marcadores aprendidos aceitos acima de limiar, ou fallback de recusa. Um marcador declarado não precisa desse score; nenhuma árvore declarada é recusada pela política de marcador aprendido se for bem formada.

Se uma estrutura contém marcadores aprendidos de scores 0,8 e 0,9, o produto é 0,72. Com limiar 0,60, a política de árvore permite a proposta. Com scores 0,7 e 0,7, o produto é 0,49 e recusa. Esse produto é heurístico para decisões seletivas, não probabilidade derivada de independência nem confiabilidade factual dos eventos. A decisão correta do marcador não prova que o texto livre tem aquela anexação; os parênteses fornecem o escopo.

### 6. Leitura do código

O código principal está em [operator_scope.py](../src/athenas_zero/operator_scope.py):

- OperatorGrammar: aliases de marcador e vínculo ao contrato temporal.
- tokenize_scope e _Parser: delimitação e análise descendente; sem resolução ambígua de precedência.
- ScopeNode: AST imutável com validação local dos tipos de nó, número de filhos, spans e frases; from_object impõe limites globais.
- evaluate_tree: verifica o contrato, vincula todas as folhas, percorre a árvore com bloqueadores ancestrais. interpret_operator_state recusa atomicamente as falhas delimitadas.
- MarkerNet, marker_loss_gradient e train_marker: classificador, perda e derivados, treino esparso e snapshot validação.
- OperatorProposer: valida hash da gramática, resolve primeiro aliases declarados, chama o classificador para os demais, verifica política de árvore e devolve somente proposta estrutural.

A separação de interfaces é real: interpret-operator-state não recebe checkpoint aprendido; propose-operator-tree não recebe aridade, contrato de execução ou estados iniciais. O segundo não devolve terminal/trace. Testar uma árvore proposta com um oráculo de folhas em um script de pesquisa não habilita essa combinação no CLI.

### 7. Desenho experimental sem confundir tarefas

Construímos 135 marcadores distintos por expressão normalizada, em cinco partições. Alguns radicais e palavras aparecem em mais de um split; não afirmamos retenção de raízes inteira. Os marcadores são formulados para a convenção delimitada, e uma sequência de palavras classificada como negate não é universalmente um operador de negação em língua livre.

| Partição de marcador | Total | Válidos |
|---|---:|---:|
| Treino | 50 | 40 |
| Validação | 20 | 16 |
| Calibração de marcador | 20 | 16 |
| Calibração de árvore | 20 | 16 |
| Teste | 25 | 20 |

As árvores são geradas a partir de especificações hierárquicas e seus spans e traços são renderizados independentemente do parser. O gerador usa estruturas verbais conhecidas E-018 para parte das folhas novas, mas nenhum modelo para rotular. As árvores incluem abreviações inválidas, marcadores unsupported, delimitadores faltantes, expressões excedentes, operadores aninhados, anexação de um operador a sequência inteira ou apenas a um irmão e uma folha desconhecida dentro de retenção. A gramática explícita e a semântica hipotética definem o gabarito, não a resposta de uma IA.

| Partição de árvore | Total | Sintaxe válida | Semântica válida com oráculo |
|---|---:|---:|---:|
| Calibração | 256 | 192 | 176 |
| Teste | 320 | 240 | 220 |

Há 100 pares de teste com os mesmos multiconjuntos de palavras e árvores diferentes. Sessenta mantêm inclusive a mesma sequência de palavras quando retiramos os delimitadores; quarenta produzem estados terminais diferentes. Vinte árvores de teste possuem uma folha desconhecida e são aceitas como **sintaxe** pelo oráculo, mas recusadas como semântica. As restantes 80 entradas inválidas são não suportadas pela gramática. Com oráculos, 220 casos são semanticamente interpretáveis e 100 não são.

Suponha duas amostras \(x,y\) com os mesmos indicadores bag (ou a mesma sequência desprovida de delimitadores) e rótulos de árvore \(T_x\ne T_y\). Uma função determinística \(f(\phi(x))\) deve produzir a mesma saída se \(\phi(x)=\phi(y)\); portanto não pode acertar ambas. Essa é uma demonstração de perda de informação: **a falta de delimitadores exige investigação de evidências reais de fronteira ou declaração de ambiguidade**, e não mais treino de um modelo que não enxerga essas pistas. Nós mantivemos os delimitadores no teste E-021. Isso prova a importância do tipo de representação, não que o proponente aprendeu a inserir sinais ausentes.

### 8. Seleção e oráculos independentes

Os classificadores word/subword usam o mesmo treino e 60 épocas, taxa .30, seeds 17/29/43. Melhor CE de validação: word seed17 época60, .300599; subword seed29 época60, .075327. Seus vocabulários são construídos do treino; os outros marcadores não entram. A calibração de marcador usa 55 candidatos, incluindo fallback. A calibração de árvore usa 12 alternativas (11 limiares de produto e fallback), em partição de árvores com marcadores distintos. Escolha maior número de válidos exatos, sujeita a risco seletivo ≤10% e taxa OOD ≤10%, com desempates definidos. No teste, a meta adicional é cobertura válida exata ≥50%. Risco em 0 aceites é indefinido.

Oráculo 1: fornece o tipo correto do marcador (ou recusa não suportado) ao mesmo parser. Se a árvore ainda sair errada, a falha não é da rede de marcador, mas da delimitação/topologia. Oráculo 2: fornece a árvore correta e as folhas anotadas à avaliação determinística. Se o estado/trace sair errado, o erro é da composição/vinculação. Um terceiro diagnóstico fornece árvore correta e folhas reconhecidas pela política local congelada de E-018/E-020. Esse ensaio não usa a política de sequência antiga nem promove reconhecimento aprendido ao modo de estados. A comparação combinada com árvore proposta e folhas congeladas é diagnóstico offline adicional.

O baseline E-020 congelado relativo classifica modalidade de eventos completos, não inclui o tipo negate. Mapeamos raw argmax attributed → report, intention → intend, uncertain → possible, e recusamos asserted; isso é explicitamente um controle diagnóstico de transferência entre tarefas, não um novo modelo calibrado. O baseline de declaração exata usa somente os aliases explicitamente permitidos.

### 9. Resultados medidos

**Calibração local:** word não encontra política útil: 0/16 válidos, 0/4 OOD, risco indefinido; fallback. Subword 15/16 válidos, 0/4 OOD, 0/15 risco, limiares confiança .40 e margem 0 com vencedor estrito. **Calibração de árvore:** word 48/192 árvores declaradas, sem aceites aprendidos por política de marcador; subword 192/192 exatas e 64/64 recusas, produto .60.

**Teste dos marcadores:**

| Modelo | Válidos exatos | Erros/aceitos | OOD aceitos |
|---|---:|---:|---:|
| Declarado | 0/20 | indefinido | 0/5 |
| E-020 transferência argmax | 8/20 | 5/13 | 3/5 |
| Word calibrado | 0/20 | indefinido | 0/5 |
| Subword calibrado | 18/20 | 0/18 | 0/5 |

O argmax isolado word acertou 20/25 classes e o subword 24/25, mas a política seletiva word não teve utilidade sob a calibração. Isso ensina que a capacidade de classificar e a capacidade de oferecer aprovação segura não são equivalentes. O teste tem somente cinco marcadores unsupported; zero falso aceite nesse denominador é evidência pequena, não certeza populacional.

**Teste estrutural completo:**

| Método | Árvores válidas exatas | Erros/aceitos | OOD | Pares completos |
|---|---:|---:|---:|---:|
| Oráculo | 240/240 | 0/240 | 0/80 | 100/100 |
| Declaração exata | 40/240 | 0/40 | 0/80 | 0/100 |
| E-020 argmax | 104/240 | 36/140 | 12/80 | 32/100 |
| Word | 40/240 | 0/40 | 0/80 | 0/100 |
| Subword | 200/240 | 0/200 | 0/80 | 80/100 |
| Subword somente gate local (diagnóstico) | 216/240 | 0/216 | 0/80 | 88/100 |

A versão subword cobre \(200/240=83,33\%\) das árvores válidas exatamente. O limiar de árvore selecionado .60 deixa de aceitar 16 árvores corretas nesse teste. Não retirar o limiar depois de observar o teste: usar o teste para retunar elimina sua função de avaliação. Os resultados preliminares anteriores ao teste e a escolha de calibração ficam registrados.

**Semântica offline — estrutura + folhas + estado e trilha exatos:**

| Combinação | Válidas exatas | OOD aceitos | Com folhas inéditas exatas /88 |
|---|---:|---:|---:|
| Oráculo árvore + oráculo folhas | 220/220 | 0/100 | 88 |
| Oráculo árvore + folhas congeladas | 209/220 | 0/100 | 77 |
| Modo declarado | 12/220 | 0/100 | 0 |
| Word árvore + folhas oráculo | 20/220 | 0/100 | 8 |
| Subword árvore + folhas oráculo | 180/220 | 0/100 | 72 |
| Word árvore + folhas congeladas | 19/220 | 0/100 | 7 |
| Subword árvore + folhas congeladas | 173/220 | 0/100 | 65 |

A dupla combinação subword+folhas congeladas é diagnóstico e não a API de estado publicado. A diferença entre 220/220 no oráculo e 173/220 combinados evidencia perdas de reconhecimento de marcador e de folha antes de compostor. O modo declarado interpreta somente 12/220 porque a maioria dos casos usa marcadores novos e parte usa folhas novas; ele não afirma ter aprendido esses casos. A comparação não mede o domínio livre da língua. As árvores são correlacionadas dentro dos grupos e o número de marcadores independentes é pequeno. As 320 árvores não equivalem a 320 novos marcadores.

### 10. Reproduzir e inspecionar

Na raiz athenas-zero, configure PYTHONPATH=src:
~~~sh
python data/operator_pt_v1/build_corpus.py
python experiments/train_operator_scope.py
python -m unittest discover -s tests
~~~
A regeneração reproduziu três corpora. O treinador reexecutou seis treinos, calibrações e testes e verificou dois checkpoints e dois relatórios exatamente; --write-report regenera somente E-021. 733/733 testes (45 novos) e 28/28 casos CLI. Confira [dados](../data/operator_pt_v1/README.md), [relatório](../experiments/results/operator_scope_v1.json) e [casos](../experiments/results/operator_scope_cases_v1.json).

~~~sh
python -m athenas_zero interpret-operator-state --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --arity 2 --text "relatou que ( ( [ liberou o acesso ] ) depois ( [ bloqueou o acesso ] ) )"
python -m athenas_zero interpret-operator-state --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --arity 2 --text "( relatou que ( [ liberou o acesso ] ) ) depois ( [ bloqueou o acesso ] )"
~~~

Observe tree, blocked_by, applied, before e after. Na segunda expressão, o irmão fora do relato efetiva efeito inactive hipotético. Na primeira, nenhum descendente do relato efetiva efeito. Agora troque o primeiro evento por uma expressão não declarada: a árvore deve ser recusada por semântica, mesmo sob relato.

~~~sh
python -m athenas_zero propose-operator-tree --grammar examples/operators/grammar.json --checkpoint models/operator_pt_v1/subword_operators_v1.json --text "informavam que ( [ liberou o acesso ] )"
~~~

O comando de proposta poderá apresentar a árvore de tipo report se a política aprovar; não emite terminal, trace ou base de fatos. O marcador “informavam que” não faz parte da gramática declarada. O comando de estados recebe texto, não aceita checkpoint de proposta e não aplica esse marcador por aprendizado.

### 11. Exercícios resolvidos e projeto da etapa seguinte

**1. Derivação sintática.** Encontre a árvore de “se (não ([A])) então (relatou que ([B]))”. Raiz CONDITION, filho esquerdo NEGATE(EVENT A), direito REPORT(EVENT B). A trilha de A tem bloqueadores [condition:antecedent, negate], e a de B [condition:consequent, report]. Ambas são retidas por definição; não há inferência de B.

**2. Invariância do estado versus estrutura.** Para \(S(p)=active\), seja \(e\) efeito active. Compare EVENT(e), NEG(EVENT(e)), REPORT(EVENT(e)). Todas produzem \(S(p)=active\). Em EVENT, applied=true e B vazio; nas outras, applied=false e bloqueadores distintos. Uma avaliação apenas do terminal colocaria as três como equivalentes, mas a trilha resolve a distinção operacional.

**3. Classificação de marcador.** Suponha scores \((.1,.45,.15,.20,.10)\) nas classes negate, report, intend, possible, unsupported. O vencedor é report com margem .25. A política subword (.40/margem 0 estrita) aprovaria se houver feature conhecida. Com dois marcadores aceitos de .45 e .9, produto .405, a árvore é recusada pelo limiar .60. Se houvesse um único marcador declarado, ele não participaria do produto. Essa escolha é ranking seletivo, não inferência probabilística da ocorrência.

**4. Métricas em níveis.** Uma árvore tem quatro marcadores aprendidos, três tipos corretos e um tipo errado. A acurácia por marcador é 75%, mas a árvore não é exata. Mesmo que o estado terminal seja igual por coincidência, a proposta de árvore deve contar como erro. A avaliação de árvores e trilhas completas evita recompensar erro estrutural invisível no estado final.

**5. Ambiguidade irredutível.** Retire os delimitadores dos exemplos de anexação da seção 1. Existe uma leitura com o relato abrangendo os dois eventos e outra com o segundo independente. Se não houver pistas suficientes para uma leitura única, nenhum classificador determinístico pode garantir o rótulo certo em ambos os contextos. Uma política responsável pode retornar alternativas ou recusar. Elabore um corpus com casos realmente ambíguos, casos com conectores que fecham escopo e casos em que palavras semelhantes ocorrem dentro de objetos. Anote o conjunto de árvores aceitáveis, não fabrique um único gabarito para a superfície ambígua.

**6. Trilha profissional.** Proponha a arquitetura da próxima etapa: um modelo próprio de rotulagem de fronteiras (por exemplo BIO para marcador/evento/conector e tags auxiliares de escopo, ou chart de spans). Derive a diferença entre perda local de tag e erro de árvore inteira. Implemente um oráculo que fornece fronteiras corretas, mantendo classificador de tipo e composição congelados, e outro que fornece anexação. Compare erro conjunto, calibrando cobertura e risco com partições independentes. Aprendizagem de fronteira é um problema distinto de reconhecer o marcador depois que já sabemos onde começa e termina.

**Desafio de síntese:** faça uma revisão crítica do E-021 em um parecer técnico. Defenda a evidência de aprendizado subword e a correção da semântica declarada dentro da especificação; depois explique por que 200/240 árvores explícitas não equivale a descobrir operadores de português livre. Identifique os 60 pares cuja sequência sem delimitadores é igual e descreva como um sistema de múltiplas hipóteses poderia tratá-los. Não prometa autonomia, verdade factual ou interpretação de discurso real.

## Laboratório 0.2.2 — Fronteiras aprendidas, programação dinâmica e ambiguidade sintática

### 1. Um problema de identificabilidade

No laboratório anterior, cada parêntese era uma instrução explícita de anexação. Retire os delimitadores:

~~~text
relatou que liberou o acesso depois bloqueou o acesso
~~~

Há pelo menos duas leituras na nossa gramática artificial. Defina A como liberou o acesso, B como bloqueou o acesso, R como relato e S como sequência. Então:

- T₁ = R(S(A,B)): o relato governa ambos os eventos.
- T₂ = S(R(A),B): o segundo evento é irmão do relato, não seu descendente.

As árvores são diferentes. Na tarefa explícita anterior, poderiam produzir trilhas hipotéticas diferentes; **nesta tarefa não calculamos trilhas**. As palavras na ordem em que chegaram são idênticas. Uma função determinística f(x) com contradomínio de uma única árvore não pode satisfazer simultaneamente f(x)=T₁ e f(x)=T₂ quando T₁≠T₂. Isso é uma demonstração simples de não identificabilidade nas observações fornecidas. Não há quantidade de treinamento capaz de tornar a informação ausente presente, embora contexto adicional possa resolver casos reais.

Mude, portanto, a tarefa. Seja X o conjunto de textos e 𝒯 o conjunto de árvores admissíveis. O alvo passa a ser G: X → 𝒫(𝒯), o conjunto de todas as árvores admissíveis dentro da especificação. Se G(x)=∅, não há parse autorizado. Se |G(x)|=1, há uma árvore no gabarito. Se |G(x)|>1, há ambiguidade estrutural. Em uma máquina aprendida Ĝ(x), essas cardinalidades são **propostas**: |Ĝ(x)|=1 não demonstra |G(x)|=1.

### 2. Gramáticas e reconhecimento lexical

A gramática do laboratório não é uma descrição completa do português. Em metanotação:

~~~text
E → evento
E → marcador E
E → E depois E
E → se E então E
marcador ∈ {negação, relato, intenção, possibilidade}
~~~

O lado esquerdo E é um não terminal: categoria que admite expansão. Os conectores são palavras reservadas, terminais. Um evento ou marcador pode possuir diversas palavras e é uma unidade lexical proposta. Não adotamos precedência arbitrária entre prefixo e sequência. A gramática é propositalmente ambígua: um texto pode ter mais de uma derivação. Não se estuda aqui anáfora, flexão verbal completa, classes abertas, pontuação, elipse ou ordem livre.

Se x=(x₀,...,xₙ₋₁) é a sequência normalizada, span [i,j) significa xᵢ,...,xⱼ₋₁. O comprimento é j−i. O fim exclusivo permite concatenar [i,k) e [k,j) sem duplicar o token na fronteira. Delimitadores foram removidos; agora um nó unário pai e seu filho podem ter a mesma extremidade direita. Em E-021 isso não ocorria porque o fechamento delimitava o pai. Por isso o tipo FlatNode é separado da AST explícita; não forçamos invariantes incompatíveis só para reutilizar código.

Reconhecemos spans com até oito palavras, sem atravessar conector. Marcadores têm limite seis. A cada span atribuímos uma hipótese entre evento, negar, relatar, intencionar, possibilidade e rejeitar. Aliases declarados ganham prioridade; a classificação aprendida dos demais não resolve o predicado, efeito ou aridade.

### 3. O classificador é uma regressão multinomial esparsa

Seja F o vocabulário de características construído apenas no treino. Para um span u, considere o conjunto A(u) de índices ativos: comprimento, primeira e última palavra, palavras e bigramas. A versão subword acrescenta n-gramas de caracteres de ordem 2, 3 e 4 com bordas e informação de posição dentro do span. Isso é diferente de tokenização BPE e não utiliza um modelo externo. A codificação não aprende a partir do contexto exterior da frase.

Defina o vetor v(u) de dimensão |F|:

\[
v_j(u)=\begin{cases}|A(u)|^{-1/2},&j\in A(u),\cr 0,&\text{caso contrário.}\end{cases}
\]

Se A é vazio, v=0. Se A não é vazio, a norma euclidiana é 1, pois a soma dos quadrados é |A|/|A|. Reconhecer somente a característica de comprimento não basta como evidência lexical; o código exige uma característica adicional ativa. Para seis classes, W∈ℝ^(6×|F|), b∈ℝ⁶:

\[
z=Wv+b,\qquad p_c=\frac{e^{z_c-m}}{\sum_r e^{z_r-m}},\quad m=\max_r z_r.
\]

Subtrair m evita estouro de exponenciais e não altera o quociente, pois multiplica numerador e denominador por exp(−m). A perda de uma amostra com classe y é

\[
L=-\log p_y=\log\sum_r e^{z_r}-z_y.
\]

Para derivar, observe que ∂log(S)/∂z_c = (1/S) e^{z_c}=p_c. Logo

\[
\frac{\partial L}{\partial z_c}=p_c-\mathbf 1_{c=y},\qquad
\frac{\partial L}{\partial W_{cj}}=(p_c-\mathbf 1_{c=y})v_j,\qquad
\frac{\partial L}{\partial b_c}=p_c-\mathbf 1_{c=y}.
\]

A atualização de descida estocástica é θ←θ−η∇L. Como v é esparso, somente pesos de características ativas mudam, além dos vieses. No arquivo implicit_scope.py, span_loss_gradient permite conferir derivadas analíticas; train_spans faz as atualizações sem calcular a matriz densa de gradientes. Testamos diferenças finitas centradas em 24 parâmetros de uma rede pequena. Declare uma classe ausente no treino e o treinamento deve recusá-la; sem exemplos de um rótulo não poderíamos medir honestamente seu aprendizado.

#### Por que o conjunto de negativos é importante?

Para um texto de n palavras, há n(n+1)/2 spans sem limite. Com limite l, há no máximo n·l spans antes da exclusão dos que atravessam conectores. A maioria não corresponde a constituintes. Se todos fossem usados com peso igual, a perda poderia ser dominada por rejeição. Nesta experiência preservamos os negativos únicos e reamostramos positivos de baixa frequência deterministicamente. Isso modifica a distribuição de treino; softmax não é probabilidade calibrada de correção no mundo. A validação permanece sem reamostragem. Uma forma positiva pode ser candidata não anotada em outro contexto; o classificador sem contexto não tem como distinguir esses usos. A regra de anotação lexical a considera positiva na partição em que foi reconhecida. É uma limitação intencional, não garantia de segmentação perfeita.

### 4. Do vetor de probabilidades à lattice lexical

O conjunto de rótulos de um span é uma relação ℒ(i,j). No modo declarado, ℒ recebe papéis exatos conhecidos. Caso contrário, p tem argmax c*, segundo maior escore p₂, margem p_{c*}−p₂; se houver evidência lexical, se c* não for rejeição e confiança/margem passarem os limiares, ℒ={c*}. Empates são recusados. Se não, ℒ=∅. Alguns spans se sobrepõem: não adotamos segmentação gulosa pelo maior prefixo. A mesma entrada pode dar distintas sequências de spans. A lattice é uma representação de possíveis constituintes, e não uma lista de tokens definitivamente classificados.

Aqui está uma sutileza: o modelo usa somente o melhor rótulo por span não declarado; portanto a lattice não inclui todos os rótulos plausíveis de acordo com sua distribuição. A floresta que vem a seguir é completa **condicionalmente à lattice construída**, não à verdadeira língua. Na próxima fase, compararemos com múltiplos rótulos viáveis e informação contextual. Não confunda esta hipótese de engenharia com uma solução já implementada.

### 5. Programação dinâmica para uma floresta de árvores

Suponha n palavras e uma tabela triangular C[i,j] de conjuntos de árvores que cobrem exatamente [i,j). Para construir a célula em ordem de comprimento crescente, unimos quatro conjuntos:

1. Se event∈ℒ(i,j), acrescente a folha event(i,j).
2. Para cada k com i<k<j e m∈ℒ(i,k) que seja operador, acrescente m(i,j,t) para cada t∈C[k,j].
3. Para cada k interno com xₖ=depois, combine todo a∈C[i,k] e b∈C[k+1,j], formando then(i,j,a,b).
4. Se xᵢ=se e xₖ=então, combine a∈C[i+1,k] com b∈C[k+1,j], formando condition(i,j,a,b).

Não existe produção que gere intervalo vazio; todo filho de produção tem intervalo estritamente menor que o pai. Obtém-se C[0,n] após preencher a tabela. A palavra chart é usada em análise sintática para a tabela de constituintes por intervalos. Aqui guardamos árvores explícitas deduplicadas por assinaturas, não uma floresta compartilhada compacta.

**Correção (solidez e completude relativa):** indução sobre o comprimento L. Para L=1, só pode haver uma folha autorizada, pois regras com operadores/conectores precisam de filhos não vazios. Assuma que todas as células menores são exatamente as árvores deriváveis segundo ℒ. Uma árvore inserida na célula de comprimento L resulta de uma produção válida e filhos válidos por hipótese de indução, portanto é derivável. No sentido inverso, toda árvore derivável de comprimento L tem uma produção na raiz entre as quatro acima; seus filhos têm comprimento menor e estão nas células correspondentes pela hipótese de indução. A recorrência visita esse corte e combina esses filhos; a assinatura evita duplicação sem remover estruturas distintas. Concluímos C correto **quando a busca termina sem exceder os limites**. Se um limite for excedido, o sistema não entrega subconjunto como se fosse floresta completa.

### 6. Cálculo manual: ambiguidade a partir de uma única superfície

Considere tokens normalizados:

| Índice | Palavra |
|---:|---|
| 0 | relatou |
| 1 | que |
| 2 | liberou |
| 3 | o |
| 4 | acesso |
| 5 | depois |
| 6 | bloqueou |
| 7 | o |
| 8 | acesso |

Aliases fornecem ℒ(0,2)={report}, ℒ(2,5)={event}, ℒ(6,9)={event}. C[2,5] e C[6,9] têm uma folha cada. C[0,5] tem R(A); C[2,9] tem S(A,B). Na célula C[0,9] aparecem R(S(A,B)) via regra 2 e S(R(A),B) via regra 3. Ambos cobrem o texto todo. O comando novo devolve ambiguous e as duas árvores; não escolhe qual é “mais provável”. O marcador está entre 0 e 2 tanto em R(A) como em R(S(A,B)); é a anexação que muda.

Você pode reproduzir:
~~~bash
export PYTHONPATH=src
python -m athenas_zero propose-implicit-tree --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/implicit_pt_v1/subword_spans_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~

Compare com a árvore explícita 0.2.1: os dois textos delimitados são distinguidos, e não há inferência de fatos. Agora execute sem delimitadores “não relatou que liberou o acesso” e “relatou que não liberou o acesso”: ordem do prefixo altera a raiz. No modo plano, a gramática só retorna propostas; nem sequer aceita aridade ou estado inicial.

### 7. Complexidade, números de Catalan e limites

Uma sequência de k folhas idênticas separadas por “depois”, sem convenção de associatividade, pode ser parentetizada de C_{k−1} modos, onde C₀=1 e

\[
C_m=\sum_{r=0}^{m-1}C_r C_{m-1-r}=\frac{1}{m+1}{2m\choose m}.
\]

Três folhas admitem duas associações; quatro, cinco; cinco, quatorze; seis, quarenta e duas. A relação surge do corte na raiz: cada filho tem um número independente de associações, daí o produto; soma-se sobre todos os cortes. Essa contagem não é um defeito do parser: é uma propriedade combinatória da gramática. Com n palavras e até K árvores em cada célula, a busca de combinações binárias tem teto de ordem O(n³K²), além da classificação de spans e custos de armazenar/serializar árvores. A memória tem O(n²K) referências de raízes, sem contar seus descendentes e assinaturas. Não é um algoritmo linear, nem garantia realista de custo para texto arbitrário; por isso 40 palavras, 24 alternativas por célula e 60.000 adições de nós. Se a ambiguidade explodir, não mostramos apenas as 24 primeiras. Recusamos atomicamente. O número de operações reportado conta adições tentadas, não tempo de CPU nem todas as instruções. Testes geram sequências de quatro e cinco folhas e verificam o estouro em seis.

Uma alternativa para fase futura é floresta compartilhada (packed parse forest): representar o mesmo constituinte uma vez e suas derivações como arestas alternativas. Pode reduzir duplicação, mas não elimina o problema de enumerar todas as árvores completas. Também poderíamos ordenar hipóteses com uma distribuição estrutural treinada; isso não autorizaria descartar as demais silenciosamente.

### 8. Avaliar conjuntos e não apenas acurácia de classe

Se G e Ĝ são gold e predição, a igualdade exata exige G=Ĝ. Produzir uma árvore correta de três admissíveis não é sucesso do conjunto, como produzir uma espúria a mais também não. Se G≠∅ e Ĝ=∅, há recusa e perda de cobertura. Se G=∅ e Ĝ≠∅, há falsa aceitação OOD. Se |G|>1 e |Ĝ|=1, há falsa unicidade, mesmo que o único elemento esteja correto.

Defina:
- Cobertura exata válida = número de conjuntos válidos recuperados exatamente / número de casos válidos.
- Risco de conjunto = número de conjuntos não vazios incorretos / número de conjuntos não vazios emitidos. Denominador zero implica risco indefinido, não zero.
- Falsa unicidade = gold ambíguo e retorno unitário / todos os golds ambíguos.
- OOD = fora do domínio com algum candidato / todos fora do domínio.

Uma política que recusa tudo reduz aceitação OOD, mas não resolve nenhuma entrada válida. Portanto avalie risco, cobertura e falsa unicidade conjuntamente. O oráculo que recebe spans e papéis corretos é necessário para distinguir defeito do chart de falha do modelo lexical. Não faz parte da CLI pública e não deve ser comparado como modelo autônomo.

### 9. Experimento E-022 e leitura crítica

992 sentenças sintéticas: treino 346, validação 178, calibração 178, teste 290. Casos agrupados reutilizam formas de eventos E-018 e marcadores E-021 em partições históricas disjuntas para treino novo, além dos controles declarados. Não são 992 observações independentes; os exemplos têm padrões repetidos conhecidos. Cada gold de alternativas é render de estruturas de referência, não gerado pelo parser. A validação escolhe pesos por entropia cruzada; calibração separada ajusta confiança e margem (25 políticas); teste somente após seleção. O treino tem 5.334 instâncias de spans após balanceamento determinístico, e 2.774 formas únicas. Word 4.578 parâmetros e subword 37.614; ambos seed 29, época 13, escolhidos entre dois seeds com 14 épocas. Política calibrada confiança 0,5 e margem 0 com empate recusado.

| Método | Únicos exatos (126) | Ambíguos exatos (84) | Cobertura válida | Risco | OOD | Falsa unicidade |
|---|---:|---:|---:|---:|---:|---:|
| Oráculo | 126 | 84 | 210/210 | 0/210 | 0/80 | 0/84 |
| Declarado | 6 | 4 | 10/210 | 0/10 | 0/80 | 0/84 |
| Word | 66 | 43 | 109/210 | 17/126 | 0/80 | 1/84 |
| Subword | 78 | 50 | 128/210 | 10/138 | 0/80 | 1/84 |

Subword passa as metas sintéticas (cobertura exata 60,95%, risco 7,25%, OOD 0%, falsa unicidade 1,19%); word falha risco 13,49% >10%. Subword na calibração tinha somente 40/130 cobertura e risco 1/41. A variação é evidência de dependência do conjunto e não autoriza garantia. O teste de fronteiras anotadas recupera 466/500 eventos no subword, mas só 9/45 marcadores de intenção e 18/45 de possibilidade. Repare que a arquitetura sintática não corrige por si só reconhecimento lexical insuficiente.

No caso test_14_wide_or_narrow (“ambicionou cancelou a reserva do arquivo depois restaurou a marcação do almoxarifado”), as duas estruturas intencionais deveriam estar presentes. O reconhecedor absorveu ambicionou como parte da folha de evento na primeira metade e retornou somente uma sequência de eventos. A política anunciou uma proposta única, errada. Este é um problema especialmente perigoso quando se pretende associar linguagem a efeitos; por isso o comando não produz estado. Falsa unicidade observada é uma razão técnica para pesquisar contexto e lattices multi-rótulo, não para reexecutar o treino até esse exemplo ficar certo. O teste congelado agora faz parte do histórico; não é novo conjunto de validação.

### 10. Exercícios e prova de domínio

1. **Matemática discreta:** derive C₀ até C₅ pela recorrência, justificando o produto e a soma. Use uma sequência de quatro eventos conhecidos para comparar à saída do parser. Por que uma árvore binária ordenada com quatro folhas tem cinco associações?
2. **Representação:** escreva os spans de “se liberou o acesso então bloqueou o acesso depois revogou a entrada”. Mostre as duas possíveis raízes. Construa manualmente a célula final a partir das menores. Repita com “se liberou o acesso depois bloqueou o acesso então revogou a entrada”.
3. **Cálculo:** para p=(0,4;0,2;0,1;0,1;0,1;0,1), alvo segunda classe e dois atributos ativos, calcule gradientes das duas entradas de cada linha de W e dos seis vieses. Calcule a atualização com η=0,2. Explique o sinal do gradiente, não apenas a fórmula.
4. **Computação:** implemente um chart didático em papel ou Python, apenas para A depois B depois C, sem chamar o núcleo. Prove por indução que todo filho ocupa intervalo menor. Demonstre por que armazenar apenas a primeira árvore por célula oculta ambiguidades.
5. **Engenharia experimental:** leia os dois casos de falsa unicidade no relatório (um por modelo, mesma entrada). Calcule taxa de recuperação de intenção e de evento. Discuta como um classificador contextual poderia diferenciar marcador de primeira palavra de evento sem usar gold de teste no treino. Proponha treino/validação/calibração/teste por famílias sem vazamento.
6. **Rigor:** se um sistema retorna 80 conjuntos exatos entre 100 válidos, 10 conjuntos incorretos não vazios, 10 recusas, e 5 candidatos OOD entre 50 inválidos, calcule cobertura, risco de conjunto e OOD. A falsa unicidade pode ser obtida desses totais? Justifique por que faltam distribuições por cardinalidade.
7. **Desafio de projeto:** projete lattice que mantenha mais de uma classe para span incerto, com limite de cardinalidade e política de recusa. Apresente um caso em que isso recupera a árvore perdida e outro em que aumenta conjuntos espúrios. Defina uma avaliação que não confunda maior cobertura com melhor risco.

**Competência esperada:** conseguir derivar gradientes, provar a recorrência, interpretar uma floresta de árvores, distinguir ambiguidade de incerteza lexical e justificar a separação da proposta de qualquer execução. O objetivo é compreender por que a Athenas pode errar mesmo quando todos os testes unitários do chart passam.

## Laboratório 0.2.3 — Contexto de fronteira, alvos distribuídos e lattice multi-rótulo

### 1. Da classificação de um segmento à incerteza de classificação

Na versão 0.2.2, um classificador atribuía no máximo um papel lexical a um span desconhecido. No teste, “ambicionou cancelou a reserva do arquivo depois restaurou a marcação do almoxarifado” foi reconhecido com uma folha grande na primeira metade, absorvendo o marcador. Uma árvore sobrevivente parecia única justamente porque outras tinham desaparecido antes da busca. Isto é uma falsa unicidade. Não é solucionável ordenando as árvores restantes: a alternativa perdida já não está no espaço de busca.

Vamos distinguir três problemas:

1. **Fronteira:** quais palavras pertencem ao constituinte? Um intervalo longo pode representar um átomo, ou decompor-se em marcador e evento.
2. **Papel:** para o mesmo intervalo, que tipo de constituinte é plausível? Um relato de conjectura pode ser operacionalmente marcado como relato ou possibilidade.
3. **Anexação:** como os constituintes combinam-se nas árvores? Mesmo com fronteiras e papéis conhecidos, uma sequência pode ser interna ou externa ao escopo de um operador.

A relação lexical ℒ(i,j) agora é um subconjunto dos cinco papéis válidos. Em um mesmo intervalo podem restar múltiplas classes. Uma lattice lexical é o conjunto desses intervalos e possibilidades, que podem sobrepor-se. A gramática de E-022 recebe essa relação, enumera árvores completas e recusa se o limite for excedido. Não é a gramática que decide qual relato é verdadeiro. O modelo nem é autorizado a interpretar estados.

### 2. Contexto exterior: quais informações a máquina observa?

Considere, de maneira didática, “idealizava a revisão do arquivo” e “idealizava cancelou o cadastro no arquivo”. No nosso corpus artificial, a primeira pode ser uma descrição lexical de uma atividade planejada, a segunda um marcador de intenção seguido por uma descrição de evento. O mesmo intervalo da primeira palavra tem observações internas idênticas, porém vizinhos diferentes. Uma função de palavras internas f(u) devolve a mesma distribuição para o mesmo u; ela não consegue distinguir esses dois contextos, mesmo que tenha parâmetros ilimitados. Se a decisão depende do vizinho, precisamos ampliar a entrada.

Para a sequência x=(x₀,...,xₙ₋₁), tomamos o intervalo [i,j), até duas palavras imediatamente anteriores e duas posteriores. Seja

\[
\phi(x,i,j)=\big(\phi_{\mathrm{lex}}(x_{i:j}),\phi_{\mathrm{ctx}}(x,i,j)\big).
\]

Na implementação, essas não são matrizes densas concatenadas, mas um conjunto de chaves esparsas. As características lexicais compartilhadas são comprimento, palavras, bigramas e n-gramas subword de ordem 2/3/4, com posição interna. Para as externas, adicionamos palavra adjacente e distância, indicação de conector, borda, n-gramas 2/3 e pares de fronteira. Posição start/end/inside/whole. Os modos local e context usam a mesma quota lexical de até 3.400; context tem quota adicional de 1.800 chaves. Selecionamos por frequência **apenas no treino** ordenada deterministicamente. Vocabulário da validação ou teste não influencia essa seleção.

Não confunda com representação contextual global de Transformer. A janela de dois vizinhos não observa palavras distantes. Duas frases cuja observação interna e janela sejam iguais têm features iguais, mesmo que a interpretação exija contexto exterior mais longo. Palavras fora da janela não alteram as features, propriedade verificada em teste. Informação exclusivamente contextual ou de comprimento não licencia o span: é preciso ao menos uma feature lexical ativa. Essa é uma decisão conservadora, não garantia de ausência de falso positivo.

### 3. Distribuição-alvo em vez de rótulo escolhido arbitrariamente

Definimos seis classes: evento, negação, relato, intenção, possibilidade e rejeição. Para um candidato com conjunto de papéis positivos S, definimos:

\[
q_r=\begin{cases}|S|^{-1},&r\in S,\\0,&r\notin S.\end{cases}
\]

Quando nenhum papel é anotado, S={reject}. Rejeição não é simultaneamente alvo positivo de outra classe. Se o segmento de conjectura está anotado com relato e possibilidade, q_relato=q_possibilidade=1/2, todos os demais zero. Isso é uma distribuição de supervisão artificial uniforme; não estamos estimando a frequência de interpretações humanas. A uniformidade não impõe que as duas leituras sejam equiprováveis no mundo.

Para o vetor esparso normalizado v, logits z=Wv+b e softmax p_r, use a perda:

\[
L(q,p)=-\sum_r q_r\log p_r=\log\sum_r e^{z_r}-\sum_rq_rz_r,
\]

porque Σq_r=1. A derivada por logit é p_r−q_r, logo

\[
\frac{\partial L}{\partial W_{rk}}=(p_r-q_r)v_k,
\qquad
\frac{\partial L}{\partial b_r}=p_r-q_r.
\]

Daí decorre a implementação de context_loss_gradient e o SGD manual de train_context. Se a rede tem 6 classes e 4 features, são 24 pesos mais 6 vieses: 30 parâmetros. As diferenças finitas centradas verificam todos esses 30 gradientes no teste para alvo duplo. Se q é one-hot, recuperamos exatamente a derivação anterior. Quando há mais de um papel, a perda não exige concentrar toda a massa em um arbitrariamente.

**Interpretação pela teoria da informação:** H(q,p)=H(q)+D_KL(q||p). Para qualquer distribuição p com suporte contendo o de q, D_KL≥0. Logo se p pudesse ser ajustada livremente em todo o simplex, a mínima CE seria atingida por p=q. Uma softmax finita produz p estritamente positivo; zeros de q são aproximados, não atingidos exatamente por logits finitos. Em modelo compartilhado sobre muitos spans, não há garantia de alcançar esse ótimo simultaneamente em todas as ocorrências.

**Exemplo numérico.** Ordem das classes [event, negate, report, intend, possible, reject], p=(.10,.05,.40,.05,.30,.10), alvo q=(0,0,.5,0,.5,0). Gradiente de logits = (.10,.05,−.10,.05,−.20,.10), cuja soma é zero. Se duas features ativas normalizam-se por 1/√2, cada peso ativo de report recebe −.10/√2; com taxa .2, o peso aumenta em .02/√2. O peso de possible aumenta em .04/√2. Os de evento e reject diminuem. A soma zero mostra invariância a deslocamento comum aditivo dos logits. O algoritmo não necessita decorar a fórmula: ela vem da derivada de log-sum-exp.

### 4. Candidatos, supervisão e desbalanceamento

Construímos um candidato para cada intervalo de até oito palavras, sem atravessar conector reservado. A anotação de uma superfície é a união dos papéis e spans presentes em **todas** as árvores explicitamente construídas pelo autor. As ocorrências não anotadas são rejeição. No E-022 a anotação era lexical global da forma; aqui a unidade é ocorrência, incluindo seu contexto. Um marcador positivo numa posição pode não ser positivo em outra ocorrência. O modelo local que não observa exterior tem acesso à mesma informação lexical, mas não consegue distinguir as ocorrências pelo contexto.

Treino E-023 contém 502 candidatos positivos (24 com dois papéis), 6.669 negativos. Mantemos todos os positivos e amostramos 1.004 negativos com semente fixa 17. Essa amostragem limita custo e evita dominância absoluta de rejeição; mas altera a distribuição de classes. A validação usa 338 positivas e 4.647 negativas sem amostragem. Probabilidades da softmax não são automaticamente calibradas para decisão de árvore. O treino usa dois modos, duas sementes candidatas e 12 épocas; seleção por menor CE de validação. A prioridade de aliases declarados é uma restrição de engenharia que não foi aprendida.

### 5. Da distribuição à lattice: seleção relativa e contra rejeição

Se p é uma distribuição sobre as seis classes, defina h=max_{r≠reject}p_r. O operador de lattice aceita cada papel válido r quando, em conjunto:

- p_r ≥ a (mínimo absoluto);
- h−p_r ≤ δ (folga relativa ao melhor);
- p_r > p_reject e p_r−p_reject ≥ m (margem contra rejeição);
- existe evidência lexical, o papel atende aos limites do tipo e a política não é somente declarada.

No modo single exigimos ainda um único argmax não rejeição. No modo multi, empate entre papéis não rejeição não é automaticamente erro: ambos podem ser admitidos. Aliases declarados têm prioridade exata. O chart recebe a relação aceita e produz a floresta; não há combinação probabilística de scores de árvores, nem escolha de hipótese por ordem alfabética ou frequência.

Exemplo: p_report=.45, p_possible=.40, p_reject=.15, restantes zero. Com a=.25, δ=.15, m=0, ambos os papéis são admitidos. Single retém report. Com δ=.04, possibility é removido porque .05>.04. O modelo não pode declarar que a alternativa não existe apenas porque se tornou inaceitável pelo limiar. O campo multi_role_spans mostra os intervalos com múltiplos rótulos sobreviventes; não afirma que todos participem de alguma árvore completa.

### 6. Monotonicidade da busca, não da qualidade

Se uma lattice L₁ é subconjunto de L₂ (cada papel de cada span em L₁ está presente em L₂), as árvores geradas pelo mesmo chart sem estouro de limites satisfazem T(L₁)⊆T(L₂). Prove por indução no comprimento do intervalo: uma folha aceita por L₁ continua aceita em L₂; cada combinação de filhos previamente derivável continua derivável porque os filhos permanecem no chart. A propriedade é relativa à mesma gramática, aos mesmos tokens e à ausência de recusa de orçamento.

Mas igualdade com o gold não é monotônica. Se G={A,B}:
- T(L₁)={A} é incompleto (falsa unicidade);
- T(L₂)={A,B} é correto;
- T(L₃)={A,B,C} contém todo gold, mas ainda está errado em igualdade exata.

Assim, aumentar a lattice pode reduzir falsas unicidades e ao mesmo tempo aumentar conjuntos espúrios. Diminuí-la pode melhorar precisão ao custo de omitir leituras importantes. Em caso de estouro de limite, recusamos toda a floresta: a monotonicidade conjuntista não implica monotonicidade de saída quando há um orçamento computacional. A construção de L é exatamente onde E-023 atua; o algoritmo de chart E-022 permanece inalterado, para separar mudanças experimentais.

Existe uma sutileza sobre alternativas de **fronteira**, mesmo quando há apenas um papel por span. Uma frase "conjecturou que autorizou a passagem no farol" pode ter, na gramática artificial, uma descrição atômica de registro de relato ou um operador de relato/possibilidade com evento filho, dependendo do gabarito. A hipótese de átomo longo é distinta da hipótese de papéis múltiplos num span curto. Precisamos avaliar separadamente essas dimensões. Não devemos concluir que resolver ambiguidade de papel resolve fronteiras.

### 7. Separação experimental e metas decididas antes do teste

Corpus: 768 sentenças, 219 treino, 147 validação, 147 calibração, 255 teste. Grupos construídos com descrições e marcadores disjuntos de cada partição, except controles conhecidos. Os golds de conjunto vêm de especificações e renderização independente; o oráculo recebe os spans/papéis corretos e deve recuperar todos os conjuntos. Não é avaliação de linguagem natural: nomes e variantes podem soar artificiais. As ambiguidades duplas de conjectura são convenções operacionais. As superfícies por família são correlacionadas. Teste contém 98 únicos, 109 ambíguos, 48 inválidos e 36 casos de topologias de condição/prefixo reservadas exclusivamente a ele.

Local tem 2.768 features, 16.614 parâmetros e validação CE aproximada .073510; contextual 4.568, 27.414 e CE .049854. Ambos seed 29, época 12, entre seeds 17 e 29. A comparação de duas arquiteturas mostra perda local menor com contexto, mas a tarefa final é outra: conjuntos.

Em calibração, a grade single tem 15 políticas e multi tem 57, incluindo somente declarado. As restrições são risco de conjunto ≤10%, falsa unicidade ≤10%, retorno OOD ≤10%; maximização de cobertura exata entre as factíveis. O critério adicional em teste é cobertura ≥50%. Nenhuma configuração aprendida respeitou simultaneamente os tetos; as quatro políticas selecionadas desabilitam fallback aprendido e aceitam só aliases declarados. Isso é uma decisão experimental legítima, não falha silenciosa do código. Um sistema que recusa entradas desconhecidas não resolve a tarefa aprendida, mesmo que tenha 0% de risco sobre poucos controles.

| Teste | Conjuntos válidos exatos /207 | Risco | OOD | Falsa unicidade |
|---|---:|---:|---:|---:|
| Oráculo spans e tipos | 207 | 0/207 | 0/48 | 0/109 |
| E-022 congelado | 11 | 7/18 | 0/48 | 2/109 |
| Quatro políticas E-023 selecionadas (declarado) | 3 | 0/3 | 0/48 | 0/109 |

É incorreto afirmar que a nova versão "melhorou para 0% de falsas unicidades" omitindo que devolveu apenas três conjuntos. A avaliação é seletiva: risco condicional e cobertura têm relação crítica. Meta de cobertura não satisfeita. Mantemos os pesos para investigação posterior, com a política aprendida desabilitada.

### 8. Diagnósticos após a falha de calibração: aprender sem manipular teste

Como análise retrospectiva, sem alterar o modo publicado, escolhemos da grade a configuração com maior cobertura exata na calibração mesmo que viole risco. Avaliamos esses quatro diagnósticos no teste para caracterizar a falha. Isso é **exploratório**, não uma confirmação independente da política, nem um checkpoint recomendado, e não retreina a rede ou altera a seleção original.

| Hipótese diagnóstica | Válidos exatos /207 | Ambíguos exatos /109 | Falsa unicidade /109 | Risco de conjunto |
|---|---:|---:|---:|---:|
| Local single | 100 | 24 | 24 | 48/148 |
| Local multi | 118 | 48 | 12 | 30/148 |
| Contexto single | 142 | 47 | 20 | 44/186 |
| Contexto multi | 154 | 68 | 11 | 29/183 |

Os quatro têm 0/48 OOD. Contexto multi, 74,40% válidos exatos, tem risco 15,85% e falsa unicidade 10,09%; não passou nem no diagnóstico testado. Na calibração recupera 96/115, risco 17/113=15,04% e falsa unicidade 7/57=12,28%, já inviável. Os limiares escolhidos diferem entre estratégias; portanto o contraste não isola causalmente apenas arquitetura ou apenas cardinalidade. O conjunto de dados agrupa exemplos, logo não se deve tratar as frequências como ensaio de observações independentes.

O diagnóstico multi recuperou 24/24 dual_role (local e contextual), enquanto single recuperou 0/24. Por quê? O gold contém duas classes de operador no mesmo intervalo. Nenhuma previsão single aprendida pode incluir ambos no mesmo span, por construção. Em contraste, o grupo lexical de átomo vs operador tem contexto multi 13/24, contexto single 16/24; as 11 falsas unicidades de contexto multi pertencem a essa família. O mesmo ganho na diversidade de rótulos não recuperou a folha longa faltante. Topologias novas: 18/36 contexto (single ou multi), 12/36 local. Contexto multi recupera os 24 spans dual-role anotados, 597 de 634 spans totais, inclui o conjunto gold em 172/207, mas igualdade exata em 154/207. A diferença são conjuntos com árvores adicionais. Em diagnóstico otimista, remover spans não-gold dá 169 conjuntos exatos; substituir os papéis no cruzamento de limites recuperados e gold dá 172. Nenhuma dessas intervenções é implementada em produção, elas têm acesso a informações que não estarão disponíveis ao usuário.

### 9. Implicação de engenharia e continuidade

Há uma diferença entre implementar uma capacidade algorítmica (manter vários rótulos, enumerar árvores) e demonstrar que o modelo aprendeu a exercê-la sob as metas operacionais. A primeira foi verificada por testes e oráculo; a segunda não passou. O próximo laboratório deve explorar uma perda ou revisão estruturada para aprender a **cobertura de conjunto** e rejeitar extras, não otimizar apenas CE local. Pode-se construir um conjunto inicial de candidatos e aprender a identificar spans extras, hipóteses faltantes ou custo de uma intervenção estrutural. Quaisquer novos critérios devem ser registrados antes de um teste com novas famílias. O sistema deverá explicitar que não consegue determinar a leitura, quando necessário, em vez de produzir certeza falsa. Nenhuma proposta aprendida se converte automaticamente em estado.

### 10. Exercícios de compreensão, cálculo e pesquisa

1. **Cálculo e entropia:** derive ∂L/∂z_r para q uniforme sobre três rótulos. Verifique a soma dos seis componentes. Compare o gradiente de um alvo one-hot nas mesmas probabilidades.
2. **Álgebra e otimização:** escreva o vetor esparso para três features ativas. Calcule a atualização de uma coluna de W para p_r=.25 e q_r=.5, η=.2. Demonstre por que o peso aumenta. O que aconteceria se v não fosse normalizado em spans longos?
3. **Identificabilidade:** construa duas frases que compartilham o mesmo span interior mas têm contexto diferente; depois duas que compartilham também as duas palavras de cada lado e diferem apenas a distância maior. Explique quais modos conseguem distingui-las pelas features existentes.
4. **Teoria de conjuntos:** demonstre T(L₁)⊆T(L₂) para L₁⊆L₂ dentro do orçamento. Dê contraexemplo para a afirmação de que cobertura de igualdade exata sempre melhora ao acrescentar papéis. Esclareça por que estouro de chart não é uma poda válida.
5. **Políticas:** calcule as classes aceitas para p=(.10,.05,.40,.05,.30,.10), mínimo .25, folga .15, margem contra reject .2; depois aumente a margem a .21. Compare single e multi. O que muda se p_report=p_possible=.35 e p_reject=.15?
6. **Estatística e ciência:** calcule risco do contexto multi no diagnóstico, cobertura exata, falsa unicidade, e os critérios de calibração que falharam. Explique por que aprová-lo porque recuperou 154/207 seria violação da metodologia. É relevante que E-022 e E-023 usam corpora diferentes?
7. **Desafio profissional:** abra context_scope_cases_v1.json; escolha uma família lexical que sofreu falsa unicidade e uma dual_role recuperada. Desenhe a lattice gold e a lattice proposta. Proponha métrica para avaliar cobertura de fronteiras e uma revisão de árvore que não elimine leitura plausível. Defina grupos de treino, validação, calibração, teste, oráculos e critérios de parada antes do novo experimento.

**Meta de domínio:** entender e derivar alvos distribuídos, distinguir informação lexical de contexto de janela, provar a propriedade de inclusão da busca e detectar a diferença entre um ganho exploratório e uma política aprovada. Um engenheiro de IA não deve esconder resultados negativos nem manipular o teste para produzir uma versão aparentemente melhor.

## Laboratório 0.2.4 — Revisão de conjuntos, fechamento lexical e aprendizado listwise

### 1. O revisor não pode encontrar o que não lhe foi oferecido

Em E-023, aprendemos a manter vários papéis para um mesmo span. O resultado diagnóstico melhorou, mas as políticas não respeitaram as metas de risco. Houve falsos únicos quando faltava uma fronteira viável: um relato era reconhecido apenas como operador + evento ou apenas como átomo. Ambas são hipóteses na gramática artificial de nosso estudo, não equivalências semânticas universais.

Considere a superfície controlada:

~~~text
registrou que autorizou a passagem no saguão depois cancelou o cadastro no saguão
~~~

Para este laboratório, a convenção autoriza duas análises lexicais da primeira parte: um átomo de registro longo, X, ou marcador R + evento A. B é o evento de cancelamento. Há três árvores admissíveis:

- S(X,B)
- S(R(A),B)
- R(S(A,B))

Os últimos dois diferem em anexação, não na sequência de constituintes lexicais. A primeira utiliza uma fronteira e papel diferentes. Uma árvore não constitui, portanto, uma unidade intercambiável de classificação. Há um fechamento de alternativas que a gramática torna obrigatório quando admitimos certa análise lexical.

Se um algoritmo de revisão recebe envelope E(x) de árvores, pode devolver apenas subconjuntos de E(x). Se o conjunto gold G(x) não for subconjunto de E(x), nenhuma seleção pode recuperá-lo exatamente. A desigualdade é simples:

\[
\Pr(\widehat G=G\mid G\neq\emptyset)
\le \Pr(G\subseteq E\mid G\neq\emptyset).
\]

A revisão não cria informação ausente. Precisamos medir qualidade da geração separadamente da seleção. Essa desigualdade motivou dois mecanismos: um envelope expandido que propõe fronteiras, e um revisor listwise treinado para escolher um conjunto completo ou rejeitar.

### 2. Expandir antes de revisar, sem confundir proposta com interpretação

E-024 usa pesos próprios do ContextProposer E-023 congelados. A política operacional anterior não muda. Internamente construímos uma lattice CORE com os limiares do diagnóstico histórico (mínimo .2, folga .65, margem .1 contra reject) e outra EXPANDED (.12, .75, 0). A união mantém os papéis admitidos pelas duas. Nenhuma delas, isoladamente, foi aprovada como política E-023; usamos somente suas hipóteses como candidatos da nova investigação, cuja calibração é independente.

A expansão extra é simbólica e experimental: se report ocupa [i,k) e event ocupa [k,j), proponha event no intervalo [i,j) quando a forma respeita limites e não contraria alias exato. É uma operação de **fusão lexical**, não uma regra de lógica para afirmar o conteúdo do relato. Não concatenamos textos distantes, não atravessamos conectores, não inventamos palavras; o segmento composto já está na entrada. A fusão ocorre uma única vez sobre os pares originais, não recursivamente. O revisor decidirá se a hipótese inteira pertence ao conjunto de leituras operacionais.

Por que não só baixar limiar de confiança? Um átomo composto pode ter probabilidade lexical inferior à de rejeição, embora os dois constituintes adjacentes sejam plausíveis. A fusão oferece essa fronteira sem exigir que o classificador local tenha aprendido a reconhecê-la. Por outro lado, introduz candidatos incorretos: se todo report + event fosse aceito como átomo, confundiríamos relato com evento em muitos casos. Logo a expansão deve ser avaliada por cobertura e pela quantidade de hipóteses espúrias.

### 3. Classes de equivalência: fechar anexações de mesma análise lexical

Para cada árvore t, seja λ(t) a sequência ordenada de triplas (início, fim, papel) dos marcadores e folhas. Nós binários não adicionam papel lexical; as palavras depois, se, então são terminais estruturais fixos. Define-se a relação

\[
t\sim t'\iff\lambda(t)=\lambda(t').
\]

Demonstre que é reflexiva, simétrica e transitiva. Portanto é relação de equivalência; decompõe o envelope em classes disjuntas C₁,...,C_m. No exemplo acima, S(X,B) pertence a uma classe C₁; as duas árvores de relato pertencem a C₂. Uma classe não desempenha o papel de "árvore mais provável": ela contém todas as anexações que o chart encontrou para a mesma configuração lexical.

A escolha do revisor será uma união de classes inteiras. Se I é subconjunto não vazio de {1,...,m}, então

\[
H_I=\bigcup_{i\in I}C_i.
\]

Acrescentamos H₀=∅ como opção de recusa, não como interpretação. Quando m=2, as quatro opções são ∅, C₁, C₂, C₁∪C₂. Nenhuma inclui arbitrariamente só uma das árvores de C₂. Um modelo que operasse sobre árvores individuais poderia gerar falsa unicidade ao descartar uma anexação dentro da mesma classe, mesmo que estivesse estruturalmente correta. Nosso espaço de busca proíbe essa omissão. Isso **não** impossibilita falsa unicidade em geral: se uma classe inteira plausível está ausente ou é rejeitada, ainda podemos perder leituras. E se a gramática aceita anexações que o objetivo humano não pretende, a nossa convenção de fechamento pode estar errada para essa tarefa. O fechamento vale somente para a especificação artificial adotada.

#### Contagem e limite

m classes disjuntas não vazias têm 2^m uniões distintas incluindo vazia. Prova: cada classe pode estar presente ou ausente, duas escolhas independentes por classe. Como são disjuntas, dois vetores de bits diferentes têm uniões diferentes; logo temos uma bijeção com {0,1}^m. Com m=7, são 128 opções, 127 não vazias e rejeição. Com m=20, 1.048.576 opções. A explosão é exponencial mesmo que o chart anterior seja polinomial em n sob limites de árvores por célula.

Por esse motivo a implementação impõe máximo 7 grupos; se exceder, recusa tudo. Não toma os sete melhores, pois isso produziria uma lista truncada sem saber se o gold foi omitido. Os limites de chart do laboratório 0.2.2 também continuam. Neste domínio, a representação por grupos reduziu combinações sem remover anexações dentro deles, mas não é uma solução escalável para discurso arbitrário.

### 4. Revisor log-linear listwise

Para cada opção H_j, construa um vetor esparso de características φ(x,H_j,E). A versão aditiva soma descritores normalizados dos grupos selecionados, incluindo estrutura, papéis e comprimentos de spans, prefixos e n-gramas, scores de papéis discretizados, origem declarada/core/expandida/fusão, e padrão de fusão. A versão estruturada acrescenta features do conjunto: cardinalidade, quantidade de árvores, grupos omitidos, papéis em competição no mesmo span, fusão e diferenças entre análises selecionadas. A rejeição tem descritores próprios do envelope. A palavra listwise aqui significa que a distribuição é definida **sobre a lista de conjuntos da mesma sentença**, não sobre classes lexicais independentes; cada sentença contribui com uma perda.

Com vetor de parâmetros θ, definimos

\[
z_j=\theta^\top\phi_j,\qquad
p_j=\frac{\exp(z_j-m_z)}{\sum_{h=0}^{2^m-1}\exp(z_h-m_z)},\quad
m_z=\max_h z_h.
\]

A subtração do máximo mantém estabilidade numérica; o denominador inclui a alternativa rejeição. Se G coincide exatamente com algum H_y, y é alvo. Se o texto é OOD ou não há opção idêntica a G, y=0. Ressalte-se: gold não representável pode ocorrer porque uma árvore está fora do envelope, ou porque o gold não é união de classes inteiras. O algoritmo não injeta gold ausente no envelope para treinar.

Perda de uma sentença:

\[
L(\theta;x,G)=-\log p_y=\log\sum_j\exp(z_j)-z_y.
\]

Agora derive pelo cálculo multivariado. Temos ∂L/∂z_j=p_j−1_{j=y}; ∂z_j/∂θ=φ_j. Pela regra da cadeia,

\[
\nabla_\theta L = \sum_j p_j\phi_j-\phi_y.
\]

A primeira parcela é a expectativa de features sob a distribuição do modelo. A segunda é a representação da opção de supervisão. Descender o gradiente aumenta a compatibilidade com a opção gold e reduz a compatibilidade relativa com alternativas; não se ensinou a classificar uma árvore isoladamente para depois montar um conjunto arbitrário. Em código, calculamos scores sobre vetores esparsos, somamos contribuições dos candidatos, atualizamos θ por SGD e escolhemos o checkpoint por entropia cruzada de validação. Uma opção somente de rejeição dá p₀=1, L=0 e ∇L=0; não ensina o revisor a escolher rejeição *contra* hipótese plausível. Essa será uma limitação essencial dos dados observados.

#### Cálculo manual

Suponha quatro opções com descritores de duas dimensões φ₀=(0,0), φ₁=(1,0), φ₂=(0,1), φ₃=(1,1). Inicialmente θ=(0,0), cada p=.25. Se alvo é a união H₃, então E_pφ=(.5,.5) e gradiente=(-.5,-.5). Com η=.3, θ'=(.15,.15). Os logits seguintes são 0,.15,.15,.30. A probabilidade de H₃ aumenta, mas não é 1. Se o alvo fosse rejeição, o gradiente seria (.5,.5) e os parâmetros diminuiriam. Nesse caso a opção 0 fica relativamente favorecida. Não estamos definindo probabilidade de verdade: a distribuição é normalizada apenas sobre os conjuntos da lista disponível.

### 5. Calibração seletiva e invariantes

A rota declarada da gramática já existente tem prioridade: quando há parse completo com aliases exatos, devolvem-se as árvores declaradas; nenhum score aprendido é calculado. Essa é uma escolha de contrato e não de verdade sobre língua livre. Caso contrário, montamos envelope e opções, computamos p, verificamos se há argmax único não rejeição, confiança p≥τ e margem entre o primeiro e o segundo ρ≥μ. Se o modelo escolher rejeição ou não superar a política, devolve conjunto vazio, sem candidatos parciais. A lista inteira escolhida é devolvida, jamais uma árvore isolada dentre as do mesmo grupo.

Se a hipótese vencedora tiver uma árvore, o status é proposed, não confirmado. Se tiver várias, ambiguous (exit 4); abstained se nenhuma, também exit 4. Não existe passagem automática a interpret-operator-state. A API exige hash do gerador congelado, gramática/contrato e checkpoint próprios, sem aridade, estado, efeito ou base de fatos. Somente a interpretação explícita E-021 permanece capaz de produzir estado hipotético dentro de seu contrato.

Reprodução de um controle na raiz athenas-zero:
~~~bash
export PYTHONPATH=src
python -m athenas_zero review-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/structured_scope_pt_v1/additive_review_v1.json --text 'relatou que liberou o acesso depois bloqueou o acesso'
~~~
O controle retorna duas árvores pela rota declarada. Para observar a rota aprendida nos dados de teste, use um registro do relatório E-024, compare as assinaturas, e veja source, envelope_trees, lexical_groups e review_confidence. Não altere os arquivos de checkpoint para forçar uma resposta. O controle não demonstra que os pesos do revisor foram usados.

### 6. Avaliar um sistema composto

Se o gold tem duas árvores e o envelope contém ambas mais uma espúria, cobertura por inclusão é sucesso, igualdade exata do envelope é falha. O oráculo de seleção de grupos recebe o gold e pode escolher o subconjunto ideal **só se representável**. Ele mede o teto local da arquitetura, não é comparável a um modelo autônomo. Oráculo completo de spans/tipos serve para validar o chart e a anotação.

E-024 corpus tem 716 superfícies artificiais: treino 207, validação 139, calibração 139, teste 231. Dados não naturais agrupados em famílias, com formas não declaradas distintas entre splits e dos spans positivos E-022/E-023. Convenções operacionais de registro composto, relato simples e conjectura dual. Teste: 98 válidas únicas, 85 ambíguas, 48 inválidas. 24 topologias novas (registro dentro de condição e condição aninhada com dual role) reservadas ao teste. Construções renderizadas de especificações independentes; o oráculo de spans e tipos concorda com as anotações. Não são observações independentes nem prova de compreensão geral.

Treinamos com dois modos A e S, duas sementes 17 e 29, 18 épocas, η=.3. Ambos selecionaram seed29 época18; aditivo 1.335 parâmetros (CE validação .176774), estruturado 1.407 (.182523). O modo com mais features não ficou automaticamente melhor. Calibração testa 28 políticas (9 confianças × 3 margens + somente declarado) e exige risco de conjunto, aceitação OOD e falsa unicidade ≤10%. Cobertura mínima de teste 50%. Aditivo seleciona τ=.35 e μ=.15; estruturado τ=.35 e μ=0, empate ainda recusado. Calibração: ambos 92/107 válidos exatos, riscos 4/96 e 7/99. O teste só foi preparado após congelar escolhas. Não se alteram parâmetros ou limiares retrospectivamente.

| Método | Válidos exatos /183 | Risco | Falsa unicidade /85 | OOD /48 |
|---|---:|---:|---:|---:|
| Oráculo spans/tipos | 183 | 0/183 | 0 | 0 |
| E-023 publicado | 3 | 0/3 | 0 | 0 |
| CORE diagnóstico congelado | 126 | 30/156 | 12 | 0 |
| Expandido sem fusão | 116 | 42/158 | 12 | 0 |
| Envelope bruto | 86 | 72/158 | 0 | 0 |
| Oráculo de seleção fechada | 155 | 0/155 | 0 | 0 |
| Aditivo | 152 | 3/155 | 0 | 0 |
| Estruturado | 146 | 12/158 | 0 | 0 |

Envelope bruto inclui o gold de 155/183 embora só 86 exatos; CORE inclui 141 e expandido sem fusão 143. A fusão recupera algumas alternativas mas cria extras. O revisor aditivo alcança 83,06% de conjuntos válidos, risco 1,94%, zero falsas unicidades nesta amostra; acertou 152 dos 155 conjuntos representáveis. Estruturado 79,78%, risco 7,59%. Ambos passaram as metas sintéticas, aditivo menor risco observado. Não isolar causalmente features estruturadas, pois políticas têm margens diferentes. Aditivo recupera 24/24 record (CORE 12/24 e 12 falsas unicidades), 24/24 dual role, 21/24 report e 12/24 novel. Três erros em report são decisões de tipo sobre "declararia publicamente que", reconhecido como negar; a hipótese de relato correta não estava no envelope. 12 condicionais com registro não tiveram árvore e foram recusadas; 12 condições aninhadas com dual role exatas. Não há garantia de generalização mesmo quando um indicador observado é 0/85.

### 7. O negativo que faltou: como ler uma falha de cobertura

Na preparação de treino houve 54 casos sem opções competitivas, dos quais 48 inválidos e seis válidos sem árvore; três casos rota declarada e 150 treináveis, todos com o gold representável. Na validação 40 sem opções competitivas, dos quais 32 inválidos e oito válidos sem árvore; três declarados e 96 treináveis. **Zero exemplos com rejeição como alvo quando havia alternativas não vazias.** Com probabilidade de rejeitar treinada apenas como alternativa negativa para os exemplos válidos, a rede não possui evidência supervisionada de como reconhecer um envelope competitivo porém incompleto. O zero de OOD aceitos no teste é consistente com os 48 OOD terem envelope vazio. Não descrevemos esse resultado como aprendizagem robusta de rejeição adversarial.

Uma próxima experiência deve introduzir negativos competitivos sem contaminar os dados de teste: tomando envelopes de treino, retirar grupos que contêm gold, ou gerar análises espúrias plausíveis para entradas OOD, e anotar rejeição. Também deve criar controles onde o gold permanece representável apesar de espúrios adicionais, pois não se quer que a política recuse toda hipótese complexa. Deve medir cobertura de gold, risco de conjunto e falsa aceitação especificamente condicionada a envelope não vazio. Separar famílias de train/validation/cal/test antes de gerar intervenções evita repetir o mesmo negativo artificial em todas as partições. Congele E-024 como baseline, não retreine os erros deste teste para alegar melhoria inédita.

### 8. Exercícios avançados

1. **Relações de equivalência:** prove que λ(t)=λ(u) define equivalência. Para as três árvores do exemplo inicial, liste triplas de cada uma e mostre a partição. Quais leituras poderiam ser perdidas se o modelo selecionasse árvores individualmente?
2. **Combinatória:** prove a bijeção entre vetores binários de m bits e uniões de m classes disjuntas não vazias. Calcule opções para 7, 10 e 20 grupos. Compare com enumerar todos os subconjuntos de 24 árvores. Por que a recusa por limite é mais honesta que selecionar simplesmente as primeiras 127 opções?
3. **Cálculo multivariado:** derive ∇θL para a perda listwise, incluindo a opção rejeição. Use φ₀=(1,0), φ₁=(0,1), φ₂=(1,1), θ=(0,0), y=1. Calcule o gradiente e a atualização η=.2. Mostre o que ocorre se a lista possui apenas φ₀.
4. **Representação:** construa a lattice de "registrou que autorizou ... depois cancelou ...", sem e com fusão. Mostre por que a expansão é capaz de aumentar inclusão do gold e diminuir igualdade exata. Dê um caso onde a fusão seria espúria conforme nossa convenção.
5. **Estatística:** a partir da tabela, calcule risco e cobertura aditivos; calcule a proporção de golds que o envelope perdeu. Compare o teto 155/183 com 152/183. Por que 3 conjuntos errados não implicam que todos os 28 casos fora do envelope tenham sido recusados satisfatoriamente? Distinga recusa por ausência de candidato da recusa de um candidato errado.
6. **Engenharia:** desenhe um protocolo com quatro partições e negativos competitivos que inclua gold ausente, OOD com candidato e envelopes completos com extras. Defina antes do teste os limites de risco, cobertura, falsa unicidade e falsa aceitação condicionada a envelope não vazio. Descreva oráculos diferentes para geração e seleção.
7. **Desafio de projeto:** abra os casos E-024 e encontre os três erros de report como negate. Proponha uma intervenção que recupere o tipo correto sem usar esses exemplos para ajustar checkpoint publicado. Explique qual avaliação nova testaria a intervenção. Se a política não atingir metas, que decisão técnica deve tomar?

**Competência esperada:** compreender uma arquitetura de geração/revisão, derivar a perda sobre um conjunto de candidatos, explicar fechamento por equivalência, provar limites de recuperação e desenhar um experimento que exponha — em vez de ocultar — uma hipótese falsificada. Esta é uma etapa de pesquisa sintática, não uma demonstração de inteligência generalista.


## Laboratório 0.2.5 — Aprendizado discriminativo de completude, risco seletivo e contrafactuais

### I. Por que a maior probabilidade do conjunto não prova que ele é correto?

Athenas possui uma pipeline, isto é, uma cadeia de transformações: texto $x$ → envelope $E(x)$ → conjunto selecionado $S(x)$ → decisão de aceitar. O revisor E-024 define uma distribuição softmax sobre as opções enumeradas; essa distribuição soma 1 mesmo se todas as opções não vazias forem erradas. Portanto, normalização probabilística não cria evidência externa à lista. Se o gold $G(x)$ está ausente, a operação de revisão sozinha não pode recuperá-lo.

Denotemos o rótulo binário por $y=\mathbf{1}[S=G]$ para um $S$ não vazio. A igualdade é forte: não basta uma das árvores corretas estar presente. Quando há duas interpretações e a máquina exibe uma única, ela pode aparentar confiança e produzir uma conclusão incompleta. Quando o conjunto contém o gold mais uma leitura espúria, ele também é errado. Uma política de recusa é diferente da escolha da árvore mais provável.

Exemplo: na convenção artificial de E-025, “registraríamos formalmente que autorizou a passagem no portão” admite um evento composto e uma estrutura de relato. Suponha $G=\{a,b\}$. O conjunto $\{a\}$ é negativo, $\{a,b\}$ é positivo, $\{a,b,c\}$ é negativo. Se $E=\{a,c\}$, toda opção não vazia é negativa, apesar de conter a hipótese correta $a$. Um texto como “simulou a passagem no portão” pode ter análise lícita em português, mas está fora da convenção de eventos que nosso experimento aceita; a máquina deve recusar o que está fora desse contrato. Não use essa regra para classificar a língua em geral.

A decisão de engenharia foi congelar E-023 e E-024 e adicionar um classificador binário. Um modelo mais complexo seria possível, mas uma regressão logística fornece um baseline auditável capaz de isolar o valor dos negativos competitivos.

### II. Regressão logística: construir o classificador, não importar uma biblioteca pronta

Se a função $f(x,E,S)$ produz um conjunto de características observáveis $K$, definimos um vetor esparso $v_j=\mathbf{1}[j\in K]/\sqrt{|K|}$. O vocabulário é ajustado só a partir de treino; features não conhecidas são ignoradas, sem renormalizar o denominador. Com pesos $w$ e viés $b$, o logit e a estimativa são

$$
z=b+\sum_j w_jv_j,\qquad q=\sigma(z)=\frac{1}{1+e^{-z}}.
$$

A função logística mapeia números reais para o intervalo (0,1). A derivada é $\sigma'(z)=\sigma(z)(1-\sigma(z))$. Seja a perda por amostra $L=-y\log q-(1-y)\log(1-q)$. Substituindo a expressão da sigmoid e simplificando:

$$
L(z,y)=\log(1+e^z)-yz=\max(z,0)-yz+\log(1+e^{-|z|}).
$$

A segunda formulação é estável: não precisamos calcular $e^{1000}$ ou $\log(0)$. No código, sigmoid separa $z\ge 0$ de $z\lt 0$ e BCE usa log1p. Para derivar o gradiente:

$$
\frac{\partial L}{\partial z}=q-y,\qquad
\frac{\partial L}{\partial w_j}=(q-y)v_j,\qquad
\frac{\partial L}{\partial b}=q-y.
$$

Com peso amostral $\alpha$, SGD atualiza $w_j\leftarrow w_j-\eta\alpha(q-y)v_j$ e $b\leftarrow b-\eta\alpha(q-y)$. Exemplo manual: $v=(1/\sqrt2,1/\sqrt2)$, $w=0$, $b=0$, $y=0$, $\alpha=1/4$, $\eta=0{,}6$. Então $q=0{,}5$, $\alpha(q-y)=0{,}125$; cada $w_j$ diminui aproximadamente 0,0530 e $b$ diminui 0,075. Uma amostra negativa faz a previsão diminuir na direção das suas características. Testamos derivadas por diferença central, $[L(w+h)-L(w-h)]/(2h)$, inclusive viés.

O mecanismo real está em [completeness.py](../src/athenas_zero/completeness.py): GuardSample, CompletenessNet, gradient, train_guard, GuardPolicy e CompletenessGuard. Não é rede profunda, mas é um modelo discriminativo com pesos treinados desde zero. O objetivo foi testar a metodologia de dados antes de adicionar arquitetura. Features incluem escore condicional e margem do revisor, posição do candidato, decisão de política, quantidade de grupos, papéis e fronteiras escolhidos e omitidos, palavras/prefixos e descritores da fonte lexical. Não há acesso a gold, rótulo, ID de família ou nome da intervenção durante classificação.

### III. O contrafactual como supervisão e seus limites

Para uma frase de treino, o revisor pode produzir um único conjunto ordinário. Uma maneira de explicitar o que está errado consiste em criar outras opções de conjuntos sobre o mesmo texto. Se $G$ é representável como união de grupos fechados, construímos $S=G$ (controle), $S=G\setminus g$ (omissão de grupo necessário, desde que reste grupo), $S=G\cup h$ (adição de grupo estranho) e $S=h$ (substituição). Esta operação preserva todas as árvores de anexação de cada grupo. Se retirarmos um grupo gold do envelope apresentado e escolhermos a opção não vazia de maior escore restante, sabemos que o conjunto não pode ser exato. Como controle, retiramos também um grupo irrelevante e mantemos o gold. Quando o gold não estava representável ou é vazio para OOD, pontuamos a melhor opção não vazia. São intervenções offline; a interface operacional não aceita uma proposta injetada.

As variantes não são observações independentes. Se uma frase gera oito variantes e outra gera duas, ponderar todas por 1 daria à primeira quatro vezes a influência da segunda. Assim para cada frase $i$ com $n_i$ variantes, $\alpha_{ij}=1/n_i$, e a perda ponderada

$$
J=\frac{1}{N}\sum_{i=1}^{N}\frac{1}{n_i}\sum_{j=1}^{n_i}L(z_{ij},y_{ij})
$$

onde $N$ é o número de frases que fornecem amostras. A implementação aplica SGD ponderado; não equivale a uma atualização batch de todo o gradiente de uma vez. O vocabulário de features recebe contagem ponderada pelo mesmo princípio. Distinguir unidade de amostragem e unidade de intervenção é essencial ao interpretar uma métrica.

O experimento retém uma referência original para comparar a lista modificada durante stress. Se o guarda vê um grupo desaparecido nessa referência, dispõe de informação que pode não existir quando o próprio gerador falha. Portanto, os resultados de omissão artificial não provam identificação da informação perdida de modo invisível. Diferente disso, os OOD competitivos naturais são gerados sem a intervenção na lista, mas continuam dependentes do corpus artificial. A próxima etapa investiga dois geradores de origem própria com desacordos e gold ausente de ambas as listas.

### IV. Seleção experimental, calibração e métricas condicionais

Em E-025 o corpus tem 660 sentenças e quatro splits: treino 194, validação 130, calibração 130, teste 206. As formas positivas não declaradas de cada família são diferentes entre divisões e de E-022/23/24; controles declarados são exceção intencional. Há padrão sintético recorrente e vocabulário de foils, de modo que o teste não constitui validação em texto natural. Validação escolhe semente/época (17 e 29, 40 épocas, taxa .6, inclusive época zero); calibração escolhe limiar; teste só executado após as escolhas. A ablação natural usa propostas ordinárias; competitivo usa também as variantes de contraste. Competitivo tem 809 amostras de 176 sentenças, 3469 parâmetros; natural 175 amostras de 175 sentenças, 1751 parâmetros.

O guarda não cria propostas: se declarado, passa sem classificar; se E-024 recusa, não resgata; se há proposta aprendida, aceita quando $q\ge\tau$ e política não está desativada. Calibração restringe risco, OOD, falsa unicidade e taxa de negativos stress a no máximo 10%, maximiza acertos válidos naturais e depois positivos stress, minimiza negativos aceitos e prefere limiar maior em empate. O limiar competitivo selecionado foi .5; o natural precisou disabled. As metas de utilidade no teste (cobertura válida e positivos stress >=50%) impedem confundir recusa total com solução útil. O resultado $q$ é uma estimativa discriminativa dependente da distribuição de treinamento, não uma probabilidade garantidamente calibrada de verdade nem certificado de completude.

| Teste natural | E-024 | E-025 competitivo |
|---|---:|---:|
| Exatos dentre 146 válidos | 125 | 125 |
| Risco entre emitidos | 48/173 = 27,75% | 2/127 = 1,57% |
| OOD aceitos dentre 60 | 45 | 0 |
| Falsa unicidade dentre 73 ambíguos | 0 | 0 |

No stress offline, E-024, realizando sua política no envelope apresentado, aceita 186/186 positivos e 165/387 negativos. O guarda competitivo avaliado isoladamente (inclusive opções forçadas recusadas pelo revisor) aceita 186/186 positivos e 2/387 negativos. A operação natural usa interseção de ambas as decisões. A ablação natural desativada aceita zero stress, produz apenas dois controles declarados exatos. Seu diagnóstico de cobertura sem restrição de negativos aceitou 342/387 negativos stress: não promovido. Dentre 117 envelopes modificados retirando gold, o guarda rejeitou todos, e conservou 63/63 controles com grupo irrelevante removido. Entretanto dois dos três stress com gold ausente originalmente permaneceram aceitos: operador report tratado como negate. Esse é o obstáculo científico, não um erro de formatação. Um guardião não pode introduzir uma hipótese que desconhece.

### V. Executar, observar e auditar

Na raiz athenas-zero:
~~~bash
export PYTHONPATH=src
python -m athenas_zero guard-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --reviewer models/structured_scope_pt_v1/additive_review_v1.json --checkpoint models/completeness_pt_v1/competitive_guard_v1.json --text 'simulou a passagem no portão'
python data/completeness_pt_v1/build_corpus.py
python experiments/train_completeness.py
python -m unittest discover -s tests
~~~

Comparar com review-scope-set e texto idêntico. O revisor retorna um candidato, o guarda recusa todo o conjunto (reason completeness_rejected). Em seguida trocar a frase por “registraríamos formalmente que autorizou a passagem no portão” e observar o conjunto preservado. Não modificar checkpoint para forçar resposta; a rota declarada tem guard_score nulo e permite auditar que o modelo não foi consultado. A saída não emite estado, aridade ou confirmação. Testamos 894 unidades de teste, 10/10 verificações CLI e reproduzimos artefatos. Consulte [relatório](../experiments/results/completeness_v1.json) e [casos](../experiments/results/completeness_cases_v1.json).

### VI. Exercícios de domínio e pesquisa

1. **Cálculo:** derive a forma estável da BCE e o gradiente da sigmoid. Faça dois passos de SGD no exemplo manual, primeiro negativo depois positivo, com a mesma feature; explique por que os passos não se anulam exatamente.
2. **Probabilidade:** construa um envelope onde todas opções não vazias são erradas e demonstre que a softmax ainda soma 1. Esclareça o significado de $q$ e da confiança anterior.
3. **Álgebra linear:** prove que, antes de descartar features desconhecidas, a norma euclidiana do vetor de $k$ features presentes é 1. Discuta o efeito de features desconhecidas no teste.
4. **Estatística:** calcule a redução absoluta e relativa de risco entre 48/173 e 2/127; por que não usar 206 como denominador nesse cálculo? Por que um conjunto de teste com zero OOD aceito não implica taxa populacional zero?
5. **Computação:** leia variants e guard_features. Prove que nenhuma intervenção divide um grupo de anexações. Identifique onde gold entra e onde deixa de entrar. Compare peso total de uma sentença com uma e outra com dez variantes.
6. **Desenho experimental:** imagine um gerador que confunde todos os report com negate. Crie um teste que esconda o gold de ambas as referências, sem vazar o rótulo na feature; proponha um baseline de reparação/geração independente, uma divisão por famílias e critérios de promoção.
7. **Auditoria crítica:** abra os dois casos test_03_report_scope e test_11_report_scope e explique por que são falhas de representação e de recusa. Uma regra de blacklist baseada nesses dois casos seria uma avaliação retrospectiva, não evidência de generalização. Proponha como testar a hipótese de generalização sem reutilizar o teste para seleção.

**Competência esperada:** derivar e implementar classificação logística estável, distinguir confiança condicional de exatidão, construir negativos competitivos com controles positivos, ponderar amostras dependentes e desenhar experiências que revelem insuficiência de geração — e aceitar uma limitação documentada em vez de a ocultar. Athenas ainda é laboratório de português controlado, não interlocutora generalista.



## Laboratório 0.2.6 — Diversidade de modelos, classificação multi-rótulo e composição de hipóteses

### I. O limite informacional de um classificador

Athenas v0.2.5 aprendeu a rejeitar várias propostas erradas. Mas rejeitar não é o mesmo que corrigir. Se uma entrada admite o conjunto gold $G$ e o gerador produz um envelope $E$ que não contém $G$, qualquer seletor restrito a $S\subseteq E$ está impossibilitado de devolver $G$. Demonstração: $S=G$ implicaria $G\subseteq E$, contradizendo a premissa. A ausência de uma análise é uma falha de geração, não apenas de classificação.

O que acontece se criarmos outro gerador? Não queremos simplesmente duplicar o mesmo mecanismo com outra semente. Queremos uma fonte de evidência que falhe de modo diferente. E-026 congela o gerador E-023 (softmax contextual, com expansão/fusão E-024), constrói um classificador de spans diferente e o treina em novas famílias. Isto é independência de parâmetros, regras de decisão e conjunto de ajuste, não a hipótese estatística de erros independentes. Os modelos compartilham língua, convenções de tarefa e chart. Dizer que os erros são independentes exigiria medições e uma hipótese própria.

### II. Softmax versus sigmoid: classes exclusivas ou rótulos simultâneos?

Na classificação categórica, se os logits são $z_k$, softmax define $p_k=e^{z_k}/\sum_j e^{z_j}$, logo $\sum p_k=1$. Uma classe ganha massa às custas das demais. O softmax multi-target E-023 usa distribuição-alvo uniforme entre papéis admissíveis; isso não elimina a competição.

Aqui, para cada span $[i,j)$, anotamos um vetor $y\in\{0,1\}^5$ sobre event, negate, report, intend e possible. Uma conjectura pode licenciar report e possible simultaneamente. Um segmento inválido pode ter cinco zeros. Definimos cinco cabeças logísticas próprias:

$$
z_k=b_k+\sum_{f=1}^d W_{kf}v_f,\qquad q_k=\sigma(z_k).
$$

Não exigimos $\sum q_k=1$. Se os dois logits de relato e possibilidade são 2, os escores são aproximadamente 0,881 cada; a soma é maior que 1 sem contradição. Eles expressam pertinência a rótulos simultâneos. Não derivamos daí a probabilidade conjunta de todos os rótulos, pois as cabeças compartilham informação, e não há garantia de independência. Nenhum estado semântico é associado a uma classificação.

### III. Perda ponderada, gradiente e desbalanceamento

Para os exemplos de treino, sejam $N$ spans amostrados e $n_k$ ocorrências positivas do papel $k$. O código adota a heurística

$$
a_k=\min\left(8,\sqrt{\frac{N-n_k}{n_k}}\right),
\qquad \omega_k(y_k)=\begin{cases}a_k,&y_k=1\\1,&y_k=0.\end{cases}
$$

Por que ponderar? A maioria dos spans enumerados não representa operador nem evento. Um classificador que sempre responde negativo pode ter pouca perda média e nenhuma utilidade. A ponderação aumenta a influência dos positivos raros, mas não corrige automaticamente generalização. Há uma convenção de amostragem explícita: usar todos os spans positivos, todos os negativos que ocupam um segmento delimitado por conectores/bordas, e amostrar outros negativos com semente fixa até três vezes a quantidade positiva.

Para um exemplo de features $v$ e rótulos $y$, a perda é a média das cinco BCE ponderadas:

$$
L(v,y)=\frac{1}{5}\sum_{k=1}^5\omega_k(y_k)
\left[\max(z_k,0)-y_kz_k+\log(1+e^{-|z_k|})\right].
$$

O termo entre colchetes é a BCE estável do laboratório anterior. Diferenciando cada cabeça:

$$
\delta_k=\frac{\omega_k(y_k)}{5}(q_k-y_k),\qquad
\frac{\partial L}{\partial W_{kf}}=\delta_k v_f,\qquad
\frac{\partial L}{\partial b_k}=\delta_k.
$$

Os gradientes de uma cabeça não incluem logits das demais. Cada passo SGD atualiza $W_{kf}\leftarrow W_{kf}-\eta\delta_kv_f$ e $b_k\leftarrow b_k-\eta\delta_k$. Se $q_k=0,5$, $y_k=1$, $a_k=8$, $\delta_k=-0,8$; se $y_k=0$, $q_k=0,5$, $\delta_k=0,1$. Esta assimetria é uma escolha de engenharia, não uma lei. Consequentemente, escores não são posterior calibrada de papéis. Limiar deve ser avaliado por métricas de tarefa e não suposto a priori. O módulo [recovery.py](../src/athenas_zero/recovery.py) contém RoleNet, RoleExample, role_gradient e train_roles, com testes de diferenças finitas inclusive para bias.

O vetor de presença de features usa $v_f=1/\sqrt{|K|}$ para características de um conjunto ativo $K$ incluídas no vocabulário; features desconhecidas são descartadas sem alterar denominador. O modelo observa caracteres iniciais, prefixos, sufixos, posições internas, pares lexicais e limites com palavras adjacentes. Só evidência de comprimento/contexto não autoriza proposta; é necessário alguma forma inicial lexical conhecida. É uma aproximação artesanal para nosso corpus estreito, não um analisador universal.

### IV. União de lattices é mais expressiva que união de florestas

Modelemos cada lattice $L$ como conjunto de triplas $(i,j,k)$ indicando um span e papel. Seja $C(L)$ a floresta gerada pela gramática plana. Se $L_1\subseteq L_2$, e ambas as charts terminam dentro dos limites, então $C(L_1)\subseteq C(L_2)$. Prova por indução na extensão da derivação: cada folha/evento de $C(L_1)$ é admitida por $L_2$; cada operador e conector que combina filhos disponíveis na menor extensão também está disponível na maior. Assim a união por papéis satisfaz

$$
C(L_A)\cup C(L_B)\subseteq C(L_A\cup L_B).
$$

Pode ser inclusão estrita. Suponha que o texto tenha a forma "marcador evento", que $L_A$ tenha apenas o papel de relato para o marcador, e $L_B$ tenha apenas o papel de evento para seu complemento. Cada gerador isolado não forma a árvore; a união possibilita report(event). Esse cruzamento é benefício da representação, não prova de que a leitura é verdadeira. Também pode combinar dois erros. Em nosso sistema aliases declarados mantêm prioridade, e quando limites de chart/alternativas/grupos são atingidos, a operação recusa em vez de devolver conjunto truncado. Portanto monotonicidade algorítmica só vale se as charts terminarem sem estouro; recusa por limite é explicitamente distinta de ausência de gold.

Na revisão, cada grupo de análise lexical recebe proveniência: both se todos seus papéis são admitidos nos dois lattices, old/independent se apenas um os cobre por completo, cross caso cada papel venha de pelo menos uma fonte, mas nenhuma cubra o grupo inteiro. Estes são descritores de cobertura de papéis, não certificados nem nomes de modelos confiáveis. O revisor reusa o algoritmo listwise, treina novos pesos e recebe features adicionais de proveniência e bins dos escores multi-rótulo. O guarda binário aprende a conservar ou recusar conjunto inteiro. A saída é proposta, não execução.

### V. Separar componentes e introduzir stress cego

Um problema frequente em sistemas em cascata é treinar o revisor com previsões do gerador sobre frases que o gerador acabou de memorizar. E-026 divide o corpus original em oito famílias:

| Função | Ajuste | Validação |
|---|---:|---:|
| Gerador independente | 241 | 121 |
| Revisor | 241 | 121 |
| Guardião | 241 | 121 |
| Calibração conjunta | 161 | — |
| Teste intocado para decisões | 265 | — |

Total 1512. Nenhuma sentença de ajuste ou validação de um componente participa desses processos em outro. As superfícies positivas não declaradas são separadas das etapas anteriores e entre divisões, mas os moldes e raízes se repetem. Uma frase declarada por divisão é controle explícito. Cada estágio escolhe a menor perda de validação (sementes 17,29; épocas limitadas). Gerador ajustado por 20 épocas a taxa .65, vencedor 17 época 20, 12005 parâmetros; limiar .55 escolhido pelo teto oracular da união em gen_validation. O revisor, 1633 parâmetros, semente 29 época 25, taxa .35, escolhe política .6 de confiança e .05 de margem na review_validation. A guarda, 2994 parâmetros, semente 17 época 34, taxa .6, aprende contrastes com peso total 1 por frase, política .7 pela calibração conjunta. Os valores são decisões experimentais, não constantes universais.

A etapa anterior simulava retirar o gold do envelope apresentado mas manter a referência intacta visível ao guarda. Neste laboratório, os grupos são eliminados das duas referências fornecidas ao classificador. Se retirarmos a análise correta só restam opções erradas; o guarda não recebe a lista intacta, o ID da intervenção nem a anotação. O mesmo procedimento retira irrelevantes para obter controles positivos. Ainda restam evidências locais dos papéis dos geradores; não se trata de remover toda informação lexical. Portanto uma falha real de geração em ambos os modelos pode ser mais difícil que este stress. Devemos observar diretamente o teto de recuperação e os casos em que nem a união tem gold.

### VI. Ler o experimento sem confundir oráculo com desempenho

| Gerador, teste de 205 válidos | Gold representável |
|---|---:|
| Congelado antigo | 157 |
| Independente | 175 |
| União | 190 |

A união recupera 33 conjuntos em relação ao antigo e não perde nenhum na amostra; três só são representáveis por cruzamento. O teto é obtido por um seletor oracular que conhece gold e só escolhe subconjunto de grupos efetivamente representável, não um componente operacional. Não podemos interpretar 190/205 como taxa de acertos da Athenas antes de revisar.

| Pipeline no novo teste de 265 superfícies | Exatos / 205 | Risco | OOD / 60 |
|---|---:|---:|---:|
| E-024 congelado | 141 | 65/206 | 48 |
| E-025 congelado | 128 | 45/173 | 36 |
| E-026 revisor sem guarda | 187 | 2/189 | 2 |
| E-026 completo | 187 | 2/189 | 2 |

A cobertura válida subiu de 62,44% (E-025 congelado no corpus novo) para 91,22%. Risco entre emitidos de 26,01% para 1,06%. A comparação de pipelines não isola causalmente o efeito de unir lattices, pois dados, revisor e guarda mudam; a comparação dos tetos isola a possibilidade de recuperação. No teste natural, o guarda não modificou o resultado da nova revisão. Sob stress cego, o revisor aceitou 110/510 negativos, a guarda isolada 14/510; ambos aceitaram 277/289 positivos. Dentre os negativos com gold removido, revisor 108/154, guarda 12/154. O critério <=10% era agregado, não por tipo; na calibração a última categoria ainda teve 12/97 (12,37%) de falsos aceites. A melhoria não significa garantia de completude; as variantes não são sentenças independentes.

Dos 24 válidos de topologias inéditas no teste, apenas 9 estavam representáveis e 6 exatos. Os 15 não representáveis e três recuperáveis cruzados foram recusados. Nos outros 181 válidos, todos exatos; isso mostra o efeito do compartilhamento de moldes no conjunto de teste. Dois OOD “autorizou a visita” foram aceitos: verbo conhecido, objeto fora da convenção operacional. OOD aqui não significa língua errada. É importante não transformar a média de acertos em evidência de generalização composicional. O próximo experimento propõe investigar separação de núcleo verbal, objeto e papel, e contexto posicional de fronteiras, com metas por estratos.

### VII. Laboratório de reprodução e exercícios

Execute na raiz athenas-zero:
~~~bash
export PYTHONPATH=src
python -m athenas_zero recover-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --generator models/context_scope_pt_v1/context_multi_v1.json --checkpoint models/recovery_pt_v1/recovery_v1.json --text 'declararia categoricamente que autorizou a passagem no balneário depois cancelou o cadastro no balneário'
python data/recovery_pt_v1/build_corpus.py
python experiments/train_recovery.py
python -m unittest discover -s tests
~~~

O exemplo de relato tem duas árvores recuperadas (status ambiguous); verificar a diferença com guard-scope-set, mantendo texto e gramática. O JSON expõe envelope_sources e contagens de papéis, guard_score e upstream_status, não estado. 922 testes e cinco verificações CLI aprovados; checkpoint e relatórios reproduzidos byte a byte. [Relatório](../experiments/results/recovery_v1.json) e [casos](../experiments/results/recovery_cases_v1.json).

1. **Cálculo:** derive os cinco gradientes ponderados e confirme a diferença entre uma cabeça com positivo raro e uma negativa. O que ocorreria com perda não ponderada e positivos raros?
2. **Álgebra:** dado $z=(0,0,2,-1,2)$, calcule sigmoid por cabeça e softmax. Quantos papéis o limiar .55 admitiria na primeira? Por que não é correto dizer que as cinco sigmoids formam uma distribuição?
3. **Computação:** prove a inclusão de florestas por indução na extensão do segmento. Crie uma combinação cruzada mínima e um caso em que a união gera uma análise espúria. Como o limite de árvores pode invalidar a monotonicidade operacional?
4. **Método:** descreva um desenho em que gerador e revisor sejam ajustados nas mesmas frases. Explique o viés e por que dados de ajuste distintos não garantem erros independentes. Proponha medir concordância e cobertura complementar.
5. **Auditoria:** calcule os ganhos oraculares (157→190) e ganhos de acertos (128→187), e explique por que são denominadores/objetivos distintos. Calcule taxa de stress blind_gold_removed e compare com a taxa agregada. Que critérios específicos por estrato adotaria?
6. **Generalização:** encontre em recovery_cases_v1.json os três casos condition_neg cuja união é representável mas nenhum gerador isolado contém gold. Por que rejeitar pode ser melhor que inventar? Proponha novos exemplos com combinações que não reutilizem os textos de teste.
7. **Projeto:** proponha uma representação fatorada para verbo e objeto que não aceite automaticamente "autorizou a visita" por conhecer "autorizou a passagem". Distinga restrição operacional de gramática natural; defina teste de objeto inédito e outro de topologia inédita.

**Competência esperada:** compreender aprendizagem multi-rótulo e suas derivadas, formular hipóteses sobre diversificação de modelos, provar propriedade de união de lattices sob limites, auditar erros com oráculos, avaliação por estratos e calibração, sem extrapolar um experimento sintético para inteligência generalista.



## Laboratório 0.2.7 — Invariância, fatoração de quadros e generalização composicional

### I. O que exatamente deve generalizar?

Reconhecer palavras de uma frase e generalizar a combinação de palavras em uma estrutura inédita não são a mesma competência. Em E-026, a chart poderia enumerar novos arranjos de constituintes se recebesse todos os intervalos/papéis corretos. Contudo, os modelos locais dependiam de características externas ao span, e o revisor/guarda tinham experiência limitada com novas composições. Além disso, aceitar automaticamente "autorizou a visita" porque se aprendeu "autorizou a passagem" é indevido na convenção artificial: o verbo não é toda a relação. Uma autorização de visita é uma frase perfeitamente possível em português; apenas não pertence ao domínio finito que construímos. O sistema deve saber quando sua competência é limitada.

E-027 investiga duas hipóteses: invariância à posição externa, e licenciamento lexical por componentes. O experimento foi executado com objetivos separados de avaliação. Uma melhoria agregada é insuficiente para garantir generalização: devemos examinar o estrato de estruturas que o treinamento não continha.

### II. Invariância e o teorema local

Defina o span $s=x_{i:j}$, isto é, a sequência de palavras entre os índices $i$ e $j$ (excluído o último). Um classificador contextual computa

$$
q_k(x,i,j)=\sigma(b_k+W_k^\top\phi(x,i,j)).
$$

Mesmo se dois spans forem textualmente iguais, $\phi$ pode mudar com posição, vizinhança ou sentença. O modelo local usa uma função apenas do span:

$$
\phi_L(x,i,j)=f(x_{i:j}),\qquad
x_{i:j}=x'_{i':j'}\Rightarrow \phi_L(x,i,j)=\phi_L(x',i',j').
$$

Logo, para pesos fixos, $q_{L,k}(x,i,j)=q_{L,k}(x',i',j')$. Esta é uma propriedade arquitetural, verificável por teste, não um resultado probabilístico observado. Em [factor_scope.py](../src/athenas_zero/factor_scope.py) a função local_features chama a representação do span isolado e retira as features de borda, vizinhança esquerda/direita e respectivas interações. A entrada contém palavras, seus prefixos/sufixos, posições internas, comprimento e pares internos. Isso garante invariância por relocação textual, **não** invariância por paráfrase, mudança de modificador interno ou semântica.

Considere a frase "se desmentira expressivamente que autorizara a passagem no cercado então ...". Uma representação local do operador é a mesma se a frase começar diretamente por ele. Mas a expressão "idealizara cuidadosamente ainda" tem comprimento e conteúdo diferentes de "idealizara enfaticamente". O modelo ainda pode falhar nessa transferência. Além disso, o português natural contém ambiguidades que exigem contexto; uma arquitetura cega a ele pode ser inadequada em outra tarefa. A hipótese local é plausível somente para a convenção operacional deste laboratório. Comparamos dois modelos multi-head sigmoid com as mesmas amostras, taxa, épocas, sementes e orçamento; as políticas de limiar são escolhidas independentemente por validação. Assim estudamos a arquitetura sem atribuir todas as diferenças do pipeline a essa única escolha.

### III. Separar papel e compatibilidade lexical

Um evento em nosso corpus tem tipicamente cauda artigo, objeto, relação, local. A regra de extração não lista verbos nem objetos licenciados, mas assume essa forma e local de uma palavra. Em um composto de registro, se existe "que" na parte anterior, o primeiro termo após o último que é núcleo interno; o primeiro termo total é externo. Prefixos de quatro caracteres fornecem uma aproximação morfológica. Assim abstraímos a chave

$$
K(s)=(\text{prefixo externo},\text{prefixo interno},\text{artigo},\text{objeto literal},\text{relação}).
$$

Para "autorizara a passagem no jardim", a chave é (auto, auto, a, passagem, no). O local é variável, não entra na chave. Para "registrara bem que autorizara a passagem no jardim", a chave é (regi, auto, a, passagem, no). Para "autorizara a remessa no jardim", a chave muda. A compatibilidade de remessa com confirmar não implica compatibilidade de remessa com autorizar segundo este domínio.

O classificador de quadro é um modelo BCE logístico próprio com características de núcleo, objeto, artigo, relação, par e interações de chave, prefixo/sufixo do objeto, comprimento e presença de que. Seja $r(s)=\sigma(w^\top\psi(s)+b)$ o escore de quadro, e $D=\{K(s) : s\text{ é event positivo em gen_train}\}$. $D$ é aprendido por observação de spans anotados, não obtido de dicionário externo. O limiar de papel $\tau$ e de quadro $\gamma$ são selecionados antes de teste. Temos três critérios de ablação (além do modelo contextual):

$$
\begin{aligned}
A_L(s)&=\mathbf 1[q_{\rm event}(s)\ge\tau],\\
A_S(s)&=A_L(s)\,\mathbf 1[\text{quadro extraível}]\mathbf 1[r(s)\ge\gamma],\\
A_F(s)&=A_S(s)\,\mathbf 1[K(s)\in D].
\end{aligned}
$$

Também se exige evidência lexical inicial e validade formal do span. Os aliases declarados têm prioridade; operadores não são julgados pelo gate de evento. Como estas são conjunções de indicadores, para o mesmo $\tau,\gamma$, $A_F\le A_S\le A_L$. Mais rigor significa menos propostas, jamais mais. Isso não prova melhoria de acerto: a supressão de um papel necessário pode destruir toda uma árvore. A chave literal torna o suporte conservador e incapaz de admitir um objeto válido inédito em tarefa aberta. Nosso teste mantém os objetos válidos da convenção, varia as formas inteiras e desafia pares incompatíveis e objetos de foil. A ablação score existe precisamente para descobrir se há ganho adicional da máscara de suporte, em vez de presumir seu valor.

### IV. Dados e risco por estratos

O corpus autoral E-027 de 2132 sentenças possui oito partições: 337/169 ajuste/validação para cada um dos três componentes gerador, revisor e guarda; calibração 241, teste 373. Superfícies não declaradas de papéis são distintas entre componentes e de etapas anteriores, mas moldes e raízes se compartilham. Teste: 265 válidas, 108 OOD (48 pares incompatíveis com objeto conhecido, 48 objetos não licenciados, 12 fáceis), 36 válidas de três topologias inéditas. A calibração tem duas outras recombinações (16 challenge), nunca os três moldes reservados ao teste. A chart com papéis oraculares verifica o gold.

Um classificador com 95% de acerto agregado pode ainda falhar em todo um estrato minoritário. Para cada estrato $h$, podemos medir

$$
C_h=\frac{\#\text{conjuntos exatos válidos em }h}{\#\text{válidos em }h},\quad
R_h=\frac{\#\text{conjuntos errados emitidos em }h}{\#\text{emitidos em }h}.
$$

Risco com denominador zero não é taxa de acerto; é indefinido. Para OOD medimos aceites pelo total de OOD no estrato. A cobertura geral pondera pela frequência dos estratos, logo pode ocultar falha sistemática. Exigimos limites de risco, OOD, falsa unicidade, negativos stress <=10%, também limites específicos para foils pair/object e blind_gold_removed; cobertura geral e de topologias inéditas e positivos stress >=50% no teste. Se uma meta falhar, a pesquisa pode ser útil, porém o modelo não deve ser promovido por conveniência.

As cabeças treinaram 18 épocas (taxa .65, sementes 17/29), ambas selecionaram semente 17 época 18, 12005 parâmetros. O gate recebeu 540 superfícies únicas (72 positivas,468 negativas), validação 252, 254 parâmetros e 9 chaves de suporte; semente 17 época 19. A calibração de geração escolheu context .45, local .55, score/factor .55 e quadro .85 com a mesma prioridade de teto; revisor listwise .9/.05 e guarda .9, os dois treinados em suas próprias famílias. Guardião não usa referência intacta quando o stress remove hipótese.

### V. Resultados: o êxito parcial não autoriza aprovação

| Gerador no mesmo teste | Teto oracular / 265 | Teto novel / 36 | OOD com envelope / 108 |
|---|---:|---:|---:|
| E-026 congelado | 172 | 3 | 84 |
| Contextual pareado | 181 | 12 | 21 |
| Local | 193 | 24 | 36 |
| Local + escore de quadro | 193 | 24 | 0 |
| Local + escore e suporte | 193 | 24 | 0 |

O componente local obteve maior teto nesse teste, embora a perda BCE de validação do contextual seja menor. O gate de escore elimina os 36 OOD do envelope local sem sacrificar gold representável. Adicionar suporte duro não altera as métricas desta amostra; por isso não há evidência experimental de benefício adicional da regra $D$. A comparação E-026 e E-027 envolve novos dados e modelos, não uma ablação causal isolada. Os modelos local/context foram pareados para a comparação de representação.

| Pipeline | Exatos / 265 | Errados / emitidos | OOD aceitos / 108 | Novel exatos / 36 |
|---|---:|---:|---:|---:|
| E-026 congelado | 136 | 27/163 | 16 | 3 |
| E-027 revisor sem guarda | 193 | 0/193 | 0 | 24 |
| E-027 completo | 181 | 0/181 | 0 | 12 |

A cobertura geral sobe de 51,32% para 68,30% e risco observado cai de 16,56% para zero. Mas em topologias inéditas alcança só 33,33%, aquém do critério de 50%. O revisor acerta os 24 casos representáveis de topologia nova; a guarda rejeita todos os 12 nested_right corretos. Nos stress cegos, o revisor aceita 192/192 positivos e 120/240 negativos; o guarda 180/192 e 0/240, incluindo todos os 120 blind_gold_removed rejeitados. O guarda aprendeu a recusar casos incompletos, mas às custas de conjuntos certos. Não houve OOD com envelope não vazio na rota fatorada do teste, nem adições/substituições/remoções irrelevantes em stress; logo não podemos afirmar que a guarda tenha aprendido tais contrastes aqui. Recusa de OOD nessa amostra é efeito de geração.

**Diagnóstico posterior (não usado para ajustar):** dos 72 golds ausentes, todos pertencem a seis moldes com intenção. O treino de gerador usa dois modificadores nas marcas de intenção ("cuidadosamente ainda"), outras partições usam um. Isso é confundimento de comprimento com partição. Por exemplo, "idealizara enfaticamente a revisão do cercado" tem chave suportada, mas escores de quadro .561 e papel event .009, abaixo dos limiares. A presença de suporte não resgata a negativa da cabeça. "idealizara enfaticamente cancelara o cadastro no cercado" tem score de intend .069. Já em cond_nested_right, o gerador e revisor resolvem, mas o guarda, com confiança .785961 no caso test_00, recusa por limiar .9. Propor nova hipótese exige novos dados, não alterar thresholds com base nesses exemplos.

**Decisão experimental: target_pass=false.** Preservar resultados e checkpoint, não substituir E-026. O código é utilizável apenas como laboratório explícito. 951 testes automatizados, 5 verificações CLI e reprodução de corpus/checkpoint/relatórios demonstram funcionamento e determinismo do experimento, não aprovação da hipótese geral. A próxima etapa cruzará os comprimentos e tipos de modificador com papéis, objetos e posição de modo independente e estudará guardas que compõem evidências por constituintes.

### VI. Auditoria prática e exercícios

Na raiz athenas-zero:
~~~bash
export PYTHONPATH=src
python -m athenas_zero factor-scope-set --grammar examples/operators/grammar.json --contract examples/temporal/contract.json --checkpoint models/factor_scope_pt_v1/factor_scope_v1.json --text 'se declarara enfaticamente que confirmara a remessa no cercado então desmentira expressivamente que cancelara o cadastro no cercado'
python data/factor_scope_pt_v1/build_corpus.py
python experiments/train_factor_scope.py
python -m unittest discover -s tests
~~~

Consulte [relatório](../experiments/results/factor_scope_v1.json) e [casos](../experiments/results/factor_scope_cases_v1.json). A saída do CLI é proposta sem estado, com diagnósticos de quantidade de papéis e quadros suportados. Não utilize checkpoint de pesquisa para executar ações, nem edite limiares para forçar aceite. O exemplo permite uma estrutura novel correta na convenção.

1. **Prova de invariância:** demonstre a igualdade dos logits para spans iguais em contextos distintos. Dê contraexemplo em que dois spans semanticamente semelhantes não possuem features iguais.
2. **Fatoração:** calcule as chaves para autorização de passagem, confirmação de remessa e autorização de remessa. Com as duas primeiras no suporte, quais pares passam a máscara? Por que a máscara pode rejeitar frase natural válida?
3. **Conjuntos:** prove $A_F\le A_S\le A_L$ quando os limiares são fixos. Por que a comparação sob limiares calibrados independentemente não precisa respeitar essa inclusão? Construa um caso em que retirar um papel elimina todas as árvores.
4. **Estatística:** calcule a cobertura geral e novel dos dois pipelines E-027; explique por que 181/265 pode satisfazer uma meta e simultaneamente falhar outra. Calcule o risco E-026 sobre emitidos, não todos os exemplos. Explique por que 0/108 não é certeza de risco populacional zero.
5. **Desenho fatorial:** tome três comprimentos de modificador e quatro famílias de intenção. Construa uma matriz de combinações treino/validação/calibração/teste de modo que todos os fatores apareçam em treino, mas algumas combinações sejam reservadas. Defina um teste que distinga invariância a comprimento de memorização de frase.
6. **Guarda:** considere as duas árvores condicionais nested_right completas. Proponha uma função que agregue evidência por filhos e penalize grupos incompletos sem inferir que um texto longo é suspeito. Qual experimento compararia essa função com a guarda global?
7. **Ética metodológica:** explique por que baixar o limiar de .9 depois de observar .785961 no teste transformaria o teste em ajuste. Como propõe uma nova experiência e como registra uma não promoção?

**Competência esperada:** formular invariância como propriedade matemática, construir modelos de características fatoradas e ablações, distinguir restrição operacional de semântica aberta, medir generalização por estratos, identificar confundimentos e preservar uma falha experimental em vez de ocultá-la.

## Laboratório 0.2.8 — Invariâncias condicionais, aprendizado de licenças e consenso composicional

### I. Invariância não é equivalência de sentido

Em E-027, a localidade garantia que um span idêntico deslocado na frase produzisse as mesmas características; não protegia contra a mudança de adverbiais internos. E-028 contrasta três abstrações da sequência lexical no domínio fechado da chart. A hipótese é mais forte, e por isso mais arriscada: um operador reconhecível deveria continuar reconhecível quando um adorno permitido é deslocado ou acrescentado dentro do seu constituinte. Não supomos que qualquer alteração em português preserve significado. O sufixo `-mente` é somente um detector de superfície; "supostamente" pode afetar a força epistêmica do evento. Esta distinção será a causa de nossa refutação experimental.

### II. Estimar licenças por suporte em famílias distintas

Seja $s=x_{i:j}$ o span, $r$ um rótulo em event, report, negate, intend ou possible, e $\phi_m(s,r)$ a chave na modalidade $m$. Para eventos, a chave invariante conserva os núcleos e a cauda artigo/objeto/relação, abstrai o local quando possui uma palavra e retira até dois advérbios de superfície em slots elegíveis. Para operadores, preserva a sequência restante; o modelo literal mantém o adverbial, e a ablação head_only ignora o quadro do evento. A tabela não lista manualmente pares de verbo e objeto: aprende-os dos dados rotulados.

Se $F$ é o conjunto de famílias de treinamento, a frequência de suporte é

$$
n_m(r,k)=\sum_{f\in F}\mathbf 1[\exists\,(s,r)\text{ anotado em } f:\phi_m(s,r)=k].
$$

O estimador de licença é $L_m(s,r;h)=\mathbf 1[n_m(r,\phi_m(s,r))\geq h]$, condicionado à forma válida e ao limite de span. Observe que duplicar cem vezes a mesma anotação na mesma família não aumenta esse suporte. Isto não é probabilidade calibrada: um limiar de três famílias não implica 75%, 95% ou confiança estatística. É uma decisão discreta de aprendizagem supervisionada por contagem, sem descida de gradiente. Regras de forma são viés indutivo explícito; não são aprendidas. Um núcleo realmente desconhecido, ou um evento com objeto novo, pode ficar de fora.

Exemplo: `autorizara a passagem no jardim` e `autorizara calmamente atentamente a passagem no pomar` têm chave invariante (autorizara, a, passagem, no, @place). `autorizara a remessa no jardim` tem chave diferente. Na ablação head_only as duas primeiras relações podem colidir com a terceira. O contraste mede se preservar o objeto ajuda a recusar relações fora do domínio; não generaliza a sinônimos.

### III. A segunda floresta como crítica de completude

Para um texto $x$, a chart acíclica e limitada calcula $\mathcal C(x,L)$, o conjunto de assinaturas completas permitido pelo lattice de papéis. Treinamos as licenças $L_g$ e $L_c$ em famílias separadas e usamos a regra

$$
\widehat Y(x)=\begin{cases}
\mathcal C(x,L_g), & \mathcal C(x,L_g)=\mathcal C(x,L_c)\ne\varnothing,\\
\varnothing, & \text{caso contrário}.
\end{cases}
$$

A função `critique` recebe texto, aliases declarados e assinaturas candidatas; rederiva a floresta via licenças próprias, preservando ambiguidades. Ela não recebe o conjunto gold ou uma referência de árvore antes da remoção. Se $G=\{a,b\}$ e a proposta é $\{a\}$ enquanto o crítico reconstitui $G$, recusa o candidato inteiro. Se ambos omitem $b$, a igualdade não detecta o erro. Mais profundamente, se a transformação $\phi_m$ colide para uma expressão válida e um foil, e os dois modelos compartilham essa transformação, diversificar as famílias de treino não resolve a colisão. Independência do conjunto de ajuste não é independência dos erros. O algoritmo não avalia a verdade da proposição, só compara conjuntos de análise.

### IV. Planejamento experimental e resultado

Foram construídas 2.178 frases autorais em seis partições. Cada partição cruza quatro flexões/raízes de referência com 0/1/2 modificadores; adverbiais e locais separam famílias, embora núcleos e quadros se repitam. A topologia inédita é uma recombinação da gramática existente. O gold é a floresta de papéis autorais fechada pela própria chart: não é avaliação independente do português. Os limiares (1–4) são escolhidos em validações separadas, resultando em 1 para literal, 3 para invariante e head_only, 3 para crítico. A calibração anterior ao teste verifica cobertura, risco, OOD por estrato e stress; todas as suas metas passaram. Nenhum peso, tabela ou limiar foi corrigido após medir o teste. Consulte [relatório](../experiments/results/constituent_scope_v1.json) e [casos](../experiments/results/constituent_scope_cases_v1.json).

| Método | Exatos / 253 | Falsos aceites OOD / 156 |
|---|---:|---:|
| E-027 congelado | 36 | 0 |
| Literal | 81 | 0 |
| Invariante | 253 | 24 |
| Só núcleo | 253 | 120 |
| Invariante e consenso | 253 | 24 |

O modelo recupera 48/48 papéis de intenção contra 0/48 na referência congelada; 36/36 topologias novas e 84/84 conjuntos ambíguos. Contudo, a análise por categoria é determinante. Todos os 24 foils de postura epistêmica foram erroneamente aceitos; 24/156 = 15,38% OOD, acima da meta de 10%. O risco condicional aos emitidos é 24/277 = 8,66%; passar nesse índice e no de cobertura não autoriza ignorar o erro OOD. O teste de remoção cega rejeitou 240/240 negativos por supressão de assinatura, mas o crítico aceitou 24/24 negativos naturais de postura. Logo, a crítica não melhorou a qualidade natural em relação à tabela invariante. O resultado é **não promovido**, embora o software esteja completo como investigação.

### V. Exercícios de engenharia e raciocínio científico

1. Demonstre por que $n_m$ não muda ao repetir uma frase no mesmo grupo, mas pode crescer ao observá-la em outro. Explique por que isso não estabelece independência estatística.
2. Calcule manualmente as taxas de risco e de OOD do modelo head_only (120/373 e 120/156) e compare com invariante. Qual comparação testa a contribuição do quadro? Por que a ablação não demonstra compreensão semântica de todos os objetos?
3. Rode o comando `constituent-scope-set` do [manual](OPERACAO.md), com `registrara atentamente que autorizara a passagem no jardim`. Inspecione todas as assinaturas, a diferença entre ambiguidade e recusa e os campos de operações. O CLI devolve código 4 em ambos os casos de ambiguidade/recusa; o campo `status` distingue-os.
4. Sem alterar E-028, proponha um novo desenho experimental com adverbiais neutros e modais em todas as divisões, novas famílias de teste, e duas formas de crítica com evidência diferente. Fixe critérios de risco por classe antes de medir. Discuta a tensão entre abster-se diante de modificadores desconhecidos e preservar capacidade útil.
5. Reproduza corpus, checkpoint e relatórios, depois execute a suíte de testes. Explique por que testes unitários aprovados (981/981) e falha da hipótese (target_pass=false) podem coexistir.

**Competência esperada:** distinguir invariância de equivalência semântica, contagem supervisionada de estimação probabilística, consenso estrutural de certificação semântica; desenhar ablações, detectar colisões de representação e respeitar critérios de promoção previamente definidos.


## Laboratório 0.2.9 — Função lexical, modalidade explícita e generalização seletiva

### I. Uma transformação que apaga informação não sabe o que perdeu

E-028 aceitava `autorizara supostamente a passagem no jardim` na mesma classe que um evento sem postura epistêmica. O sufixo `-mente` não diz se a palavra especifica maneira, possibilidade, necessidade, negação ou outra relação. Nossa nova hipótese é separar forma, papel e posição; um marcador que altera a modalidade precisa ser representado, ou recusado quando sua posição não está modelada. Na convenção finita deste experimento, `supostamente autorizara a passagem no jardim` recebe uma árvore possible(event), ao passo que o marcador epistêmico interno é OOD. Isso não afirma que `supostamente` seja sempre sinônimo de possibilidade em português, nem que a frase interna seja agramatical.

### II. Evidência lexical supervisionada e abstinência

Para função $k\in\{neutral,possible,negate,other\}$, palavra $w$ e famílias $F$, conte

$$
n(w,k)=\sum_{f\in F}\mathbf1[\text{há uma ocorrência anotada de }(w,k)\text{ em }f].
$$

A política exata atribui função quando a palavra possui uma única classe observada e $n(w,k)\ge2$. Se houver conflito ou contagem insuficiente, não classifica. Duplicar anotações de uma mesma família não aumenta suporte. Para desconhecidos com sufixo `mente`, a sondagem `prefix` remove esse sufixo, compara prefixos do núcleo de tamanhos 6, 5 e 4 e exige unanimidade de pelo menos duas superfícies observadas, cada uma com o suporte mínimo. Por exemplo, `atentamente` e `atenciosamente` compartilham `aten`; isso fornece uma hipótese de classe para uma nova palavra com esse prefixo. Mas prefixos podem ser iguais em palavras com sentidos opostos. A regra não é compreensão morfológica ou semântica geral. Desconhecidos não recebem uma classe automaticamente, e o experimento não aprende com o próprio teste.

A chave funcional de um evento preserva sua relação núcleo–objeto, só remove modificador reconhecido como neutral nos slots permitidos, e nunca remove possible/negate/other. Marcador simples possible/negate em prefixo recebe licenciamento de papel explícito. Assim o modelo não confunde, por construção, o evento proposto com um evento sob modalidade. Os papéis da chart são análises estruturais, não verdades sobre o mundo.

### III. Por que pedir duas evidências diferentes?

Em E-028 ambos os modelos apagavam advérbios pelo mesmo sufixo. A probabilidade de dois erros não se multiplica automaticamente: $P(A\cap B)=P(A)P(B\mid A)$, igual a $P(A)P(B)$ somente sob independência. Na versão nova, o gerador usa rótulos funcionais do seu conjunto de ajuste e a crítica aprende a superfície literal das anotações de papel em outras famílias, sem receber os rótulos de função. A crítica rederiva árvores pela chart. Mesmo assim há dependência: mesma gramática, núcleos, convenção e desenho sintético. O preço da estratégia é que o crítico pode rejeitar uma análise correta por não conhecer a superfície. A igualdade de florestas é critério operacional, não prova de compreensão ou verdade.

### IV. Avaliação por estrato: o erro muda de natureza

O corpus E-029 tem 2.010 frases, 6 divisões e 385 elementos de teste; separa 253 válidos (48 com superfícies novas) e 132 OOD. Os núcleos e 12 superfícies conhecidas se repetem intencionalmente e as superfícies de novidade são disjuntas do ajuste, da validação e da calibração. O gold deriva dos papéis autorais pela chart. Limiares foram escolhidos antes do teste, com calibração separada. A comparação é no mesmo corpus novo:

| Método | Exatos / 253 | OOD emitidos / 132 | Exatos com superfície nova / 48 |
|---|---:|---:|---:|
| E-028 congelado | 121 | 48 | 12 |
| Função exata | 205 | 0 | 0 |
| Sondagem prefixal | 229 | 0 | 24 |
| Prefixo + crítico literal | 205 | 0 | 0 |

A crítica preserva 36/36 recombinações inéditas (vocabulário conhecido) e 48/48 conjuntos ambíguos; não confundir novidade topológica com lexical. A sondagem por prefixo classifica corretamente 30/72 ocorrências inéditas, e abstém 42/72. Em nível de frase, ela recupera 24/48 válidos novos; o crítico recusa as 24 recuperadas por ausência de evidência literal e as restantes também não são emitidas. O consenso tem cobertura global 205/253=81,03% e OOD 0/132, mas cobertura inédita 0/48. A meta de >=50% para cada estrato inédito falha, ainda que o risco empírico dos 205 emitidos seja zero. Não promover. Um intervalo de confiança binomial simples também seria inadequado como prova abrangente, pois as observações são correlacionadas por superfícies e famílias.

### V. Exercícios de investigação

1. Explique por que reconhecer exatamente 600/600 ocorrências conhecidas não demonstra generalização lexical. Como mudaria o experimento se as palavras de treino e teste fossem todas disjuntas?
2. Use a regra de dois núcleos de superfície e a equação de apoio familiar para construir manualmente uma classificação de modificador. Crie um caso hipotético de conflito e mostre por que a política deve abster-se. 
3. Execute `functional-scope-set` do [manual](OPERACAO.md). Compare `supostamente autorizara a passagem no jardim`, `autorizara supostamente a passagem no jardim` e `autorizara atentivamente a passagem no jardim`. Inspecione os campos `modifier_evidence`, `critic_agrees` e `status`. Por que o terceiro pode ter função estimada pelo prefixo e mesmo assim ser recusado?
4. Calcule o ganho da sondagem prefixal isolada (24/253 de cobertura adicional (9,49 pontos percentuais)) e a perda introduzida pela crítica. Proponha uma fonte de evidência contextual que o crítico possa aprender sem memorizar toda a superfície. Como testar os erros conjuntos sem reaproveitar as frases de teste?
5. Reproduza o relatório e a suíte unitária; explique por que 1019 testes de software aprovados e `target_pass=false` são resultados compatíveis.

**Competência esperada:** diferenciar conhecimento lexical fechado, generalização seletiva, composição de escopo e calibração por estrato; raciocinar sobre evidência dependente, abstinência e limites de uma hipótese morfológica. E-029 não interpreta linguagem livre nem executa ações.


## Laboratório 0.2.10 — Aprendizagem contextual condicionada e limites da corroboração

### I. O que é possível aprender sem conhecer a palavra?

Em E-029 identificamos que uma regra morfológica conseguia produzir algumas hipóteses inéditas, mas a crítica exigia suporte literal. Nesta etapa distinguimos duas tarefas: identificar a função de uma palavra sem informação alguma e identificá-la com exemplos de apoio. A primeira não é identificável em geral: uma sentença isolada com palavra inventada poderia ter diferentes interpretações, todas consistentes com a mesma superfície. A segunda admite aprendizagem condicionada. Recebemos descrições locais e alegações de paráfrase para o modificador; não consultamos a internet e não persistimos a hipótese como fato.

### II. Classificação a partir de contexto mascarado

Suponha a descrição `a nota com suavemente descrevia maneira e modo`. Remova a palavra a inferir e construa um conjunto de palavras-pista. Para classe $k$, seja $n_{kw}$ o número de descrições distintas rotuladas que contêm $w$; conservamos o vocabulário discriminativo $V$ com contagens diferentes entre classes. Para um conjunto de pistas conhecidas $D$ de tamanho pelo menos 2, calcule o log-score

$$
\ell_k(D)=\sum_{w\in D}\log\frac{n_{kw}+1}{\sum_{u\in V} n_{ku}+|V|},\qquad
s_k(D)=\frac{e^{\ell_k(D)}}{\sum_j e^{\ell_j(D)}}.
$$

A suavização evita logaritmo de zero; o prior é uniforme. O score $s$ é normalizado, mas não é necessariamente a probabilidade verdadeira de uma classe. No experimento, exigimos dois contextos mascarados distintos com mesma classe e score individual acima do limiar 0,95 escolhido na validação. A máscara impede que a palavra-alvo seja a pista direta; não impede que as descrições contenham vocabulário fortemente discriminativo por construção. Neste corpus todas as 24 pistas já foram observadas no ajuste. Logo o experimento testa transferência para novas superfícies em descrições controladas, não compreensão de vocabulário totalmente novo em texto livre.

### III. Corroboração por alinhamento

A segunda derivação recebe somente dois pares de frases alegadamente equivalentes: `ele anotou suavemente a informação` e `ele anotou atentamente a informação`; outro par usa âncora distinta e outro esqueleto. Verificamos igualdade de tokens fora de uma única substituição e classe conhecida da âncora. Dois esqueletos e duas âncoras reduzem a repetição trivial. Isso não demonstra que as frases tenham de fato o mesmo significado. O gerador recebe os contextos; o crítico recebe os pares; cada um tem sua lexicon e tabela de papéis supervisionadas em famílias próprias. Duas árvores completas são comparadas como conjuntos de assinaturas (não escolher arbitrariamente uma alternativa). A adequação dos testemunhos é condição de aprendizagem, não fonte de certeza objetiva.

### IV. Evidência, ambiguidade e contraexemplo

O novo corpus tem 1.454 frases-alvo, dividido em seis partes. No teste, 185 válidas segundo o protocolo (48 com palavras novas e evidência adequada) e 120 que exigem recusa, das quais 48 seriam estruturalmente possíveis, mas carecem de apoio concordante. O gold operacional é diferente do gold estrutural; OOD não é sinônimo de agramaticalidade. Os modelos históricos recebem somente frase-alvo; compare também as ablações da arquitetura nova. Resultados:

| Método | Exatos / 185 | Aceites indevidos / 120 |
|---|---:|---:|
| E-029 congelado | 137 | 0 |
| E-030 sem apoio | 137 | 0 |
| Contexto isolado | 185 | 24 |
| Pares isolados | 185 | 24 |
| Consenso | 185 | 8 |

O contexto combinado com uma paráfrase alinhada recupera 48/48 válidos inéditos, contra 0/48 sem apoio. O consenso preserva 40/40 topologias inéditas e 40/40 ambiguidades. Mas todos os oito foils de corrupção conjunta são aceitos: o conjunto de descrições induz a classe neutral e os pares mentem coerentemente sobre a equivalência, embora o modificador não seja neutro na convenção. Um observador que recebe exatamente os mesmos dados em dois mundos em que a verdade é diferente não tem uma função determinística capaz de distingui-los. Se $X$ é o conteúdo observável e $Y$ a verdadeira classe, não há como garantir $\widehat Y(X)=Y$ para ambos os mundos se $X$ é igual e $Y$ difere. Precisaríamos de evidência extra, uma hipótese de confiança ou uma resposta de incerteza.

Taxas: 8/120 =6,67% de aceites indevidos em todo o conjunto, 8/193 =4,15% de risco condicional; 8/8 =100% de falha no grupo conjuntamente corrompido. Mesmo que as médias passem, o estrato falha; pesquisa não promovida. A calibração já revelou a limitação, sem retocar a hipótese e o teste. O próximo problema não é aumentar cegamente a confiança, mas diferenciar evidência alegada, procedência, dependência e credibilidade.

### V. Exercícios de pesquisa

1. Calcule os scores de duas classes para três palavras-pista usando contagens hipotéticas e suavização +1. Mostre o efeito de uma palavra recorrente em ambas as classes e por que o score não é uma garantia de semântica.
2. Crie dois contextos distintos sobre uma palavra inventada e dois pares alinhados com âncoras conhecidas. Faça uma cópia supervisionada do exemplo de evidência e observe o que ocorre ao repetir exatamente o mesmo testemunho. Não altere o corpus de teste publicado.
3. Execute o [manual](OPERACAO.md) com o exemplo `suavemente`; depois use o objeto vazio com `contexts` e `pairs` vazios. Compare `status`, `needs_evidence` e `critic_agrees`. Explique por que o checkpoint não aprende de forma persistente com a primeira chamada.
4. Demonstre o argumento de dois mundos indistinguíveis e proponha um protocolo de procedência e evidência independente. Por que assinar uma afirmação digitalmente não garante que ela seja verdadeira? Como confrontar fontes dependentes sem simplesmente contar testemunhos?
5. Reproduza o relatório; diferencie 1061 testes unitários aprovados e a contraprova que impede a promoção. Calcule os indicadores por estrato e explique por que 185/185 válidos não é compreensão geral do idioma.

**Competência esperada:** implementar e auditar um modelo probabilístico simples, entender aprendizagem condicionada, diferença entre rótulo e testemunho, alinhamento versus equivalência, dependência de erros e limites epistêmicos;
formular critérios de confiança e experimentos com fontes sem confundir corroboração interna com verdade externa.


## Capítulo 15 — Trilha avançada e formação profissional

### 15.1 Currículo e pré-requisitos

O presente volume fornece uma primeira exposição fundamentada, não um substituto de todas as disciplinas universitárias. A progressão a seguir exige estudo dedicado e implementação. A duração dependerá do diagnóstico e da disponibilidade; a ordem de dependências é mais importante que um calendário rígido.

| Unidade posterior | Fundamentos exigidos | Conteúdo a aprofundar | Evidência de domínio |
|---|---|---|---|
| Matemática elementar e pré-cálculo | Aritmética | Equações, desigualdades, exponenciais, logaritmos, trigonometria, funções e gráficos | Resolver e justificar problemas inéditos |
| Cálculo I | Álgebra e funções | Limites rigorosos, continuidade, diferenciação e integração; teoremas do valor médio e fundamental | Demonstrações e modelagem de taxa de variação |
| Cálculo II | Cálculo I | Técnicas de integração, sequências, séries, Taylor, convergência | Justificar critérios de convergência e aproximação |
| Cálculo multivariável e vetorial | Cálculo I, vetores | Gradiente, jacobiano, Hessiana, integrais múltiplas, divergência, rotacional e teoremas integrais | Derivar gradientes de funções vetoriais e otimizar com restrições |
| Álgebra linear rigorosa | Álgebra | Espaços, bases, sistemas, transformações, espectro, SVD, mínimos quadrados | Implementar operações e decomposições; provar propriedades |
| Análise real | Cálculo e lógica | Completude, convergência, continuidade uniforme e séries de funções | Demonstrar resultados com quantificadores |
| Equações diferenciais | Cálculo e álgebra linear | EDOs, sistemas, estabilidade; introdução a EDPs | Resolver e simular sistemas dinâmicos |
| Probabilidade e estatística | Cálculo e conjuntos | Distribuições, variáveis conjuntas, LLN, CLT, estimação, Bayes e inferência | Quantificar incerteza e avaliar experimentos |
| Métodos numéricos | Cálculo e álgebra linear | Condicionamento, erros, solução de sistemas, diferenciação e integração numéricas | Comparar estabilidade e erro de algoritmos |
| Matemática discreta e lógica | Álgebra | Combinatória, grafos, provas, lógica proposicional e predicados | Implementar busca e inferência |
| Otimização avançada | Cálculo multivariável | Convexidade, Lagrange, KKT, SGD, momentum, Adam, regularização | Derivar e comparar otimizadores |
| Ciência da computação | Programação | Estruturas de dados, complexidade, sistemas, arquitetura, bancos de dados, concorrência | Construir programas testáveis e medir eficiência |
| ML clássico | Estatística e otimização | Regressões, árvores, k-NN, SVM, PCA, clustering, avaliação | Implementar baselines, comparar e justificar escolhas |
| Deep learning | Álgebra linear e cálculo | MLP, CNN, RNN, normalização, inicialização, autodiff, treinamento | Implementar backprop e treinar modelos próprios |
| Linguística e NLP | Probabilidade, programação | Morfologia, sintaxe, semântica, corpora, tokenizadores, embeddings, modelos sequenciais | Construir tokenizador e modelo de linguagem |
| Transformers e pós-treino | Deep learning, NLP | Atenção, posição, máscaras, pré-treinamento autorregressivo, ajuste por instruções, avaliação e preferências | Treinar modelo próprio pequeno e medir seu comportamento |
| Aprendizado por reforço | Probabilidade, sistemas | Processos de decisão de Markov, Bellman, exploração, políticas e valor | Resolver ambiente sintético com baseline |
| MLOps e engenharia de IA | Software, ML | Dados, rastreamento de experimentos, checkpoints, monitoramento, segurança e implantação | Pipeline reproduzível, análise de recursos e documentação |
| Tópicos de pesquisa | Disciplinas anteriores | Teoria da informação, causalidade, aprendizado neuro-simbólico, interpretabilidade e arquiteturas cognitivas | Protocolo de pesquisa, ablação e relatório crítico |

Análise complexa, teoria de grupos, topologia, geometria diferencial, cálculo tensorial e análise funcional poderão constituir uma trilha matemática adicional, sobretudo para formação científica abrangente. Não são pré-requisitos universais do primeiro modelo de linguagem, mas não devem ser excluídos do projeto educacional.

### 15.2 Método de estudo de cada ciclo

1. Leia o capítulo, identifique símbolos e reconstrua uma definição em suas palavras.
2. Resolva um exemplo manual, antes de observar o programa.
3. Acompanhe a implementação realizada pelo assistente, questionando as escolhas.
4. Preveja a saída para um caso novo; compare com a saída real quando o código for executado.
5. Leia o teste que valida a propriedade e proponha um teste que possa fazê-lo falhar.
6. Registre o conceito aprendido e uma limitação no diário do projeto.

Não se exige que o estudante escreva todo o código. Exige-se que possa explicar como ele funciona, localizar falhas e identificar o que seria necessário para reproduzir o resultado. A autonomia progressiva será avaliada por problemas novos, não pela quantidade de páginas lidas.

### 15.3 Primeiro ciclo dirigido: 0.0.1

**Matéria:** capítulos 2 a 4. **Problema:** representar objetos numéricos, validar dimensões e implementar operações elementares.

O núcleo numérico foi criado e testado na versão 0.0.1; consulte o Laboratório 0.0.1 desta apostila. O estudante deverá justificar o produto interno, calcular uma multiplicação manual e descrever como detectar uma incompatibilidade dimensional. As funções de ativação e as derivadas do primeiro neurônio estão implementadas na versão 0.0.2 (Laboratório 0.0.2). A regressão e o gradiente da perda foram implementados em 0.0.3; a rede multicamadas e sua retropropagação foram validadas em 0.0.4. Consulte os respectivos laboratórios. A memória e inferência simbólica foram implementadas em 0.0.5 (Laboratório 0.0.5); a representação linguística com tokenizador próprio e baselines probabilísticos foi concluída em 0.0.6 (Laboratório 0.0.6). O modelo neural de linguagem foi treinado do zero em 0.0.7 (Laboratório 0.0.7). Atenção causal e um Transformer pequeno foram implementados e avaliados em 0.0.8 (Laboratório 0.0.8); a atenção aprendida não superou os controles neste experimento. A integração experimental de recuperação, inferência, crítica e seleção de formulações foi implementada e avaliada em 0.0.9 (Laboratório 0.0.9). O protótipo de pesquisa auditável foi consolidado em 0.1.0 (Laboratório 0.1.0 e manual OPERACAO.md). A próxima etapa proposta é interpretação controlada de enunciados em português.

---

## Laboratório 0.2.11 — Proveniência, confiança e contestabilidade

### 1. Problema epistemológico

Quatro depoimentos podem descrever o mesmo fenômeno e ainda repetir uma única notícia. Contar depoimentos não conta observações independentes. A contraprova E-030 demonstrou que dois canais de análise podem concordar incorretamente. Em E-031 acrescentamos metadados sobre a fonte; não introduzimos um detector de mentiras. Uma alegação contém dados; a procedência descreve a história desses dados; a verificação de verdade requer confronto com evidência adequada.

### 2. Modelo matemático de linhagem

Seja G um grafo dirigido acíclico, com uma aresta de um documento à fonte da qual deriva. Para um vértice v sem pais, R(v) = {v}. Caso contrário, R(v) é a união dos conjuntos R(p) de todos os pais p. Calculamos R pela ordem topológica dos vértices, rejeitando ciclos, pais ausentes e IDs duplicados. Uma raiz recebe autorização por decisão do operador, não pela própria fonte derivada. Um documento de múltiplos pais herda todas as raízes, inclusive as revogadas.

Para testemunhos i e j sobre a mesma palavra, exigimos R(i) ∩ R(j) = ∅ e autorização de cada raiz de cada conjunto. Exemplo: R(A)={x,y}, R(B)={z}, R(C)={y,w}; A e B passam o contraste de linhagem; A e C não. Isso é uma condição suficiente para separação **no grafo fornecido**, não para independência estatística ou causal no mundo. A implementação conservadora rejeita o pacote inteiro ao encontrar falha; não procura a combinação mais conveniente.

### 3. Integridade e limites

SHA-256 transforma uma representação canônica em digest de 256 bits. O digest do testemunho inclui seu canal, evitando reutilizar livremente um registro de contexto como paráfrase. O hash esperado do registro precisa vir de uma referência controlada pelo operador. Se o mesmo remetente puder trocar conteúdo e hash, comparar os dois nada afirma sobre procedência. O pin não é assinatura digital; os identificadores não são identidades autenticadas externamente. Mesmo um registro congelado pode documentar uma afirmação falsa. Confira o código [provenance.py](../src/athenas_zero/provenance.py).

### 4. Avaliação científica

O checkpoint de E-030 foi congelado. Compare cinco rotas no mesmo novo teste contrafactual (248 episódios, 56 distintos textos, 8 famílias):

| Rota | Acertos/56 | Aceites indevidos/192 |
|---|---:|---:|
| Sem apoio | 16 | 0 |
| Conteúdo, sem controle | 56 | 136 |
| Integridade | 56 | 88 |
| Confiança adicional | 56 | 48 |
| Independência adicional | 56 | 8 |

A política completa conservou 56/56 acertos, recusou 184/192 negativos e manteve 8/8 conjuntos ambíguos. Em 8/8 corrupções por fontes autorizadas e formalmente independentes, continua emitindo proposta indevida. O risco condicional é 8/(56+8)=12,5%, não 4,17% (esta última é a taxa de aceites entre negativos). O alvo de risco e a meta por estrato falham. O corpus inclui as condições artificiais de falha deliberadamente e as observações compartilham famílias: as proporções são descritivas, não probabilidade de erro no mundo. Não houve promoção.

### 5. Exercícios

1. Desenhe um DAG de quatro testemunhos e dois ancestrais comuns. Calcule os conjuntos de raízes; analise o efeito de revogar um ancestral.
2. Troque um caractere de um testemunho do exemplo em examples/provenance; não altere o registro ou pin. Reexecute a CLI e examine o diagnóstico.
3. Explique por que trocar o registro e fornecer seu novo hash pelo mesmo canal de uma fonte não garante procedência. Como um operador manteria o pin independente?
4. Calcule as duas taxas de erro, 8/192 e 8/64. Explique por que cobertura perfeita e 1104 testes unitários aprovados não implicam validade da hipótese.
5. Proponha um teste que possa refutar uma afirmação mesmo se quatro fontes independentes aparentes a sustentarem. Separe proposição, prova, contraprova e fatos observados.

**Laboratório reproduzível:** execute os comandos da seção 27 do [manual](OPERACAO.md). O [protocolo](../data/provenance_pt_v1/PROTOCOL.md) fixou metas antes da avaliação; os dois relatórios são artefatos reprodutíveis, incluindo a contraprova. 

## Laboratório 0.2.12 — Contraexemplos, identificação e verificação finita

### 1. Falsificabilidade em um universo controlado

A proveniência diz de onde veio a informação; uma contestação pergunta como ela se comporta sob uma experiência. Não encontrar erro não equivale a certificar o enunciado. Se o domínio é finito, uma enumeração completa pode estabelecer igualdade de duas funções naquele domínio, condicionada à confiabilidade das observações.

Neste laboratório escolhemos D={(0,0),(0,1),(1,0),(1,1)}. Cada função recebe dois bits a,b. As quatro hipóteses foram estipuladas como análogos de funções lexicais, não como definição geral de palavras ou modalidades.

| (a,b) | neutral = a | possible = a OR b | negate = NOT a | other = a AND b |
|---|---:|---:|---:|---:|
| 0,0 | 0 | 0 | 1 | 0 |
| 0,1 | 0 | 1 | 1 | 0 |
| 1,0 | 1 | 1 | 0 | 0 |
| 1,1 | 1 | 1 | 0 | 1 |

### 2. Eliminação de hipóteses

Se O é um conjunto de triplas (a,b,resultado), o conjunto compatível H(O) contém as funções que coincidem com todas as observações. Uma contraprova é uma entrada em que o valor previsto não coincide com o observado. H vazio indica que nenhuma função da família explica os dados (ou que os dados são inconsistentes). H unitário distingue uma hipótese da família, mas não exclui uma função fora da família quando o domínio ainda está incompleto.

Por exemplo, observar neutral(0,1)=0 e neutral(1,0)=1 identifica neutral entre as quatro hipóteses. Uma quinta função g(a,b)=a AND NOT b também coincide nessas entradas e diverge em (1,1). Logo, identificação entre candidatos não implica verificação exaustiva. Duplicar uma observação não acrescenta entrada distinta. Duas saídas conflitantes para a mesma entrada violam a hipótese determinística e exigem recusa.

### 3. Integração com Athenas

E-031 ainda verifica procedência. E-032 recebe as hipóteses de função dos canais e as confronta com observações vinculadas à frase por digest de tokens e referência com pin separado. A política pública exige as quatro entradas e classe compatível única, igual à hipótese proposta, para cada palavra contestada. Não substitui automaticamente uma classe refutada nem ignora evidência inconsistente. Nenhum estado ou evento factual é executado. Propostas previamente conhecidas sem evidência nova permanecem não verificadas formalmente.

O gerador de casos usa máscaras de bits, não o algoritmo de contestação; os rótulos e máscaras latentes ficam no corpus de avaliação e nunca na API de inferência. Mesmo assim, a microsemântica e os dados têm autoria compartilhada. A prova de igualdade relativa à tabela recebida é válida no domínio estipulado; se a tabela é falsificada e o operador a aceita como referência, a verdade real não é recuperável por coerência interna. A referência completa fortalece o teste sem eliminar a necessidade de observação independente.

### 4. Evidência experimental

Em 288 episódios de teste (48 frases distintas, 8 famílias), E-031 aceitou indevidamente 208/248 casos negativos. A política de ausência de refutação aceitou 104, identificação única 56 e verificação completa 16. As quatro mantiveram 40/40 casos válidos. As últimas 16 falsidades têm tabelas completas coerentes e pins correspondentes; passam na validação relativa, mas não na referência latente da simulação. Risco condicional 16/(40+16)=28,57%, e taxa entre negativos 16/248=6,45%. O protocolo falhou nas metas de risco e estrato de referência falsa; não houve promoção. O aumento da taxa de risco em relação ao experimento anterior não é comparável diretamente porque o novo corpus e critérios operacionais diferem.

### 5. Exercícios

1. Calcule H(O) para O={(0,0,0)} e para O={(0,1,0),(1,0,1)}. Identifique uma quinta função que concorda parcialmente.
2. Altere uma observação no exemplo, preservando o pin original. Compare o erro de entrada com um pin atualizado que autentica integridade (mas não verdade).
3. Demonstre que há 2^4=16 funções binárias distintas D→{0,1}. Por que o conjunto inicial de quatro hipóteses não é exaustivo no espaço de funções?
4. Distinga os erros de aceitar uma referência incompleta correta e aceitar uma referência completa falsa. Como desenharia uma fonte observacional separada?
5. Reproduza os relatórios e explique por que 1142 testes aprovados não demonstram compreensão geral ou validação de eventos.

[Protocolo e corpus](../data/formal_challenge_pt_v1/README.md) · [implementação](../src/athenas_zero/formal_challenge.py) · [manual seção 28](OPERACAO.md).

## Laboratório 0.2.13 — Circuitos, reprodução e impossibilidade informacional

### 1. Observação declarada e reproduzível

Na etapa anterior, uma tabela exaustiva podia ser falsa. Uma alternativa em um domínio formal é fornecer uma referência que possa ser calculada, em vez de apenas suas saídas alegadas. O circuito não é uma fonte de verdade sobre o mundo; é uma especificação operacional de uma função. Uma divergência entre declaração e cálculo mostra incompatibilidade entre evidências, não automaticamente qual delas é verdadeira.

### 2. Circuitos e forma normal disjuntiva

Um circuito booleano é um DAG cujas entradas são bits e cujos vértices representam portas lógicas. Na ordem topológica, cada nó usa apenas valores já definidos. Exemplo: r = NOT(a), s = NOT(b), t = NAND(r,s). Pela lei de De Morgan, t = a OR b. Em quatro entradas possíveis, ambos têm tabela [0,1,1,1].

Toda função booleana de duas entradas pode ser representada por uma disjunção de termos mintermos: para cada par com saída 1, tome a conjunção de a ou NOT(a) e b ou NOT(b) conforme a entrada. A disjunção desses termos reproduz a tabela; se não há termos, a saída é constante 0. Há 2^4=16 funções distintas. Exatamente quatro compõem a família E-032. O teste unitário de E-033 percorre as 16, sem restringir os circuitos aos quatro candidatos.

### 3. Reconciliação

Dada a função de referência P, percorremos os quatro pares (a,b), produzindo R(a,b) por regras fixas. Para cada declaração (a,b,y), exigir y=R(a,b). Uma declaração ausente não é refutação; a referência executável pode completar as entradas faltantes. Entradas repetidas não criam observações independentes. Quando uma declaração difere, o mecanismo recusa em vez de substituir silenciosamente o dado. Depois aplica E-032 à tabela reproduzida. Não permite scripts arbitrários: portas, IDs, dependências, saída e limites são validados. O digest do programa fixa o artefato esperado, mas a validade do modelo continua uma premissa.

### 4. Limite lógico: entradas indistinguíveis

Seja X o conjunto dos dados de entrada ao mecanismo (frase + fontes + tabela + circuito + pins). Considere dois mundos possíveis, um em que X representa o comportamento verdadeiro, outro em que X é uma fabricação coerente. Para um decisor determinístico f(X), a saída é necessariamente a mesma nos dois mundos. Se as conclusões corretas são diferentes, pelo menos um erro é inevitável ao emitir a mesma conclusão. A abstinência ou a aquisição de nova informação discriminante são alternativas; fazer mais cálculos do mesmo X não resolve a diferença.

E-033 constrói 16 pares exatamente assim em cada divisão. A verificação da igualdade de entradas é feita no avaliador. A classe/máscara latente e o gabarito não entram na inferência. Essa contraprova demonstra a diferença entre reproduzir uma observação e estabelecer sua correspondência empírica.

### 5. Resultado experimental

Teste 360 episódios (48 frases, 8 famílias), 96 positivos e 264 negativos. A exigência operacional mudou desde E-032: uma declaração parcial correta pode agora ser completada pelo circuito.

| Rota | Acertos/96 | Aceites indevidos/264 |
|---|---:|---:|
| Sem apoio | 16 | 0 |
| E-032 | 40 | 104 |
| Verificar declaração | 40 | 16 |
| Replay sem reconciliar | 96 | 56 |
| Replay com reconciliação | 96 | 16 |

E-033 recupera 56 positivos corretamente e reduz 88 aceites indevidos no novo teste. Risco condicional 16/(96+16)=14,29%; 16/16 casos latentemente falsos e de dados indistinguíveis passam. Falham duas metas; não promovemos. Os resultados descrevem o protocolo sintético, não taxas reais do idioma. O código e relatórios são verificáveis em [replay.py](../src/athenas_zero/replay.py), [protocolo](../data/replay_pt_v1/PROTOCOL.md) e [manual](OPERACAO.md).

### 6. Exercícios

1. Desenhe circuitos equivalentes para a OR b usando somente AND e NOT, ou somente NAND. Compare as tabelas.
2. Construa um circuito XOR pela forma normal disjuntiva e explique por que E-032 precisa recusá-lo como fora das quatro funções.
3. No exemplo do manual com zero observações declaradas, acompanhe as quatro saídas reproduzidas. Adicione uma declaração incompatível, com pin atualizado para simular uma fonte íntegra porém contraditória; o circuito permanece congelado.
4. Identifique os inputs iguais de um par full/coherent_false. Demonstre por que nenhum algoritmo determinístico dos mesmos dados consegue separar os dois mundos.
5. Proponha uma nova observação que os distinguia e defina o que fazer se o mecanismo não tiver acesso a ela. Investigue aquisição de informação, não a repetição de uma verificação.

## Laboratório 0.2.14 — Aquisição ativa, árvores de decisão e custo de informação

### 1. Da recusa à pergunta

Se duas hipóteses são indistinguíveis pelos dados observados, repetir o mesmo cálculo não resolve a incerteza. Precisamos de uma observação que tenha previsões distintas nas hipóteses concorrentes. E-034 representa explicitamente as previsões de testes binários; recomenda o teste, mas não o executa. Separar planejador, fonte e resultado evita que o próprio planejador invente evidência.

### 2. Particionar hipóteses

Considere quatro hipóteses H00, H01, H10, H11 com previsões de bits para os testes a,b. Testar a divide H em duas classes de dois. Se o resultado observado é 1, restam H10,H11. Testar b distingue essas duas. Com custo 1 por teste, orçamento 1 garante no máximo duas hipóteses restantes; orçamento 2 garante identificação única. Se b estiver inacessível, a observação de a nunca distingue H10 de H11. Essa barreira é uma equivalência observacional, não falta de poder computacional.

### 3. Programação dinâmica minimax

Seja S o conjunto sobrevivente, b o orçamento restante e p uma sonda acessível com custo c(p). A resposta divide S em S0 e S1. Defina V(S,b) como o menor número de sobreviventes no pior caso possível. Podemos parar (|S|), ou escolher uma sonda discriminante, pagar c(p) e escolher o restante do plano após a resposta. Portanto:

V(S,b) = min(|S|, min_p max(V(S0,b-c(p)), V(S1,b-c(p)))),

onde o mínimo interno só contém sondas acessíveis, que dividem S e cabem em b. Cada ramo tem conjunto menor, o que garante término. Usamos memorizar subproblemas de máscara de hipóteses e orçamento. Uma sonda já observada tem previsão constante em S, então não precisa ser registrada na chave do planejador. A segunda recorrência G(S) calcula o menor custo no pior ramo necessário para garantia de unicidade, sem limite de orçamento; se não houver caminho para distingui-las, G é inexistente. Isso distingue falta de acesso de falta de orçamento.

O guloso considera somente redução imediata do pior conjunto por custo. O ótimo considera a continuação adaptativa. Minimizar pior resíduo não é minimizar custo esperado nem maximizar identificações médias; entre soluções de mesmo V, o desempate local favorece menor custo do próximo teste e ID. O objetivo ideal é verificável por enumerar todas as árvores admissíveis em um domínio limitado.

### 4. O que a garantia não significa

O histórico precisa ser íntegro, mas uma sequência falsa de respostas pode coincidir exatamente com as previsões de outra hipótese. Um resultado relativo à família de candidatos não estabelece que a hipótese verdadeira pertence à família. Um conjunto vazio sinaliza inconsistência; um conjunto unitário significa identificação somente sob as premissas do contrato. Por isso a saída declara observations_acquired=false e hypothesis_truth_verified=false.

### 5. Evidência experimental

54 contratos de teste e 549 episódios por método (contrastes repetidos por matriz): fixo 158, guloso 170, ótimo 174 identificações corretas; custos agregados 2688, 2116 e 2145. Ótimo iguala oráculo em 54/54 e melhora estritamente o pior resíduo em 9 comparações com fixo e 2 com guloso. Identifica os 155/155 episódios nos contratos cuja garantia cabe no orçamento; zero erro de identificação com oráculo ideal. Os 12/12 testes de respostas coerentemente falsas induzem identificação errada; não há promoção a verificador factual. Aprovação dos critérios finitos significa que o algoritmo resolve a tarefa matemática definida, não que adquira evidência real.

### 6. Exercícios

1. Faça a árvore de decisão das quatro hipóteses do exemplo, com custo de a=1 e de b=3. Determine V para orçamentos 0 a 4.
2. Se b estiver indisponível, calcule as classes de equivalência. Qual informação faltaria para distinguir cada par?
3. Deduza a recorrência de custo G e explique por que pode retornar inexistência de garantia.
4. Reproduza o primeiro pedido do exemplo e depois use o histórico explicitamente simulado. Compare sobreviventes e orçamento; não trate resposta simulada como observação real.
5. Proponha uma estratégia para responder a uma fonte que pode errar uma vez. Como o limite de erros e a separação entre vetores de previsões afetam a identificação?

[Implementação](../src/athenas_zero/active_probe.py) · [protocolo](../data/active_probe_v1/PROTOCOL.md) · [manual, seção 30](OPERACAO.md).

## Laboratório 0.2.15 — Distância de Hamming e planejamento sob erros

### 1. O que muda quando uma fonte pode errar

E-034 pressupõe resposta exata. Uma observação contrária elimina imediatamente a hipótese. Se admitirmos até e respostas erradas no histórico, cada hipótese prevista produz um vetor binário. Defina d_h como o número de posições observadas que divergem da sua previsão. A hipótese é compatível quando d_h <= e; sua folga é r_h=e-d_h. O algoritmo não sabe qual resposta foi errada: apenas verifica quantos erros seriam necessários caso cada hipótese fosse verdadeira.

### 2. Códigos e separação

Dois vetores de previsões (000 e 111) diferem em três posições. Se até um bit for errado, as esferas de raio 1 não se intersectam: nenhuma sequência está a distância <=1 dos dois simultaneamente. Já 00 e 11 diferem em duas posições; 01 está a distância 1 de ambos, então a garantia de identificar falta, embora 00 observado seja identificável.

Em sondas remanescentes, os candidatos i,j possuem folgas r_i,r_j e distância d. Há resposta futura compatível com ambos se, e somente se, d <= r_i+r_j: nas d posições distintas, divida as divergências entre os dois respeitando as folgas; nas iguais não é necessário divergir. Se existir par sobreposto, nem a observação de todas as sondas garante unicidade. Se todos pares forem separados, observar todas garante unicidade, dadas as premissas. Para e global inicialmente igual, distância mínima maior que 2e garante correção no modelo de erros. Isto explica redundância de medições com previsões iguais: IDs distintos podem aumentar a distância, mas cada observação custa e não se assume independência.

### 3. Árvores com ramos sobrepostos

A transição em resposta y diminui r_h se y difere da previsão de h. Ramos 0 e 1 podem conter os mesmos candidatos com folgas diferentes. Portanto, a chave da programação dinâmica inclui todo vetor de folgas, testes remanescentes e orçamento. Para estado s, conjunto remanescente T, orçamento b, a recorrência V minimiza entre parar com número de sobreviventes e consultar cada teste acessível cujo custo cabe, tomando máximo dos resíduos dos ramos admissíveis. T diminui estritamente, logo termina. Calcular também custo mínimo garantido e pares sobrepostos. O desempate guloso usa volume (contagem) de sequências binárias compatíveis: para n posições e folga r, soma dos binomiais C(n,k), k de 0 até min(n,r). Não é uma estimativa probabilística de verdade.

### 4. Experimento E-035

28 contratos e 1064 episódios de teste por política. Enumeramos cada hipótese verdadeira e todos os subconjuntos de até e sondas acessíveis como inversões. As trajetórias compartilham matrizes, hipóteses e erros não solicitados; são contrafactuais artificiais. O oráculo enumera árvores e recalcula discrepâncias diretamente a partir de histórico.

| Política | Corretas | Erradas | Não resolvidas |
|---|---:|---:|---:|
| E-034 | 628 | 420 | 16 |
| Robusto fixo | 397 | 0 | 667 |
| Robusto guloso | 442 | 0 | 622 |
| Robusto ótimo | 433 | 0 | 631 |

Ótimo iguala o oráculo em 28/28 e preserva a verdade em 1064/1064, com 240/240 identificações onde o custo de garantia cabe. A política gulosa tem mais acertos médios neste teste (442 contra 433), o ótimo tem menor pior resíduo em dois contratos e nunca pior nesse objetivo. Não confunda os objetivos. Zero erros condicionados ao limite não quer dizer zero erros reais: 6/6 contraprovas de respostas coerentes fora do limite selecionam a hipótese falsa. A hipótese verdadeira pode não estar entre os candidatos ou o limite ser inválido. O sistema sempre explicita que não o verificou.

### 5. Exercícios

1. Enumere as oito sequências binárias de comprimento 3 e as bolas de raio 1 centradas em 000 e 111.
2. Para 00 e 11 com e=1, liste as sequências ambíguas. Por que não há garantia de unicidade?
3. Observe 1,0,0 para a família {000,111}; calcule as folgas após cada resposta. Compare com E-034.
4. Reproduza o histórico explicitamente simulado do manual, observando que h00 permanece apesar de uma divergência. Não trate simulação como evidência real.
5. Proponha duas origens com limites diferentes de erros. Que pressupostos precisaria justificar antes de interpretar uma identificação?

[Implementação](../src/athenas_zero/noisy_probe.py) · [protocolo](../data/noisy_probe_v1/PROTOCOL.md) · [manual seção 31](OPERACAO.md).

## Apêndice — Gabarito, glossário e bibliografia

### A. Respostas comentadas (seleção)

- **1A:** respostas prontas podem coincidir com exemplos conhecidos sem que o sistema ajuste parâmetros ou generalize. **1B:** uma regra explícita e válida pode ser deduzida de fatos por lógica, sem treinar um classificador.
- **2A:** $5x=25$, $x=5$. **2B:** $1+4+9+16=30$. **2C:** o resultado de uma função pode modificar a entrada da próxima; composição depende da ordem. **2D:** base 1 = $1^2$; supondo soma igual a $n^2$, adicionar o ímpar seguinte $2n+1$ produz $(n+1)^2$.
- **3A:** $6-2+4=8$. **3B:** $2\times4$. **3C:** $W0+b=b$, não zero em geral. Em 3D, inclua dimensão diferente e vetor vazio segundo o contrato adotado.
- **4A:** 100 visitas crescem linearmente; pares não ordenados são $100\cdot99/2=4950$, crescimento quadrático. **4C:** exceção torna uma condição inválida explícita; saída numericamente errada pode parecer utilizável e propagar erro.
- **5A:** expansão binomial fornece $3x^2$ no limite. **5B:** $6(3x-2)=18x-12$. **5C:** $0{,}6-0{,}1(-4{,}8)=1{,}08$. **5D:** fator do erro $1-2(1{,}1)=-1{,}2$: alternância e crescimento em magnitude. **5E:** $[x^3/3]_0^3=9$.
- **6A:** $(1+2+\cdots+6)/6=3{,}5$. **6C:** perdas $-\ln 0{,}8\approx0{,}223$ e $-\ln0{,}2\approx1{,}609$. **6D:** o modelo é avaliado com informação que já viu, superestimando generalização.
- **7A:** $-2+3=1$, $\sigma(1)\approx0{,}731$. **7B:** $\sigma(0)=1/2$, derivada $1/4$. **7C:** viés altera o ponto em que a soma ponderada cruza zero.
- **8A:** $(1^2+(-2)^2)/2=2{,}5$. **8B:** método de referência ao qual se compara desempenho. **8C:** uma divisão possível é 70/15/15, com agrupamento de duplicatas antes da divisão.
- **9A:** $\partial L/\partial b_2=\hat y-y$ e $\partial L/\partial b_1=(\hat y-y)w_2h(1-h)$. **9B:** $A(Bx+c)+d=ABx+(Ac+d)$.
- **10A:** de $P\to Q$ e $P$, deduzimos $Q$, mas $Q$ sozinho não implica $P$. **10C:** a incerteza e a procedência precisam ser preservadas.
- **11C:** $0{,}5\cdot0{,}25=0{,}125$. **11D:** previsão estatística de texto e correspondência factual são propriedades distintas.
- **12A:** $5\times5$. **12B:** $e^{z_i-m}=e^{-m}e^{z_i}$; o fator cancela na razão. **12C:** $(1/3,1/3,1/3)$. **12D:** máscara zero na diagonal e abaixo dela, $-\infty$ acima. **12E:** $(2T)^2=4T^2$.
- **13B:** uma regra ingênua pode marcar como repetição uma reprise literária deliberada e eliminar a estrutura da obra. Indique o falso alerta.
- **14A:** $5\,000\,000\cdot16=80\,000\,000$ bytes, ou 80 MB decimais, sem ativações e buffers. **14B:** validação orienta escolhas; teste estima desempenho após congelar essas escolhas.

As questões abertas restantes serão discutidas em aula e no registro de cada experimento. Respostas alternativas fundamentadas são aceitáveis.

### B. Glossário bilíngue

| Português | Inglês | Significado operacional |
|---|---|---|
| Peso | Weight | Parâmetro que ajusta contribuição de uma entrada |
| Viés | Bias | Termo aditivo de transformação afim |
| Função de perda | Loss function | Quantificação matemática do erro |
| Gradiente | Gradient | Vetor de derivadas parciais de uma função escalar |
| Retropropagação | Backpropagation | Cálculo eficiente de gradientes em funções compostas |
| Taxa de aprendizado | Learning rate | Escala de alteração dos parâmetros |
| Passada completa | Epoch | Percurso completo do conjunto de treino |
| Minilote | Mini-batch | Subconjunto utilizado em uma atualização |
| Sobreajuste | Overfitting | Ajuste que prejudica generalização |
| Conjunto retido | Holdout set | Dados reservados fora de uma etapa de ajuste |
| Ponto de restauração | Checkpoint | Estado salvo para recuperar treinamento ou inferência |
| Atenção | Attention | Ponderação aprendida de representações |
| Embedding | Embedding | Representação numérica vetorial de uma entidade |
| Inferência | Inference | Obtenção de saída de modelo ou conclusão lógica, conforme contexto |
| Ablação | Ablation | Experimento removendo ou modificando componente |
| Reprodutibilidade | Reproducibility | Possibilidade de reproduzir procedimento e verificar resultados |

### C. Leituras de referência para aprofundamento

Referências bibliográficas recomendadas, não fontes de trechos copiados. O texto desta apostila é uma exposição original; não se indica edição ou página específica sem verificação.

1. GILBERT STRANG — *Introduction to Linear Algebra*. Base conceitual e computacional da álgebra linear.
2. MARC PETER DEISENROTH; A. ALDO FAISAL; CHENG SOON ONG — *Mathematics for Machine Learning*. Integra álgebra linear, cálculo, probabilidade e otimização.
3. MICHAEL SPIVAK — *Calculus*. Estudo de cálculo com atenção a demonstrações e rigor.
4. DAVID C. LAY e colaboradores — *Linear Algebra and Its Applications*. Exercícios e aplicações.
5. THOMAS H. CORMEN e colaboradores — *Introduction to Algorithms*. Algoritmos e análise de complexidade.
6. STUART RUSSELL; PETER NORVIG — *Artificial Intelligence: A Modern Approach*. IA simbólica, probabilística, aprendizado e planejamento.
7. IAN GOODFELLOW; YOSHUA BENGIO; AARON COURVILLE — *Deep Learning*. Fundamentos de redes neurais e otimização.
8. DAN JURAFSKY; JAMES H. MARTIN — *Speech and Language Processing*. Linguística computacional e modelos de linguagem.
9. RICHARD S. SUTTON; ANDREW G. BARTO — *Reinforcement Learning: An Introduction*. Aprendizado por reforço.
10. ASHISH VASWANI e colaboradores — *Attention Is All You Need* (2017). Artigo fundamental sobre a arquitetura Transformer.

### D. Política editorial

A apostila será expandida à medida que os experimentos forem realizados. Quando houver código real, cada capítulo pertinente deverá vincular o arquivo, sua versão e os resultados obtidos. Correções matemáticas ou técnicas serão registradas no histórico de evolução. Não serão transformados resultados previstos em resultados observados, nem serão ocultadas limitações.

**Encerramento do Volume I:** a primeira tarefa não é ensinar Athenas a conversar. É construir um mecanismo cujas operações conhecemos e cuja capacidade de funcionar conseguimos demonstrar. O primeiro neurônio, embora pequeno, deve estar apoiado em uma base matemática e computacional que possamos defender.

## Laboratório 0.2.16 — Heterogeneidade das fontes e análise de sensibilidade

### Problema científico

Na versão anterior existia uma única cota de erros. Agora considere dois instrumentos: um pode falhar duas vezes, outro nenhuma; ou pode ocorrer o inverso, conforme a condição experimental. Somar as falhas sem distinguir sua origem pode descartar informações úteis. Atribuir confiança automática a um deles é ainda mais perigoso. O objetivo não é aprender a honestidade de fontes reais; é raciocinar corretamente diante de pressupostos alternativos declarados.

### Formalização: orçamento de discrepâncias por origem

Sejam H o conjunto de hipóteses, P as sondas acessíveis, g(p) a origem de p e v_h(p) a previsão binária de h. Um histórico O é um conjunto de pares (p,y) com sondas distintas. Definimos D(h,O) = número de previsões divergentes de y e D_g(h,O) = número dessas divergências cuja origem é g. Em cada perfil j há limite global E_j e limites locais E_{j,g}. A hipótese h é admissível no perfil j quando simultaneamente D(h,O) ≤ E_j e D_g(h,O) ≤ E_{j,g} para todas as origens. A decisão robusta usa S(O) = união dos S_j(O), e não a interseção. A interseção é apenas diagnóstico de estabilidade. Uma hipótese que sobrevive em um só perfil não tem menor probabilidade conhecida: perfis não são frequências ou votos.

**Exemplo manual:** duas hipóteses predizem 00 e 11 para sondas a e b, de origens distintas. Perfil A permite uma falha apenas na origem de a; perfil B apenas na de b. Observamos 01. Em A, 11 diverge só em a; em B, 00 diverge só em b. A interseção é vazia, mas ambas são possíveis na união. Se uma hipótese prediz 00 e observamos 11, nenhum dos dois perfis isolados admite ambas as discrepâncias. Trocar de perfil a cada observação aceitaria um episódio que o contrato não permite.

### Algoritmo: conjunto de respostas completas

Com n≤8 sondas, existem até 2^n vetores de respostas. Para cada (h,j), enumeramos as máscaras de erro compatíveis com os limites e aplicamos XOR à previsão completa de h. Uma máscara é um inteiro binário cujos bits marcam posições divergentes. Representamos o conjunto de vetores por um inteiro de até 256 bits: o bit número w está ativo quando o vetor w é admissível. A união por hipótese é OR bit a bit; condicionar pela resposta a uma sonda é AND com a máscara dos vetores que respeitam essa resposta. A filtragem do conjunto inicial assegura que algum perfil inteiro, não uma colagem de perfis por resposta, seja compatível.

Para h e k, uma interseção não vazia de conjuntos de vetores condicionados é certificado de impossibilidade de separação garantida pelas sondas restantes: o mesmo futuro pode ocorrer sob ambas. Quando todos os conjuntos são idênticos, nenhuma sonda disponível pode distingui-los definitivamente ou parcialmente. Se são apenas sobrepostos, pode haver aprendizado parcial. O custo garantido de unicidade é o mínimo entre sondas admissíveis do custo da sonda somado ao maior custo garantido de seus ramos possíveis. O pior resíduo, com orçamento finito, é a recorrência minimax do número de candidatos. Um ramo que não tem resposta admissível é excluído; estados inconsistentes não são identificações.

Uma alternativa seria manter apenas a cota global máxima, como E-035, evitando falso descarte sob qualquer perfil porém aceitando vetores proibidos por todas as cotas locais. Outra seria aceitar só o primeiro perfil, o que é mais eficiente em situações favoráveis, mas arriscado sem evidência de que ele vale. Uma terceira é modelar probabilidades de falha dependentes, mas exigiria dados e calibração externa não disponíveis. Escolhemos enumeração exata e união finita; exponencial, porém verificável no limite de oito sondas. O oráculo independente recalcula discrepâncias a partir do histórico e enumera árvores, sem depender dos bitsets.

### Resultado executado — E-036, 30/12/2026

Corpus prefixado de 48 contratos, 24 por divisão, 1.490 episódios por divisão/política. São contrafactuais sintéticos; não representam prevalência populacional. No teste:

| Política | Corretas | Erradas | Inconclusivas | Custo total |
|---|---:|---:|---:|---:|
| E-035 global | 236 | 0 | 1254 | 15103 |
| Primeiro perfil | 574 | 312 | 604 | 11801 |
| União gulosa | 333 | 0 | 1157 | 14109 |
| União ótima | 417 | 0 | 1073 | 14457 |

A união ótima preservou a hipótese verdadeira em todos os 1.490 episódios, verificou 1.087 históricos distintos contra o oráculo e identificou 200/200 episódios com garantia dentro do orçamento (6 contratos). Em 18/24 contratos a garantia de unicidade era matematicamente impossível mesmo sem limitação monetária. Pior resíduo melhor que E-035 em 12/24 e que guloso em 5/24; custo mínimo para garantir identificação melhor ou tornado finito frente E-035 em 4/24. 1.174 episódios passaram por estado sensível a perfis. Calibração: 384/1.490 corretas, zero erradas no ótimo; 1.060 históricos verificados, 188/188 episódios garantidos. Os 1.340 testes de regressão passaram.

### Contraprova e exercício

Fora da união dos perfis, simular vetores coerentes com uma hipótese errada causou 8/12 identificações falsas no teste e 10/12 na calibração. Portanto, resultado condicional não equivale a verdade. Nem a atribuição de origem nem as cotas são verificadas pelo módulo. O modelo admite erros coordenados dentro dos limites, mas não descreve toda a estrutura causal de dependência, nem aprende confiabilidade por consenso.

**Desafio:** considere três fontes diferentes, duas copiadas de uma mesma origem; proponha duas partições alternativas e explique qual cenário produz falsa segurança. Depois, construa um caso de duas hipóteses em que o limite global é suficiente para manter ambas, mas uma cota local elimina uma delas. Verifique se a conclusão muda ao permitir que a atribuição de origem esteja errada. Não use contagem de fontes como probabilidade. Veja [protocolo](../data/grouped_probe_v1/PROTOCOL.md) e [relatório](../experiments/results/grouped_probe_v1.json).

## Laboratório 0.2.17 — Topologias alternativas e dependências sobrepostas

### O problema da proveniência incerta

Duas notícias concordantes podem reproduzir uma só origem. Dois instrumentos podem compartilhar um componente que compromete ambas as medições, e um deles pode compartilhar outro componente com um terceiro. Uma partição separa cada sonda em apenas um grupo; ela é insuficiente quando grupos reais de falhas podem se sobrepor ou quando a atribuição de origem é desconhecida. Isso não significa que toda coassociação prova causalidade ou que toda separação prova independência.

### Um modelo finito de restrições sobrepostas

Chamamos configuração k a um conjunto de grupos G_k de sondas, cada grupo R com limite e_{k,R}, e um limite global e_k. Dado um histórico O e hipótese h, seja F(h,O) o conjunto de sondas com resposta diferente da prevista. A hipótese é compatível com k quando |F| ≤ e_k e |F ∩ R| ≤ e_{k,R} para **todos** os grupos R de k. Grupos podem compartilhar sondas. Um erro único entra uma vez no contador global e em cada restrição local que contém aquela sonda. Isso não constitui duas observações, nem dois eventos de falha. A configuração deve existir para todo o histórico, não variar por resposta.

**Exemplo 1:** sondas a, b, c, d; grupos {a,b}, {c,d}, ambos com cota 1; global 2. A máscara de discrepância {a,c} passa. Acrescente restrição {a,c} com cota 1, representando hipótese de dependência comum. A mesma máscara deixa de ser admissível. A cota global continua 2: a alteração vem de uma restrição local sobreposta. Uma única discrepância a conta em {a,b} e {a,c}, mas uma vez no global.

**Exemplo 2:** configuração A tem grupo sem erro {a,b}, podendo falhar até duas vezes em {c,d}. Configuração B tem grupo sem erro {a,c}, podendo falhar até duas vezes em {b,d}. Considere hipóteses com previsões 0000 e 1111 e observações b=1, c=0. A primeira hipótese é possível em B; a segunda em A. Escolher A ou B sem comprovação elimina uma hipótese verdadeira admissível. A união não identifica; interseção vazia é diagnóstico de sensibilidade, e não inconsistência de todas as configurações.

### Método computacional

Cada configuração induz um conjunto de máscaras de erro admissíveis. Para cada hipótese, aplique XOR à previsão completa e forme um conjunto de vetores de resposta. Represente esse conjunto por bitset de até 256 bits, pois oito sondas admitem 2^8 vetores. A união por hipótese contém os vetores possíveis em qualquer configuração inteira. O AND com máscara de observação filtra o resultado, conservando a configuração inteira em informação auxiliar. Reutilizamos a recorrência de programação dinâmica E-036, congelada, para minimizar o pior número de hipóteses sobreviventes. Os códigos de seleção e garantia não precisam conhecer a natureza da atribuição de origem — só a relação hipótese–vetor e custos.

A alternativa de considerar exclusivamente a primeira partição pressupõe que a geometria de dependência é correta, o que não foi demonstrado. Outra alternativa é apagar todos os limites locais, mantendo só o global máximo; ela preserva admissibilidade, mas perde discriminação. A ablação remove apenas restrições sobrepostas extras, mantendo as partições alternativas. Essa é uma comparação mais específica sobre o efeito de sobreposição, ao contrário da comparação que altera vários pressupostos de uma só vez.

Expor quais configurações explicam cada hipótese e vice-versa, equivalência condicional de configurações (mesmos conjuntos de respostas por hipótese), e pares de sondas cuja coassociação em algum grupo depende da configuração ainda compatível. Esses são diagnósticos de consistência sob contrato. Mesmo configurações equivalentes matematicamente podem descrever proveniências reais distintas; uma ausência de coassociação não prova independência.

### Experimento E-037 (30/12/2026)

48 contratos sintéticos: 24 por divisão; 1.258 episódios de calibração e 1.256 de teste por política, com máscaras de erro enumeradas sem duplicação. Oráculo independente baseado em discrepâncias diretamente calculadas por histórico, enumeração de árvores, sem bitsets.

| Política | Teste corretas | Erradas | Inconclusivas | Custo total |
|---|---:|---:|---:|---:|
| E-036 fixo (primeira partição) | 377 | 114 | 765 | 12167 |
| E-036 global relaxado | 174 | 0 | 1082 | 14627 |
| Partições alternativas, sem extras | 284 | 0 | 972 | 13695 |
| União completa gulosa | 362 | 0 | 894 | 13385 |
| União completa ótima | 406 | 0 | 850 | 13394 |

A união completa preservou a verdade 1.256/1.256 e identificou os 200/200 episódios garantidos no orçamento (6 contratos). A partição fixa perdeu a hipótese verdadeira em 183 episódios. O pior resíduo ótimo foi melhor que E-036 global em 19/24 contratos, que a ablação em 5/24 e que o guloso em 7/24; nunca pior no objetivo matemático avaliado. Restrições extras reduziram máscaras admissíveis em 8/24. Custo garantido melhor ou tornado finito em 8/24 frente ao global e 4/24 frente à ablação. 908 episódios foram sensíveis quanto a hipóteses e 1.144 quanto a coassociação de sondas (em algum estado). Em 16 contratos não havia garantia de unicidade mesmo sem custo máximo. Calibração: 426/1.258 corretas, zero erradas na união ótima, 200/200 garantidos, 24/24 oráculo. 1.397 testes passaram.

### Limitações e exercício

Fora de todas as configurações admissíveis para a verdade, 10/12 contraprovas coerentes com hipótese distinta em cada divisão induziram identificação falsa; duas ficaram inconclusivas. O módulo não aprende nem autentica a proveniência, nem observa a causalidade, nem garante que algum modelo esteja correto. A garantia é condicional aos limites e à inclusão da hipótese verdadeira. A busca continua exponencial e restrita a oito sondas. Os contrafactuais não são eventos independentes nem amostra populacional.

**Desafio:** modele três sensores que compartilham duas peças em comum, uma delas restrita a a e b, outra a b e c. Suponha duas configurações de montagem alternativas. Construa uma máscara de erro que uma configuração permita e a outra proíba. Depois explique por que uma sonda de auditoria (examinar a montagem) pode ser diferente de repetir a medição. Proponha uma observação que separe configurações e diga quais premissas seriam necessárias para confiar nela. Consulte [protocolo](../data/topology_probe_v1/PROTOCOL.md) e [relatório](../experiments/results/topology_probe_v1.json).

## Laboratório 0.2.18 — Auditoria ativa e planejamento sobre pares

### Problema científico

Repetir uma medição não equivale a investigar de onde ela veio. Imagine dois instrumentos com montagens alternativas que mudam qual leitura está protegida contra erro. Uma sonda de conteúdo mede o objeto do estudo; uma sonda de auditoria pode indicar a montagem. Se o resultado dessa auditoria for confiável dentro de um limite declarado, pode modificar o valor informativo da próxima medição. Porém a própria auditoria também é falível: inferir que uma configuração foi identificada no contrato não prova origem real.

### Formalização dos mundos possíveis

Seja H o conjunto de hipóteses de conteúdo, C o conjunto de configurações alternativas e P o conjunto de sondas, particionado em subconjuntos P_c (conteúdo) e P_a (auditoria). Um mundo possível é um par (h,k) em H × C. A hipótese h prevê cada sonda em P_c. A configuração k prevê as auditorias em P_a e fornece cotas de erro. Para histórico O, definimos F_c(h,O) como conjunto de sondas de conteúdo discrepantes e F_a(k,O) como conjunto de auditorias discrepantes. Um par sobrevive quando simultaneamente:

- |F_c| ≤ e_{k,c}, |F_a| ≤ e_{k,a}, |F_c|+|F_a| ≤ e_{k,total};
- para cada restrição de conteúdo R da configuração k, |F_c ∩ R| ≤ e_{k,R}.

O limite total pode acoplar erros entre canais. Não se supõe probabilidade ou independência. Preserva-se a relação de pares, em vez de usar produto cartesiano das projeções após cada observação: projetar e recombinar pode inventar pares que jamais foram admissíveis.

**Exemplo manual:** h0 prevê 00, h1 prevê 11 para a,b. Configuração A admite um erro em b e nenhum em a; B admite um em a e nenhum em b. Auditoria x prevê 0 em A e 1 em B, inicialmente sem erro permitido. Após a=0,b=1, sobrevivem exatamente (h0,A) e (h1,B). O produto cartesiano de projeções incluiria (h0,B) e (h1,A), indevidamente. Se x=0, apenas (h0,A) resta, condicional à premissa sobre x. Se x puder falhar, a mesma resposta pode ser insuficiente. Se o limite de erro total for um e já houve uma discrepância de conteúdo, uma discrepância adicional de auditoria não pode ser admitida, ainda que cada limite local isolado permita uma.

### Planejamento lexicográfico e três garantias

Enumerar vetores completos admissíveis por par, em bitsets de até 256 bits, e filtrar pelas observações. Seja o custo de um estado terminal V(S) = (número de hipóteses distintas, número de pares distintos). Entre duas duplas, primeiro comparar a primeira componente; somente em empate comparar a segunda. O planejador calcula o mínimo lexicográfico entre parar e, para cada sonda acessível que caiba no orçamento, o máximo lexicográfico sobre respostas admissíveis do valor futuro. Esse critério prioriza reduzir o pior resíduo de conteúdo; depois busca reduzir pares nos ramos empatados em conteúdo. Não minimiza isoladamente o pior número de configurações, o custo médio nem sequer o pior número de pares se o primeiro componente diferir. Desempate local por redução de volume de pares-vetores por custo/menor custo/ID.

Calcular separadamente custo mínimo garantido para identificar h, k e (h,k). Para um alvo, dois pares com valores diferentes desse alvo e mesmo vetor futuro admissível tornam impossível a separação garantida. Pares que compartilham h podem impedir identificação de k sem impedir identificação de h. Um estado de conteúdo único pode merecer outra consulta de auditoria até o orçamento, se isso separar configurações; a política escolhida não foi desenhada para maximizar acertos de configuração isoladamente.

O E-037 só investiga conteúdo; serve como controle congelado. A alternativa auditoria-primeiro investiga a configuração prioritariamente quando houver sonda acessível, possivelmente consumindo orçamento de conteúdo. O guloso reduz volume local, mas não garante pior valor lexicográfico ótimo. O novo planejador combina ambos canais adaptativamente. O oráculo independente enumera árvores e verifica discrepâncias diretamente por histórico, dispensando os bitsets.

### Resultado executado — E-038 (30/12/2026)

48 contratos, 24 por divisão. 2.290 episódios por divisão/política, enumerando por par verdadeiro as máscaras admissíveis; 18.320 trajetórias dependentes simuladas.

| Política | Hipóteses corretas | Configurações corretas | Pares corretos | Custo total (teste) |
|---|---:|---:|---:|---:|
| E-037 apenas conteúdo | 231 | 152 | 7 | 20193 |
| Auditoria primeiro | 640 | 1267 | 514 | 25037 |
| Conjunta gulosa | 736 | 959 | 546 | 24493 |
| Conjunta ótima | 744 | 903 | 546 | 24970 |

Zero perda do par verdadeiro ou identificação falsa de qualquer alvo sob premissas nas quatro políticas. O ótimo identificou 384/384 episódios garantidos de conteúdo e de par no orçamento (seis contratos em cada alvo). 24/24 oráculo, 2.277 históricos distintos no teste; 16 contratos sem garantia de hipótese/par mesmo com orçamento ilimitado, 12 sem garantia de configuração. Pior resíduo primário melhor que E-037 em 10/24; dupla lexicográfica melhor que guloso em 8/24 e auditoria-primeiro em 10/24; custo garantido de hipótese melhor ou tornado finito em 8/24 frente a E-037. 3.732 consultas de auditoria em 1.741 episódios do ótimo, menos que a auditoria prioritária (5.660 em 2.098). A estratégia ótima obteve menos configurações identificadas que auditoria-primeiro e guloso; custo total maior que E-037/guloso. Calibração: ótimo 697 hipóteses/774 configurações/533 pares corretos, zero falsas; 2.406 históricos verificados, 384/384 garantidos. 1.458 testes aprovados.

### Contraprovas de auditoria e desafio

Simular um vetor coerente com outro par, fora das cotas reais, produziu hipótese errada em 9/12 e par errado em 5/12 contraprovas tanto no teste quanto na calibração. Quando apenas as auditorias foram adulteradas fora das cotas, 6/8 configurações e 5/8 pares foram identificados incorretamente em cada divisão; não houve hipótese falsamente identificada nessas oito contraprovas, o que não demonstra proteção universal. A ausência de falsos dentro do contrato é garantia condicional à inclusão do par verdadeiro e validade das cotas, não autenticação da auditoria. O corpus não é real, e o método de enumeração é exponencial e restrito a oito sondas.

**Desafio:** construa um contrato em que a auditoria custe três unidades e cada sonda de conteúdo uma. Compare dois orçamentos e explique por que o ótimo pode mudar o canal da primeira consulta. Em seguida introduza um terceiro par real que não pertença ao contrato. Mostre uma situação em que todas as observações parecem coerentes com um par incorreto e defina que observação adicional poderia contestá-lo. Consulte [protocolo](../data/audit_probe_v1/PROTOCOL.md) e [relatório](../experiments/results/audit_probe_v1.json).

## Laboratório 0.2.19 — Contestação de cobertura e reconhecimento condicionado do desconhecido

### Problema científico: modelo fechado e realidade aberta

Um sistema pode resolver corretamente um problema matemático e, ainda assim, responder incorretamente se o modelo não incluir a verdadeira hipótese. A versão anterior preserva o par hipótese–configuração se o par verdadeiro pertence ao contrato e satisfaz as cotas. Porém, quando uma causa não foi prevista, nenhuma prova que depende da inclusão da causa verdadeira pode ser diretamente aplicada ao mundo. Precisamos distinguir coerência com hipóteses conhecidas de evidência de que a família conhecida cobre o caso.

### Envelopes observacionais interno e externo

Seja W_{h,k} o conjunto de vetores de respostas admissíveis para cada par interno (h,k), obtido de E-038. Seja U_j o conjunto de vetores aceitos pelo padrão externo j. Neste experimento, um padrão é um vetor ternário: 0 ou 1 fixa uma resposta efetivamente observada; null deixa a resposta livre. Não se trata de previsão de uma nova hipótese nem de um valor probabilístico. Uma alternativa externa tem ao menos uma coordenada de identidade desconhecida (hipótese ou configuração). A identidade conhecida anotada é uma premissa, não autenticação. Os padrões não herdam automaticamente cotas de erro internas.

Ao observar um histórico, condicionamos todos os conjuntos aos mesmos valores. Se I é o conjunto de pares internos com vetor compatível e U a união das palavras externas ainda compatíveis, há quatro estados:

| Estado | Condição | Decisão |
|---|---|---|
| inside_only | I não vazio, U vazio | Se I é único, aceitar par **condicionalmente** |
| outside_only | I vazio, U não vazio | Contestar cobertura interna; não identificar qual desconhecido real |
| ambiguous | I e U não vazios | Não aceitar par interno |
| inconsistent | I e U vazios | Nenhum mundo descrito explica o histórico; recusar |

**Exemplo manual:** conhecidos h0,h1 predizem respectivamente 00 e 10 para sondas a,b, sem erros. Um padrão externo (?,1) admite 01 ou 11. Observação a=0 deixa h0 e o vetor externo 01; aceitar h0 sem observar b é indevido. Observação b=0 exclui o externo; b=1 contesta o modelo interno. Se a sonda b estiver bloqueada, o caso pode ser impossível de separar. Se substituirmos o padrão por (?,?), qualquer resposta de h0 é indistinguível de um externo; nenhum plano pode garantir aceitação correta do interno diante desse desconhecido irrestrito.

A razão é formal: duas alternativas com um mesmo vetor completo observável geram a mesma sequência de respostas a qualquer plano determinístico adaptativo. Por indução sobre o histórico, o plano escolhe a mesma sonda nos dois mundos. Portanto, sem informação adicional, uma decisão que aceita um deles como conhecido e exclui o outro será falsa em pelo menos um mundo. A conclusão não depende de mais poder computacional.

### Algoritmo e escolhas de decisão

Reutilizar a enumeração de palavras dos pares internos do E-038 congelado. Para cada padrão externo, usar interseções de máscaras de respostas fixadas para gerar o conjunto de palavras compatíveis. Unir palavras externas em **um** alvo de decisão; duplicar padrões não cria votos nem altera objetivo. Os IDs e anotações continuam disponíveis como diagnóstico. Não alternar partes de padrões incompatíveis durante o histórico.

Minimax lexicográfico sobre três componentes: (ambiguidade de cobertura, número de hipóteses internas, número de pares internos). A primeira é 1 quando podem ser internos ou externos, 0 quando a cobertura está resolvida sob envelope. O plano reduz primeiro o pior risco de permanecer ambíguo quanto à cobertura, depois o pior número de hipóteses/pares nos empates. Fora exclusivo é decisão de contestação, não identificação de par. Um histórico inconsistente não é sucesso. Calcula-se separadamente custo mínimo garantido de decidir cobertura, decidir conteúdo conhecido ou externo, e decidir par conhecido ou externo. A garantia de decisão inclui contestar, não significa que toda trajetória aceitará um conhecido.

Alternativa fechada E-038 ignora externos; guarda pós-hoc bloqueia aceite ambíguo mas segue a política fechada, que pode parar cedo demais para contestar. Guarda gulosa avalia a pior redução imediata; guarda ótima escolhe consulta adaptativa sob orçamento. O oráculo independente reconstrói discrepâncias dos internos e verifica diretamente cada valor fixo do padrão externo, enumerando árvores.

### E-039 — Resultado executado em 30/12/2026

48 contratos, 24 por divisão. 748 episódios internos em cada divisão, 668 externos na calibração e 494 no teste (10.632 trajetórias nas quatro políticas). Contrafactuais enumerados, não amostra populacional.

| Política | Internos corretos /748 | Falsos aceites externos /494 | Externos contestados /494 | Custo total (teste) |
|---|---:|---:|---:|---:|
| E-038 fechado | 201 | 333 | 0 | 7891 |
| Guarda pós-hoc | 56 | 0 | 0 | 7891 |
| Guarda gulosa | 109 | 0 | 226 | 8662 |
| Guarda ótima | 110 | 0 | 248 | 8877 |

Guarda ótima: nenhum falso aceite interno, nenhum falso contestado, nenhuma perda de verdade admissível; 638/748 casos internos e 246/494 externos ficaram sem decisão. Ela reconhece 248 externos sob envelope, não identifica o que eram realmente. 24/24 contratos iguais ao oráculo, 1.419 históricos no teste; decisões garantidas no orçamento: cobertura 336/336, conteúdo/fora 92/92, par/fora 60/60. Não havia garantia de cobertura em 14/24 contratos mesmo sem orçamento, nem garantia de conteúdo/par em 18/24. Controle curinga 4/4 não permitiu aceitação segura. Pior resíduo ótimo melhor que guloso em 6/24 e que pós-hoc em 12/24; nunca pior na métrica definida. Calibração: 97 internos corretos/748 e 310 externos contestados/668, zero falsos; 24/24 oráculo, 1.444 históricos. O custo aumentou frente à estratégia fechada; a proteção é obtida com recusas, não um aumento geral de acurácia. 1.512 testes passaram.

### Contraprova fora do envelope e desafio

Mesmo com a guarda, desconhecidos que imitam um vetor interno e que não correspondem a nenhum padrão externo declarado provocaram 5/9 falsos aceites em cada divisão, quatro recusas. Nenhuma observação disponível distinguiria perfeitamente um mundo desconhecido com vetor idêntico a um interno. O módulo não aprende padrões externos nem garante que a realidade pertença à união. O desconhecido irrestrito protege contra falsas aceitações ao preço de não aceitar internos; um padrão externo estreito permite aceitação mas pode deixar desconhecidos genuínos de fora.

**Desafio:** proponha uma sonda de falsificação que reduza um conjunto externo parcial sem descartar o verdadeiro. Mostre dois mundos observacionalmente equivalentes e explique por que sua sonda não pode distingui-los se não acrescenta informação. Depois descreva um candidato novo cuja previsão para uma sonda ainda não observada seja testável, em vez de simplesmente ajustar a explicação ao histórico. Leia o [protocolo](../data/open_probe_v1/PROTOCOL.md) e [relatório](../experiments/results/open_probe_v1.json).

## Laboratório 0.2.20 — Indução estrutural, descoberta e validação prospectiva

### Problema científico

Uma hipótese conhecida que falha diante de nova observação pode estar incompleta. Há várias maneiras de corrigi-la, inclusive memorizar o resultado que acabou de contradizê-la. O problema científico não consiste em ajustar o passado, mas em construir previsões que possam ser testadas em observações ainda não usadas para gerar a explicação. A versão anterior contesta a cobertura do conjunto conhecido; este laboratório acrescenta uma família explícita de novos candidatos, sem declarar que ela cobre toda a realidade.

### Álgebra booleana sobre GF(2)

Se x_i vale 0 ou 1, a multiplicação de atributos preserva essa faixa (AND) e a soma módulo 2 é XOR. Monômios são produtos de atributos distintos, por exemplo x1, x1*x2; o produto de zero fatores vale 1 (constante), diferente de uma soma sem termos, que vale 0. Para hipótese-base b(x), uma correção é

f(x) = b(x) XOR m1(x) XOR ... XOR mk(x).

Limitamos grau de cada monômio a d≤2 e quantidade de termos distintos k≤2. Com quatro atributos existem 1+4+6=11 monômios (constante, lineares e pares); incluindo nenhuma correção, há 1+11+55=67 polinômios candidatos por base, antes de observações e deduplicação. Cada vetor de previsão completo é uma hipótese operacional, e representações distintas que dão o mesmo vetor não são evidências independentes.

**Exemplo manual:** dois atributos a,b, modelo base 0; observamos f(0,0)=0 e desejamos correções de até um termo linear (constante ou a ou b). Restam 0, a, b. Separar uma observação posterior f(0,1)=1 elimina 0 e a, deixando b; prevê f(1,0)=0 e f(1,1)=1. Essas duas previsões ainda não são observações. Se o mundo real tiver uma interação não representada, o mesmo histórico pode deixar b única e mesmo assim errada. Uma explicação única em uma família é uma conclusão condicional.

### Descoberta, validação e auditoria cega

O contrato divide os pontos em discovery (geração), validation (novas observações para testar hipóteses) e reserved (não disponíveis para nenhuma das duas fases). O proponente recebe somente contrato e descoberta. Enumera todas correções compatíveis, dá a cada tabela um ID derivado de SHA-256 e fixa a proposta completa, inclusive partições. O validador recebe outra transcrição, vinculada à proposta, e recompila proposta usando apenas descoberta para impedir que se omitam candidatos incompatíveis com uma conclusão desejada. Em seguida filtra as previsões **sem gerar novas tabelas**. Somente com a validação completa e sobrevivente único devolve unique_supported_under_family. Caso contrário, refutação/ambiguidade ou validação pendente. Consensos em reserved são predições hipotéticas.

Pins vinculam conteúdo. Não comprovam que o experimento foi realmente registrado antes da observação, que os dados são independentes ou que o contrato é completo. Uma prova de transparência operacional exigiria registro temporal externo e fontes autenticadas, não implementados.

### Alternativas e oráculo independente

Memorização altera apenas os valores de descoberta e mantém as previsões da base nos outros pontos. Mínimo esparso seleciona apenas candidatos de menor número de termos; pode favorecer simplicidade, mas também eliminar a verdade quando uma explicação mais simples se ajusta por acaso. Método completo enumera todas correções dentro dos limites, preservando o verdadeiro vetor representável sob observações exatas. Sem viés algum, 16 pontos binários com sete observações exatas deixam 2^9=512 tabelas admissíveis: não há garantia de unicidade.

O oráculo independente usa a transformada inversa de Möbius sobre GF(2). Dado o vetor de diferenças entre uma tabela e base, para recuperar seus coeficientes algébricos, em cada atributo i substitua coeficiente no subconjunto S que contém i pelo XOR com coeficiente de S sem i. No final, os bits ativos indicam monômios da forma normal algébrica. Verifique grau e quantidade de coeficientes; assim o oráculo testa completude por transformação inversa, não executa a mesma enumeração direta de monômios.

### Resultado executado — E-040 (30/12/2026)

192 mundos sintéticos (96 por divisão, 64 representáveis e 32 fora da gramática), 4 atributos e 16 pontos cada: 4 descoberta, 3 validação, 9 reservados, sementes disjuntas. O avaliador fixou todas as propostas antes de validar e só depois leu o arquivo de tabelas verdadeiras. Nenhum valor reservado entrou na proposta/validação. No teste:

| Método | Verdade preservada /64 representáveis | Unicidades corretas /96 | Unicidades falsas /96 | Ambíguas /96 |
|---|---:|---:|---:|---:|
| Memorização | 16 | 29 | 19 | 6 |
| Mínimo esparso | 43 | 35 | 9 | 11 |
| Família estruturada completa | 64 | 7 | 10 | 68 |

Completo: 995 candidatos de descoberta ao total, 232 sobreviventes após validação; 7 unicidades corretas (6 novas) e 57 ambíguas nos 64 mundos representáveis; nenhuma falsa unicidade nesses 64. Nos 32 fora da gramática: 10 falsas, 11 ambíguas, 11 refutadas/sem candidato. Previsões de consenso em reserved são corretas em 243/243 pontos cobertos nos representáveis (576 pontos possíveis); fora da gramática 80/118 cobertos corretos (288 possíveis). Total 323/361 cobertos corretos de 864 pontos possíveis. O mínimo esparso perde 21 verdades representáveis, com quatro unicidades falsas mesmo nesses mundos; conclui mais, mas não tem a garantia do conjunto completo. A memorização é especialmente boa no caso de remendo pontual cuja própria natureza favorece o baseline, e não prova generalização estrutural. Refutados/sem candidato: 42 memorização, 41 mínimo, 11 completo. E-039 curinga contesta cobertura das bases em 76/96 e nunca aceita, mas não propõe novos candidatos.

Na calibração, o método completo preservou 64/64 representáveis, 23 unicidades corretas e nove falsas fora da família; 54 ambíguas no total. A diferença de 23 para 7 unicidades corretas entre divisões mostra sensibilidade à escolha dos pontos. Ambos os conjuntos estruturado e mínimo coincidiram 96/96 por divisão com oráculo inverso. 1.571 testes aprovados.

### Contraprovas, decisão e exercício

Alterar um valor reserved mantendo descoberta e validação idênticas criou mundo fora da gramática em todas as 16 contraprovas por divisão: uma falsa unicidade no teste e três na calibração (demais ambíguas). Inverter um único resultado de validação de mundo conhecido eliminou a verdade em 16/16 de cada divisão, provocando três falsas unicidades no teste e seis na calibração. O método assume observações exatas; a família não é completa. **Não aprovar a transferência da unicidade para conhecimento factual.** As metas condicionais de enumeração/preservação foram atingidas; desempenho de identificação global não superou baselines.

**Desafio:** compare as funções a XOR b e a OR b. Dê a menor coleção de pontos de descoberta que as torna compatíveis e escolha uma sonda nova que possa refutar uma delas. Depois construa uma terceira função que imite as duas nos pontos já observados, mas difira num ponto reservado. Explique por que escolher a hipótese mais simples ou obter uma única candidata na família não autentica verdade. Proponha uma política que priorize escolher pontos de validação discriminativos sem modificar a família depois de ver as respostas. [Protocolo](../data/induction_v1/PROTOCOL.md) e [relatório](../experiments/results/induction_v1.json).

## Laboratório 0.2.21 — Desenho experimental ativo: escolher o que observar

Um pesquisador não é apenas alguém que inventa hipóteses. Também precisa decidir qual observação merece o próximo investimento. Se duas propostas predizem exatamente o mesmo resultado para uma medição, essa medição não as distingue; ainda pode refutar ambas. Não confunda informação discriminante com evidência verdadeira.

### Estado, orçamento e árvore de decisão

Imagine um conjunto S de tabelas booleanas completas, sobreviventes à descoberta. R é o conjunto de pontos de validação ainda disponíveis, B o orçamento restante. Para um ponto p de custo c(p), particione S em S0(p) e S1(p), conforme a previsão de cada tabela. Só após obter a resposta y será permitido eliminar as incompatíveis. Cada observação tem custo positivo, não pode repetir, e os pontos reservados para estimar generalização não podem participar.

- Política fixa: observar o ponto disponível mais barato; desempatar pelo ID.
- Gulosa: escolher a maior redução garantida imediatamente por unidade de custo: (|S| − max(|S0|, |S1|)) / c(p).
- Minimax: estudar as consequências de cada resposta possível até acabar o orçamento. A função de valor W é:

```text
W(S,R,B) = |S|, se S vazio ou nenhum ponto cabe no saldo
W(S,R,B) = min_p max_y W(S_y(p), R sem p, B - c(p)), caso contrário
```

O máximo inclui ramos de resposta 0 e 1; ramo vazio termina em zero. Com hipóteses representáveis e observações exatas, a tabela verdadeira permanece em S. Com mundo fora da família, uma resposta unânime ainda pode refutar a família. Esta é uma árvore de decisão adaptativa, não um plano fixo de várias perguntas sem considerar as respostas. A noção de dominância é específica: o minimax não pode ser pior no pior resíduo representável do mesmo estado. Não promete melhor média, custo mínimo ou maior chance de acerto factual.

### Exemplo calculável à mão

| Hipótese | a (custo 1) | b (2) | c (2) | d (2) |
|---|---:|---:|---:|---:|
| H1 | 0 | 0 | 0 | 0 |
| H2 | 0 | 0 | 0 | 1 |
| H3 | 0 | 0 | 1 | 0 |
| H4 | 0 | 1 | 0 | 1 |
| H5 | 1 | 0 | 1 | 0 |

Orçamento 3. Gulosa favorece c: divisão 3/2 e razão 2/2=1; a também tem razão 1/1=1, mas máximo imediato 4. d empata com c e perde por ID. Após c=0, a é unânime, sobram três. Se escolher d primeiro, o ramo d=0 tem H1,H3,H5; a divide em 2/1. O ramo d=1 tem H2,H4; a é unânime, sobram duas. O pior resíduo de d é 2, contra 3 de c. A vantagem deriva de planejar o segundo passo. a sozinha como primeiro passo não melhora o pior além de 2 quando seguida de d; minimax empata e prefere o máximo imediato menor de d.

### Da equação ao código

O módulo E-041 usa um inteiro como máscara de bits de sobreviventes: a interseção com a máscara dos candidatos que preveem 1 particiona o conjunto; XOR com a máscara corrente dá o ramo 0. O cache de W evita recalcular estados iguais. Cada passo remove um ponto e reduz o saldo; com até oito pontos, a busca é finita. O oráculo de avaliação usa árvores de conjuntos explícitos, não as máscaras do planejador. O contrato externo fixa custo/estratégia; o arquivo de histórico é reexecutado em ordem, para não escolher retrospectivamente qual pergunta parece ter sido feita. Pins comprovam vínculo de conteúdo, não que alguém registrou a proposta antes de observar o mundo.

### Experimento e leitura crítica

| Política | Pior resíduo agregado (96 mundos teste) | Resíduo real | Singleton correto | Singleton falso | Custo |
|---|---:|---:|---:|---:|---:|
| Fixa | 343 | 258 | 13 | 10 | 480 |
| Gulosa | 275 | 217 | 19 | 7 | 510 |
| Minimax | 265 | 214 | 15 | 8 | 524 |

Soma dos máximos por mundo não equivale à soma observada. Todas preservam 64/64 realidades representáveis, e nenhuma falsa unicidade dentro da família exata; minimax melhora o máximo em 53/96 casos frente à fixa e 10/96 frente à gulosa. Mesmo assim, gulosa identifica mais singletons corretos que minimax no teste. Nenhum dos três completou os sete pontos de validação com orçamento seis, portanto singleton é apenas residual diagnóstico. A validação integral fora do orçamento encontra 59/64 singletons corretos representáveis, cinco falsos externos, sete ambiguidades no total; custa 1967 unidades em vez do cap agregado 576.

Altere apenas um resultado reservado de um mundo conhecido, sem alteração nas observações acessíveis: minimax tem 1/16 falsos singletons no teste. Inverta a primeira resposta adquirida: perde a verdade em 16/16 e produz 1/16 falso singleton. O algoritmo resolve o problema matemático enunciado, não os pressupostos sobre a realidade. Todos os 1.601 testes passaram; nenhuma promoção de hipótese. [Protocolo](../data/validation_design_v1/PROTOCOL.md), [relatório](../experiments/results/validation_design_v1.json), [manual](OPERACAO.md).

**Desafio:** modifique o custo de d para 3 no exemplo de cinco hipóteses e calcule a nova decisão minimax. Depois construa uma sexta tabela que concorde com todas as consultas de uma trajetória, mas difira num ponto reservado. Explique por que a escolha ótima não permite afirmar a completude da família; proponha um limite de erro explícito e uma métrica que penalize falso singleton sem tratar recusa como acerto.

## Laboratório 0.2.22 — Validação robusta, discrepância e cobertura

Um erro isolado de medição não implica que uma hipótese seja falsa. Porém, simplesmente ignorar todos os desacordos também não é ciência: uma explicação que se adapta arbitrariamente a qualquer observação deixa de ser refutável. É necessário declarar, antes dos testes, qual tolerância de erro será admitida e quais alternativas serão consideradas.

### Distância de Hamming e cota

Para uma hipótese f, o histórico H contém pares (p,y) de ponto consultado e resposta efetivamente obtida. Defina D(f,H) como número de pares para os quais f(p) difere de y. A regra exata E-041 conserva f se D=0. A regra robusta conserva f se D≤e, para uma cota inteira e declarada. A cada nova resposta, D aumenta em zero ou um. Se o erro real não passa de e e a tabela verdadeira está no conjunto inicial, sua contagem não passa de e. Esta prova não se aplica a erro na descoberta, que continua exata; a hipótese verdadeira precisa estar inicialmente presente.

Pense em palavras binárias como códigos. Duas palavras ideais separadas por distância de Hamming ≤2e admitem sobreposição entre suas bolas de erro e podem ser indistinguíveis sob a cota. Mais observações, se discriminantes, podem separar as bolas. Cota maior mantém mais candidatos: robustez não vem de graça.

### Hipóteses internas e mundo externo

Uma alternativa externa é uma declaração de respostas validation possíveis que podem resultar de explicação não representada. Um curinga null permite 0 e 1 naquele ponto sem gastar cota. A alternativa externa não fornece explicação causal ou previsão em reserved. Por isso, o sistema distingue quatro coberturas relativas ao envelope:

| Internas vivas | Externos vivos | Cobertura |
|---|---|---|
| Sim | Não | known_only |
| Não | Sim | outside_only |
| Sim | Sim | ambiguous |
| Não | Não | inconsistent |

Nenhuma dessas classes prova cobertura do mundo. singleton_under_envelope indica uma interna e nenhum externo sobrevivente; guarded_singleton_under_envelope exige declaração externa existente. Ainda assim, fora da família ou cota a conclusão pode estar errada; unicidade condicional requer todos validation observados. Curinga total nunca é excluído, protegendo contra aceitar um desconhecido arbitrário, mas impede resolver cobertura interna. Consenso reservado deve ser suprimido se um externo sobrevive.

### Construção manual

Considere hipótese H0 que prevê 0 em a,b,c; H1 que prevê 1 em a,b,c; padrão externo E=(1,0,null). Cota 1, sequência observada 0,1,0:

| Alternativa | D após a=0 | D após b=1 | D após c=0 | Sobrevive? |
|---|---:|---:|---:|---|
| H0 | 0 | 1 | 1 | sim |
| H1 | 1 | 1 | 2 | não |
| E | 1 | 2 | 2 | não |

Após a e b, ambas internas sobrevivem e externo foi excluído, não há unicidade; após c, resta H0. O curinga de E não resgata E de duas discrepâncias acumuladas. Se a verdadeira tabela é H0 e b foi um erro, a preservamos. Se há dois erros ou a verdade difere somente fora dos pontos disponíveis, não existe essa garantia.

### Implementação e escolha ativa

O planejador guarda uma máscara por contagem 0,1,...,e. A máscara de match M para resposta y preserva bits da mesma camada; a máscara complementar transfere bits para a próxima camada, descartando o excedente. Cada tabela/padrão pertence a no máximo uma camada; a união são os sobreviventes. O minimax avalia o vetor de escore (cobertura mista?, quantidade interna). Minimizar lexicograficamente o pior terminal prioriza resolver cobertura antes de diminuir o número de hipóteses. Não considerar o número bruto de externos uma probabilidade — repetir declarações não torna mundo externo mais provável. Custos e orçamento são compromisso prospectivo; a política é reexecutada a cada passo. Oráculo usa pares explícitos (alternativa, folga restante) e árvore de decisão, independentemente das máscaras.

### Resultado e análise crítica

Em 96 mundos de teste com primeira resposta obtida invertida:

| Método | Verdade preservada (64 representáveis) | Singleton correto/falso (96) | Custo |
|---|---:|---:|---:|
| E-041 exato | 0 | 0/42 | 678 |
| Robusto fechado | 64 | 5/4 | 705 |
| Guarda fixa | 64 | 3/0 | 656 |
| Guarda minimax | 64 | 3/0 | 714 |

O erro pode incidir em pontos diferentes de acordo com a decisão de cada política; é um adversário causal de um erro, não um transcript fixo comum. O minimax melhora o pior escore frente à guarda fixa em 65/96 mundos; 69 coberturas mistas vs 78, mas maior custo. Em dados limpos, exato 33 singletons corretos/13 falsos, guarda minimax 0/0; a robustez diminui capacidade conclusiva. Todos testes robustos preservam a verdade sob um erro representável; guardas mantêm 16/16 padrões externos declarados. Porém 3/16 desconhecidos não modelados têm cobertura known_only sob um erro (4/16 limpo), sem singleton. Duas inversões eliminam verdade em 16/16 known_base. 

Não interpretar 0 falsos singletons da amostra como certeza. Contraexemplo construtivo testado: H=constante zero, externo prevê sempre 1, cota 1, todos pontos de validação observados zero. Externo excluído, unicidade condicional H. Mundo cuja tabela difere de H só por um bit reservado não representado gera a mesma trajetória, e H está errado. Nenhuma quantidade de replay comprova a verdade da família. É por isso que não validamos a própria cota, proveniência ou cobertura a partir de concordância interna. 1.633 testes passaram. [Protocolo](../data/robust_validation_v1/PROTOCOL.md), [relatório](../experiments/results/robust_validation_v1.json).

**Desafio:** para palavras 0000 e 1110, cota 1 e custo uniforme, encontre um subconjunto de pontos de tamanho mínimo que garante separação sob erro admissível. Depois acrescente externo (0,null,0,1), compare se ainda há garantia de cobertura, e explique por que uma descoberta errada eliminando a tabela verdadeira antes de iniciar validação não é corrigida pela cota E-042.

## Laboratório 0.2.23 — Robustez em dois momentos da ciência

Uma hipótese eliminada antes de começar a validação não pode ser recuperada por uma regra robusta que apenas filtra hipóteses existentes. E-042 protege a segunda fase, mas não a primeira. Para resolver essa falha condicional, tratamos as observações da descoberta e da validação como conjuntos disjuntos, cada um com cota definida antes de observar.

### Família integral, propostas e cotas

Seja F a gramática finita de tabelas booleanas deduplicadas. Para conjunto de descoberta D e observações y, d_D(f) é o número de desacordos de f em D; para histórico de validação V, d_V(f) é o número de desacordos em V. Com cotas e_D e e_V, a proposta é o conjunto de todas f em F com d_D(f)≤e_D. Depois da validação, ficam somente f que também satisfazem d_V(f)≤e_V.

Esta interseção não equivale à soma de discrepâncias limitada pela soma das cotas. Para e_D=e_V=1:

| d_D | d_V | Separadas | Soma ≤2 |
|---:|---:|---|---|
| 0 | 0 | admite | admite |
| 1 | 1 | admite | admite |
| 2 | 0 | exclui | admite |
| 0 | 2 | exclui | admite |
| 2 | 1 | exclui | exclui |

A separação evita que uma fase reutilize o limite de erro de outra. Se a verdadeira tabela f pertence a F e cada fase respeita sua cota, por definição d_D e d_V nunca excedem as respectivas tolerâncias. Logo f sobreviverá em ambas; a prova nada afirma sobre o número de outras tabelas sobreviventes.

### Exemplo: descoberta imperfeita versus validação robusta

Considere H0=0000 e H1=1100; primeiras duas posições discovery, últimas duas validation. Observação descoberta 10 (um erro para H0) e validação 01 (um erro para ambas). Com descoberta exata nenhuma tabela entra; a validação robusta não pode ressuscitar H0. Com cota discovery 1, ambas entram, com d_D=1 cada. Com cota validation 1, ambas permanecem, com d_V=1. H0 foi preservada, mas não identificada. Se validarmos sem cota, ambas desaparecem. O exemplo distingue conservar uma possibilidade de afirmar verdade.

### Implementação

Athenas gera todas as correções booleanas E-040 sem filtrar por descoberta, deduplica e computa a distância em D para cada tabela. Só registra as admitidas, sua distância imutável, contagem total da gramática e IDs das partições no objeto pinado. Na validação reconstitui o objeto a partir de contrato, descoberta e política; alteração de tabela, distância ou subconjunto é rejeitada, mesmo repinada. O motor E-042 inicia a contagem de validação do zero, sem transferir folga. O oráculo usa inversa ANF e distância Hamming direta, árvore de pares explícitos; não usa as máscaras do motor. As alternativas externas modelam apenas respostas validation e são conservadas independentemente da descoberta; não afirmam representar todas as explicações.

### Comparação fatorial

Quatro políticas, com a mesma guarda, custos e orçamento, diferem apenas nas cotas. Em 96 mundos sintéticos de teste, 64 são representáveis. A tabela indica quantas verdades representáveis sobrevivem até o fim:

| Cotas discovery/validation | Limpo | Erro discovery | Erro validation | Ambos |
|---|---:|---:|---:|---:|
| 0/0 | 64 | 0 | 0 | 0 |
| 0/1 | 64 | 0 | 64 | 0 |
| 1/0 | 64 | 64 | 0 | 0 |
| 1/1 | 64 | 64 | 64 | 64 |

A proteção conjunta cumpre a meta de preservação, mas não a de identificação universal. Sob erro nas duas fases, 4.053 propostas no conjunto dos 96 mundos contra 878 na exata; 1.766 internas sobreviventes, 82 coberturas mistas, 0 singletons corretos/falsos, 0/480 previsões de consenso disponíveis. A guarda conjunta ainda classifica 3/16 externos não modelados como conhecidos exclusivos (sem singleton); o limite de respostas disponíveis impede certeza universal. 16/16 known_base perdem a verdade com dois erros exclusivamente discovery; o mesmo com dois exclusivamente validation. A cota precisa ser verificada independentemente; não pode ser ajustada retrospectivamente para confirmar uma teoria.

Metas condicionais verificadas por 192 mundos, 3.168 trajetórias e 14.022 verificações de decisões/estados, 1.668 testes. Não promover esta camada a conhecimento factual. [Protocolo](../data/joint_induction_v1/PROTOCOL.md), [relatório](../experiments/results/joint_induction_v1.json), [manual](OPERACAO.md).

**Desafio:** construa três tabelas com 4 pontos discovery e 4 validation, de modo que todas sejam admitidas com e_D=1 e só uma sobreviva com e_V=1. Depois procure dois mundos de tabela distinta que produzam o mesmo histórico sob as duas cotas. Explique por que escolher melhores pontos de descoberta antes de comprometer proposta pode reduzir ambiguidade, sem resolver desconhecidos irrestritos.


## Laboratório 0.2.24 — Descoberta ativa: qual observação pedir?

Na versão anterior a lista de observações de descoberta estava fixada. Agora a pergunta passa a ser: se medir é caro e pode haver erro, qual ponto medir antes de comprometer uma proposta? Uma política científica precisa definir o critério antes de conhecer o resultado.

### Estado e otimização minimax

Sejam F a família finita, H o histórico ordenado de respostas, e_D a cota de discrepâncias e B o saldo. O conjunto admissível é F(H) = {f em F : d_H(f) ≤ e_D}. A transição para (p,y) incrementa o contador de cada f que prevê algo diferente de y. Não se perde f verdadeira se ela está em F e o histórico contém no máximo e_D erros. Cada ponto tem custo c(p); apenas pontos ainda não consultados da partição discovery podem ser escolhidos com c(p) ≤ B.

O valor de uma política minimax é definido recursivamente. No terminal, V(H,R,B) = |F(H)|. Caso haja escolha admissível, V(H,R,B) = min_p max_y V(H + (p,y), R sem p, B - c(p)). O máximo percorre as duas respostas binárias possíveis. Não é valor esperado, não pressupõe distribuição de probabilidades e não promete reduzir o resíduo em toda realização. Uma política fixa particular não pode melhorar o ótimo de pior caso desse mesmo problema; isso não implica que o ótimo seja melhor em média ou mais barato.

### Da descoberta para a validação

Athenas recompila a gramática completa, reexecuta escolhas anteriores e só emite proposta terminal quando não há recomendação válida. Se o orçamento acabou antes da lista de discovery, a proposta guarda os pontos pendentes. Não é lícito movê-los para validation retroativamente. A fase de validação começa com contador zero e orçamento separado; a proposta inteira e seu pin são regenerados para rejeitar seleção oportunista. Um digest correto prova consistência do conteúdo, não momento de coleta ou independência.

A guarda externa do experimento é um padrão curinga (null em cada ponto de validação). Como não contradiz nenhuma resposta, ela mantém aberta a possibilidade de explicação externa. Isso impede unicidade sob o envelope, mesmo que uma única hipótese interna sobreviva. Não significa que o curinga seja um mundo real ou que a família tenha sido provada completa.

### Resultado experimental

Em 32 mundos sintéticos de teste (24 representáveis), todas as verdades representáveis foram preservadas sob um erro em discovery e um em validation. O custo da descoberta é limitado a 8 por mundo para ambas políticas.

| Métrica no teste | Fixa | Minimax |
|---|---:|---:|
| Soma dos piores resíduos prospectivos | 2.306 | 2.059 |
| Soma de resíduos observados com erros em ambas fases | 1.927 | 1.895 |
| Resíduo interno após validation | 775 | 743 |
| Custo de descoberta agregado | 212 | 239 |

Minimax melhorou o pior caso em 23/32 mundos, igualou em 9 e não piorou. Mas o resultado efetivamente observado foi maior em 7/32 mundos sob ambos erros, igual em 10 e menor em 15. Na calibração limpa o resíduo observado agregado do minimax foi maior que o da ordem fixa. Não confundir robustez, redução de um limite superior, eficiência observada e identificação factual. Houve zero singletons com guarda curinga em todos os episódios. O experimento verificou 56 mundos, 448 trajetórias, 3.995 estados/decisões contra um oráculo independente; a suíte total tem 1.690 testes.

**Exercício:** considere seis hipóteses booleanas distintas, quatro sondas de custos 1, 1, 2 e 3, orçamento 3 e cota 1. Construa uma matriz de previsões em que a ordem fixa deixe mais hipóteses no pior caso do que uma política adaptativa. Percorra as duas respostas de cada escolha, conte discrepâncias e calcule o valor terminal. Depois compare um resultado individual em que a política fixa possa ser melhor. Explique por que um desconhecido que coincide em todos os pontos observados ainda pode diferir em reserved.

[Protocolo](../data/active_discovery_v1/PROTOCOL.md) · [Relatório](../experiments/results/active_discovery_v1.json) · [Manual](OPERACAO.md). O módulo continua consultivo.


## Laboratório 0.2.25 — A explicação desconhecida deve manter identidade

Uma guarda externa é uma declaração finita e parcial de respostas possíveis. Ela não representa automaticamente tudo o que ignoramos. Se usarmos três padrões externos, o fato de os três serem contrariados não demonstra que o universo não contém uma quarta explicação.

### Interseção de alternativas, não união de fases

Para cada padrão externo g, defina a discrepância d_D(g) contando somente previsões especificadas (0 ou 1) que diferem das observações de descoberta; null não contribui para a discrepância. Na validação defina d_V(g) analogamente. Um mesmo g permanece admissível quando d_D(g) ≤ e_D E d_V(g) ≤ e_V. As cotas não são somadas.

Exemplo sem erro: A prevê D=0,V=1; B prevê D=1,V=0. Observamos D=0,V=0. Na descoberta resta A; na validação A é refutado. B não pode ressuscitar só porque concorda com V. A proposição "existe um padrão compatível com D e existe um padrão compatível com V" tem quantificadores diferentes de "existe um mesmo padrão compatível com D e V". A segunda é a condição correta.

O design completo da experiência (custos, tolerâncias e padrões em ambas fases) é comprometido antes da descoberta. O motor só usa pontos de discovery na primeira etapa, não respostas de validação. A proposta terminal inclui todos os sobreviventes internos e IDs externos; uma vinculação derivada da proposta e do design permite iniciar a validação, que reexecuta a descoberta antes de filtrar. Pins detectam divergência de conteúdo, mas não provam que a declaração foi realmente publicada antes de medir.

### O custo de discriminar

No teste sintético com um erro em cada fase, com 24 mundos, 12 verdades internas e seis explicações externas declaradas sobreviveram nas três políticas. Mas seis outros mundos eram externos que não estavam nos padrões declarados:

| Guarda | Casos mistos ao final | Não modelados classificados como known_only |
|---|---:|---:|
| Curinga total | 24 | 0/6 |
| Parcial só na validação | 23 | 0/6 |
| Parcial nas duas fases | 18 | 4/6 |

A última guarda gera mais decisões de cobertura exclusiva, mas é pior na métrica de erro para desconhecidos. Este é um exemplo de otimização de uma medida substituta: reduzir o pior número de hipóteses ou a mistura sob um modelo não equivale a aumentar a verdade fora dele. Em todas as trajetórias do corpus houve zero singletons; a amostra não demonstra identificação geral. Em contraste, um curinga total nunca exclui externos, mas sacrifica discriminação.

O resultado foi conferido contra oráculo independente em 40 mundos, 480 trajetórias, 4.096 verificações de estados/decisões; 1.712 testes passaram. O módulo permanece pesquisa consultiva, sem promoção factual.

**Exercício:** construa três padrões externos para D=(p1,p2,p3), V=(p4,p5,p6), um null em cada fase, cota 1 por fase. Monte um histórico em que dois padrões juntos cubram etapas separadas mas nenhum padrão individual cubra as duas. Em seguida crie uma quarta tabela, não declarada, compatível com o histórico e diferente apenas em um ponto reservado de uma hipótese interna. Explique por que reduzir a ambiguidade do envelope não certifica a hipótese.

[Protocolo](../data/guarded_discovery_v1/PROTOCOL.md) · [Relatório](../experiments/results/guarded_discovery_v1.json) · [Manual](OPERACAO.md).


## Laboratório 0.2.26 — Quando dizer “não sei”

A versão E-045 mostrou que eliminar todos os padrões externos que declaramos não significa eliminar todas as explicações que existem. Nesta etapa construímos contramodelos: tabelas que satisfazem as observações, mas não pertencem à gramática nem completam os padrões externos prefixados.

### Três conjuntos disjuntos

Seja U o universo de tabelas booleanas de n pontos. Há 2^n tabelas (para 16 pontos, 65.536). Seja C o subconjunto que respeita as duas cotas de discrepância. F é a família interna, G é a união dos completamentos exatos dos padrões externos. Classificamos C sem dupla contagem:

1. C ∩ F (internas).
2. (C sem F) ∩ G (externas declaradas).
3. R = C sem (F ∪ G) (residuais).

Observe a diferença entre um padrão que sobrevive à medição com ruído e uma tabela que *pertence* ao padrão: a segunda concorda com todos os bits especificados; nos null qualquer bit é admissível. Uma tabela compatível em C que complete um padrão obrigatoriamente mantém aquele padrão vivo nas duas fases (a discrepância do padrão nunca excede a da tabela). Assim, se a guarda foi excluída e R é vazio, todas as tabelas compatíveis estão em F. Esse é um teorema de pertença sob premissas finitas. Não identifica necessariamente qual f é real.

### Exemplo de impossibilidade e controle positivo

Considere quatro pontos a,b,c,d, sendo d reservado. Observamos a=b=c=0 sem ruído. Se F contém só 0000 e o padrão externo exige 111 em abc, a guarda é refutada. Ainda existem duas tabelas compatíveis: 0000 e 0001. A segunda é contramodelo residual. A regra known_only aceita pertença ao envelope, mas não sabe se d é 0 ou 1. A regra E-046 se abstém. Se a família também contém 0001, ambas completudes são internas; a pertença é sustentada no universo declarado, mas não há hipótese única. Não se mediu d.

### Risco seletivo e custo de abstenção

Risco seletivo é quantos resultados aceitos são falsos, dividido pelo número de aceitações. Se nenhum resultado foi aceito, a divisão é indefinida, não uma prova de risco zero. Cobertura é aceitações/episódios.

| Teste (108 trajetórias) | Aceita | Erra | Abstenções | Risco seletivo |
|---|---:|---:|---:|---:|
| Envelope exclusivo | 25 | 12 | 83 | 48% |
| Envelope completo | 7 | 2 | 101 | 28,57% |
| Guarda residual | 3 | 0 | 105 | 0/3 |

Toda aceitação residual ocorreu no estrato de dois atributos, limpo. Nos estratos de três e quatro atributos não houve aceitação: isso é uma limitação científica central. O mecanismo é mais cauteloso, não mais produtivo. Os 60 mundos e 180 trajetórias (540 avaliações verificadas por oráculo independente) não são amostra representativa do mundo real. A enumeração é exponencial e apenas vale para universo e cotas declarados; uma tabela real fora de U ou um erro acima da cota invalida o argumento. Nenhuma probabilidade de fenômenos desconhecidos é inferida.

**Exercício:** construa uma família de três tabelas de quatro pontos, duas fases com cota 0, e um padrão externo que seja excluído. Conte C, as três classes e um contraexemplo residual. Refaça com cota 1 em apenas uma fase. Mostre como mais tolerância aumenta a possibilidade de preservar verdade, mas também pode impedir a conclusão de pertença. Explique por que converter hipótese em fato exigiria premissas independentes da própria enumeração.

[Protocolo](../data/residual_abstention_v1/PROTOCOL.md) · [Relatório](../experiments/results/residual_abstention_v1.json) · [Manual](OPERACAO.md). Pesquisa consultiva, sem promoção.


## Laboratório 0.2.27 — E-047: planejamento ativo contra contramodelos

A observação seguinte pode ser selecionada pelo valor da evidência que ela é capaz de produzir, e não apenas pelo número de hipóteses explícitas que elimina. O E-047 mantém a formação de hipóteses do E-045 e a contestação residual do E-046. O novo planejador compara ações de validação sem consultar respostas futuras.

### Teoria: decisão minimax sobre um universo finito

Seja U(t) o conjunto de tabelas booleanas compatíveis com o histórico t e com as cotas de discrepância independentes da descoberta (D) e da validação (V). A restrição por cota é uma premissa, não uma estimativa probabilística. Seja F a família conhecida. A contagem |U(t) \\ F| registra tabelas externas ainda possíveis. O escore terminal ordena lexicograficamente quatro contagens: tabelas externas, tabelas residuais, padrões externos sobreviventes e tabelas internas. Menor é melhor. Para cada ação possível, examinam-se todos os ramos de resposta admissíveis; o minimax escolhe a ação cujo pior escore terminal é mínimo, respeitando custo, orçamento e encerramento. Empates são resolvidos pelo pior escore imediato, custo e identificador. A estratégia de referência minimiza o envelope explícito pelo critério anterior do E-045.

O máximo lexicográfico não é o máximo independente de cada componente. Uma melhora do pior escore não implica melhora em cada realização: ela protege apenas o objetivo de planejamento definido. Não há probabilidade inferida dos números de tabelas. A guarda de aceite continua exigindo encerramento, apenas candidatos conhecidos e ausência de tabelas externas ou residuais. Pertencimento condicional não constitui verdade factual.

### Experimento independente

O protocolo fixa sementes, orçamento, cotas e estratégias antes da validação. São 12 mundos de calibração, 24 de teste, três cenários por mundo e duas políticas por cenário. Um oráculo independente enumera as tabelas, reconstrói a forma algébrica normal e resolve a árvore de decisões. Foram verificadas 858 avaliações de estados de validação e 216 trajetórias.

Nos 72 pares de teste, o somatório do primeiro componente dos piores escores caiu de 438.547 para 370.143 (15,60%); reduziu-se estritamente em 24 pares. O pior escore lexicográfico melhorou em 26 e empatou em 46. Nas realizações, as tabelas residuais somaram 403.429 e 367.861, respectivamente; houve melhora em 10 pares, empate em 54 e piora em 8. O custo total de observação de validação subiu de 465 a 476. Ambas as políticas obtiveram apenas 3 conclusões corretas de pertencimento, sem falsas aceitações e com 69 abstenções. Nos estratos maiores não houve aceite; não se estima risco seletivo quando não há decisões aceitas.

**Limitação científica:** otimizar a seleção de observações não cria informação impossível de obter; tabelas indistinguíveis sob as cotas e orçamento podem impedir a conclusão. Os cenários repetidos não são amostras independentes. A evidência é finita, não uma garantia de robustez geral. Próximo laboratório: identificabilidade estrutural e custo mínimo de evidência sob restrições de observação.

**Exercício:** para uma família de funções booleanas de duas variáveis, enumere as 16 tabelas, fixe um histórico e cota de discrepância, compare os piores ramos das ações possíveis e construa um caso em que a redução do pior escore não melhora a realização observada. Explique quando a abstenção é obrigatória.


## Laboratório 0.2.28 — E-048: identificabilidade estrutural e custo de evidência

Planejar uma observação e demonstrar que uma conclusão é possível são problemas distintos. A identificabilidade responde se duas explicações de classes diferentes podem produzir exatamente a mesma evidência, sob as restrições do experimento. Quando podem, nem o melhor algoritmo decisório é capaz de distingui-las em todos os casos.

### 1. Universo e projeção

Fixe o histórico de descoberta D, sua cota de erro d e a família F de tabelas booleanas. O conjunto U(D) contém toda tabela que diverge de D em no máximo d pontos. Para um subconjunto S da partição de validação V e resposta hipotética y, U(D,S,y) contém as tabelas de U(D) que divergem de y em no máximo v pontos de S, onde v é a cota de validação independente. As variáveis reservadas e os pontos D não consultados continuam livres como completudes matemáticas, não como respostas observadas.

Um estado viável é aquele com pelo menos uma tabela. Ele é misto se contém alguma tabela de F e alguma tabela fora de F. Um estado positivo guardado contém alguma tabela de F, nenhuma tabela externa a F e nenhum padrão externo admitido que sobreviva à resposta. Mesmo uma classe interna pura pode ser bloqueada por um padrão externo abrangente: essa é uma limitação conservadora da guarda. Um estado externo puro descreve o universo condicional, não uma rejeição factual no mundo.

### 2. Custo existencial, uniforme e adaptativo

O mínimo existencial é a soma de custos do subconjunto mais barato para o qual **existe** uma resposta positiva guardada. Esse mínimo não promete que a resposta real será positiva. O custo uniforme fixo minimiza o custo entre subconjuntos cujas respostas viáveis são todas de classe pura; na variante guardada, qualquer possibilidade de classe interna deve também passar a guarda.

Para a estratégia adaptativa, escreva C(t)=0 quando o objetivo está satisfeito no estado t. Caso contrário, C(t) é o mínimo, sobre pontos ainda não observados, do custo do ponto mais o máximo do custo remanescente entre seus ramos. Um estado sem ação que satisfaça o objetivo tem custo infinito (representado por null no JSON); o valor zero significa objetivo já satisfeito. Ramos sem nenhuma tabela compatível não exigem distinção. A aquisição antecipada é apenas virtual: não modifica as políticas ou condições de término do E-047.

Por candidato, o diagnóstico calcula o mínimo custo de subconjunto fixo que garante positivo guardado para todas as respostas compatíveis com aquele candidato e a cota V. Não se trata de um plano que sabe qual candidato é verdadeiro. O número de candidatos certificados tampouco é probabilidade de verdade.

### 3. Certificado de impossibilidade

Se uma tabela interna e outra externa admitem a mesma palavra V completa sob as cotas, ambas sobrevivem a qualquer subconjunto dessa palavra. A ordem de aquisição também não remove essa ambiguidade. Assim, aumentar somente o orçamento para consultar todos os pontos V não garante distinção universal. O programa fornece essas duas tabelas como testemunha explícita e o histórico V hipotético compartilhado. Elas não são medições reservadas nem verdades adquiridas.

### 4. Resultados pré-validação

O E-048 comparou 20 diagnósticos de calibração e 40 de teste em 36 mundos (60 históricos de descoberta), por enumeração combinatória e oráculo independente de projeções de extensões completas. Os dois métodos enumeraram 18.252 estados hipotéticos. Em teste, 32/40 históricos (80%) não admitem positivo guardado mesmo com todos os pontos V; os 8 restantes admitem ao menos uma resposta positiva com custo mínimo entre 1 e 2. Todos os 40 têm ao menos uma palavra V completa compartilhada por uma tabela interna e outra externa. Logo, nenhuma decisão universal de classe é possível nesses históricos, inclusive nos oito favoráveis. Entre 1.706 instâncias de candidatos admitidos na descoberta, somente 28 têm certificado fixo robusto dentro do orçamento, todas no estrato menor.

**Limitação:** isso não mede desempenho preditivo, não mede ganhos de aceite e não demonstra que impossibilidade permaneça sob outro desenho experimental. O custo da parada virtual não é uma garantia de custo operacional E-047. O universo é limitado a até 16 pontos booleanos e as cotas são premissas não verificadas.

**Exercício:** construa uma família com duas tabelas que concordem no ponto reservado e uma tabela externa que coincida com uma delas em D e V. Prove que a escolha adaptativa de pontos de V não separa o par. Em seguida, contraste o menor custo de um ramo favorável com o de uma decisão correta em todos os ramos.

Próximo laboratório: desenho prospectivo de novos experimentos discriminantes, comparando partições e custos antes da aquisição, sem reclassificar dados de um contrato já comprometido.


## Laboratório 0.2.29 — E-049: desenho experimental discriminante

O E-048 diagnostica a ambiguidade depois de D e antes de V. O E-049 passa a planejar um novo experimento antes de qualquer resposta. Compara todas as repartições possíveis dos pontos observáveis entre descoberta D e validação V, mantendo os tamanhos das partições, a reserva R integral, a gramática, os custos por ponto, as cotas e os orçamentos. Em cada desenho, a mesma política fixa seleciona pontos por menor custo e ID até esgotar os acessíveis. Isso isola a comparação de repartições sob uma política comum, não confunde resultado com comparação ao minimax E-047.

### 1. Distância entre classes e cotas independentes

Sejam g uma tabela interna à família e h uma tabela externa. Em cada agenda de observação, suas previsões são palavras binárias. Sob cota de erro d na fase D, as duas bolas de Hamming de raio d compartilham uma resposta se, e somente se, a distância entre as previsões nos pontos da agenda D não exceder 2d. Prova: a desigualdade triangular é necessária; para suficiência, distribuir as coordenadas divergentes entre as duas palavras de modo que cada uma divirja em no máximo d pontos da resposta. O mesmo vale em V com a cota v, separadamente. Assim, o par (g,h) é confundível exatamente quando ambas as condições forem satisfeitas.

Para uma tabela interna, o total de tabelas confundíveis (internas e externas) é o produto das duas somas binomiais truncadas pelos limites 2d e 2v, multiplicado por 2 elevado ao número de pontos não agendados. Subtrair o número de tabelas internas que satisfazem ambas as condições dá a quantidade de tabelas externas confundíveis. O algoritmo usa máscaras de pares internos, sem enumerar todas as respostas do universo para cada atribuição. Um padrão externo parcialmente especificado (wildcards) pode impedir uma certificação mesmo sem tabela externa confundível: contar divergências apenas nas coordenadas conhecidas e aplicar as duas cotas.

Uma tabela interna é robustamente certificável sob o desenho se toda resposta que ela pode produzir dentro das cotas mantém apenas a classe interna e elimina todos os padrões externos. Isso não afirma que a tabela seja verdadeira e não identifica necessariamente sua identidade individual.

### 2. Um limite independente de orçamento

Considere grupos de tabelas internas que têm a mesma projeção em toda a partição observável D∪V. Cada projeção admite 2^|R| completudes reservadas. Se um grupo contém k tabelas internas, sobram 2^|R| - k tabelas externas com exatamente a mesma projeção. Portanto, pelo menos k*(2^|R| - k) pares internos-externos são confundíveis em qualquer repartição que preserve R, mesmo sem erros e com orçamento ilimitado. Se o grupo não está cheio, nenhum candidato daquele grupo pode ser robustamente certificado somente com D e V. Esse é um limite estrutural, não falha da heurística.

A otimização E-049 usa um objetivo lexicográfico: maximizar candidatas robustamente certificáveis pela guarda; minimizar pares interna-externa confundíveis; minimizar gasto total; desempatar pela ordem de IDs de D. A comparação inclui a atribuição original, sob a mesma política fixa, garantindo que o objetivo selecionado não piore. A otimalidade vale apenas para esse catálogo de partições e agendas fixas.

### 3. Resultados e interpretação

36 contratos simulados (12 calibração, 24 teste) foram comparados sem ler respostas nem referência de verdade. O oráculo independente por inversão ANF e histograma de diferenças verificou 11.364 atribuições e 5.458 palavras de resposta compatíveis nas agendas baseline e selecionada. Em teste, 14/24 desenhos melhoraram o objetivo científico, 10/24 empataram. A soma de pares confundíveis reduziu de 45.264.986 para 37.039.658 (18,17%), ao custo de agendas agregadas de 225 para 249 unidades, dentro dos mesmos limites por fase. Candidatas robustamente certificáveis: 64 de 1.590 antes e depois.

O cálculo estrutural explica por que não houve ganho de candidatos: 1.526 das 1.590 instâncias de candidatas têm alguma completude externa com a mesma projeção observável. Portanto, no máximo 64 poderiam ser robustamente certificadas com a mesma reserva, mesmo que todos os pontos observáveis fossem acessíveis sem erros. As duas estratégias atingiram esse teto no corpus, embora nenhuma garanta distinção universal de classe.

**Limitação:** contagens não são probabilidades; o resultado não mede acerto preditivo nem garante universalidade de classificação. O custo pode subir dentro do orçamento; a política fixa não foi comparada a uma política adaptativa. A recomendação não modifica um contrato ativo, não adquire respostas e não promove hipóteses.

**Exercício:** se quatro tabelas internas têm a mesma projeção observável e há três pontos reservados, calcule os pares confundíveis irredutíveis. Mostre por que redistribuir D/V não separa esses pares. Em seguida, explique como um novo protocolo independente poderia avaliar um desenho diferente sem reutilizar respostas reservadas.

Próximo laboratório: requisitos mínimos de observabilidade e reserva para novos contratos independentes, antes de qualquer aquisição; procurar condições necessárias e suficientes para superar o limite estrutural sem relaxar a guarda ou a independência experimental.


## Laboratório 0.2.30 — E-050: requisitos mínimos de observabilidade e reserva

Os experimentos anteriores investigaram como observar e como desenhar as partições. Este laboratório prova uma condição de possibilidade mais fundamental: quais coordenadas são indispensáveis para decidir o pertencimento à família de hipóteses, em oposição ao universo completo de tabelas booleanas?

### 1. Coordenadas essenciais do indicador de pertencimento

Seja F uma família não vazia de tabelas booleanas de N pontos. Seu indicador atribui 1 a uma tabela se, e somente se, ela pertence a F. Uma coordenada i é essencial para esse indicador quando existe uma tabela g em F cuja inversão em i produz uma tabela h fora de F. O algoritmo entrega g e h como testemunha explícita: diferem em apenas uma coordenada. Não há resposta real nem previsão confirmada nessa testemunha.

Se uma coordenada não é essencial, F é invariante à inversão desse bit. Compor tais inversões demonstra que, para cada projeção em coordenadas essenciais, todas as completudes não essenciais têm o mesmo pertencimento. A família é um cilindro sobre as coordenadas essenciais. Isso é uma propriedade da família especificada, não do fenômeno real.

### 2. Teorema da separação universal sob cotas independentes

Uma agenda completa D/V separa universalmente tabelas internas de externas se, e somente se, observa **todas as coordenadas essenciais em fases de cota zero**.

Necessidade: tome a testemunha g,h que difere somente em i. Se i não é observado, as tabelas têm projeções idênticas. Se i é observado numa fase com cota de erro pelo menos 1, ambas ainda podem produzir uma mesma resposta admissível, pois diferem em apenas um bit. Nenhuma regra decisória baseada nessa resposta consegue separar as duas classes universalmente.

Suficiência: se duas tabelas concordam em todos os pontos essenciais, uma pode ser transformada na outra somente por inversões não essenciais; seu pertencimento é idêntico. Logo quaisquer interna e externa diferem em alguma essencial observada sem erro. Suas palavras admissíveis não se sobrepõem nessa fase.

A reserva máxima estrutural sob exigência de ao menos uma observação em D e V é o mínimo entre N-2 e o número de coordenadas não essenciais. O limite é anterior a orçamento. Pode ser ainda menor devido a cotas, capacidade e custos separados por fase. Se todas as coordenadas são essenciais, preservar qualquer reserva torna a separação universal impossível neste universo. Isto não afirma que todo ramo é inconclusivo.

### 3. Guarda externa: condição adicional, não relaxamento

Se um padrão externo fonte admite alguma tabela interna, essa tabela pode satisfazer o padrão e o próprio modelo simultaneamente. Nenhuma agenda consegue garantir extinção daquele padrão em todas as respostas da tabela; a guarda universal está bloqueada. Se nenhum padrão admite interna, cada par interna–padrão diverge em pelo menos uma coordenada essencial conhecida pelo padrão: caso contrário seria possível alterar somente coordenadas não essenciais para produzir outra interna que o satisfaz. Portanto, observar todas as essenciais sem erro também elimina todos os padrões externos para toda resposta interna admissível.

Em um novo desenho, um antigo ponto reservado agora observável recebe null nos padrões externos, e coordenadas agora reservadas são omitidas. O programa não inventa restrições ou remove padrões para obter melhora. A prova da guarda permanece válida: um padrão sem interseção só é separado por coordenada essencial, que a agenda obrigatoriamente mede.

### 4. Requisitos mínimos e custo

Prefixar preços inclusive de pontos antes reservados, com custos anteriores mantidos. O módulo preserva gramática, cotas e orçamentos. Busca todas as divisões das essenciais entre fases de cota zero, acrescentando somente uma coordenada não essencial quando uma fase teria agenda vazia (uma a oito observações por fase). O restante fica reservado. Custos positivos e monotonicidade provam que algum ótimo de todas as agendas completas está nesse catálogo reduzido: pontos não essenciais extras não melhoram a separação nem a guarda e apenas aumentam custo. O mínimo sem orçamento conserva cotas e limites; o mínimo com orçamento exige respeitar os dois limites separadamente. null indica impossibilidade, nunca custo zero. A reserva mínima não pode ser inferior à original. O resultado é um modelo novo, não uma alteração de experimento em curso.

### 5. Resultados

60 modelos foram analisados: 36 nativos de corpus novo (12 calibração e 24 teste), mais 24 sondas construídas para contrastar oito situações (8/16). O oráculo independente por inversão ANF, fibras de projeção e enumeração de atribuições verificou 444 testemunhas essenciais, 17.820 atribuições admissíveis nas situações não previamente excluídas e 96 agendas mínimas.

Nos 24 modelos nativos de teste, todos os 224 pontos eram essenciais: nenhuma reserva não vazia permite distinção universal, mesmo antes de considerar orçamento e cotas. Nos 16 modelos de sondas, dois falharam por reserva, quatro por cota/capacidade, dois exigiram orçamento adicional, quatro permitiram separar a classe mas a guarda bloqueou a garantia universal, e quatro admitiram desenho guardado com custo mínimo (dois de custo 3 e dois de custo 7). As sondas foram construídas para verificar casos, não para estimar prevalência.

**Limitação:** trata-se de decisão universal de classe em universo finito de tabelas booleanas e protocolos de agenda completa; as cotas e custos são premissas, não fatos verificados. O modelo não identifica necessariamente a hipótese individual, não usa respostas e não garante cronologia ou independência física. Uma impossibilidade universal não exclui um resultado condicional favorável.

**Exercício:** tome uma família de tabelas com N=4 que fixa três pontos e deixa o quarto livre. Derive as três testemunhas essenciais e demonstre por que o quarto pode ser reservado. Se ambas as fases têm cota 1, explique por que a distinção universal falha. Depois construa um padrão externo que intercepte a família e outro disjunto, e compare a guarda.

Próximo laboratório: certificação de propriedades parciais invariantes, sem confundir conhecimento parcial com pertencimento integral a uma família ou relaxar a guarda.


## Laboratório 0.2.31 — E-051: certificação de propriedades parciais invariantes

Uma hipótese completa pode permanecer inconclusiva sem que toda a informação disponível seja inútil. O objetivo deste laboratório é responder à pergunta mais restrita: quais propriedades explicitamente formuladas sobrevivem a todos os contramodelos compatíveis com as evidências?

### 1. Entailment condicional em um universo finito

Fixe o contrato booleano, os históricos D e V reproduzidos pelo E-047 e as cotas independentes de discrepância. Seja U o conjunto de **todas** as tabelas compatíveis, incluindo internas, externas declaradas e residuais. Uma propriedade P é um predicado booleano sobre uma tabela. Particione U em U1, as tabelas que satisfazem P, e U0, as que a refutam.

Se U não está vazio e U0 é vazio, P é condicionalmente sustentada. Se U1 é vazio, P é condicionalmente refutada. Se ambos são não vazios, o sistema deve se abster. Se U for vazio, também deve se abster, evitando uma conclusão por vacuidade. Em um prefixo experimental não terminal, a unanimidade é apenas um diagnóstico provisório; nenhuma certificação é emitida até o encerramento previsto pela política de validação.

A prova é direta: se a tabela verdadeira pertence a U, uma proposição unânime em U vale para ela. Logo a validade é **condicional** à adequação do universo e das cotas. O oposto não é válido: unanimidade na família interna não basta se a tabela verdadeira pode estar fora da família. Uma conclusão parcial não implica pertencimento integral ou identidade de hipótese; a guarda E-046/E-047 permanece inalterada.

### 2. Linguagem de propriedades e máscaras exatas

A política de propriedades deve ser definida antes das respostas e vinculada por hash ao desenho e à política E-047. O protocolo admite quatro tipos não tautológicos por construção:

- point_is: valor binário de um ponto.
- count_in_range: número de pontos com valor 1 em um conjunto pré-especificado, dentro de intervalo inteiro inclusivo.
- parity_is: paridade da soma de um conjunto de pontos (0 par ou 1 ímpar).
- implies: se o valor do antecedente é 1, o do consequente é 1.

O algoritmo atribui um bit de máscara a cada tabela possível. AND e complemento calculam a interseção de U com a verdade e falsidade do predicado; XOR calcula a paridade. Para contagens, uma recorrência divide o universo em camadas disjuntas por número de uns. Isso calcula um intervalo de contagem mesmo quando nenhum ponto isoladamente é conhecido. Contagens são cardinalidades, não probabilidades: não há distribuição assumida sobre as tabelas.

O relatório contém contagens de verdade/falsidade por classe, uma tabela testemunha de cada lado quando existe, e um certificado com hash de dados vinculados quando a decisão terminal é unânime. Uma tabela testemunha descreve possibilidade matemática, não medição. Qualquer menção a reserved no predicado é referência a incógnita, não acesso à resposta reservada.

Por exemplo, duas observações de valor 0 em V com cota 1 tornam a proposição "no máximo um dos dois é 1" verdadeira em toda tabela compatível, embora cada ponto possa, individualmente, ter valor 1. Isso é conhecimento parcial genuíno dentro das premissas, sem identificar a tabela inteira.

### 3. Experimento

36 mundos novos, 12 de calibração e 24 de teste; 108 trajetórias dentro das cotas e 36 sondas separadas de violação; o catálogo de propriedades deriva somente de IDs e papéis, não de respostas ou referência de verdade. Oráculo independente por inversão ANF, enumeração de tabelas e avaliação aritmética conferiu 6.504 propriedades terminais e 52 verificações de prefixo. As referências completas foram lidas apenas depois das trajetórias, no avaliador.

Nos 72 históricos de teste dentro das cotas, das 3.344 consultas, a unanimidade somente interna teria decidido 1.116 (27 divergências da verdade); o universo completo certificou 778 (407 sustentadas e 371 refutadas), nenhuma divergência observada. Contestou 338 unanimidades internas, abstendo-se em 2.566 consultas. Houve conclusão parcial em 63 dos 69 históricos de abstenção de pertencimento. Entre os 778 certificados, 722 eram intervalos de contagem, 24 valores pontuais, 16 paridades e 16 implicações. O comparador interno é somente diagnóstico, não política operacional.

**Teste fora das premissas:** em 24 sondas de teste com violação efetiva da cota de descoberta, os certificados condicionais apresentaram 41 divergências em 300 decisões. As testemunhas continuavam matematicamente corretas para U, mas a verdade podia estar excluída. Uma prova condicional não verifica a adequação de suas premissas. O risco observado zero dentro da cota não demonstra segurança geral ou independência física.

**Limitações:** domínio finito de até 16 pontos booleanos, quatro famílias de predicado, orçamento e cotas assumidos, propriedades correlacionadas e históricos repetidos. Nenhuma promoção a fatos, nem aquisição ou alteração de política. As referências reservadas não entram no certificado.

**Exercício:** para V com três respostas 1,1,0 e cota 1, calcule o intervalo de valores possíveis da soma; demonstre quais consultas envolvendo os três pontos são invariantes, e construa um contramodelo para uma consulta que não é. Em seguida, mostre como um segundo erro fora da premissa pode invalidar uma propriedade certificada.

Próximo laboratório: planejamento ativo orientado a propriedades, para selecionar observações que minimizem a ambiguidade das consultas declaradas, preservando a guarda de pertencimento e a reserva.


## Laboratório 0.2.32 — E-052: planejamento ativo orientado a propriedades

### 1. Escolher a experiência em função da pergunta

Em E-047, a ordem das observações foi concebida para reduzir contramodelos; em E-051, identificamos propriedades verdadeiras ou falsas em todo o universo U de tabelas compatíveis. Agora a pergunta é: dadas as propriedades prefixadas, qual observação deve ser feita primeiro? Não basta reduzir a quantidade de mundos: dois conjuntos igualmente numerosos podem concordar sobre propriedades diferentes.

Exemplo didático: um domínio contém pontos a,b,c,d; a foi observado, d é reservado, b e c custam uma unidade, saldo um. O objetivo p é "c=1". Consultar b mantém c=0 e c=1 possíveis. Consultar c identifica o valor da proposição em ambos os ramos se a cota de erro de V for zero. O valor observado não é necessário para planejar qual consulta faz diferença. Mesmo que c seja identificado, d ainda pode variar, e a guarda pode impedir uma conclusão de pertencimento.

### 2. Recorrência de Bellman e minimax

Para o catálogo P e U não vazio, I(U) conta os predicados cuja máscara de verdade e de falsidade intersectam U. Se U estiver vazio, I(U)=|P|: não premiamos vacuidade. Definimos um custo terminal lexicográfico S(U)=(I(U), O, R, E, K), em que O são as tabelas de fora da família, R as residuais, E os padrões externos sobreviventes e K as internas. A prioridade principal é a ambiguidade do catálogo, e as quatro dimensões seguintes são o escore E-047.

Se nenhuma opção de V couber no saldo ou a guarda determinar parada por envelope vazio, F(U,A,b)=S(U); caso contrário, F(U,A,b)=min sobre x admissível [max sobre y em {0,1} F(T(U,x,y), A sem x, b-c(x))]. T atualiza camadas de discrepância com a resposta hipotética. O máximo lexicográfico representa o pior ramo; não é expectativa estatística. O desempate é pior escore imediato, custo, ID. O valor |P|-primeiro_componente(F) é o piso de propriedades invariantes no fim da política, sob as regras e universo adotados. Por indução no número de pontos restantes, o mínimo sobre todas escolhas admissíveis não pode exceder o pior primeiro componente da política E-047 nesse mesmo estado inicial. Isso não garante melhora de cada trajetória real, nem que as premissas de erro sejam verdadeiras.

### 3. Implementação e avaliação

O novo módulo property_validation_planning reutiliza replay estrito e guarda E-047; o binding inclui digest do catálogo e da política planejadora. A certificação terminal usa a lógica E-051 com digest adicional. Nunca lemos resultados reservados; potenciais respostas são simuladas matematicamente. A aceitação de pertencimento exige a mesma guarda E-047 (cobertura known_only, nenhum contramodelo externo/residual e parada válida). A ordem escolhida pode mudar a decisão realizada, não a regra que a autoriza.

O experimento congelou 36 mundos, 12 de calibração e 24 de teste. O catálogo dirigido a um ponto de V e relações com D/V/R foi determinado somente por IDs/papéis. A comparação foi pareada com respostas potenciais comuns, orçamento V idêntico e cotas separadas. Oráculo independente: família por ANF, máscaras por enumeração aritmética, união de cubos para subconjuntos de discrepância, busca completa memoizada por histórico. Foram conferidos 1.016 prefixos de planejamento, 13.152 consultas terminais e 17.291 consultas de prefixo (30.443 consultas de propriedades). A verdade completa entrou só na avaliação posterior.

No teste principal de 72 pares, cada método recebeu 3.368 consultas. E-047 certificou 421; E-052, 471 (+50, aproximadamente 11,9%), com zero divergências em ambos. O piso agregado passou de 340 para 396, superior em 32 pares e igual nos outros 40. O ganho realizado ocorreu em 23 pares, empate em 47 e perda em dois. O custo agregado aumentou de 470 para 481 apesar de 204→196 observações; assim, não se demonstrou redução de custo. Ambos se abstiveram sobre pertencimento em todos os 72 pares. Exemplos simulados de calibração mostram 12→17 certificados com custo um e 2→6 com custo seis.

**Teste de violação de premissas:** nos 24 pares de teste com erros D acima da cota, E-047 produziu 33 divergências em 194 conclusões e E-052, 46 em 225. Houve uma aceitação incorreta de pertencimento no antigo e duas no novo (três aceitações condicionais E-052, uma correta). Isso não relaxa a regra: a tabela verdadeira pode ter sido excluída por uma premissa falsa. Não declarar segurança fora das cotas nem superioridade universal. Consultas correlacionadas não equivalem a fatos independentes; as estratégias são consultivas, finitas e sem promoção.

**Exercício:** suponha saldo um, a=0 observado, e propriedades c=1, "b=1 implica c=1" e "b+c está em [0,1]". Enumere os dois ramos para consultar b e c, determine qual minimiza a maior ambiguidade e verifique se a escolha muda quando a cota V é um. Depois compare dois caminhos com custos distintos e proponha um critério que conserve um piso de cobertura sem pagar por ganho irrelevante.

Próximo laboratório: E-053, fronteira prospectiva de custo e cobertura com política de parada prefixada e guarda inalterada.


## Laboratório 0.2.33 — E-053: otimização do custo do conhecimento

### 1. O problema econômico do experimento

Perguntar o máximo possível não é sinônimo de investigar eficientemente. E-052 maximizou um piso de propriedades identificadas no pior caso, mas continuava consultando enquanto o orçamento e a guarda permitissem. Agora distinguimos o valor do conhecimento certificado e o custo para garanti-lo. A questão não é escolher a resposta mais provável, mas quantificar um compromisso robusto antes das observações V.

Exemplo didático: três propriedades, a=1 já conhecida, b=1 e c=1 ainda ambíguas, sem erro V admitido. Observar b custa 1, c custa 5. O piso agregado de três propriedades pode ser garantido por custo 6. O piso de duas pode ser garantido por custo 1. O piso de uma custa zero. Esses três pares (0,1), (1,2), (6,3) formam fronteira não dominada: nenhum deles oferece pelo menos o mesmo piso a custo estritamente menor. Se o alvo préfixado for dois, paramos ao atingir dois, e não assumimos que c foi identificado. Se a guarda antiga ainda exigiria observações, não certificamos pertencimento.

### 2. Programação dinâmica e dualidade de objetivos

Seja G(s) a contagem de propriedades invariantes no universo U compatível com o estado s; G=0 para U vazio. Para um alvo q, defina C_q(s)=0 se G(s)>=q. Senão, C_q(s)=min sobre ações x admissíveis [c(x)+max(C_q(T(s,x,0)), C_q(T(s,x,1)))], ou infinito se nenhum caminho garante q. As cotas de D/V continuam separadas; a disponibilidade de ações é a E-047, incluindo parada quando o envelope fica vazio. O custo é o máximo ao longo de uma árvore adaptativa, não soma de custos de ramos incompatíveis. Podemos calcular o vetor C_0,...,C_|P| para cada estado e eliminar pares dominados. Não há distribuição de probabilidades.

O problema dual usado pelo oráculo independente é H(s,b), o máximo de G(s) (parar) e do mínimo dos valores H dos ramos 0/1 para cada experimento com custo c<=b, reduzindo b para b-c. Enumeramos os limites b inteiros até o saldo; C_q é o menor b para o qual H(s,b)>=q. A equivalência decorre de ambos enumerarem as mesmas árvores admissíveis com parada. No domínio completo disjunto, cada histórico consistente de IDs distintos admite pelo menos uma tabela, e as restrições adicionais apenas diminuem U; invariância não se perde. Assim, o maior q viável iguala o piso minimax do E-052 de continuação obrigatória.

Em preserve_maximum_floor, o alvo derivado é esse maior q antes de V. Em explicit_floor, o usuário pode declarar um inteiro de zero ao tamanho do catálogo; rejeitamos inviabilidade. O alvo integra o binding e permanece fixo. A recomendação minimiza pior custo para q, desempata pelo pior escore imediato E-052, custo e ID. Se G>=q, encerrar. A fronteira do prefixo ainda descreve alternativas hipotéticas, mas não autoriza trocar a meta durante o experimento. Um alvo zero pode parar sem adquirir observações mesmo havendo potencial ganho realizado.

### 3. Guarda e resultados

A certificação de propriedades conserva a regra E-051 para todas as tabelas compatíveis e usa o digest E-053 adicional. Se a parada voluntária ocorre com observações ainda admissíveis, a conclusão de pertencimento é obrigatoriamente abstenção, inclusive quando todo U seja interno. Uma parada natural conserva a guarda E-047. Não há relaxamento, promoção, aquisição nem acesso a respostas reservadas.

Novos 36 mundos (12 de calibração/24 de teste), 144 pares (288 trajetórias V). O alvo automático foi confrontado com o E-052 antes de V. O oráculo por H(s,b) independente conferiu 584 fronteiras, 1.237 pontos não dominados, 918 estados de planejamento, 13.152 consultas terminais e 30.142 de prefixo. Referências completas somente depois das trajetórias no avaliador.

No teste de 72 pares dentro das cotas, piso agregado 352 para cada estratégia, custos máximos agregados 464→400 e realizados 455→388 (−14,7%), observações 172→149. Custo realizado menor em 34 pares, igual em 38, maior em nenhum nesta amostra. Cobertura realizada 415→411 (8 pares com ganho, 52 iguais, 12 com perda). Ambos sem divergências; uma aceitação correta de pertencimento em cada método. A nova política realizou 18 paradas voluntárias; dois alvos foram zero. Não interpretar a soma do piso como número de fatos independentes.

Os exemplos simulados de calibração demonstram 8→5 unidades com quatro certificados em ambos (parada voluntária) e 8→7 unidades com seis certificados em ambos (menor pior custo). Esses casos são ilustrações, não parte do teste independente.

**Limitações e falhas:** acima das cotas, 24 sondas de teste efetivas; E-052 40 divergências em 204 certificados, E-053 40 em 202, uma aceitação incorreta de pertencimento em cada. Custo matemático garantido não comprova verdade das premissas nem elimina o erro factual; as consultas se correlacionam, custos são unidades sintéticas, busca exata exponencial e domínio finito de até 16 pontos booleanos/8 V/64 propriedades. Uma política de menor pior custo não garante custo realizado menor nem igual cobertura em cada trajetória de problemas futuros.

**Exercício:** para b e c desconhecidos e propriedade "b implica c", ambas observações custam um. Calcule C_1 e a árvore com parada quando a verdade se torna invariante. Em quais ramos custa um e em quais custa dois? Repita para cota V=1; explique a diferença entre inviabilidade do alvo e propriedade refutada. Proponha um controle de replicação que investigue o erro sem consultar a reserva.

Próximo laboratório: E-054, controles prospectivos e replicações para investigar adequação das cotas de erro, separando consistência lógica de confiabilidade empírica.


## Laboratório 0.2.34 — E-054: auditoria prospectiva de confiabilidade das evidências

### 1. Consistência não é confiabilidade

E-051 a E-053 dependem de a verdade estar no universo compatível com cotas de erro. Uma medição por ponto em um universo de todas as tabelas booleanas não testa, por si só, essa premissa: sempre podemos construir uma tabela que copie as respostas, mesmo quando erradas. Repetir uma medição com fontes declaradas e usar controles de valores de referência permite fazer perguntas sobre a coerência das premissas, mas não prova que as fontes sejam independentes nem que o controle corresponda à realidade.

Exemplo didático: duas fontes informam 0 e 1 para um ponto estável, ambas com cota zero. Nenhum valor único satisfaz ambas; portanto ao menos uma premissa do conjunto é inválida. Não sabemos qual fonte errou, se o alvo mudou ou se houve falha de referência. Se ambas informarem 1, a hipótese de valor 1 é compatível, mesmo se o valor real for 0. Aumentar o número de fontes que compartilham um viés não resolve a ambiguidade. Um controle declarado com valor 0 e resposta 1 contesta cota zero se a referência for correta; também pode revelar que o próprio rótulo de controle está incorreto.

### 2. Modelo formal e certificado de conflito

Usamos um desenho novo, comprometido antes das respostas, com matriz completa de fontes × pontos D/V e controles, custo total prefixado. Para cada faixa (fase p, fonte s), seja e_ps(t) a soma das divergências da atribuição booleana t aos pontos medidos mais divergências em controles predeclarados. A restrição é e_ps(t)<=k_ps. Intersectar essas restrições no universo de pontos observáveis (sem assumir pertencimento à família geradora). R não é medido; o número de tabelas completas é o número de atribuições observáveis multiplicado por 2^|R|. Vazio prova incompatibilidade condicional; não vazio prova somente que alguma atribuição é possível.

A ausência de solução pode ser explicada por núcleo de restrições mínimo por deleção: começamos com todas as faixas ativas e removemos iterativamente uma faixa quando o restante continua inviável. Ao final, apagar qualquer faixa do núcleo torna aquele subconjunto viável; não implica menor cardinalidade nem unicidade. A relaxação mínima é min_t soma_ps max(0,e_ps(t)-k_ps). A testemunha de menor excesso desempata pelo menor total de discrepâncias e menor palavra booleana; ela indica custo lógico de rever premissas, não autorização para aumentá-las. O mínimo condicionado a todas as demais faixas só existe se estas coexistirem; mesmo conflito condicional não estabelece culpa real. Comparadores que somam cotas por fase ou globalmente são deliberadamente diagnósticos, nunca autorizam transferência entre fontes ou fases.

No prefixo, conflito é diagnóstico provisório, sem hash terminal. A agenda fixa deve ser reproduzida, incluindo controles; a próxima recomendação não executa medições. No terminal, o hash vincula desenho, contrato, transcript e evidência matemática de conflito. Se não há conflito, o status é no_contradiction_detected, nunca "validado" ou "confiável". Nenhuma decisão de contratos E-047 a E-053 é recategorizada.

### 3. Experimento e interpretação

Novo corpus com 36 mundos, 12 calibração e 24 teste, estratos 4/8/16 pontos. Três fontes com cotas independentes D/V (zero no estrato pequeno; (1,1), (1,0), (0,1) nos maiores); controles de ambas polaridades por fase. Oito cenários por mundo: limpo, dentro das cotas, excesso de fonte primária em D, excesso secundário em V, excesso em controles, excesso misto, viés comum nos pontos e referência de controle inválida sem erro instrumental. Nos casos n2, o cenário dentro das cotas coincide com limpo. Nenhum resultado reservado é usado ou escrito no corpus de resultados.

O oráculo enumerou atribuições D e V separadamente, contou discrepâncias diretamente e reconstruiu núcleos, testemunhas, decisões e hashes. 288 históricos terminais e 96 prefixos, três vistas cada (1.152 verificações). Referências observáveis e controles reais somente depois dos replays. No teste, 48 históricos válidos: zero contradições nas três vistas. 144 históricos violaram ao menos uma premissa: medição única 0 alertas, replicações sem controles 40, replicações com controles 104 (72,2%). Dos 120 excessos reais simulados de erro de fonte, 80 foram sinalizados, e as 24 referências de controle inválidas foram contestadas, sem atribuir culpa.

Os 40 casos não detectados merecem atenção: 24 vieses compartilhados nos pontos e 16 excessos secundários compatíveis com alguma tabela alternativa. A verdade havia sido excluída, mas U não estava vazio. O pooling global/por fase das cotas detectou apenas 56 de 144 na vista completa. Controles e restrições individuais ajudam, mas são caros: nos 192 históricos de teste, medições 1.344→4.032→6.336; custos sintéticos 1.344→6.720→10.560. O orçamento da auditoria é separado do planejamento anterior e não deve ser interpretado como economia.

**Limitações:** cotas não verificadas, controles podem ser inválidos, estabilidade/independência fonte-alvo não verificadas, observações de mesmo mundo correlacionadas, domínio finito e simulado. Não inferir 72,2% de detecção em ambientes reais, não concluir ausência de erro a partir de coerência e não promover uma testemunha a fato. Melhorar a detectabilidade de erros comuns exige informação adicional discriminante, não somente mais cópias da mesma evidência.

**Exercício:** três fontes observam dois pontos. Os relatos são (0,0), (1,0) e (1,1), com cotas 0,1,0. Enumere as quatro atribuições, calcule a interseção e o mínimo excesso. Mostre um núcleo mínimo por deleção. Depois troque a terceira fonte por (0,0); explique por que a consistência resultante não garante verdade. Proponha um controle cujo valor não dependa do mecanismo de erro comum.

Próximo laboratório: E-055, controles discriminantes contra alternativas de viés compartilhado, avaliando detectabilidade e custo de informação sem pressupor independência física.


## Laboratório E-055 — Controles discriminantes e viés sistemático compartilhado (0.2.35)

### 1. O problema da concordância

Se três fontes reportam a mesma tabela, podem compartilhar a mesma distorção. A replicação E-054 não distingue a tabela verdadeira de uma tabela alternativa igualmente consistente. Para investigar isso, definimos perfis de exposição antes das medições: b(p) indica se um ponto sofre inversão comum; b(c) indica se um controle sofre inversão. A resposta esperada a um ponto é t(p) XOR b(p), e a um controle, r(c) XOR b(c), onde r é a referência declarada. A hipótese nula tem b=0 em todo o desenho. A cota de erros locais em cada faixa fonte/fase é compartilhada por pontos e controles; nenhum empréstimo de cotas.

### 2. Distância, separação e custo de informações

Uma assinatura de perfil é o vetor de respostas esperadas nos controles escolhidos. Para dois centros binários u,v, duas bolas de Hamming de raio k têm interseção exatamente quando d(u,v) <= 2k. Necessidade pela desigualdade triangular; suficiência construindo palavra intermediária que distribua as coordenadas divergentes entre os centros (cada lado recebe no máximo k). Como as faixas são independentes no modelo matemático, basta uma faixa com d>2k para impedir resposta comum. Quando todas se interceptam, escolhemos uma palavra comum em cada faixa e duas tabelas verdadeiras de pontos que compensam inteiramente suas exposições; ambas podem gerar respostas de pontos iguais a zero. Tal testemunha estabelece indistinguibilidade estrutural, não identidade das causas físicas.

Exemplo: na mesma faixa com k=1, assinaturas 000 e 111 são disjuntas (d=3). Com apenas dois controles divergentes, 00 e 11 têm palavra intermediária 01 dentro das duas cotas. Uma medição invariável sob ambos os perfis acrescenta informação sobre erros locais, mas não os separa diretamente. Diferentes fontes/fases não permitem somar distâncias contra a cota de apenas uma faixa.

Enumeramos subconjuntos de até 16 controles dentro do orçamento; maximizamos primeiro pares separados entre nulo e viés, depois todos os pares, minimizamos custo e desempate por IDs. O planejamento não conhece respostas. Em cada replay, para cada perfil, subtraem-se discrepâncias em controles da cota de sua faixa; a interseção de tabelas efetivas admissíveis é então transformada pelo XOR das exposições. A conclusão terminal de necessidade condicional de viés exige incompatibilidade do nulo E sobrevivência de ao menos um não nulo. Incompatibilidade de todos não é detecção de um viés específico. Unicidade do perfil é uma questão mais forte, distinta da existência; consenso de valores deve valer sobre todas as tabelas e perfis sobreviventes. Prefixo nunca emite certificado terminal. Sem utilização de reserva.

### 3. Resultados e limites

36 mundos sintéticos, 12 calibração e 24 teste; 7 perfis, 12 controles candidatos, orçamento 6, 3 fontes com cotas por fase. Potenciais respostas e erros são compartilhados pelas duas políticas, sem consultar referências do avaliador para escolher controles. Em cada mundo ambas selecionaram custo 4 (não necessariamente igual número de controles). No teste, separação garantida do nulo: 8/144 pares ordinários, 104/144 discriminantes. Dos 288 históricos válidos com viés (limpos e com erros limitados), 47 versus 208 exigiram algum perfil de viés; 47 versus 112 identificaram unicamente o perfil correto. Nenhum alerta em 48 válidos sem viés. Custo agregado do estrato de viés: 11.232 para cada política.

80 históricos com viés não sinalizados pelo método discriminante: 48 sem assinatura discriminante e 32 de viés fraco. Os perfis bias_a e bias_alias apresentam a mesma assinatura dos controles, embora descrevam inversões de pontos distintas; em 96 trajetórias são distinguíveis do nulo, mas não entre si. Em 24 cenários fora do modelo, ambas as políticas rejeitaram todos os perfis. Em 24 cenários de referência incorreta sem viés instrumental, apenas a política discriminante excluiu o nulo em todos — uma conclusão condicional válida sob premissa falsa, portanto inadequada como atribuição de viés real. A referência não se torna verdadeira por estar no contrato. As cotas e a família de exposições também não são validadas fisicamente. Mundos sintéticos finitos, perfis declarados não exaustivos, trajetórias correlacionadas; não extrapolar taxas a aplicações reais.

Oráculo independente: 1.512 verificações de pares de perfis, 1.152 replays terminais, 48 prefixos; enumeração direta de palavras por faixa e tabelas observáveis. 1.928 testes de regressão, 103 artefatos reproduzidos com hashes idênticos.

**Exercício:** três controles na mesma faixa com k=1 e centros 000, 111 e 110. Determine quais pares são disjuntos. Se a referência de um dos controles estiver errada, explique por que a conclusão sobre erro instrumental pode falhar mesmo que a prova matemática de separação se mantenha correta sob a referência declarada.

Próximo laboratório E-056 / 0.2.36: auditoria de validade de referências de controle, modelando alternativas de corrupção de referências e dependência de mecanismos, sem confundir evidência condicional com verdade física.


## Laboratório E-056 — Questionar as próprias referências (0.2.36)

### 1. O que uma referência é (e o que não é)

Um valor de referência declarado é uma premissa, não uma medição necessariamente verdadeira. A discrepância entre uma medição e a referência pode resultar do instrumento, da própria referência, de um erro local, de uma combinação desses fatores ou de mecanismos que nem foram modelados. Repetir a comparação com o mesmo mecanismo pode reproduzir a mesma confusão.

Exemplo: um controle tem referência declarada 0 e instrumento responde 1. Se o instrumento está invertido (B=1, R=0), observamos 1. Se o valor real da referência difere do declarado (B=0, R=1), observamos igualmente 1. Se B=R=1, observamos 0, embora ambas as premissas sofram alterações. A álgebra XOR mostra por que concordância também não elimina erros.

### 2. Modelar causas concorrentes

Para cada ponto p, controle c e verificação a de c, as predições condicionais são, respectivamente:

- y(p) = T(p) XOR B(p);
- y(c) = ref(c) XOR R(c) XOR B(c);
- y(a) = ref(c) XOR R(c) XOR E(a,B).

T é uma tabela booleana desconhecida; B é um perfil de viés comum; R é um perfil de divergência da referência; E é a exposição declarada da verificação a B. Os erros locais são discrepâncias adicionais. Para cada faixa fonte/fase, pontos e controles compartilham a cota; para mecanismo de verificação/fase, a cota é separada. Não tratamos medições como amostras probabilisticamente independentes.

Enumeramos todos os pares (B,R) definidos antes das observações. Para cada par, descontamos as discrepâncias de controles das cotas de pontos e verificamos as cotas das verificações. A interseção das camadas de contagem de erros (bitsets) determina as tabelas efetivas; invertendo B(p) obtemos as tabelas T condicionais. Um par também admite ausência de erro local se o subconjunto de discrepância zero satisfaz todas as faixas, controles e verificações. O oráculo independente enumera tabelas por fase, sem essa recorrência.

A conclusão é universal sobre o conjunto não vazio de pares compatíveis: se todos têm R diferente de valid_reference, alguma referência incorreta é necessária **sob o modelo**. A regra análoga vale para B; se não existe testemunha sem erro local, erro de medição local é necessário. Não confundir necessidade de R com R como única causa: viés não ancorado pode coexistir sem assinatura observável. Quando todos os pares pertencem à mesma categoria (nenhum, só B, só R, ambos), há unicidade de categoria, ainda que o par exato não seja único. Sem pares viáveis há conflito conjunto, não autodiagnóstico causal. Nenhuma conclusão terminal em prefixos; R reservado do contrato anterior (pontos de teste reservados, não o perfil R desta notação) não é consultado.

### 3. Comparar mecanismos, não só repetir

Quatro políticas sobre os mesmos resultados potenciais: trusted restringe R a válido e reproduz E-055; joint admite todas as referências declaradas; shared verifica cada controle selecionado por mecanismo com exposição igual à de B no controle; diverse verifica os mesmos alvos com exposição declarada nula. Shared e diverse têm número de verificações e custo iguais. A diversidade é uma premissa do desenho sintético, e não uma propriedade verificada no mundo. Não realizamos otimização nova de seleção além do desenho E-055 prefixado.

36 mundos novos (12 calibração/24 teste), 7 perfis instrumentais, 5 perfis de referência, 22 históricos por mundo (20 cobertos pelo modelo conjunto, dois stresses). No teste coberto, 480 históricos: trusted fez 160 atribuições indevidas de necessidade de viés nos 192 cenários somente com referência corrompida e 192 classificações únicas erradas no conjunto; joint/shared/diverse, zero dessas atribuições e zero classificações únicas erradas. A política diversa exigiu corrupção de referência em 224/288 casos realmente corrompidos (128/192 somente referência e 96/96 ambos), comparada a 16/288 da compartilhada. Identificações únicas corretas: 16 (joint), 16 (shared) e 96 (diverse); dessas últimas 32 identificam categoria bias_only e 64 both. Nenhuma história limpa ou só referência foi identificada unicamente em categoria, devido às alternativas ainda compatíveis. A diversidade não melhorou o indicador de necessidade de erro local: 160/480 em todas as políticas. O custo agregado das 480 trajetórias: 18.720 sem verificações e 20.480 em ambas com verificações (+9,4%). Uma simulação não estabelece taxa de erro de instrumentos reais.

**Falhas e limites:** 384/480 trajetórias cobertas permaneceram ambíguas na política diversa; 64/288 corrupções não foram requeridas (64/192 de referência apenas); 112/240 histórias com viés não exigiram viés. Em 24 históricos de stress com referência correta, uma dependência oculta nas verificações diversas imitou corrupção em todos, sem classificação única de categoria — a flag de necessidade foi errada. Em 24 excessos locais acima do envelope, nenhuma política achou par compatível, sem atribuição. Um mesmo conjunto de padrões foi usado entre tamanhos e mundos, com valores/partições distintos; não são observações independentes e a validação é limitada a um catálogo finito. O fato de a própria Athenas saber que uma referência pode falhar não a torna capaz de verificar a verdade física da referência.

**Exercício:** suponha ref=0, observado no controle=1, verificação compartilhada=1 e diversa=0, sem erro local. Enumere os quatro pares de bits (B,R) e indique quais são compatíveis. Troque a verificação diversa por 1. O que muda se você admitir que o mecanismo diverso também pode sofrer B? Acrescente cota local de um erro para cada mecanismo e explique por que ambiguidade aumenta.

Próximo laboratório E-057: admitir exposições de mecanismo concorrentes e avaliar novos desenhos de proveniência que possam contestar dependências ocultas, sem fazer da ausência de conflito uma prova de independência.


## Laboratório E-057 — Dependência oculta e proveniência (0.2.37)

### 1. Independência é hipótese, não rótulo

No E-056, uma leitura de controle e uma verificação supostamente diversa apresentavam a mesma discrepância quando realmente compartilhavam o viés instrumental. A Athenas podia requerer corrupção da referência mesmo quando ela era correta. O problema não se resolve atribuindo um nome novo ao instrumento nem adicionando infinitas réplicas. É preciso formular quais mecanismos poderiam compartilhar a causa e que evidência mudaria entre os modelos.

Definimos topologias D antes das observações. A nominal mantém as exposições do E-056; alternativas adicionam exposições de perfis de viés aos checks diversos. Para o ponto e controle, a predição mantém T(p) XOR B(p) e ref(c) XOR R(c) XOR B(c); para verificação a do controle c, torna-se ref(c) XOR R(c) XOR E(a,B,D). Aqui E é união da exposição anterior e da adicional declarada para D. Se E=B(c), as duas medições podem ser exatamente redundantes. Mesmo conhecer D não basta para separar B e R quando a expressão só informa seu XOR.

### 2. Qual informação pode contestar a dependência?

O novo desenho declara marcadores binários de proveniência: resultados hipotéticos de uma intervenção ou observação de caminho, previstos sob cada topologia. São observações distintas dos valores dos controles; pressupomos um catálogo de assinaturas e cotas de erro por mecanismo/fase, não uma fonte perfeita de metadados. A experiência é sintética: não implementa sensores, instrumentação física nem auditoria real de componentes.

Duas topologias são garantidamente separáveis pelos marcadores selecionados se suas assinaturas diferem em mais de 2k bits em alguma faixa com cota k de cada topologia. Se d<=2k em todas, existe resposta comum: distribua até k dos desacordos para um centro, mantendo os restantes para o outro. Por exemplo, k=1, 000 e 111 são disjuntos; 00 e 11 compartilham 01. A seleção enumera subconjuntos de até 14 candidatos, maximiza pares nominal/alternativa separados, depois todos os pares, minimiza custo e desempata por IDs. A resposta comum é testemunha de impossibilidade de distinção só por esses marcadores, não de igualdade física. O cronograma, orçamento e catálogo são pinados antes das respostas; não altere um perfil após observar.

### 3. Inferir sem escolher uma única narrativa cedo demais

Reproduzimos E-056 diverso para cada topologia cujos marcadores permanecem compatíveis com as cotas. É uma execução contrafactual nova com exposição alterada segundo perfil predeclarado, não uma modificação da decisão antiga. O cronograma de pontos, controles e verificações deve permanecer idêntico; os marcadores adicionam medições de proveniência no fim de cada fase. Para cada topologia, o módulo anterior determina pares B/R e tabelas possíveis. O conjunto U agora é união de triplas (D,B,R) com testemunhas. Uma causa é requerida condicionalmente somente se U é não vazio no terminal e cada elemento a exige. Se a topologia nominal não está em U, alguma dependência adicional é necessária dentro do catálogo; não significa que conhecemos a topologia exata. Erro local inclui discrepâncias nos marcadores, além do E-056. Consenso de ponto precisa valer em todos os sobreviventes; não há consulta dos resultados reservados. Nenhum sobrevivente significa conflito de premissas, não identificação automática.

Exemplo: marcadores excluem a nominal e admitem duas topologias compartilhadas. O controle e seu verificador informam ambos 1 com referência declarada 0. As explicações B=1,R=0 e B=0,R=1 podem sobreviver. Podemos requerer dependência sem requerer viés nem corrupção; não é falha de execução, é uma fronteira de informação.

### 4. Experimento e resultados

36 mundos novos (12 calibração, 24 teste), cinco topologias (nominal, compartilhada, alias, parcial e não ancorada), sete perfis B e cinco R. 31 histórias por mundo, 28 cobertas pelo modelo aberto e três stresses. Quatro políticas: nominal_only equivale a E-056 diverse; open_topologies admite todas sem marcadores; ordinary_fixed mede marcadores de assinatura constante; discriminant_optimal seleciona prospectivamente marcadores que separam alternativas. A constância dos ordinários e os contrastes dos discriminantes foram deliberadamente construídos como controle experimental; não são estimativas de desempenho sobre marcadores naturais. As duas políticas de marcadores gastam 2 unidades em n=2 e 4 em n=3/4. Em cada mundo, os discriminantes separam 3/4 alternativas da nominal e 8/10 pares de topologias; hidden_unanchored tem a assinatura nominal, hidden_shared e hidden_alias a mesma assinatura entre si.

Nos 672 históricos cobertos de teste, 480 com dependências e 192 nominais. A política nominal_only requereu incorretamente corrupção 189 vezes e classificou 29 categorias B/R unicamente de modo incorreto; ao admitir todas as topologias, esses erros caíram a zero. Com marcadores discriminantes, dependência requerida em 384/480 contra 0/480 com ordinários (0/192 falsos requisitos em nominais); topologia única correta 144/672, nenhuma incorreta; 528 topologias ambíguas. Dos 48 casos com hidden_shared, bias_a e referência válida, todos deixaram de requerer corrupção indevidamente e todos exigiram dependência, mas nenhum identificou categoria B/R única. Os 96 históricos de hidden_unanchored permaneceram sem detecção. As 144 topologias únicas foram 96 parciais e 48 alias; não houve identificação nominal única. A categoria de causa única correta foi 39 em todas as políticas abertas, apesar da melhor detecção. Necessidade correta de referência subiu de 23 a 71 com marcadores; tríplice identificação única de 0 a 16. Custo agregado 28.672 sem marcadores e 30.912 com cada uma das duas políticas de marcadores (+7,8%). Não generalizar, pois os desenhos compartilham padrões e as histórias são correlacionadas dentro de mundos.

**Falha crucial:** se a assinatura dos marcadores é adulterada sistematicamente, a hipótese incorreta pode sobreviver. Em 24 stresses de dependência ocultada, a política discriminante voltou a requerer falsamente corrupção de referência em 24/24. Em 24 stresses de falsa assinatura dependente com topologia nominal, sinalizou dependência inexistente em 24/24. Em 24 de excesso de erros locais nos pontos, nenhuma política teve tripla viável, sem atribuição. Marcadores de proveniência também são premissas sujeitas a contestação. Abrir o catálogo reduz falsas atribuições dentro do envelope, mas não fornece verdade física nem garante independência. Topologias são finitas e adicionam somente exposições modeladas; não cobrem novas classes arbitrárias de falha.

**Exercício:** com topologias nominal 0000, dependente A 1110, B 1110 e C 0001, três primeiros bits em faixa k=1 e quarto em k=0, encontre os pares separáveis e construa testemunha dos demais. Se o marcador de k=0 falha fora da cota, que conclusão enganosa pode aparecer? Depois proponha intervenção que produza assinaturas distintas sob A e B sem presumir a verdade do controle original.

Próximo laboratório E-058: contestação prospectiva dos marcadores e canais de proveniência, com alternativas de comprometimento de mecanismos, contrastes e fronteira custo-identificabilidade. Não há cadeia infinita de verificadores cuja simples existência assegure verdade.


## Laboratório E-058 — Integridade da proveniência e economia do contraste (0.2.38)

### 1. Qual premissa está sendo testada?

O E-057 condiciona sua conclusão a assinaturas de marcadores sob topologias concorrentes. Se um canal altera os bits desses marcadores, uma topologia pode imitar outra. A solução não é afirmar que um novo verificador é perfeito. Se a topologia D prediz assinatura S_D(p) para marcador p, e um perfil de comprometimento C inverte certos bits, o resultado previsto é S_D(p) XOR C(p). O par (D,C) pode explicar a mesma palavra de respostas que (D',C'), especialmente se as inversões compensarem a diferença de topologia.

Por exemplo, a topologia compartilhada tem assinatura 111, a nominal 000. Uma inversão sistemática 111 produz 000 na compartilhada e 111 na nominal. O modelo que fixa o canal íntegro pode dar confiança excessiva precisamente nos casos em que o canal o engana.

### 2. O que um contraste pode acrescentar?

O novo desenho E-058 congela o cronograma discriminante do E-057 e admite perfis de canal. Um contraste replicate relê a assinatura prevista de um marcador por caminho declarado; um challenge envia um sinal sintético com referência prefixada 0/1. A predição do contraste inclui inversão sob o perfil C. Um canal pode comprometer tanto o marcador quanto a réplica, e uma referência do desafio pode ser falsa fora do modelo. Os identificadores de mecanismos, as exposições e as cotas não comprovam independência física. Todos os resultados desta experiência são simulados; nenhum mecanismo de sensor real ou de autenticação externa foi implementado.

Comparamos estados conjuntos (D,C). Para cada par, a distância de Hamming entre suas respostas previstas é computada separadamente em cada faixa de mecanismo/fase. As bolas com raio k não se interceptam se d>2k; caso contrário existe resposta comum. Um par é prioritário quando difere sobre presença de dependência ou comprometimento, não apenas identidade exata de perfil. As 25 combinações de cinco topologias e cinco perfis formam 300 pares; 168 são prioritários.

### 3. Fronteira lexicográfica de custo e identificabilidade

Seja S um subconjunto de contrastes, c(S) a soma de seus custos e f(S)=(p(S),a(S)), onde p conta pares prioritários separados e a todos os pares separados sob cotas, incluindo os marcadores E-057 fixos. Para cada orçamento b, encontramos o subconjunto de custo c(S)<=b que maximiza lexicograficamente f(S), depois minimiza c(S), depois IDs. Enumeração de até 2^12 subconjuntos, com máscaras de bits e agrupamento de assinaturas equivalentes. Guardamos os pontos em que o escore lexicográfico aumenta, não todo o conjunto de soluções Pareto para três dimensões independentes.

No desenho n=3/4, o acidente de compartilhar o mesmo caminho é explicitamente modelado nos ordinários: eles repetem assinaturas ambíguas. Com orçamento adicional zero, 129/168 pares prioritários e 233/300 totais separados pelos marcadores originais. Custo 1: 141 e 257; custo 2: 149 e 270; custo 3: 155 e 282. O custo 4 não melhora o escore e não é utilizado. Em n=2, cotas menores, o último escore é obtido por custo 2 (dois desafios). Nos maiores, réplica primária com exposição distinta declarada e desafio secundário custam três, em vez de repetir quatro medições ou pagar três desafios primários mais um secundário. Esta é uma propriedade do desenho sintético e de seus custos, não de mecanismos reais. Fronteira reporta discriminação de assinaturas, não precisão empírica nem número de propriedades físicas garantidas.

### 4. Quatro hipóteses simultâneas sem promoção

Para cada par (D,C) compatível com marcadores e contrastes dentro das cotas, executamos E-056 sob D, preservando a agenda original de pontos, controles e verificações (cálculo compartilhado entre C de mesma D). Obtemos quádruplas (D,C,B,R) e tabelas condicionais. Erro local requerido se nenhum sobrevivente admite zero discrepâncias em todas as faixas; não confundir erro local de bit com perfil sistemático. Comprometimento requerido se a união não vazia exclui intact em todos os sobreviventes, apenas no terminal. Identificação única de estado D/C, categoria B/R e quádrupla são problemas distintos. Ausência de necessidade não equivale à comprovação de ausência. Se todo o catálogo falha, abstenção causal; se há uma única narrativa compatível, continua condicional. Nenhum dado reservado, aceitação ou alteração de decisões anteriores.

### 5. Resultados e limites

36 novos mundos (12 calibração/24 teste), cada um com 33 histórias (30 cobertas pelo modelo aberto e três stresses). Teste: 720 histórias, 384 comprometidas e 336 íntegras, 432 topologias dependentes. trusted_markers fixa intact e reproduz E-057; open_channels admite as cinco alternativas sem contraste; ordinary_fixed realiza réplicas pela mesma exposição; contrast_optimal escolhe a fronteira. Em 384 canais comprometidos, ordinário 0 requeridos, contraste ótimo 288 (75%), todos com perfil correto identificado; 0/336 falsas necessidades de comprometimento em íntegros. O método ótimo requereu dependência em 240/432; identificou 352 perfis de canal corretamente (288 comprometidos e 64 íntegros), 144 estados D/C únicos corretos, 16 quádruplas únicas corretas e 576 estados D/C ambíguos. Categoria B/R correta única: 32 em todas as políticas; não houve ganho nesse indicador.

Presumir marcadores íntegros produziu 144 falsos requisitos de dependência e 112 de corrupção de referência; políticas abertas, zero dentro do catálogo. Nos 48 casos compartilhados com viés e referência válida que tiveram marcador primário mascarado, o comparador exigiu referência incorreta em todos; contraste ótimo requereu dependência e comprometimento em todos, sem atribuição incorreta de referência. Nos 48 nominais com assinatura dependente falsa (referência de controle realmente incorreta), ótimo requereu comprometimento e nenhum falso requisito de dependência. Custo adicional agregado 2400 ordinário e 1920 ótimo (20% menor); custo completo 35520 vs 35040, contra 33120 sem contrastes. Não confundir redução adicional com redução de 20% em toda a auditoria. O erro local requerido permaneceu 240/720.

**Limitações e falhas:** todos os 96 comprometimentos covert_primary permaneceram indetectáveis; os seus contrastes podem compartilhar a inversão ou não mostrar sinal, e pelo menos um estado íntegro é compatível. A identificação de dependência deixou 192/432 sem requisito. Em 24 stresses com os contrastes adulterados para imitar outro estado, embora o canal de marcadores fosse íntegro, o contraste ótimo exigiu falsamente comprometimento e dependência em 24/24; em 24 stresses de contraste mascarado, perdeu a detecção do comprometimento, embora não tenha voltado a atribuir incorretamente corrupção da referência. Em 24 excessos locais, nenhum sobrevivente em todos os métodos. O catálogo só modela inversões estipuladas, não falhas arbitrárias; escolhas de assinaturas e cotas sintéticas favorecem contrastes construídos para serem discriminantes; mundos compartilham padrões. Nenhuma taxa é estimativa de desempenho no mundo real.

**Exercício:** com palavra de topologia 000 ou 111, inversão de canal 000 ou 111, e desafio previsto 0 que passa a 1 somente sob canal comprometido, enumere quatro assinaturas conjuntas. Qual partição resulta sem desafio? Sob cota k=1, quantos desafios na mesma faixa garantem separar os perfis? Modifique o modelo para permitir que o desafio também esteja adulterado: explique por que o resultado agora exige abstenção.

Próximo laboratório E-059: evitar regressão indefinida de verificadores, modelando falhas simultâneas de premissas de contraste e a fronteira de conclusões parciais que permanecem invariantes sob alternativas adversariais limitadas.

## Laboratório E-059 — Certificados condicionais sob falhas simultâneas (0.2.39)

### 1. O problema: verificadores também podem falhar

Uma conclusão E-058 só é universal dentro do catálogo e de suas cotas. Se o sinal de um contraste não tem a referência declarada, a palavra recebida pode coincidir com a assinatura de uma causa incorreta. Acrescentar outro verificador tido como infalível não resolve o fundamento lógico. Fixamos em vez disso um **envelope** que explicita quais grupos de premissas podem falhar juntos e quanto custaria admitir cada possibilidade.

Um grupo não obriga todas as medições cobertas a mudar: admite qualquer palavra binária sobre sua união. Assim, se dois grupos compartilham um alvo, esse alvo continua uma única observação. Os custos representam unidades abstratas de hipótese de falha, não reais, segundos, probabilidades ou contagem de agentes. Admite-se simultaneamente o ruído local ordinário fora dos alvos apagados. Ficam fixas as premissas dos pontos, controles e verificações E-056.

### 2. Dedução da margem de refutação

Para hipótese conjunta D,C, seja M_l o conjunto de discrepâncias entre observações e previsão na faixa l de fase/mecanismo, com cota k_l. Se F é um subconjunto dos grupos e U(F) a união dos alvos cobertos, a hipótese sobrevive aos sinais de proveniência se, para toda faixa, |M_l menos U(F)| não supera k_l. O custo mínimo de F é m(D,C). Enumeramos todos os subconjuntos (no máximo 256), inclusive acima do limite de certificação, com desempate lexicográfico por IDs. Uma quádrupla D,C,B,R sobrevive no orçamento b se m(D,C) não supera b e existe pelo menos uma tabela de pontos compatível com o replay E-056 sob D.

**Exemplo:** duas discrepâncias em faixas sem tolerância, uma coberta por grupo X de custo 1 e outra por Y de custo 1. Nem X nem Y isolados são suficientes. O custo mínimo do contramodelo é 2. Se um terceiro grupo cobre a primeira discrepância junto com X, pagá-lo não resolve a segunda. Uma cota local positiva pode mudar esse mínimo.

### 3. Certificado não é certeza global

Temos quatro proposições: existe dependência oculta; existe comprometimento do canal; existe viés compartilhado; referência está corrompida. Para cada uma, procuramos os custos mínimos de modelos com propriedade verdadeira e falsa. No terminal, em cada orçamento: se só o valor verdadeiro sobrevive, certificado verdadeiro; se só falso, certificado falso; se ambos, abstenção; se nenhum, conflito, NUNCA verdade vacuosa. Antes do terminal, toda decisão aguarda medições. A testemunha de margem não identifica a falha física real.

A expansão do orçamento é monotônica em hipóteses compatíveis. Uma vez que existam modelos, aumentar o orçamento não transforma uma ambiguidade em certificado nem inverte um certificado sem antes perder a universalidade. Se o limite excede a cobertura declarada, nenhuma garantia global pode ser inferida. O orçamento zero reproduz exatamente os sobreviventes E-058.

### 4. Laboratório simulado e resultado

Nos 234 históricos de teste cobertos no orçamento 2, quatro propriedades por histórico (936 julgamentos): orçamento 0: 180 corretos, 78 incorretos, 582 ambíguos e 96 sem modelo; orçamento 1: 42 corretos, 54 incorretos, 840 ambíguos; orçamento 2: 24 corretos, zero incorretos e 912 ambíguos. O mesmo cronograma custou 11.388 unidades experimentais em todos os orçamentos. A verdade simulada sobreviveu em 144, 180 e 234 históricos respectivamente.

Nos 90 históricos de falhas injetadas cobertas, o orçamento 2 não certificou nenhuma das 360 propriedades, uma perda substancial de cobertura, ainda que sem erro. Nos 54 stresses fora do orçamento ou das premissas de base, o mesmo orçamento ainda produz 6 certificações incorretas e 18 históricos sem modelo. É pesquisa sobre limites de conhecimento, não um detector empírico de ataques. Havia 27 mundos novos na mesma família sintética, não validação física independente.

**Exercício:** se um modelo falso requer custo 2 e um verdadeiro requer custo 0, explique decisões nos orçamentos 0, 1 e 2. Depois considere custo falso inexistente dentro de todos os grupos. A ausência de contramodelo nesse catálogo basta para provar a verdade no mundo? Por quê?

**Resposta:** verdadeiro nos limites 0 e 1, ambíguo no 2. Se não há contramodelo no catálogo, o certificado continua condicional às premissas, à cobertura de grupos e às cotas; não é prova sobre alternativas não modeladas.

**Próximo laboratório E-060:** estudar desenho prospectivo robusto que preserve mais certificados sob o mesmo orçamento adversarial, em vez de simplesmente diminuir o limite ou pedir mais observações indiscriminadamente.

## Laboratório E-060 — Desenho experimental adversarialmente robusto (0.2.40)

### 1. Planejar antes de receber sinais

E-059 demonstrou como deixar de concluir quando premissas são incertas. Mas a abstenção, embora indispensável, não produz conhecimento por si. E-060 pergunta: quais observações adicionais, de custo limitado, podem separar hipóteses que até agora sobrevivem juntas? Um desenho não deve ganhar reduzindo a cota de falha, escolhendo o alvo depois de ver o resultado ou supondo independência sem explicitá-la.

Fixamos o cronograma E-059, seu envelope e limite; selecionamos dentre réplicas ou desafios com assinaturas de D,C declaradas, custos e exposição a grupos de falha. Caminhos alternativos podem postular exposição diferente ao canal e ao grupo. A cota local nas novas leituras fora dos grupos cobertos é zero: hipótese conservadora quanto à interpretação do ruído, mas forte quanto à qualidade das medições, não validada fisicamente.

### 2. Dois mundos rivais, dois conjuntos de falhas

Para hipóteses A e B, sejam F_A e F_B quaisquer conjuntos admissíveis de grupos falhos. A resposta observada pode pertencer a ambas mesmo que os conjuntos de falhas sejam diferentes. Se eliminarmos a união de seus alvos, cada diferença antiga não coberta deve ser absorvida pelos erros locais dos dois mundos. Em uma faixa de cota k, uma palavra comum existe se restam no máximo 2k diferenças. Nas leituras novas, cuja cota local fora dos grupos é zero, não pode restar nenhuma diferença.

**Exemplo:** as palavras 00 e 11 diferem em duas leituras de grupos distintos. Se cada hipótese permite uma falha de grupo, 01 pode ser aceita por ambas: uma erra a segunda, outra erra a primeira. Com uma terceira leitura que também difere, sem tolerância local e cada grupo cobrindo só uma leitura, sobram diferenças não apagáveis pelos dois mundos. Separar hipóteses adversarialmente exige considerar essa união, não somente a falha presumida no mundo real.

### 3. Fronteira de separação por custo

Para cada subconjunto candidato dentro do orçamento de aquisição, computamos se há qualquer união admissível de duas coberturas capaz de produzir palavra comum. Escolhemos lexicograficamente: maximizar os pares que discordam da presença D/C, depois todos os pares separados, menor custo e IDs. Essa estratégia não otimiza diretamente B/R, tampouco a chance de acerto de uma conclusão. Uma testemunha de não separação contém as duas falhas e a palavra comum; assim a impossibilidade pode ser auditada. O comparador sem falhas seleciona com orçamento de falha zero, mas na avaliação usa o mesmo envelope e limite 2.

### 4. Resultados e interpretação

Em cada mundo desenhado, há 300 pares D/C, 168 prioritários. O desenho robusto separa 82 prioritários e 150 totais, contra 0/0 robustamente separados por réplicas ordinárias. Ambos usam quatro leituras adicionais unitárias. O desenho nominalmente ótimo custa 1 e separa 163 prioritários sem falhas, mas somente 4 (n=2) ou 12 (n=3/4) robustamente. Maior cobertura nominal não implica maior cobertura adversarial.

Nos 180 históricos de teste cobertos (720 propriedades), nenhuma certificação incorreta; sem aquisição ou com quatro réplicas ordinárias, 16 corretas; com aquisição nominalmente ótima, 24; com robusta, 88. Isso é 5,5 vezes o número de certificações corretas das réplicas, não taxa de acerto 5,5 vezes maior. O ganho envolve 60 certificados de canal e 12 de dependência, além dos 16 de viés/referência já possíveis. Nos 84 históricos de falhas cobertas, há 48 corretas e 288 ambíguas contra zero corretas nas repetições comuns. Custo total 9480 em ambos os métodos de quatro aquisições, 8760 sem novas leituras.

### 5. O preço de premissas erradas

Em 60 stresses fora da cobertura, o desenho robusto produz 16 falsos certificados (contra 4 ordinários); em 12 casos de inversão comum de todos os caminhos alternativos, a verdade perde compatibilidade e surge um falso certificado de canal em cada histórico. A separação é uma garantia matemática **no envelope declarado**. Não é prova de independência real. Todos os guardas físicos continuam falsos. O mesmo projeto que amplia a capacidade de concluir pode aumentar o erro sob premissas inadequadas.

**Exercício:** se dois caminhos alternativos compartilham uma causa comum não catalogada, o aumento do número de réplicas por caminho assegura robustez? Explique usando o conjunto de palavras possíveis.

**Resposta:** não. Se a causa comum permite uma palavra que coincide com as assinaturas de outro estado, a interseção reaparece. Só se pode certificar em relação aos envelopes de falha considerados. Testar alternativas de topologia dos próprios grupos pode revelar a fragilidade.

**Próximo laboratório E-061:** alternativas de estrutura de dependência entre os caminhos adicionais, fronteira de robustez simultânea a mais de um envelope, sem ajustar retrospectivamente as premissas.

## Laboratório E-061 — Estruturas rivais de falha compartilhada (0.2.41)

### 1. A independência é uma hipótese

E-060 obteve mais certificações sob sua estrutura de caminhos separados, mas errou em uma inversão comum não catalogada. Uma possibilidade é que dois desafios que pareciam percorrer caminhos distintos dependam do mesmo mecanismo. Não sabemos se isso ocorre; em vez de pressupor independência física, declaramos estruturas alternativas. Neste laboratório, as estruturas preservam os grupos do modelo original e acrescentam grupos compartilhados possíveis. Uma estrutura permite a falha, não obriga sua ocorrência. A compatibilidade de dados com uma estrutura permissiva não prova que o mecanismo correspondente existe.

### 2. União, não somente comparação dentro de cada estrutura

Para estado H=(D,C), seja W_S(H) o conjunto de palavras de resposta admissíveis sob estrutura S e limite prefixado. O conjunto robusto é a união de W_S(H) sobre todas as S ativas. Duas hipóteses são separadas se essas duas uniões são disjuntas. Verificar que W_S(A) e W_S(B) não se intersectam para cada S isolada não basta: uma palavra pode pertencer a W_S1(A) e W_S2(B), com S1 diferente de S2.

**Exemplo:** A prevê 00, B prevê 11. A estrutura 1 permite uma falha que apaga a primeira leitura; a estrutura 2 permite apagar a segunda. Dentro de cada estrutura, a leitura restante diferencia A e B. Entre as estruturas, a palavra 10 pode ocorrer com A sob estrutura 1 e B sob estrutura 2. Portanto os dois estados podem ser compatíveis com a mesma observação, mesmo que cada estrutura isolada os separe. O caso geral acrescenta cotas locais e custos de falha, como no E-060.

### 3. Projeto prospectivo e certificados

Enumeramos os subconjuntos de falhas de cada estrutura e comparamos as uniões das coberturas de duas hipóteses, possivelmente vindas de estruturas diferentes. A condição de sobreposição E-060 continua exata. Escolhemos subconjunto de aquisições por separação conjunta lexicográfica (pares prioritários, depois todos, custo, IDs). As testemunhas explicitam ambas as estruturas, os grupos e palavra comum.

No replay, calculamos custo mínimo dentro do limite para cada D,C,S, preservando os pares de viés/referência e tabelas possíveis de E-056. O mesmo D,C,B,R pode sobreviver em várias estruturas; é contado uma vez na união. Um certificado específico de S pode ser apenas contingente: se outra estrutura permite o valor oposto, o certificado conjunto é ambíguo. A decisão terminal só é emitida quando há modelos e todos concordam. Se nenhum sobreviver, há conflito, não verdade por vacuidade. Não converter compatibilidade ou exclusão condicional em diagnóstico físico.

### 4. Comparações simuladas

Catálogo: caminhos separados; duas estruturas de falha pareada, cada uma compartilhando dois desafios; e uma estrutura comum abrangendo as oito leituras diversas. Limite de falhas 2, custo adicional 4 em todas as estratégias realizadas. No desenho fixo, comparar por estrutura separadamente superestimou a separação de 24–27 pares prioritários sob as estruturas pareadas, pela sobreposição cruzada. O catálogo pleno reduz os 82 pares prioritários separados do E-060 a 29 (n3/4) ou 41 (n2); redesenhar pelo catálogo completo recupera 45 ou 53 respectivamente. Nenhuma dessas contagens significa independência verificada no mundo.

Em 216 históricos de teste cobertos pelo catálogo completo, caminhos separados (E-060) produzem 88 certificações corretas, 44 incorretas e preservam 180 verdades. Catálogo pleno com cronograma fixo: 70 corretas, zero incorretas, 216 verdades preservadas. Redesenho pleno: 105 corretas, zero incorretas, 216 verdades preservadas. Custo experimental 11.376 em cada estratégia (864 adicionais). Nos 36 históricos de estruturas compartilhadas cobertas, os dois métodos plenos se abstêm de todas as 144 propriedades. O ganho de 35 certificações corretas com redesenho pleno ocorre nos outros históricos; ainda há 759 propriedades ambíguas, de 864 propriedades.

### 5. O limite ainda existe

No conjunto de 60 stresses fora do catálogo/limite/base, o desenho pleno ótimo produz 36 incorretas, contra 16 do pleno fixo, e apenas 24 verdades permanecem compatíveis em cada. Os 12 históricos de falha comum coberta induziam 12 certificações falsas assumindo separados; nenhuma com catálogo pleno. Mas combinar falha comum com forja antiga ultrapassa o orçamento declarado e o redesenho produz falsos certificados. Uma garantia condicional mais abrangente não é uma autoridade universal.

**Exercício:** se duas hipóteses sobrevivem em estruturas diferentes, mas apenas uma sobrevive em cada estrutura isolada, pode-se escolher a estrutura que produz o valor preferido? 
**Resposta:** não. O conjunto conjunto de modelos deve incluir ambas enquanto não houver evidência ou uma restrição independente que exclua uma estrutura. A conclusão depende das premissas prefixadas.

**Próximo laboratório E-062:** fronteira de sensibilidade de cada certificado à ampliação do limite de falhas em todas as estruturas. Investigar abstenção seletiva prospectiva que preserve conclusões com maior margem sem alegar validação de limites reais.

## Laboratório E-062 — Sensibilidade ao orçamento adversarial (0.2.42)

### 1. Margem de contestação de uma conclusão

Um certificado condicional só descreve a invariância de uma propriedade dentro das premissas adotadas. Imagine que a Athenas concluiu que o canal está comprometido sob um limite de falha 2. Se existir um estado com canal íntegro que explique exatamente o mesmo histórico ao custo 3, a conclusão é frágil: basta acrescentar uma unidade ao orçamento admitido para que o contramodelo sobreviva. Não significa que a falha exista ou que o canal esteja íntegro.

Para um histórico fixo, seja C(q,S) o menor custo de um conjunto de falhas da estrutura S que torna a quádrupla q compatível, respeitando todas as cotas e a base B/R. C(q) é o mínimo entre estruturas. Seja Q(b) o conjunto de q compatíveis com custo até b. Se b cresce, Q(b) não diminui. Um certificado nominal não pode mudar diretamente para seu oposto quando Q cresce: pode continuar ou tornar-se ambíguo.

### 2. Custo de contramodelo e censura

Quando P é universal no conjunto nominal não vazio, procuramos o menor C(q) entre q que discordam de P. A margem é esse custo menos o orçamento nominal. Se a busca termina no horizonte h e não encontra oposição, a margem é pelo menos h - nominal + 1 para custos inteiros. Não concluir resistência infinita; a estrutura real pode não constar do catálogo e algumas violações da base sequer são representáveis por esses grupos.

A testemunha mostra a quádrupla oposta, estrutura, grupos de falha, custo e discrepâncias residuais. O custo mínimo não é o custo da falha verdadeira: há explicações mais baratas que a injeção experimental.

### 3. Guarda seletiva

A fronteira relaxada é uma análise diagnóstica: ela mostra estados adicionais e os valores possíveis. A guarda não permite transformar um conflito inicial em certificado novo. Se não havia certificado nominal, não há promoção. Se havia certificado e a guarda torna a propriedade ambígua, registramos abstenção por fragilidade. Prefixos não certificam. A política, horizonte e guarda são declarados e selados com o binding E-061; o hash garante integridade, não prova que a escolha ocorreu fisicamente antes da observação.

### 4. Leitura crítica do resultado

Nos 300 históricos de teste simulados em 12 mundos, 114 certificações corretas e 44 incorretas no nominal 2, custo 15.800. Guarda 3 mantém 28 corretas e elimina as 44 incorretas; guarda 4 mantém 16 corretas e nenhuma incorreta. A guarda 3 suspende 86 certificados corretos também. Nos cenários excedentes de custo 3/4 ou violação de base (84 históricos), a guarda não certifica nenhuma propriedade. Evitar erro mediante abstenção total não equivale a descobrir a resposta verdadeira. No limite 4, 288/300 verdades compatíveis; os 12 históricos de violações da base não se recuperam. A avaliação permanece sintética, finita e condicional.

### 5. Exercício

Um certificado nominal no limite 2 tem contramodelo mínimo no custo 4. Deve sobreviver à guarda 3? E à guarda 4? Qual a margem?
**Resposta:** sim à guarda 3, não à guarda 4. Margem = 4 - 2 = 2. O certificado sobrevive a orçamentos estritamente menores que 4. Se nenhuma oposição fosse encontrada até 4, seria legítimo declarar margem pelo menos 3 dentro do modelo e horizonte, não certeza incondicional.

**Próximo laboratório E-063:** planejar aquisição que maximize separação de estados sob o limite de guarda prefixado. O objetivo não é recuperar cobertura enfraquecendo o teste de robustez.
