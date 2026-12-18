import unittest
import sys
import os
sys.path.append(os.getcwd())
from unittest.mock import MagicMock
from src.controller import CalculatorController

class TestCalculatorChaining(unittest.TestCase):
    def setUp(self):
        self.mock_view = MagicMock()
        self.controller = CalculatorController(self.mock_view)

    def test_chaining(self):
        self.controller.handle_button_press('1')
        self.controller.handle_button_press('+')
        self.controller.handle_button_press('2')
        self.controller.handle_button_press('+') # Should trigger calculation of 1+2=3
        self.controller.handle_button_press('3')
        self.controller.handle_button_press('=')
        # If it doesn't chain, it might be 2+3=5 or similar
        # Let's see what happens
        self.mock_view.update_display.assert_called_with('6.0')

if __name__ == '__main__':
    unittest.main()