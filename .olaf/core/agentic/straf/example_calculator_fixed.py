"""
Simple calculator module for testing unit test generation.
"""


class Calculator:
    """A simple calculator class"""
    
    def __init__(self, precision: int = 2):
        """
        Initialize calculator with precision.
        
        Args:
            precision: Number of decimal places for results
        """
        self.precision = precision
        self.history = []
    
    def add(self, a: float, b: float) -> float:
        """Add two numbers"""
        result = round(a + b, self.precision)
        self.history.append(f"{a} + {b} = {result}")
        return result
    
    def subtract(self, a: float, b: float) -> float:
        """Subtract b from a"""
        result = round(a - b, self.precision)
        self.history.append(f"{a} - {b} = {result}")
        return result
    
    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers"""
        result = round(a * b, self.precision)
        self.history.append(f"{a} * {b} = {result}")
        return result
    
    def divide(self, a: float, b: float) -> float:
        """
        Divide a by b.
        
        Args:
            a: Numerator
            b: Denominator
            
        Returns:
            Result of division
            
        Raises:
            ValueError: If b is zero
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        
        result = round(a / b, self.precision)
        self.history.append(f"{a} / {b} = {result}")
        return result
    
    def power(self, base: float, exponent: float) -> float:
        """
        Calculate base raised to exponent.
        
        Args:
            base: The base number
            exponent: The exponent to raise the base to
            
        Returns:
            Result of base raised to exponent
            
        Raises:
            ValueError: If base is negative and exponent is fractional (would result in complex number)
        """
        # Validate: negative base with fractional exponent results in complex numbers
        if base < 0 and exponent != int(exponent):
            raise ValueError(
                f"Cannot raise negative base ({base}) to fractional exponent ({exponent}): "
                "result would be a complex number"
            )
        result = round(base ** exponent, self.precision)
        self.history.append(f"{base} ^ {exponent} = {result}")
        return result
    
    def clear_history(self):
        """Clear calculation history"""
        self.history = []
    
    def get_history(self) -> list:
        """Get calculation history"""
        return self.history.copy()


def validate_number(value: str) -> float:
    """
    Validate and convert string to number.
    
    Args:
        value: String representation of a number
        
    Returns:
        Float value
        
    Raises:
        ValueError: If value is not a valid number
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid number: {value}")


def format_result(result: float, include_sign: bool = False) -> str:
    """
    Format calculation result for display.
    
    Args:
        result: The calculation result
        include_sign: Whether to include + sign for positive numbers
        
    Returns:
        Formatted string representation
    """
    if include_sign and result > 0:
        return f"+{result}"
    return str(result)