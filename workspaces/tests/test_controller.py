import unittest
import sys
import os
sys.path.append(os.getcwd())
from unittest.mock import MagicMock
from src.controller import CalculatorController

class TestCalculatorController(unittest.TestCase):
    def setUp(self):
        self.mock_view = MagicMock()
        self.controller = CalculatorController(self.mock_view)

    def test_add_interaction(self):
        self.controller.handle_button_press('1')
        self.controller.handle_button_press('+')
        self.controller.handle_button_press('2')
        self.controller.handle_button_press('=')
        self.mock_view.update_display.assert_called_with('3.0')

    def test_divide_by_zero_interaction(self):
        self.controller.handle_button_press('5')
        self.controller.handle_button_press('/')
        self.controller.handle_button_press('0')
        self.controller.handle_button_press('=')
        self.mock_view.update_display.assert_called_with('Division by zero')

if __name__ == '__main__':
    unittest.main()