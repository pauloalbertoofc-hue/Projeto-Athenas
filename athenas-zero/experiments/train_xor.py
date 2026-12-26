"""H-02: controlled XOR comparison, seeded repeated training and gradient audit."""
import math
import platform
from statistics import median

from athenas_zero import (
    Activation, DenseLayer, DenseNetwork, Loss, Matrix, NetworkExample, TrainingConfig,
    Vector, network_batch_gradient, network_mean_loss, train_network,
)

SEEDS = (2026, 2027, 2028, 2029, 2030)
EPOCHS = 1200
RATE = 1.0
H = 1e-5
REL_TOL = 1e-7
ABS_TOL = 1e-9
LOSS_MAX = .01
THRESHOLD = .5


def perturb(model, k, row, col, change):
    layers = list(model.layers)
    layer = layers[k]
    w = [list(r) for r in layer.weights.rows]
    b = list(layer.biases.values)
    if col is None:
        b[row] += change
    else:
        w[row][col] += change
    layers[k] = DenseLayer(Matrix(w), Vector(b), layer.activation)
    return DenseNetwork(layers)


def audit(model, data, label):
    count, passed, max_error = 0, 0, 0.0
    for loss in Loss:
        gradient = network_batch_gradient(model, data, loss)
        for k, layer in enumerate(model.layers):
            for row in range(layer.output_size):
                for col in [*range(layer.input_size), None]:
                    analytic = (gradient.layers[k].biases.values[row] if col is None
                                else gradient.layers[k].weights.rows[row][col])
                    central = (network_mean_loss(perturb(model, k, row, col, H), data, loss)
                               - network_mean_loss(perturb(model, k, row, col, -H), data, loss))/(2*H)
                    count += 1
                    passed += math.isclose(analytic, central, rel_tol=REL_TOL, abs_tol=ABS_TOL)
                    max_error = max(max_error, abs(analytic-central))
    print(f"{label}: gradient checks {passed}/{count} max_abs_error={max_error:.3e}")
    return passed == count


def label(x, y):
    # Explicit extension to [0,1]^2: XOR of thresholded coordinates.
    # This is a chosen target rule, not an inherent label of continuous XOR.
    return int((x >= THRESHOLD) != (y >= THRESHOLD))


def examples(points):
    return tuple(NetworkExample(Vector([x,y]), Vector([label(x,y)])) for x,y in points)


def accuracy(model, data):
    return sum(int(model.forward(e.inputs).values[0] >= THRESHOLD) == e.targets.values[0] for e in data)


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"seeds={SEEDS} epochs={EPOCHS} eta={RATE} loss_limit={LOSS_MAX} threshold={THRESHOLD}")
    print(f"central differences h={H:g} rel_tol={REL_TOL:g} abs_tol={ABS_TOL:g}")
    smooth = DenseNetwork.initialized([2,3,2,2], [Activation.TANH,Activation.SIGMOID,Activation.IDENTITY], seed=11)
    smooth_data = (NetworkExample(Vector([.5,-.3]), Vector([.2,.7])),
                   NetworkExample(Vector([-.6,.2]), Vector([-.1,.4])))
    relu = DenseNetwork([
        DenseLayer(Matrix([[.7,.4],[-.5,.8]]),Vector([.3,-.2]),Activation.RELU),
        DenseLayer(Matrix([[.4,-.5]]),Vector([.1]),Activation.SIGMOID),
    ])
    relu_data = (NetworkExample(Vector([.5,-.3]),Vector([.2])),
                 NetworkExample(Vector([-.6,.2]),Vector([.7])))
    a = audit(smooth, smooth_data, "smooth 2-3-2-2")
    b = audit(relu, relu_data, "ReLU 2-2-1 away from kinks")
    train = examples(((0,0),(0,1),(1,0),(1,1)))
    # Disjoint probes. No off-grid points are used for any update.
    far = examples((x,y) for x in (.1,.2,.8,.9) for y in (.1,.2,.8,.9))
    near = examples((x,y) for x in (.49,.51) for y in (.49,.51))
    results, losses = [], []
    for seed in SEEDS:
        baseline = DenseNetwork.initialized([2,1],[Activation.SIGMOID],seed=seed)
        candidate = DenseNetwork.initialized([2,4,1],[Activation.TANH,Activation.SIGMOID],seed=seed)
        simple = train_network(baseline,train,TrainingConfig(EPOCHS,RATE))
        deep = train_network(candidate,train,TrainingConfig(EPOCHS,RATE))
        base_correct, deep_correct = accuracy(simple.model,train),accuracy(deep.model,train)
        passed = base_correct < 4 and deep_correct == 4 and deep.loss_history[-1] < LOSS_MAX
        results.append(passed)
        losses.append(deep.loss_history[-1])
        print(f"seed {seed} baseline={base_correct}/4 loss={simple.loss_history[-1]:.9f}"
              f" multilayer={deep_correct}/4 loss={deep.loss_history[-1]:.9f}"
              f" far={accuracy(deep.model,far)}/{len(far)} near={accuracy(deep.model,near)}/{len(near)}"
              f" criterion={'PASS' if passed else 'FAIL'}")
        print("  outputs", " ".join(f"{deep.model.forward(e.inputs).values[0]:.6f}" for e in train))
        if seed == SEEDS[0]:
            print("  baseline outputs", " ".join(f"{simple.model.forward(e.inputs).values[0]:.6f}" for e in train))
            for epoch in (0,1,10,100,300,600,1200):
                print(f"  epoch={epoch:4d} baseline={simple.loss_history[epoch]:.9f} network={deep.loss_history[epoch]:.9f}")
    print(f"H-02 criteria {sum(results)}/{len(results)}; median multilayer loss={median(losses):.9f}")
    return 0 if a and b and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
