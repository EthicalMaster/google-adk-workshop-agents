"""Isolated, safe basic-arithmetic evaluator."""
from __future__ import annotations
import ast
import operator

_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def safe_arithmetic(expression: str) -> int | float:
    """Evaluate basic arithmetic without calling eval or permitting code execution."""
    if not expression or len(expression) > 120:
        raise ValueError("Expression must have 1 to 120 characters.")
    tree = ast.parse(expression, mode="eval")
    nodes = list(ast.walk(tree))
    if len(nodes) > 50:
        raise ValueError("Expression is too complex.")

    def visit(node: ast.AST, depth: int = 0) -> int | float:
        if depth > 15:
            raise ValueError("Expression is too deeply nested.")
        if isinstance(node, ast.Expression):
            return visit(node.body, depth + 1)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if abs(node.value) > 1e12:
                raise ValueError("Numbers must be at most one trillion in magnitude.")
            return node.value
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            result = _UNARY[type(node.op)](visit(node.operand, depth + 1))
        elif isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
            a, b = visit(node.left, depth + 1), visit(node.right, depth + 1)
            result = _BINARY[type(node.op)](a, b)
        else:
            raise ValueError("Only basic arithmetic (+, -, *, /, // and %) is supported.")
        if abs(result) > 1e12:
            raise ValueError("Result is too large.")
        return result

    return visit(tree)


