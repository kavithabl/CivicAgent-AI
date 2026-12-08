import pytest
from backend.tools.general_tools import calculate

def test_calculator():
    assert calculate("2 + 3 * 4") == 14

def test_calculator_rejects_code():
    with pytest.raises(ValueError):
        calculate("__import__('os').system('echo unsafe')")
