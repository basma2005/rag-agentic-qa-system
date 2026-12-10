import ast
import operator

from langchain_core.tools import tool

_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPS:
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Expression non autorisée")


@tool
def calculator(expression: str) -> str:
    """Effectue un calcul arithmétique sécurisé (+, -, *, /, **).
    Utilise cet outil pour tout calcul numérique demandé par l'utilisateur."""
    try:
        tree = ast.parse(expression, mode="eval")
        return f"Résultat : {_safe_eval(tree.body)}"
    except Exception as e:
        return f"Erreur de calcul : {e}"