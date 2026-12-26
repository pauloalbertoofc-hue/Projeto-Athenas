import math
import unittest
from dataclasses import FrozenInstanceError

from athenas_zero import (
    Activation, BatchGradient, Example, Loss, Neuron, ShapeError,
    TrainingConfig, Vector, batch_gradient, mean_loss, train,
)


def line_data(xs):
    return tuple(Example(Vector([x]), 2*x+1) for x in xs)


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.model = Neuron(Vector([0]), 0, Activation.IDENTITY)
        self.data = line_data((-1, 0, 1))

    def test_example_validation(self):
        with self.assertRaises(TypeError):
            Example([1], 1)
        with self.assertRaises(ValueError):
            Example(Vector([1]), math.nan)
        with self.assertRaises(TypeError):
            Example(Vector([1]), False)

    def test_example_immutable(self):
        example = Example(Vector([1]), 1)
        with self.assertRaises(FrozenInstanceError):
            example.target = 2.0

    def test_config_invalid_epochs(self):
        for value in (0, -1):
            with self.assertRaises(ValueError):
                TrainingConfig(value, 0.1)
        for value in (True, 1.5):
            with self.assertRaises(TypeError):
                TrainingConfig(value, 0.1)

    def test_config_invalid_rates(self):
        for value in (0, -1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                TrainingConfig(1, value)
        with self.assertRaises(TypeError):
            TrainingConfig(1, True)

    def test_invalid_loss(self):
        with self.assertRaises(TypeError):
            TrainingConfig(1, 0.1, "half_squared")
        for fn in (mean_loss, batch_gradient):
            with self.assertRaises(TypeError):
                fn(self.model, self.data, "half_squared")

    def test_invalid_neuron_and_config(self):
        for fn in (mean_loss, batch_gradient):
            with self.assertRaises(TypeError):
                fn(None, self.data)
        with self.assertRaises(TypeError):
            train(self.model, self.data, None)

    def test_empty_dataset(self):
        for fn in (mean_loss, batch_gradient):
            with self.assertRaises(ValueError):
                fn(self.model, [])
        with self.assertRaises(ValueError):
            train(self.model, [], TrainingConfig(1, .1))

    def test_bad_example(self):
        with self.assertRaises(TypeError):
            batch_gradient(self.model, [([0], 1)])

    def test_mixed_dimensions(self):
        data = (self.data[0], Example(Vector([1, 2]), 2))
        for fn in (mean_loss, batch_gradient):
            with self.assertRaises(ShapeError):
                fn(self.model, data)
        with self.assertRaises(ShapeError):
            train(self.model, data, TrainingConfig(1, .1))

    def test_manual_loss(self):
        # Predictions are 0; targets are -1, 1, 3.
        self.assertTrue(math.isclose(mean_loss(self.model, self.data), 11/6))
        self.assertTrue(math.isclose(mean_loss(self.model, self.data, Loss.SQUARED), 11/3))

    def test_manual_gradient(self):
        grad = batch_gradient(self.model, self.data)
        self.assertIsInstance(grad, BatchGradient)
        self.assertTrue(math.isclose(grad.weights.values[0], -4/3))
        self.assertEqual(grad.bias, -1)
        self.assertEqual(grad.mean_loss, mean_loss(self.model, self.data))

    def test_squared_gradient(self):
        half = batch_gradient(self.model, self.data)
        full = batch_gradient(self.model, self.data, Loss.SQUARED)
        self.assertTrue(math.isclose(full.weights.values[0], 2*half.weights.values[0]))
        self.assertEqual(full.bias, 2*half.bias)

    def test_batch_mean_not_sum(self):
        a = batch_gradient(self.model, self.data)
        b = batch_gradient(self.model, self.data * 2)
        self.assertEqual(a, b)

    def test_simultaneous_update(self):
        # One sample x=2, y=5; initially w=b=0, gradients -10 and -5.
        data = [Example(Vector([2]), 5)]
        result = train(self.model, data, TrainingConfig(1, .1))
        self.assertEqual(result.model.weights, Vector([1]))
        self.assertEqual(result.model.bias, .5)
        self.assertEqual(result.loss_history, (12.5, 3.125))

    def test_history_matches_endpoints(self):
        result = train(self.model, self.data, TrainingConfig(10, .1))
        self.assertEqual(len(result.loss_history), 11)
        self.assertEqual(result.loss_history[0], mean_loss(self.model, self.data))
        self.assertEqual(result.loss_history[-1], mean_loss(result.model, self.data))

    def test_generator_consumed_once(self):
        config = TrainingConfig(10, .1)
        expected = train(self.model, self.data, config)
        actual = train(self.model, (row for row in self.data), config)
        self.assertEqual(expected, actual)

    def test_input_model_immutable(self):
        result = train(self.model, self.data, TrainingConfig(10, .1))
        self.assertEqual(self.model.weights, Vector([0]))
        self.assertEqual(self.model.bias, 0)
        self.assertNotEqual(self.model, result.model)
        self.assertEqual(self.model.activation, result.model.activation)

    def test_repeatable_without_randomness(self):
        config = TrainingConfig(50, .1)
        self.assertEqual(train(self.model, self.data, config),
                         train(self.model, self.data, config))

    def test_stationary_point(self):
        exact = Neuron(Vector([2]), 1, Activation.IDENTITY)
        result = train(exact, self.data, TrainingConfig(10, .1))
        self.assertEqual(result.model, exact)
        self.assertTrue(all(value == 0 for value in result.loss_history))

    def test_exact_line_converges_and_predicts_unseen(self):
        training = line_data(range(-3, 4))
        test = line_data((-2.5, -.75, .5, 2.5, 4.5))
        result = train(self.model, training, TrainingConfig(200, .1))
        self.assertLess(abs(result.model.weights.values[0]-2), 1e-6)
        self.assertLess(abs(result.model.bias-1), 1e-6)
        self.assertLess(mean_loss(result.model, test, Loss.SQUARED), 1e-12)
        self.assertTrue(all(y <= x for x, y in zip(result.loss_history, result.loss_history[1:])))

    def test_multifeature_regression(self):
        xs = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        samples = [Example(Vector([a, b]), 2*a-3*b+.5) for a, b in xs]
        n = Neuron(Vector.zeros(2), 0, Activation.IDENTITY)
        result = train(n, samples, TrainingConfig(150, .2))
        self.assertTrue(math.isclose(result.model.weights.values[0], 2, abs_tol=1e-9))
        self.assertTrue(math.isclose(result.model.weights.values[1], -3, abs_tol=1e-9))
        self.assertTrue(math.isclose(result.model.bias, .5, abs_tol=1e-9))

    def test_larger_rate_can_diverge(self):
        result = train(self.model, line_data(range(-3, 4)), TrainingConfig(12, .6))
        self.assertGreater(result.loss_history[-1], result.loss_history[0])

    def test_update_overflow(self):
        sample = Example(Vector([1.0]), 1e100)
        with self.assertRaises(OverflowError):
            train(self.model, (sample,), TrainingConfig(1, 1e308))

    def test_gradients_with_nonlinearity(self):
        data = [Example(Vector([.8, .4]), .2), Example(Vector([-.2, .3]), .9)]
        w = [.6, -.3]
        b = .1
        h = 1e-5
        for activation in Activation:
            for loss in Loss:
                n = Neuron(Vector(w), b, activation)
                grad = batch_gradient(n, data, loss)
                for k in range(2):
                    plus, minus = w.copy(), w.copy()
                    plus[k] += h
                    minus[k] -= h
                    estimate = (mean_loss(Neuron(Vector(plus), b, activation), data, loss)
                                -mean_loss(Neuron(Vector(minus), b, activation), data, loss))/(2*h)
                    with self.subTest(activation=activation, loss=loss, k=k):
                        self.assertTrue(math.isclose(estimate, grad.weights.values[k],
                                                     rel_tol=1e-7, abs_tol=1e-9))
                estimate_b = (mean_loss(Neuron(Vector(w), b+h, activation), data, loss)
                              -mean_loss(Neuron(Vector(w), b-h, activation), data, loss))/(2*h)
                self.assertTrue(math.isclose(estimate_b, grad.bias, rel_tol=1e-7, abs_tol=1e-9))

    def test_inactive_relu_gradient(self):
        model = Neuron(Vector([1]), -2, Activation.RELU)
        sample = Example(Vector([1]), 1)
        grad = batch_gradient(model, [sample])
        self.assertEqual(grad.weights, Vector([0]))
        self.assertEqual(grad.bias, 0)
        self.assertGreater(grad.mean_loss, 0)

    def test_neuron_can_learn_sigmoid_targets(self):
        teacher = Neuron(Vector([1.5]), -.4, Activation.SIGMOID)
        training = [Example(Vector([x]), teacher.forward(Vector([x]))) for x in (-2,-1,0,1,2)]
        initial = Neuron(Vector([0]), 0, Activation.SIGMOID)
        result = train(initial, training, TrainingConfig(500, .5))
        self.assertLess(result.loss_history[-1], result.loss_history[0]/100)
        self.assertLess(abs(result.model.forward(Vector([.5]))-teacher.forward(Vector([.5]))), .02)


if __name__ == "__main__":
    unittest.main()
