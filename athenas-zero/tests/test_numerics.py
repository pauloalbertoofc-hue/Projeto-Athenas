import math
import random
import unittest
from dataclasses import FrozenInstanceError
from fractions import Fraction

from athenas_zero import Matrix, ShapeError, Vector, __version__


class VectorTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "0.2.40")

    def test_construct_and_size(self):
        v = Vector(x for x in [1, 2, 3])
        self.assertEqual(v.size, 3)
        self.assertEqual(v.values, (1.0, 2.0, 3.0))

    def test_copies_mutable_input(self):
        source = [1, 2]
        v = Vector(source)
        source[0] = 9
        self.assertEqual(v.values, (1.0, 2.0))

    def test_immutable(self):
        v = Vector([1, 2])
        with self.assertRaises(FrozenInstanceError):
            v.values = (9.0, 2.0)

    def test_real_fraction(self):
        self.assertEqual(Vector([Fraction(1, 2)]).values, (0.5,))

    def test_empty(self):
        with self.assertRaises(ShapeError):
            Vector([])

    def test_bad_types(self):
        for bad in (True, "2", 1j, None):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                Vector([bad])

    def test_nonfinite(self):
        for bad in (math.inf, -math.inf, math.nan, 10**400):
            with self.subTest(bad=type(bad)), self.assertRaises(ValueError):
                Vector([bad])

    def test_zero_vector(self):
        self.assertEqual(Vector.zeros(3), Vector([0, 0, 0]))

    def test_invalid_zero_dimension(self):
        for bad in (0, -1):
            with self.subTest(bad=bad), self.assertRaises(ShapeError):
                Vector.zeros(bad)
        for bad in (True, 1.2):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                Vector.zeros(bad)

    def test_add(self):
        self.assertEqual(Vector([1, 2]).add(Vector([3, 4])), Vector([4, 6]))

    def test_subtract(self):
        self.assertEqual(Vector([1, 2]).subtract(Vector([3, 4])), Vector([-2, -2]))

    def test_scale(self):
        self.assertEqual(Vector([2, -3]).scale(-2), Vector([-4, 6]))

    def test_scale_invalid(self):
        for bad in ("2", True):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                Vector([1]).scale(bad)
        with self.assertRaises(ValueError):
            Vector([1]).scale(math.nan)

    def test_dot(self):
        self.assertEqual(Vector([1, 2]).dot(Vector([3, 4])), 11)

    def test_dot_cancellation(self):
        self.assertEqual(Vector([1e16, 1, -1e16]).dot(Vector([1, 1, 1])), 1)

    def test_norm(self):
        self.assertEqual(Vector([3, 4]).norm(), 5)
        self.assertEqual(Vector.zeros(2).norm(), 0)

    def test_norm_large_finite(self):
        self.assertTrue(math.isclose(Vector([1e308, 1e308]).norm(), math.sqrt(2)*1e308))

    def test_dimension_mismatch(self):
        a, b = Vector([1]), Vector([1, 2])
        for method in (a.add, a.subtract, a.dot):
            with self.subTest(method=method.__name__), self.assertRaises(ShapeError):
                method(b)

    def test_wrong_operand(self):
        for method in (Vector([1]).add, Vector([1]).subtract, Vector([1]).dot):
            with self.subTest(method=method.__name__), self.assertRaises(TypeError):
                method([1])

    def test_overflow(self):
        for op in (lambda: Vector([1e308]).scale(2),
                   lambda: Vector([1e308]).add(Vector([1e308])),
                   lambda: Vector([1e308]).dot(Vector([2])),
                   lambda: Vector([1.7e308, 1.7e308]).norm()):
            with self.assertRaises(OverflowError):
                op()

    def test_approximate_float(self):
        self.assertTrue(math.isclose(Vector([0.1]).add(Vector([0.2])).values[0], 0.3,
                                     rel_tol=1e-12, abs_tol=1e-15))

    def test_random_dot_symmetry_and_distributivity(self):
        rng = random.Random(2026)
        for _ in range(100):
            a, b, c = (Vector(rng.randint(-10, 10) for _ in range(6)) for _ in range(3))
            self.assertEqual(a.dot(b), b.dot(a))
            self.assertEqual(a.dot(b.add(c)), a.dot(b)+a.dot(c))


class MatrixTests(unittest.TestCase):
    def test_construct_and_shape(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(a.shape, (2, 3))
        self.assertEqual(a.rows, ((1., 2., 3.), (4., 5., 6.)))

    def test_copies_nested_input(self):
        source = [[1, 2]]
        a = Matrix(source)
        source[0][0] = 99
        self.assertEqual(a.rows, ((1.0, 2.0),))

    def test_immutable(self):
        a = Matrix([[1]])
        with self.assertRaises(FrozenInstanceError):
            a.rows = ((0.0,),)

    def test_invalid_shape(self):
        for bad in ([], [[]], [[1, 2], [3]], [[1], []]):
            with self.subTest(bad=bad), self.assertRaises(ShapeError):
                Matrix(bad)

    def test_invalid_values(self):
        with self.assertRaises(TypeError):
            Matrix([[False]])
        with self.assertRaises(ValueError):
            Matrix([[math.nan]])

    def test_zeros(self):
        self.assertEqual(Matrix.zeros(2, 3), Matrix([[0, 0, 0], [0, 0, 0]]))

    def test_identity(self):
        self.assertEqual(Matrix.identity(3), Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]]))

    def test_invalid_factory_dimensions(self):
        for op in (lambda: Matrix.zeros(0, 2), lambda: Matrix.zeros(2, -1),
                   lambda: Matrix.identity(-1)):
            with self.assertRaises(ShapeError):
                op()
        for op in (lambda: Matrix.zeros(True, 2), lambda: Matrix.identity(2.5)):
            with self.assertRaises(TypeError):
                op()

    def test_add_subtract(self):
        a, b = Matrix([[1, 2], [3, 4]]), Matrix([[2, 4], [6, 8]])
        self.assertEqual(a.add(b), Matrix([[3, 6], [9, 12]]))
        self.assertEqual(b.subtract(a), a)

    def test_scale(self):
        self.assertEqual(Matrix([[1, -2]]).scale(3), Matrix([[3, -6]]))

    def test_transpose_non_square(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(a.transpose(), Matrix([[1, 4], [2, 5], [3, 6]]))
        self.assertEqual(a.transpose().transpose(), a)

    def test_transpose_single_row_and_col(self):
        a = Matrix([[1, 2, 3]])
        self.assertEqual(a.transpose().shape, (3, 1))
        self.assertEqual(a.transpose().transpose(), a)

    def test_matvec(self):
        self.assertEqual(Matrix([[1, 2], [3, 4]]).matvec(Vector([2, 1])), Vector([4, 10]))

    def test_rectangular_matmul(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        b = Matrix([[7, 8], [9, 10], [11, 12]])
        self.assertEqual(a.matmul(b), Matrix([[58, 64], [139, 154]]))
        self.assertEqual(a.matmul(b).shape, (2, 2))

    def test_scalar_shaped_product(self):
        self.assertEqual(Matrix([[1, 2]]).matmul(Matrix([[3], [4]])), Matrix([[11]]))

    def test_identity_products(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(Matrix.identity(2).matmul(a), a)
        self.assertEqual(a.matmul(Matrix.identity(3)), a)

    def test_zero_products(self):
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(a.matmul(Matrix.zeros(3, 4)), Matrix.zeros(2, 4))
        self.assertEqual(a.matvec(Vector.zeros(3)), Vector.zeros(2))

    def test_dimension_mismatch(self):
        a = Matrix([[1, 2]])
        for method in (a.add, a.subtract, a.matmul):
            with self.subTest(method=method.__name__), self.assertRaises(ShapeError):
                method(Matrix([[1]]))
        with self.assertRaises(ShapeError):
            a.matvec(Vector([1]))

    def test_wrong_operand(self):
        a = Matrix([[1]])
        for method in (a.add, a.subtract, a.matmul, a.matvec):
            with self.subTest(method=method.__name__), self.assertRaises(TypeError):
                method([[1]])

    def test_overflow(self):
        with self.assertRaises(OverflowError):
            Matrix([[1e308]]).matmul(Matrix([[2]]))
        with self.assertRaises(OverflowError):
            Matrix([[1e308]]).scale(2)

    def test_random_associativity_with_small_integers(self):
        rng = random.Random(2026)
        for _ in range(50):
            a = Matrix([[rng.randint(-4, 4) for _ in range(3)] for _ in range(2)])
            b = Matrix([[rng.randint(-4, 4) for _ in range(4)] for _ in range(3)])
            c = Matrix([[rng.randint(-4, 4) for _ in range(2)] for _ in range(4)])
            self.assertEqual(a.matmul(b).matmul(c), a.matmul(b.matmul(c)))
            self.assertEqual(a.matmul(b).transpose(), b.transpose().matmul(a.transpose()))


if __name__ == "__main__":
    unittest.main()
