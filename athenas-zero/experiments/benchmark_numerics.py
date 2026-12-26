"""Reproducible CPU microbenchmark. Run from athenas-zero/ with PYTHONPATH=src."""
import os
import platform
import random
import statistics
import time

from athenas_zero import Matrix, Vector


def measure(label, operation, repetitions):
    # Warm up once to avoid including first-call startup in the samples.
    operation()
    samples = []
    for _ in range(repetitions):
        start = time.perf_counter()
        operation()
        samples.append((time.perf_counter() - start) * 1000)
    print(f"{label:24s} n={repetitions:2d} median={statistics.median(samples):9.3f} ms"
          f" min={min(samples):9.3f} ms max={max(samples):9.3f} ms")


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"Logical CPUs visible: {os.cpu_count()} | random seed: 2026")
    rng = random.Random(2026)
    for size in (100, 1000, 10000):
        v = Vector(rng.uniform(-1, 1) for _ in range(size))
        w = Vector(rng.uniform(-1, 1) for _ in range(size))
        measure(f"dot {size}", lambda: v.dot(w), 15)
    for size in (8, 16, 32, 64):
        a = Matrix([rng.uniform(-1, 1) for _ in range(size)] for _ in range(size))
        b = Matrix([rng.uniform(-1, 1) for _ in range(size)] for _ in range(size))
        measure(f"matmul {size}x{size}", lambda: a.matmul(b), 7)


if __name__ == "__main__":
    main()
