import tkinter as tk
from src.view import CalculatorView
from src.controller import CalculatorController

def main():
    root = tk.Tk()
    view = CalculatorView(root)
    controller = CalculatorController(view)
    view.set_controller(controller)
    root.mainloop()

if __name__ == "__main__":
    main()
