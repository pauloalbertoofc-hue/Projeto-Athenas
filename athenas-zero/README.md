# Athenas Zero

Laboratório independente de inteligência artificial própria. Sem modelos pré-treinados, sem APIs de IA integradas e, nesta etapa, sem bibliotecas externas.

**Versão 0.0.1 — fundação numérica.** Ainda não existe um modelo treinado, uma rede neural ou uma interface de conversação.

- [Registro de pesquisa, objetivos e evolução](docs/EVOLUCAO.md)
- [Apostila científica](docs/APOSTILA.md)
- [Código do núcleo numérico](src/athenas_zero/numerics.py)
- [Testes](tests/test_numerics.py)
- [Microbenchmark](experiments/benchmark_numerics.py)

## Executar

Requisito: Python 3.10 ou superior. Validado no ambiente registrado no diário. A implementação usa apenas a biblioteca padrão, sem instalar dependências.

Linux/macOS (terminal na pasta `athenas-zero/`):

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python experiments/benchmark_numerics.py
```

Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python experiments/benchmark_numerics.py
```

## Exemplo de uso

Com `PYTHONPATH=src`, abra o interpretador Python:

```python
from athenas_zero import Matrix, Vector

x = Vector([2, 1])
A = Matrix([[1, 2], [3, 4]])
print(A.matvec(x).values)  # (4.0, 10.0)
```

Os objetos são imutáveis; operações devolvem objetos novos. Valores são convertidos em floats finitos e dimensões incompatíveis são rejeitadas. Esta é uma implementação de referência educacional em CPU, não uma biblioteca de tensores otimizada.
