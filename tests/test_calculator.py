import pytest

from app.calculator import add, subtract, multiply, divide, calculate_discount


def test_add():
    assert add(2, 3) == 5
    assert add(-2, 3) == 1
    assert add(0, 0) == 0


def test_subtract():
    assert subtract(5, 3) == 2
    assert subtract(3, 5) == -2
    assert subtract(0, 0) == 0


def test_multiply():
    assert multiply(2, 3) == 6
    assert multiply(-2, 3) == -6
    assert multiply(0, 5) == 0


def test_divide():
    assert divide(6, 3) == 2
    assert divide(-6, 3) == -2
    assert divide(1, 3) == pytest.approx(0.3333333333333333)


def test_divide_by_zero_raises():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(1, 0)


def test_calculate_discount_normal():
    assert calculate_discount(100, 10) == 90
    assert calculate_discount(200, 50) == 100
    assert calculate_discount(100, 0) == 100
    assert calculate_discount(100, 100) == 0


def test_calculate_discount_rounds_to_two_decimals():
    assert calculate_discount(10, 100 / 3) == 6.67


def test_calculate_discount_negative_price_raises():
    with pytest.raises(ValueError):
        calculate_discount(-1, 10)


def test_calculate_discount_negative_percent_raises():
    with pytest.raises(ValueError):
        calculate_discount(100, -1)


def test_calculate_discount_percent_over_100_raises():
    with pytest.raises(ValueError):
        calculate_discount(100, 101)
