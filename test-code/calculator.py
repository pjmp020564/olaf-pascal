"""
Simple calculator module for testing STRAF code review
"""

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def divide(a, b):
    # Bug: No check for division by zero
    return a / b

def multiply(a, b):
    result = a * b
    return result

class Calculator:
    def __init__(self):
        self.history = []
    
    # Missing docstring
    def calculate(self, operation, a, b):
        if operation == "add":
            result = add(a, b)
        elif operation == "subtract":
            result = subtract(a, b)
        elif operation == "multiply":
            result = multiply(a, b)
        elif operation == "divide":
            result = divide(a, b)
        else:
            raise ValueError("Unknown operation")
        
        self.history.append((operation, a, b, result))
        return result
    
    def get_history(self):
        return self.history

if __name__ == "__main__":
    calc = Calculator()
    print(calc.calculate("add", 5, 3))
    print(calc.calculate("divide", 10, 0))  # This will crash
