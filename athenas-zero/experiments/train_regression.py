"""H-01: exact and noisy synthetic regression from zero initial parameters.

The fixed criteria below are checked by the script. OLS is an independently
computed closed-form reference; no trained external model is used.
"""
import math
import platform
import random
from statistics import fmean

from athenas_zero import Activation, Example, Loss, Neuron, TrainingConfig, Vector, batch_gradient, mean_loss, train

RATE = 0.1
EPOCHS = 200
PARAM_TOL = 1e-6
EXACT_TEST_MSE_MAX = 1e-12
NOISE_SD = 0.3
TRAIN_SEED = 2026
TEST_SEED = 2027


def sample(xs, rng=None):
    return tuple(Example(Vector([x]), 2*x+1+(rng.gauss(0, NOISE_SD) if rng else 0))
                 for x in xs)


def ols(data):
    """Slope/intercept from the centered closed-form normal equations."""
    xs = [e.inputs.values[0] for e in data]
    ys = [e.target for e in data]
    xbar, ybar = fmean(xs), fmean(ys)
    slope = math.fsum((x-xbar)*(y-ybar) for x, y in zip(xs, ys)) / math.fsum(
        (x-xbar)**2 for x in xs)
    return Neuron(Vector([slope]), ybar-slope*xbar, Activation.IDENTITY)


def report(name, training, testing):
    initial = Neuron(Vector([0]), 0, Activation.IDENTITY)
    reference = ols(training)
    result = train(initial, training, TrainingConfig(EPOCHS, RATE))
    trained = result.model
    test_mse = mean_loss(trained, testing, Loss.SQUARED)
    ref_mse = mean_loss(reference, testing, Loss.SQUARED)
    constant = Neuron(Vector([0]), fmean(e.target for e in training), Activation.IDENTITY)
    constant_mse = mean_loss(constant, testing, Loss.SQUARED)
    error = max(abs(trained.weights.values[0]-reference.weights.values[0]),
                abs(trained.bias-reference.bias))
    print(f"{name}: n_train={len(training)} n_test={len(testing)}")
    print(f"  OLS w={reference.weights.values[0]:.12f} b={reference.bias:.12f}")
    print(f"  learned w={trained.weights.values[0]:.12f} b={trained.bias:.12f}"
          f" max_parameter_error={error:.3e}")
    for epoch in (0, 1, 10, 50, 100, 200):
        print(f"  epoch={epoch:3d} mean_half_squared={result.loss_history[epoch]:.12g}")
    print(f"  TEST MSE learned={test_mse:.12g} OLS={ref_mse:.12g} constant={constant_mse:.12g}")
    passed = error < PARAM_TOL and test_mse < constant_mse
    if name == "exact":
        passed = passed and test_mse < EXACT_TEST_MSE_MAX
    print(f"  criterion={'PASS' if passed else 'FAIL'}")
    return passed


def check_loss_gradients():
    """Perturb each weight and bias at fixed smooth sample points."""
    samples = (Example(Vector([.8, .4]), .2), Example(Vector([-.2, .3]), .9))
    w, b, h = [.6, -.3], .1, 1e-5
    count = passed = 0
    maximum = 0.0
    for activation in Activation:
        for loss in Loss:
            model = Neuron(Vector(w), b, activation)
            grad = batch_gradient(model, samples, loss)
            pairs = []
            for k in range(len(w)):
                plus, minus = w.copy(), w.copy()
                plus[k] += h
                minus[k] -= h
                estimate = (mean_loss(Neuron(Vector(plus), b, activation), samples, loss)
                            -mean_loss(Neuron(Vector(minus), b, activation), samples, loss))/(2*h)
                pairs.append((grad.weights.values[k], estimate))
            estimate_b = (mean_loss(Neuron(Vector(w), b+h, activation), samples, loss)
                          -mean_loss(Neuron(Vector(w), b-h, activation), samples, loss))/(2*h)
            pairs.append((grad.bias, estimate_b))
            for analytic, estimate in pairs:
                count += 1
                passed += math.isclose(analytic, estimate, rel_tol=1e-7, abs_tol=1e-9)
                maximum = max(maximum, abs(analytic-estimate))
    print(f"loss gradient finite differences: {passed}/{count}, h={h:g}, "
          f"max_abs_error={maximum:.3e}, rel_tol=1e-7 abs_tol=1e-9")
    return passed == count


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"eta={RATE} epochs={EPOCHS} parameter_tol={PARAM_TOL} exact_test_mse_max={EXACT_TEST_MSE_MAX}")
    gradients = check_loss_gradients()
    exact = report("exact", sample(range(-3, 4)), sample((-2.5, -.75, .5, 2.5, 4.5)))
    print(f"noisy seeds train={TRAIN_SEED} test={TEST_SEED} Gaussian std={NOISE_SD}")
    noisy = report("noisy", sample([i/4 for i in range(-12, 13)], random.Random(TRAIN_SEED)),
                   sample([(i+.5)/4 for i in range(-12, 12)], random.Random(TEST_SEED)))
    unstable = train(Neuron(Vector([0]), 0, Activation.IDENTITY), sample(range(-3, 4)),
                     TrainingConfig(12, .6))
    grows = unstable.loss_history[-1] > unstable.loss_history[0]
    print(f"large-rate counterexample eta=.6 epochs=12 loss_initial={unstable.loss_history[0]:.12g}"
          f" loss_final={unstable.loss_history[-1]:.12g} divergence_observed={grows}")
    return 0 if gradients and exact and noisy and grows else 1


if __name__ == "__main__":
    raise SystemExit(main())
