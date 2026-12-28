# E-030 — Transferência lexical condicionada a evidências locais

Corpus sintético de 1.454 frases-alvo, seis divisões com oito famílias e um controle declarado cada. Gen_train/guard_train 161 cada (113 válidas, 48 recusa); respectivas validações 265 cada (145/120); calibração 297 (177/120); teste 305 (185/120, 145 únicas e 40 ambíguas). Frases históricas E-022–E-029 e eventos integrais não declarados não se repetem; núcleos, quadros e palavras conhecidas são compartilhados intencionalmente. Cada divisão de avaliação reserva seis superfícies (duas neutral, duas possible, duas other) distintas das de ajuste E-030 e das demais divisões. Não há positivos de negação inédita. Algumas superfícies podem constar no histórico anterior; ineditismo é relativo ao ajuste E-030.

A aprendizagem contextual usa 96 descrições autorais rotuladas (24 por classe), com a palavra-alvo mascarada. As combinações de palavras-pista das descrições de avaliação e os respectivos moldes metalinguísticos diferem dos de treino; as 24 pistas discriminativas são compartilhadas por desenho. Não é corpus de conversação livre, e não exige aprender significado de pistas desconhecidas. A segunda fonte são **alegações de paráfrase**: duas frases alinhadas que diferem apenas em uma palavra, com duas âncoras já aprendidas e dois esqueletos distintos. Os esqueletos de pares variam entre divisões. Essa fonte não consulta os rótulos do classificador de contexto; a lexicon e as licenças da segunda chart são aprendidas no guard_train. As evidências são artificiais, não observações externas verificadas.

`context_train` contém rótulos para ajuste. `support` contém objetos de execução exclusivamente `{schema, contexts, pairs}`; cada contexto tem `{word,text}`; cada par `{word,source,reference}`. A evidência não contém rótulos ou assinaturas gold. `evidence_id` de cada linha referencia uma entrada no banco; o treinador resolve a entrada e passa somente o objeto de evidência e o texto-alvo ao modelo. Cada superfície tem exemplos de apoio distintos da frase-alvo, mas o mesmo conjunto de apoio se repete em várias frases, logo ocorrências não são observações independentes. Não é aprendizagem persistente: as licenças temporárias são descartadas após a chamada.

`structural_gold` é a floresta autoral fechada pela chart sobre papéis anotados. `gold` é o alvo **operacional**: vazio tanto em estruturas não suportadas quanto nos contrastes que devem ser recusados por evidência insuficiente ou contraditória (`require_refusal=true`). São 72 recusas estruturais e 48 recusas por condição de evidência no teste. A classe `foil_joint_corrupt` contém oito contraprovas em que fontes concordam falsamente sobre uma expressão não neutra. O sistema não tem acesso à verdade externa; a classe é anotada offline e mede a fragilidade diante de apoio conjuntamente enganoso. Não interpretar OOD operacional como invalidade da língua natural.

Teste: 137 válidos conhecidos (inclui controle); 48 válidos com superfície inédita e apoio adequado (24 neutral, 24 possible), dos quais 16 também possuem recombinação topológica inédita. Total 40 topologias inéditas. Nas recusas: 16 marcadores internos conhecidos, 8 other conhecidos, 16 quadros, 8 slots, 8 modais internos inéditos, 8 other inéditos, 8 para cada um dos seis contrastes de ausência/contradição/duplicação de apoio, 8 corrupções conjuntas. A calibração reserva diferentes palavras e estruturas.

Reproduzir, na pasta `athenas-zero`:

```bash
export PYTHONPATH=src
python data/contextual_function_pt_v1/build_corpus.py
python experiments/train_contextual_function.py
python -m unittest discover -s tests
```

Sem flag, o treinador verifica byte a byte o checkpoint e dois relatórios. `--write-report` regenera apenas E-030. Resultado: 185/185 exatos com apoio requerido, 48/48 superfícies novas adequadamente apoiadas, 40/40 estruturas novas, 112/120 recusas corretas. Todos os 8 erros de emissão são corrupção conjunta (8/8): **não promovido**. Sem testemunhos, 137/185. Não demonstra inferência semântica sem evidência nem verificação de veracidade de fontes.
