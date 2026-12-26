import math
import unittest
from dataclasses import FrozenInstanceError

from athenas_zero import (
    Activation, DenseLayer, DenseNetwork, Example, Loss, Matrix, NetworkExample,
    Neuron, ShapeError, TrainingConfig, Vector, batch_gradient, network_batch_gradient,
    network_mean_loss, train_network,
)


def xor_data():
    return tuple(NetworkExample(Vector([x, y]), Vector([int(x != y)]))
                 for x, y in ((0,0), (0,1), (1,0), (1,1)))


def perturb(model, layer_index, row, col, amount):
    layers = list(model.layers)
    layer = layers[layer_index]
    weights = [list(r) for r in layer.weights.rows]
    biases = list(layer.biases.values)
    if col is None:
        biases[row] += amount
    else:
        weights[row][col] += amount
    layers[layer_index] = DenseLayer(Matrix(weights), Vector(biases), layer.activation)
    return DenseNetwork(layers)


class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.layer = DenseLayer(Matrix([[1, 2], [-1, 3]]), Vector([.5, -1]), Activation.IDENTITY)
        self.net = DenseNetwork([self.layer])
        self.data = (NetworkExample(Vector([1, 2]), Vector([2, 1])),)

    def test_layer_shape(self):
        self.assertEqual(self.layer.input_size, 2)
        self.assertEqual(self.layer.output_size, 2)

    def test_layer_forward_and_trace(self):
        trace = self.layer.evaluate(Vector([1, 2]))
        self.assertEqual(trace.inputs, Vector([1, 2]))
        self.assertEqual(trace.preactivation, Vector([5.5, 4]))
        self.assertEqual(trace.output, trace.preactivation)
        self.assertEqual(self.layer.forward(Vector([1, 2])), trace.output)

    def test_layer_invalid_bias_shape(self):
        with self.assertRaises(ShapeError):
            DenseLayer(Matrix([[1, 2]]), Vector([1, 2]), Activation.IDENTITY)

    def test_layer_invalid_types(self):
        for args in (([[1]], Vector([0]), Activation.IDENTITY),
                     (Matrix([[1]]), [0], Activation.IDENTITY),
                     (Matrix([[1]]), Vector([0]), "tanh")):
            with self.assertRaises(TypeError):
                DenseLayer(*args)

    def test_layer_invalid_input(self):
        with self.assertRaises(ShapeError):
            self.layer.forward(Vector([1]))
        with self.assertRaises(TypeError):
            self.layer.forward([1, 2])

    def test_layer_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            self.layer.biases = Vector([0, 0])

    def test_network_shapes_and_trace(self):
        second = DenseLayer(Matrix([[1, -1]]), Vector([1]), Activation.IDENTITY)
        net = DenseNetwork([self.layer, second])
        trace = net.evaluate(Vector([1, 2]))
        self.assertEqual(net.input_size, 2)
        self.assertEqual(net.output_size, 1)
        self.assertEqual(trace[1].inputs, trace[0].output)
        self.assertEqual(net.forward(Vector([1, 2])), Vector([2.5]))

    def test_network_copies_layer_list(self):
        layers = [self.layer]
        net = DenseNetwork(layers)
        layers.clear()
        self.assertEqual(len(net.layers), 1)
        with self.assertRaises(FrozenInstanceError):
            net.layers = ()

    def test_network_empty(self):
        with self.assertRaises(ShapeError):
            DenseNetwork([])

    def test_network_incompatible_layers(self):
        with self.assertRaises(ShapeError):
            DenseNetwork([self.layer, DenseLayer(Matrix([[1]]), Vector([0]), Activation.IDENTITY)])

    def test_network_wrong_layer(self):
        with self.assertRaises(TypeError):
            DenseNetwork([self.layer, None])

    def test_seeded_initialization_reproducible(self):
        a = DenseNetwork.initialized([2,4,1], [Activation.TANH, Activation.SIGMOID], seed=3)
        b = DenseNetwork.initialized([2,4,1], [Activation.TANH, Activation.SIGMOID], seed=3)
        c = DenseNetwork.initialized([2,4,1], [Activation.TANH, Activation.SIGMOID], seed=4)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertEqual(a.layers[0].weights.shape, (4,2))
        self.assertEqual(a.layers[0].biases, Vector.zeros(4))
        self.assertNotEqual(a.layers[0].weights.rows[0], a.layers[0].weights.rows[1])

    def test_initialization_bounds(self):
        for act in Activation:
            model = DenseNetwork.initialized([2,4], [act], seed=7)
            bound = math.sqrt(6/2) if act is Activation.RELU else math.sqrt(6/(2+4))
            self.assertTrue(all(-bound <= v <= bound for row in model.layers[0].weights.rows for v in row))

    def test_bad_initialization(self):
        for sizes, acts in (([2], []), ([2,3], []), ([2,0], [Activation.IDENTITY])):
            with self.assertRaises(ShapeError):
                DenseNetwork.initialized(sizes, acts, seed=1)
        for sizes, acts, seed in (([True,1], [Activation.IDENTITY], 1), ([1,1], ["relu"], 1),
                                  ([1,1], [Activation.IDENTITY], True)):
            with self.assertRaises(TypeError):
                DenseNetwork.initialized(sizes, acts, seed=seed)

    def test_example_wrong_type(self):
        with self.assertRaises(TypeError):
            NetworkExample([1], Vector([1]))

    def test_network_mean_of_outputs(self):
        # outputs (5.5,4); targets (2,1); half squared loss averaged over 2 outputs.
        self.assertEqual(network_mean_loss(self.net, self.data), (3.5**2+3**2)/4)

    def test_manual_gradient_of_one_layer_multioutput(self):
        grad = network_batch_gradient(self.net, self.data)
        self.assertEqual(grad.layers[0].biases, Vector([1.75, 1.5]))
        self.assertEqual(grad.layers[0].weights, Matrix([[1.75,3.5],[1.5,3.0]]))
        self.assertEqual(grad.mean_loss, network_mean_loss(self.net, self.data))

    def test_scalar_equivalence(self):
        n = Neuron(Vector([.6,-.3]), .1, Activation.SIGMOID)
        net = DenseNetwork([DenseLayer(Matrix([n.weights.values]), Vector([n.bias]), n.activation)])
        scalar = [Example(Vector([.8,.4]), .2), Example(Vector([-.2,.3]), .7)]
        vector = [NetworkExample(e.inputs, Vector([e.target])) for e in scalar]
        for loss in Loss:
            a = batch_gradient(n, scalar, loss)
            b = network_batch_gradient(net, vector, loss)
            self.assertTrue(math.isclose(a.mean_loss, b.mean_loss, abs_tol=1e-14))
            for x, y in zip(a.weights.values, b.layers[0].weights.rows[0]):
                self.assertTrue(math.isclose(x, y, abs_tol=1e-14))
            self.assertTrue(math.isclose(a.bias, b.layers[0].biases.values[0], abs_tol=1e-14))

    def test_mean_not_sum(self):
        self.assertEqual(network_batch_gradient(self.net, self.data),
                         network_batch_gradient(self.net, self.data*2))

    def test_three_layer_all_parameter_gradients(self):
        model = DenseNetwork.initialized([2,3,2,2], [Activation.TANH,Activation.SIGMOID,Activation.IDENTITY], seed=11)
        data = (NetworkExample(Vector([.5,-.3]), Vector([.2,.7])),
                NetworkExample(Vector([-.6,.2]), Vector([-.1,.4])))
        h = 1e-5
        for loss in Loss:
            grad = network_batch_gradient(model, data, loss)
            for k, layer in enumerate(model.layers):
                for i in range(layer.output_size):
                    for j in [*range(layer.input_size), None]:
                        analytic = grad.layers[k].biases.values[i] if j is None else grad.layers[k].weights.rows[i][j]
                        numerical = (network_mean_loss(perturb(model,k,i,j,h), data, loss)
                                     -network_mean_loss(perturb(model,k,i,j,-h), data, loss))/(2*h)
                        with self.subTest(loss=loss, layer=k, row=i, col=j):
                            self.assertTrue(math.isclose(analytic, numerical, rel_tol=1e-7, abs_tol=1e-9))

    def test_relu_active_inactive_chain(self):
        relu = DenseLayer(Matrix([[1],[-1]]), Vector([0,0]), Activation.RELU)
        output = DenseLayer(Matrix([[2,3]]), Vector([0]), Activation.IDENTITY)
        net = DenseNetwork([relu,output])
        example = NetworkExample(Vector([2]),Vector([1]))
        grad = network_batch_gradient(net, [example])
        # y=4, error=3; hidden deltas = (6,0).
        self.assertEqual(grad.layers[0].biases, Vector([6,0]))
        self.assertEqual(grad.layers[0].weights, Matrix([[12],[0]]))
        self.assertEqual(grad.layers[1].weights, Matrix([[6,0]]))
        self.assertEqual(grad.layers[1].biases, Vector([3]))

    def test_invalid_data(self):
        for fn in (network_mean_loss, network_batch_gradient):
            with self.assertRaises(TypeError):
                fn(None, self.data)
            with self.assertRaises(TypeError):
                fn(self.net, self.data, "squared")
            with self.assertRaises(ValueError):
                fn(self.net, [])
            with self.assertRaises(TypeError):
                fn(self.net, [None])
            for example in (NetworkExample(Vector([1]), Vector([0,0])),
                            NetworkExample(Vector([1,2]), Vector([0]))):
                with self.assertRaises(ShapeError):
                    fn(self.net, [example])

    def test_training_invalid_config_data(self):
        with self.assertRaises(TypeError):
            train_network(self.net, self.data, None)
        with self.assertRaises(ValueError):
            train_network(self.net, [], TrainingConfig(1,.1))

    def test_simultaneous_update_across_layers(self):
        n = DenseNetwork([DenseLayer(Matrix([[2]]), Vector([0]), Activation.IDENTITY),
                          DenseLayer(Matrix([[3]]), Vector([0]), Activation.IDENTITY)])
        sample = NetworkExample(Vector([1]), Vector([1]))
        r = train_network(n, [sample], TrainingConfig(1,.1))
        # y=6, delta_last=5, delta_first=15; all updates use old parameters.
        self.assertEqual(r.model.layers[0].weights, Matrix([[.5]]))
        self.assertEqual(r.model.layers[0].biases, Vector([-1.5]))
        self.assertEqual(r.model.layers[1].weights, Matrix([[2]]))
        self.assertEqual(r.model.layers[1].biases, Vector([-.5]))
        self.assertEqual(n.layers[0].weights, Matrix([[2]]))

    def test_generator_and_history(self):
        cfg = TrainingConfig(5,.01)
        a = train_network(self.net, self.data, cfg)
        b = train_network(self.net, iter(self.data), cfg)
        self.assertEqual(a,b)
        self.assertEqual(len(a.loss_history), 6)
        self.assertEqual(a.loss_history[0], network_mean_loss(self.net,self.data))
        self.assertEqual(a.loss_history[-1], network_mean_loss(a.model,self.data))

    def test_xor_learns(self):
        initial = DenseNetwork.initialized([2,4,1], [Activation.TANH,Activation.SIGMOID], seed=2026)
        examples = xor_data()
        result = train_network(initial, examples, TrainingConfig(1200,1.0))
        self.assertLess(result.loss_history[-1], .01)
        self.assertEqual([int(result.model.forward(e.inputs).values[0] >= .5) for e in examples],
                         [0,1,1,0])
        self.assertEqual(result.loss_history[0], network_mean_loss(initial, examples))

    def test_overflow(self):
        net = DenseNetwork([DenseLayer(Matrix([[1e308]]), Vector([1e308]), Activation.IDENTITY)])
        with self.assertRaises(OverflowError):
            net.forward(Vector([1]))


if __name__ == "__main__":
    unittest.main()
