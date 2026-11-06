import importlib.util
from pathlib import Path
import pytest

spec = importlib.util.spec_from_file_location("safe_arithmetic_testmodule", Path(__file__).resolve().parents[1] / "personal_ai_assistant" / "arithmetic.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
safe_arithmetic = module.safe_arithmetic


def test_basic_percent():
    assert safe_arithmetic("12500 * 18 / 100") == 2250
    assert safe_arithmetic("(50 + 25) / 3") == 25
    assert safe_arithmetic("-10 + 2") == -8


@pytest.mark.parametrize("expression", [
    "2 ** 10000000", "__import__('os').system('echo bad')",
    "[1, 2, 3]", "(2).__class__", "999999999999999999 * 99999999",
    "3.5e25", "1/0", "2<<5", "1 and 1",
])
def test_unsafe_expressions_rejected(expression):
    with pytest.raises((ValueError, SyntaxError, ZeroDivisionError)):
        safe_arithmetic(expression)
