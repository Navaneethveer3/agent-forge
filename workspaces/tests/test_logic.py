import unittest
import sys
import os
sys.path.append(os.getcwd())
from src.model import CalculatorModel

class TestCalculatorModel(unittest.TestCase):
    def setUp(self):
        self.model = CalculatorModel()

    def test_add(self):
        self.assertEqual(self.model.calculate(1, '+', 2), 3)

    def test_subtract(self):
        self.assertEqual(self.model.calculate(5, '-', 3), 2)

    def test_multiply(self):
        self.assertEqual(self.model.calculate(2, '*', 3), 6)

    def test_divide(self):
        self.assertEqual(self.model.calculate(6, '/', 2), 3.0)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            self.model.calculate(1, '/', 0)

if __name__ == '__main__':
    unittest.main()