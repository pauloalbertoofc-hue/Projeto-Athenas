"""Measure analytic derivative error at specified smooth points."""
import math
import platform

from athenas_zero import Activation, Neuron, Vector

STEP = 1e-5
REL_TOL = 1e-7
ABS_TOL = 1e-9
POINTS = (-5., -1., -0.1, 0., 0.1, 1., 5.)


def central(fn, center):
    return (fn(center + STEP) - fn(center - STEP)) / (2.0 * STEP)


def summarize(label, pairs):
    pairs = list(pairs)
    error = max(abs(a - b) for a, b in pairs)
    passed = sum(math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL) for a, b in pairs)
    print(f"{label:24s} checks={len(pairs):2d} passed={passed:2d} max_abs_error={error:.3e}")
    return passed, len(pairs)


def parameter_checks(activation):
    w, x = [0.6, -0.3], [0.8, 0.4]
    for bias in (0.1, -1.0):
        n = Neuron(Vector(w), bias, activation)
        result = n.derivatives(Vector(x))
        for k in range(len(w)):
            def output_with_weight(value):
                weights = w.copy()
                weights[k] = value
                return Neuron(Vector(weights), bias, activation).forward(Vector(x))
            yield result.weights.values[k], central(output_with_weight, w[k])

            def output_with_input(value):
                inputs = x.copy()
                inputs[k] = value
                return n.forward(Vector(inputs))
            yield result.inputs.values[k], central(output_with_input, x[k])
        yield result.bias, central(lambda b: Neuron(Vector(w), b, activation).forward(Vector(x)), bias)


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"Central difference step={STEP:g} rel_tol={REL_TOL:g} abs_tol={ABS_TOL:g}")
    total_passed, total = 0, 0
    for activation in Activation:
        pairs = ((activation.derivative(z), central(activation, z))
                 for z in POINTS if not (activation is Activation.RELU and z == 0.0))
        passed, count = summarize(f"activation/{activation.value}", pairs)
        total_passed += passed
        total += count
        passed, count = summarize(f"neuron/{activation.value}", parameter_checks(activation))
        total_passed += passed
        total += count
    print(f"TOTAL {total_passed}/{total}")
    n = Neuron(Vector([0.6, -0.3]), 0.1, Activation.SIGMOID)
    x = Vector([0.8, 0.4])
    print(f"example z={n.evaluate(x).preactivation:.8f} y={n.forward(x):.12f}")
    print(f"dy/dw={n.derivatives(x).weights.values} dy/db={n.derivatives(x).bias:.12f}")
    print(f"dy/dx={n.derivatives(x).inputs.values}")
    print(f"sigmoid'(40)={Activation.SIGMOID.derivative(40):.12e}")
    print(f"tanh'(20)={Activation.TANH.derivative(20):.12e}")
    return 0 if total_passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
