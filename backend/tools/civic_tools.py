from backend.tools.common import domain_api_results
from backend.config import settings
from backend.rag.store import retrieve


def search_government_schemes(query: str):
    return {
        "tool": "government_schemes",
        "api_results": domain_api_results("civic", query, settings.civic_resource_id),
        "official_sources": [
            "https://www.myscheme.gov.in/",
            "https://www.india.gov.in/",
            "https://services.india.gov.in/",
            "https://depwd.gov.in/",
            "https://swavlambancard.gov.in/",
        ],
    }


def search_public_services(query: str):
    return {
        "tool": "public_services",
        "api_results": domain_api_results("civic", query, settings.civic_resource_id),
        "official_source": "https://services.india.gov.in/",
        "query": query,
        "note": "National Government Services Portal is a service-information directory; no application is submitted by this tool.",
    }


def search_municipal_services(query: str):
    return {
        "tool": "municipal_services",
        "available": False,
        "query": query,
        "note": "Municipal systems are city-specific. A configured city/provider API or official city documents are needed; do not assume one national municipal API exists.",
    }


def search_grievances(query: str):
    return {
        "tool": "grievance_information",
        "api_results": domain_api_results("civic", query, settings.civic_resource_id),
        "official_source": "https://pgportal.gov.in/",
        "query": query,
        "features": ["Lodge eligible public grievances", "Track a grievance using its registration ID", "Submit an appeal when eligible"],
        "note": "This tool provides guidance only. It does not submit or track an actual complaint. CPGRAMS is not a substitute for local municipal complaint channels.",
    }


def search_civic_documents(query: str):
    documents = retrieve("civic", query, limit=6)
    return {"tool": "civic_document_search", "results": documents, "result_count": len(documents)}
