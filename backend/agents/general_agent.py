from backend.tools.free_web_search import search_web

import re

from backend.agents.base import answer
from backend.tools.general_tools import (
    calculate, current_time, search_general_documents,
    search_general_public_data, web_search
)


def run(question, history=None):
    extra = {
        "live_web_search": search_web(question, "general"),
        "general_documents": search_general_documents(question),
        "general_public_data": search_general_public_data(question),
        "time_utility": current_time(),
    }
    q = question.lower()

    if any(term in q for term in ("calculate", "what is", "compute")):
        match = re.search(r"(?<![A-Za-z])[-+]?\\d+(?:\\.\\d+)?(?:\\s*[+*/%-]\\s*[-+]?\\d+(?:\\.\\d+)?)+(?![A-Za-z])", question)
        if match:
            try:
                extra["calculator_tool"] = {"expression": match.group(0), "result": calculate(match.group(0))}
            except (ValueError, ZeroDivisionError, OverflowError) as exc:
                extra["calculator_tool"] = {"error": str(exc)}

    if any(word in q for word in ("latest", "current", "today", "recent", "news", "search the web")):
        try:
            extra["web_search"] = web_search(question)
        except Exception as exc:
            extra["web_search"] = {"available": False, "message": str(exc)}

    return answer("general", question, history, extra)
