from backend.tools.free_web_search import search_web

import re


from backend.agents.base import answer
from backend.tools import civic_tools as tools


def _city_from_question(question):
    match = re.search(r"\b(?:in|at|near)\s+([A-Za-z][A-Za-z .'-]{1,35}?)(?=\s+(?:for|about|regarding|when|if|because|with|and|to)\b|[?.!,]|$)", question, re.I)
    if match:
        candidate = match.group(1).strip()
        if candidate.lower() not in {"my area", "my city", "here", "india"}:
            return candidate
    return None


def run(question, history=None):
    q = question.lower()

    municipal_keywords = (
        "garbage", "waste collection", "sanitation", "drainage",
        "street light", "municipality", "municipal complaint",
        "local civic", "road damage", "pothole", "sewage"
    )
    is_municipal = any(term in q for term in municipal_keywords)
    city = _city_from_question(question)

    if is_municipal and not city:
        return (
            "Municipal complaint procedures vary by city. "
            "Which city or municipality should I check?"
        )

    if is_municipal and city:
        return (
            f"For a municipal complaint in {city}, the correct channel depends "
            "on the local municipal corporation or authority. The current "
            "knowledge base does not contain a verified city-specific portal "
            "or procedure for this request. Check the official municipal "
            "website or verified helpline, include the exact locality and "
            "supporting details, and keep any acknowledgement number. "
            "CPGRAMS is not a substitute for a local municipal complaint channel."
        )

    # UDID/disability-benefit questions use official portal references and the
    # local civic RAG corpus. Avoid calling unrelated generic datasets: they
    # are not UDID APIs and can add several sequential network timeouts.
    disability_terms = (
        "udid", "unique disability id", "disability certificate",
        "persons with disabilities", "person with disability", "divyangjan",
        "disability pension", "disability benefits", "assistive device",
        "adip scheme"
    )
    if any(term in q for term in disability_terms):
        tool_results = {
            "live_web_search": search_web(question, "civic"),
            "tool": "udid_official_source_guidance",
            "live_udid_api_queried": False,
            "official_sources": [
                "https://swavlambancard.gov.in/",
                "https://swavlambancard.gov.in/faqs",
                "https://depwd.gov.in/",
                "https://www.myscheme.gov.in/",
            ],
            "note": (
                "No dedicated UDID API is configured in this project. "
                "Use relevant indexed official UDID/DEPwD documents if present; "
                "otherwise clearly state that scheme-specific details need "
                "confirmation from the official portal."
            ),
        }
        return answer("civic", question, history, tool_results)

    # Call only the tool relevant to the question. Previously this agent called
    # three domain API wrappers for every question, each making sequential
    # requests even when the question was unrelated to those datasets.
    tool_results = {
        "official_sources": ["https://services.india.gov.in/"],
        "live_web_search": search_web(question, "civic"),
    }

    if any(term in q for term in ("scheme", "benefit", "pension", "subsidy", "welfare")):
        tool_results["government_schemes"] = tools.search_government_schemes(question)

    if any(term in q for term in ("grievance", "complaint", "cpgrams", "public grievance")):
        tool_results["grievance_information"] = tools.search_grievances(question)

    if any(term in q for term in ("public service", "certificate", "apply online", "service portal")):
        tool_results["public_services"] = {
            "official_source": "https://services.india.gov.in/",
            "note": "This portal provides information about government services; this assistant does not submit applications."
        }

    return answer("civic", question, history, tool_results)
