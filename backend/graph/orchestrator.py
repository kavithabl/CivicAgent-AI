
import re

from langgraph.graph import StateGraph, END

from backend.graph.state import AgentState
from backend.agents import (
    education_agent,
    transport_agent,
    civic_agent,
    general_agent,
)


def _matches(question: str, keywords: tuple) -> bool:
    """Match complete words or phrases, not accidental substrings."""
    for keyword in keywords:
        pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
        if re.search(pattern, question):
            return True
    return False


def classify(question: str) -> str:
    """Rule-based router with public-service intent priorities."""
    q = question.lower()

    education_specific = (
        "scholarship", "nsp", "national scholarship",
        "one time registration", "otr", "admission",
        "university", "college", "school", "student",
        "education", "exam", "jee", "neet", "cuet",
        "ugc", "aicte", "fee reimbursement",
        "hall ticket", "marksheet", "degree certificate",
        "education policy", "education scheme",
    )

    transport_specific = (
        "driving licence", "driving license",
        "learner licence", "learner license",
        "vehicle registration", "rc book", "parivahan",
        "bus", "train", "railway", "irctc", "metro",
        "transport", "traffic", "challan",
        "road safety", "bus pass", "train ticket",
    )

    civic_specific = (
        "udid", "unique disability id",
        "disability certificate", "persons with disabilities",
        "person with disability", "divyangjan",
        "disability pension", "disability benefits",
        "assistive device", "adip scheme",
        "disability reservation", "cpgrams",
        "public grievance", "grievance", "complaint",
        "garbage", "waste collection", "municipal",
        "municipality", "water supply", "sanitation",
        "property tax", "birth certificate",
        "death certificate", "street light", "drainage",
        "pothole", "government scheme", "civic service",
        "ration card", "e-district",
    )

    disability_education = _matches(q, (
        "disability scholarship",
        "scholarship for disabled",
        "scholarship for students with disabilities",
        "education for persons with disabilities",
    ))

    if disability_education or _matches(q, education_specific):
        return "education"

    if _matches(q, transport_specific):
        return "transport"

    if _matches(q, civic_specific):
        return "civic"

    return "general"


def _node(domain: str):
    def run(state: AgentState):
        agents = {
            "education": education_agent,
            "transport": transport_agent,
            "civic": civic_agent,
            "general": general_agent,
        }

        result = agents[domain].run(
            state["question"],
            state.get("history", [])
        )

        return {"domain": domain, "answer": result}

    return run


def build_graph():
    graph = StateGraph(AgentState)

    domains = ("education", "transport", "civic", "general")

    for domain in domains:
        graph.add_node(domain, _node(domain))

    graph.set_conditional_entry_point(
        lambda state: classify(state["question"]),
        {domain: domain for domain in domains},
    )

    for domain in domains:
        graph.add_edge(domain, END)

    return graph.compile()


app_graph = build_graph()


def ask(question: str, history=None):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    return app_graph.invoke({
        "question": question.strip(),
        "history": history or [],
    })
