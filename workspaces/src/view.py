import tkinter as tk
from tkinter import ttk

class CalculatorView:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        
        self.display = tk.Entry(root, width=35, borderwidth=5, font=('Arial', 14))
        self.display.grid(row=0, column=0, columnspan=4, padx=10, pady=10)
        
        self._create_buttons()
        
    def _create_buttons(self):
        buttons = [
            '7', '8', '9', '/',
            '4', '5', '6', '*',
            '1', '2', '3', '-',
            '0', 'C', '=', '+'
        ]
        
        row_val = 1
        col_val = 0
        
        for button in buttons:
            action = lambda x=button: self.controller.handle_button_press(x)
            tk.Button(self.root, text=button, width=5, height=2, command=action).grid(row=row_val, column=col_val, sticky="nsew")
            col_val += 1
            if col_val > 3:
                col_val = 0
                row_val += 1
                
    def set_controller(self, controller):
        self.controller = controller
        
    def update_display(self, content):
        self.display.delete(0, tk.END)
        self.display.insert(0, str(content))
