# Corpus sintético de relações semânticas v1 (E-013)

Frases originais elaboradas para este experimento, sem trechos de corpus externo, pesos pré-treinados, dados pessoais ou coleta na internet. Os nomes de entidades dos exemplos são fictícios. O arquivo faz parte do projeto; não se declara aqui uma licença adicional.

Cada registro contém id, split, group (família de paráfrases/tema), arity, phrase e labels (conjunto de predicados de referência). O conjunto vazio designa uma frase que não afirma nenhuma das quatro relações na tarefa. Duas etiquetas designam uma expressão deliberadamente ambígua/indeterminada entre conceitos dentro do protocolo. Isso é um gabarito definido para o laboratório, não uma anotação humana independente nem uma definição universal de português.

- Treino: 98 frases, 18 grupos.
- Validação: 32 frases, 8 grupos.
- Teste: 54 frases, 10 grupos (32 suportadas, das quais 8 ambíguas; 22 não suportadas).

A separação é por grupos inteiros e o carregador rejeita duplicatas normalizadas dentro de e entre splits, grupos sobrepostos, IDs duplicados e rótulos de aridade incompatível. Os grupos foram definidos antes da execução. Ainda há forte sobreposição de raízes e vocabulário e os exemplos são elaborados pelo mesmo projeto; portanto o teste não é cego externo nem uma transferência para predicados inéditos. O vocabulário de features e o treinamento usam somente o treino. A validação escolhe época, limiar e semente. O teste não seleciona modelos.

O rótulo vazio inclui palavras sem relação, entradas sem features e contrastes difíceis de cancelamento, revogação, suspensão e incompletude. São especialmente importantes para medir falsos aceites. Os resultados publicados revelam falhas substanciais nesses contrastes.

A polaridade lógica e os slots de sujeito/objeto são explícitos e não fazem parte da tarefa aprendida. Não é um corpus para gerar respostas ou aprender fatos. O hash SHA-256 do arquivo e o do checkpoint são registrados no relatório E-013.
