from fastmcp import FastMCP


def add(a: int, b: int) -> int:
    """将两个整数相加"""
    return a + b


def subtract(a: int, b: int) -> int:
    """从第一个数中减去第二个数"""
    return a - b


def multiply(a: int, b: int) -> int:
    """将两个整数相乘"""
    return a * b


def divide(a: int, b: int) -> float:
    """将第一个数除以第二个数"""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b