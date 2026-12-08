from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict, total=False):
    question: str
    history: List[Dict[str, str]]
    domain: str
    answer: str
