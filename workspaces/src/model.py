class CalculatorModel:
    @staticmethod
    def calculate(num1: float, operator: str, num2: float) -> float:
        """
        Performs arithmetic operations.
        Raises ValueError for invalid operators or division by zero.
        """
        if operator == '+':
            return num1 + num2
        elif operator == '-':
            return num1 - num2
        elif operator == '*':
            return num1 * num2
        elif operator == '/':
            if num2 == 0:
                raise ValueError("Division by zero")
            return num1 / num2
        else:
            raise ValueError(f"Invalid operator: {operator}")
