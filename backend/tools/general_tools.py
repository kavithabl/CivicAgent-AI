import ast
import operator
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.config import settings
from backend.rag.store import retrieve
from backend.tools.common import domain_api_results

_ALLOWED = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def calculate(expression: str):
    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic expressions are allowed.")
    return visit(ast.parse(expression, mode="eval"))


def current_time():
    return datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()


def search_general_documents(query: str):
    return retrieve("general", query, limit=5)


def search_general_public_data(query: str):
    return domain_api_results("general", query, settings.general_resource_id)


def web_search(query: str):
    if not settings.tavily_api_key:
        return {"available": False, "message": "Web search is not configured. No web search was performed."}
    import requests
    response = requests.post(
        "https://api.tavily.com/search",
        json={"api_key": settings.tavily_api_key, "query": query, "max_results": 5},
        timeout=15,
    )
    response.raise_for_status()
    return {"available": True, "results": response.json().get("results", [])}
