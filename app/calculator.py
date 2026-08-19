def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def calculate_discount(price, discount_fraction):
    if price < 0:
        raise ValueError("price must not be negative")
    if discount_fraction < 0 or discount_fraction > 1:
        raise ValueError("discount_fraction must be between 0 and 1")
    return price - (price * discount_fraction)
