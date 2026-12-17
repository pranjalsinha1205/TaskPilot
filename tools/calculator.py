def calculate(operation: str, a: float, b: float) -> float:
    """
    Perform an arithmetic operation on two numbers.
    Supported operations: add, subtract, multiply, divide
    """
    if not isinstance(a, (float, int)):
            raise TypeError("Please provide a numerical value")
    if not isinstance(b, (float, int)):
            raise TypeError("Please provide a numerical value")

    match (operation):
        case "add":
            return a + b
        case "subtract":
            return a - b
        case "multiply":
            return a * b
        case "divide":
            if b == 0:
                raise ValueError("Cannot divide by zero")
            return a / b 
    
    raise ValueError("Unsupported operation")