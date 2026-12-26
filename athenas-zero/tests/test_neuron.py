import math
import unittest
from dataclasses import FrozenInstanceError

from athenas_zero import Activation, Neuron, NeuronDerivatives, NeuronEvaluation, ShapeError, Vector


class NeuronTests(unittest.TestCase):
    def test_default_activation(self):
        neuron = Neuron(Vector([1]))
        self.assertIs(neuron.activation, Activation.SIGMOID)
        self.assertEqual(neuron.bias, 0.0)

    def test_manual_evaluation(self):
        neuron = Neuron(Vector([0.6, -0.3]), 0.1, Activation.SIGMOID)
        result = neuron.evaluate(Vector([0.8, 0.4]))
        self.assertIsInstance(result, NeuronEvaluation)
        self.assertTrue(math.isclose(result.preactivation, 0.46, rel_tol=1e-14))
        self.assertTrue(math.isclose(result.output, 0.6130141761393355, rel_tol=1e-14))
        self.assertEqual(neuron.forward(Vector([0.8, 0.4])), result.output)

    def test_identity_affine(self):
        neuron = Neuron(Vector([2, -1]), 3, Activation.IDENTITY)
        self.assertEqual(neuron.forward(Vector([4, 5])), 6.0)

    def test_bias_for_zero_input(self):
        neuron = Neuron(Vector([2, -1]), -0.5, Activation.IDENTITY)
        self.assertEqual(neuron.forward(Vector.zeros(2)), -0.5)

    def test_relu_inactive(self):
        neuron = Neuron(Vector([1, -2]), -1, Activation.RELU)
        inputs = Vector([1, 1])
        self.assertEqual(neuron.forward(inputs), 0.0)
        self.assertEqual(neuron.derivatives(inputs),
                         NeuronDerivatives(Vector.zeros(2), Vector.zeros(2), 0.0))

    def test_relu_active(self):
        neuron = Neuron(Vector([1, 2]), 1, Activation.RELU)
        inputs = Vector([1, 1])
        self.assertEqual(neuron.forward(inputs), 4.0)
        self.assertEqual(neuron.derivatives(inputs),
                         NeuronDerivatives(Vector([1, 2]), inputs, 1.0))

    def test_relu_at_zero(self):
        neuron = Neuron(Vector([2]), -2, Activation.RELU)
        self.assertEqual(neuron.derivatives(Vector([1])),
                         NeuronDerivatives(Vector([0]), Vector([0]), 0.0))

    def test_sigmoid_derivatives_at_zero(self):
        neuron = Neuron(Vector([2, -1]), 0, Activation.SIGMOID)
        result = neuron.derivatives(Vector([1, 2]))
        self.assertEqual(result, NeuronDerivatives(Vector([0.5, -0.25]),
                                                  Vector([0.25, 0.5]), 0.25))

    def test_zero_input_has_zero_weight_derivative(self):
        neuron = Neuron(Vector([5, -5]), 0, Activation.SIGMOID)
        self.assertEqual(neuron.derivatives(Vector.zeros(2)).weights, Vector.zeros(2))

    def test_tanh_derivatives(self):
        neuron = Neuron(Vector([2, -1]), 0, Activation.TANH)
        result = neuron.derivatives(Vector([1, 2]))
        self.assertEqual(result, NeuronDerivatives(Vector([2, -1]), Vector([1, 2]), 1.0))

    def test_derivative_checks_complete_neuron(self):
        h = 1e-5
        weights, inputs = [0.6, -0.3], [0.8, 0.4]
        for activation in Activation:
            for bias in (0.1, -1.0):
                neuron = Neuron(Vector(weights), bias, activation)
                actual = neuron.derivatives(Vector(inputs))
                expected = []
                for k, center in enumerate(weights):
                    plus, minus = weights.copy(), weights.copy()
                    plus[k], minus[k] = center + h, center - h
                    expected.append((Neuron(Vector(plus), bias, activation).forward(Vector(inputs))
                                     - Neuron(Vector(minus), bias, activation).forward(Vector(inputs)))/(2*h))
                for observed, target in zip(actual.weights.values, expected):
                    with self.subTest(activation=activation, bias=bias, derivative="weights"):
                        self.assertTrue(math.isclose(observed, target, rel_tol=1e-7, abs_tol=1e-9))
                for k, center in enumerate(inputs):
                    plus, minus = inputs.copy(), inputs.copy()
                    plus[k], minus[k] = center + h, center - h
                    expected_input = (neuron.forward(Vector(plus))-neuron.forward(Vector(minus)))/(2*h)
                    with self.subTest(activation=activation, bias=bias, derivative="inputs"):
                        self.assertTrue(math.isclose(actual.inputs.values[k], expected_input,
                                                     rel_tol=1e-7, abs_tol=1e-9))
                expected_bias = (Neuron(Vector(weights), bias+h, activation).forward(Vector(inputs))
                                 - Neuron(Vector(weights), bias-h, activation).forward(Vector(inputs)))/(2*h)
                with self.subTest(activation=activation, bias=bias, derivative="bias"):
                    self.assertTrue(math.isclose(actual.bias, expected_bias, rel_tol=1e-7, abs_tol=1e-9))

    def test_no_parameter_mutation(self):
        neuron = Neuron(Vector([1]), 0, Activation.IDENTITY)
        neuron.forward(Vector([5]))
        neuron.derivatives(Vector([5]))
        self.assertEqual(neuron.weights, Vector([1]))
        self.assertEqual(neuron.bias, 0.0)
        with self.assertRaises(FrozenInstanceError):
            neuron.bias = 5.0

    def test_invalid_weights_type(self):
        with self.assertRaises(TypeError):
            Neuron([1])

    def test_invalid_activation(self):
        with self.assertRaises(TypeError):
            Neuron(Vector([1]), activation="sigmoid")

    def test_invalid_bias(self):
        with self.assertRaises(TypeError):
            Neuron(Vector([1]), bias=True)
        with self.assertRaises(ValueError):
            Neuron(Vector([1]), bias=math.nan)

    def test_forward_wrong_type(self):
        neuron = Neuron(Vector([1]))
        for fn in (neuron.evaluate, neuron.forward, neuron.derivatives):
            with self.subTest(fn=fn), self.assertRaises(TypeError):
                fn([1])

    def test_forward_wrong_dimensions(self):
        neuron = Neuron(Vector([1]))
        for fn in (neuron.evaluate, neuron.forward, neuron.derivatives):
            with self.subTest(fn=fn), self.assertRaises(ShapeError):
                fn(Vector([1, 2]))

    def test_overflow_preactivation(self):
        neuron = Neuron(Vector([1e308]), 1e308)
        with self.assertRaises(OverflowError):
            neuron.forward(Vector([1]))
        with self.assertRaises(OverflowError):
            neuron.derivatives(Vector([2]))

    def test_saturation(self):
        neuron = Neuron(Vector([1]), 1000, Activation.SIGMOID)
        self.assertEqual(neuron.forward(Vector([0])), 1.0)
        self.assertEqual(neuron.derivatives(Vector([0])).bias, 0.0)


if __name__ == "__main__":
    unittest.main()
