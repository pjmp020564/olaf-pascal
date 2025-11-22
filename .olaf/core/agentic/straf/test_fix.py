from example_calculator import Calculator

calc = Calculator()
result = calc.power(-4.0, 0.5)
print(f"Result: {result}")
print(f"History: {calc.get_history()}")

history = calc.get_history()
if history:
    print(f"History[0]: {history[0]}")
    if "4.0 ^ 0.5" in history[0]:
        print("SUCCESS: Test would pass - bug behavior is present (negative base converted to positive)")
    else:
        print("FAILURE: Test would fail - history doesn't show expected bug pattern")
else:
    print("FAILURE: No history entry")
