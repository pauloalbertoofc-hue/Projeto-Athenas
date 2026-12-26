import math
import unittest

from athenas_zero import Activation


class ActivationTests(unittest.TestCase):
    def test_identity(self):
        for value in (-1000.0, 0.0, 1000.0):
            self.assertEqual(Activation.IDENTITY(value), value)
            self.assertEqual(Activation.IDENTITY.derivative(value), 1.0)

    def test_sigmoid_zero(self):
        self.assertEqual(Activation.SIGMOID(0), 0.5)
        self.assertEqual(Activation.SIGMOID.derivative(0), 0.25)

    def test_sigmoid_reference(self):
        self.assertTrue(math.isclose(Activation.SIGMOID(1), 0.7310585786300049,
                                     rel_tol=1e-14))

    def test_sigmoid_symmetry(self):
        for z in (0.1, 1.0, 5.0, 20.0):
            self.assertTrue(math.isclose(Activation.SIGMOID(z) + Activation.SIGMOID(-z),
                                         1.0, rel_tol=1e-14))
            self.assertEqual(Activation.SIGMOID.derivative(z), Activation.SIGMOID.derivative(-z))

    def test_sigmoid_monotonicity_and_range(self):
        values = [Activation.SIGMOID(x) for x in range(-100, 101)]
        self.assertTrue(all(0.0 <= x <= 1.0 for x in values))
        self.assertTrue(all(x <= y for x, y in zip(values, values[1:])))

    def test_sigmoid_extreme_input(self):
        self.assertEqual(Activation.SIGMOID(1000), 1.0)
        self.assertEqual(Activation.SIGMOID(-1000), 0.0)
        self.assertEqual(Activation.SIGMOID.derivative(1000), 0.0)

    def test_sigmoid_derivative_avoids_cancellation(self):
        self.assertEqual(Activation.SIGMOID(40), 1.0)
        self.assertGreater(Activation.SIGMOID.derivative(40), 0.0)
        self.assertTrue(math.isclose(Activation.SIGMOID.derivative(40),
                                     4.248354255291589e-18, rel_tol=1e-14))

    def test_tanh_zero(self):
        self.assertEqual(Activation.TANH(0), 0.0)
        self.assertEqual(Activation.TANH.derivative(0), 1.0)

    def test_tanh_reference(self):
        self.assertTrue(math.isclose(Activation.TANH(1), 0.7615941559557649, rel_tol=1e-14))

    def test_tanh_symmetry(self):
        for z in (0.1, 1.0, 5.0, 20.0):
            self.assertEqual(Activation.TANH(z), -Activation.TANH(-z))
            self.assertEqual(Activation.TANH.derivative(z), Activation.TANH.derivative(-z))

    def test_tanh_monotonicity_and_range(self):
        values = [Activation.TANH(x) for x in range(-100, 101)]
        self.assertTrue(all(-1.0 <= x <= 1.0 for x in values))
        self.assertTrue(all(x <= y for x, y in zip(values, values[1:])))

    def test_tanh_extreme_input(self):
        self.assertEqual(Activation.TANH(1e308), 1.0)
        self.assertEqual(Activation.TANH(-1e308), -1.0)
        self.assertEqual(Activation.TANH.derivative(1e308), 0.0)

    def test_tanh_derivative_avoids_cancellation(self):
        self.assertEqual(Activation.TANH(20), 1.0)
        self.assertGreater(Activation.TANH.derivative(20), 0.0)
        self.assertTrue(math.isclose(Activation.TANH.derivative(20),
                                     1.6993417021166355e-17, rel_tol=1e-14))

    def test_relu(self):
        self.assertEqual(Activation.RELU(-3), 0.0)
        self.assertEqual(Activation.RELU(0), 0.0)
        self.assertEqual(Activation.RELU(3), 3.0)
        self.assertEqual(Activation.RELU.derivative(-3), 0.0)
        self.assertEqual(Activation.RELU.derivative(0), 0.0)
        self.assertEqual(Activation.RELU.derivative(3), 1.0)

    def test_relu_zero_convention_not_central_difference(self):
        h = 1e-5
        central = (Activation.RELU(h) - Activation.RELU(-h)) / (2*h)
        self.assertEqual(central, 0.5)
        self.assertEqual(Activation.RELU.derivative(0), 0.0)

    def test_numerical_gradients(self):
        h = 1e-5
        for activation in Activation:
            for z in (-5., -1., -0.1, 0., 0.1, 1., 5.):
                if activation is Activation.RELU and z == 0:
                    continue
                with self.subTest(activation=activation, z=z):
                    numerical = (activation(z + h) - activation(z - h)) / (2*h)
                    self.assertTrue(math.isclose(numerical, activation.derivative(z),
                                                 rel_tol=1e-7, abs_tol=1e-9))

    def test_wrong_types(self):
        for activation in Activation:
            for value in (True, None, "1", 1j):
                for fn in (activation, activation.derivative):
                    with self.subTest(activation=activation, value=value, fn=fn), self.assertRaises(TypeError):
                        fn(value)

    def test_nonfinite(self):
        for activation in Activation:
            for value in (math.inf, -math.inf, math.nan, 10**400):
                for fn in (activation, activation.derivative):
                    with self.subTest(activation=activation, type=type(value)), self.assertRaises(ValueError):
                        fn(value)


if __name__ == "__main__":
    unittest.main()
