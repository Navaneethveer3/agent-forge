from src.model import CalculatorModel

class CalculatorController:
    def __init__(self, view):
        self.view = view
        self.model = CalculatorModel()
        self.current_input = ""
        self.operator = None
        self.first_operand = None

    def handle_button_press(self, value):
        if value.isdigit():
            self.current_input += value
            self.view.update_display(self.current_input)
        elif value in ('+', '-', '*', '/'):
            if self.current_input:
                self.first_operand = float(self.current_input)
                self.operator = value
                self.current_input = ""
                self.view.update_display(self.operator)
        elif value == 'C':
            self.current_input = ""
            self.operator = None
            self.first_operand = None
            self.view.update_display("")
        elif value == '=':
            if self.first_operand is not None and self.operator and self.current_input:
                second_operand = float(self.current_input)
                try:
                    result = self.model.calculate(self.first_operand, self.operator, second_operand)
                    self.view.update_display(result)
                    self.current_input = str(result)
                    self.operator = None
                    self.first_operand = None
                except ValueError as e:
                    self.view.update_display(str(e))
                    self.current_input = ""
