from backend.tools.free_web_search import search_web

from backend.agents.base import answer
from backend.tools import transport_tools as tools


def run(question, history=None):
    q = question.lower()
    tool_results = {
        "live_web_search": search_web(question, "transport"),
        "transport_documents": tools.search_transport_documents(question),
        "transport_public_api": tools.search_public_transport(question),
    }

    if any(term in q for term in ("driving licence", "driving license", "learner licence", "vehicle registration", "rc book", "parivahan")):
        tool_results["licence_registration_tool"] = tools.search_licence_registration(question)
    if any(term in q for term in ("traffic rule", "traffic fine", "challan", "road safety", "helmet", "seat belt", "speed limit", "morth")):
        tool_results["traffic_rules_tool"] = tools.search_traffic_rules(question)
    if any(term in q for term in ("bus", "train", "railway", "irctc", "metro", "public transport", "bus pass")):
        tool_results["bus_rail_information_tool"] = tools.search_bus_rail(question)

    return answer("transport", question, history, tool_results)
