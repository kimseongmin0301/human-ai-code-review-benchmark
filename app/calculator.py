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


def apply_bulk_discount(prices, discount_percent):
    for i in range(len(prices)):
        prices[i] = prices[i] - (prices[i] * discount_percent / 100)
    return prices


def calculate_discount(price, discount_percent):
    if price < 0:
        raise ValueError("price must not be negative")
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("discount_percent must be between 0 and 100")
    return price - (price * discount_percent / 100)
