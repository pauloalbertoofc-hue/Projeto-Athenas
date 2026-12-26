import math
import unittest

from athenas_zero import Loss


class LossTests(unittest.TestCase):
    def test_half_squared(self):
        self.assertEqual(Loss.HALF_SQUARED(2, 5), 4.5)
        self.assertEqual(Loss.HALF_SQUARED.derivative(2, 5), -3.0)

    def test_squared(self):
        self.assertEqual(Loss.SQUARED(2, 5), 9.0)
        self.assertEqual(Loss.SQUARED.derivative(2, 5), -6.0)

    def test_zero_loss(self):
        for loss in Loss:
            self.assertEqual(loss(5, 5), 0.0)
            self.assertEqual(loss.derivative(5, 5), 0.0)

    def test_symmetry_and_derivative_sign(self):
        for loss in Loss:
            self.assertEqual(loss(-2, 1), loss(1, -2))
            self.assertLess(loss.derivative(-2, 1), 0)
            self.assertGreater(loss.derivative(1, -2), 0)

    def test_difference_finite(self):
        h = 1e-5
        for loss in Loss:
            for prediction in (-5.0, 0.0, 2.0, 5.0):
                estimate = (loss(prediction+h, 2) - loss(prediction-h, 2))/(2*h)
                self.assertTrue(math.isclose(estimate, loss.derivative(prediction, 2),
                                             rel_tol=1e-8, abs_tol=1e-9))

    def test_wrong_type(self):
        for loss in Loss:
            for fn in (loss, loss.derivative):
                for bad in (True, None, "1", 1j):
                    with self.subTest(loss=loss, bad=bad), self.assertRaises(TypeError):
                        fn(bad, 1)
                    with self.assertRaises(TypeError):
                        fn(1, bad)

    def test_nonfinite(self):
        for loss in Loss:
            for fn in (loss, loss.derivative):
                for bad in (math.inf, math.nan, -math.inf, 10**400):
                    with self.assertRaises(ValueError):
                        fn(bad, 1)

    def test_overflow(self):
        with self.assertRaises(OverflowError):
            Loss.SQUARED(1e308, 0)
        with self.assertRaises(OverflowError):
            Loss.HALF_SQUARED(1e308, -1e308)
        with self.assertRaises(OverflowError):
            Loss.SQUARED.derivative(1e308, 0)

    def test_half_squared_scaled_before_product(self):
        self.assertTrue(math.isfinite(Loss.HALF_SQUARED(1.5e154, 0)))
        with self.assertRaises(OverflowError):
            Loss.SQUARED(1.5e154, 0)


if __name__ == "__main__":
    unittest.main()
