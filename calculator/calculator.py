import tkinter as tk
from tkinter import messagebox

# Safe evaluation (only basic arithmetic)
def safe_eval(expr):
    try:
        # Replace division sign for Python
        expr = expr.replace("÷", "/").replace("×", "*")
        result = eval(expr, {"__builtins__": None}, {})
        return result
    except ZeroDivisionError:
        raise ZeroDivisionError("Division by zero")
    except Exception:
        raise ValueError("Invalid Expression")

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Basic Calculator")
        self.geometry("300x400")
        self.resizable(False, False)

        # Entry field
        self.expr_var = tk.StringVar()
        entry = tk.Entry(self, textvariable=self.expr_var, font=("Arial", 18), bd=10, relief="ridge", justify="right")
        entry.pack(fill="both", ipadx=8, ipady=8, pady=10)

        # Buttons
        btns = [
            ("7", "8", "9", "÷"),
            ("4", "5", "6", "×"),
            ("1", "2", "3", "-"),
            ("0", ".", "=", "+"),
        ]

        for row in btns:
            frame = tk.Frame(self)
            frame.pack(expand=True, fill="both")
            for btn in row:
                b = tk.Button(frame, text=btn, font=("Arial", 16), relief="ridge", height=2,
                              command=lambda x=btn: self._on_button(x))
                b.pack(side="left", expand=True, fill="both")

        # Clear button
        clear_btn = tk.Button(self, text="C", font=("Arial", 16), bg="red", fg="white", height=2,
                              command=lambda: self.expr_var.set(""))
        clear_btn.pack(expand=True, fill="both")

    def _on_button(self, char):
        if char == "=":
            try:
                result = safe_eval(self.expr_var.get())
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                self.expr_var.set(str(result))
            except ZeroDivisionError:
                messagebox.showerror("Error", "Division by zero")
            except Exception:
                messagebox.showerror("Error", "Invalid Expression")
        else:
            self.expr_var.set(self.expr_var.get() + char)

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
