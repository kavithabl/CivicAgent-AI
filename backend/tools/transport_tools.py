from backend.tools.common import domain_api_results
from backend.config import settings
from backend.rag.store import retrieve


def search_public_transport(query: str):
    return domain_api_results("transport", query, settings.transport_resource_id)


def search_bus_rail(query: str):
    return {
        "api_results": domain_api_results("transport", query, settings.transport_resource_id),
        "official_sources": ["https://www.indianrail.gov.in/", "https://www.irctc.co.in/"],
        "note": "Live train inventory, PNR and ticket booking are not performed by this assistant.",
    }


def search_traffic_rules(query: str):
    return {
        "api_results": domain_api_results("transport", query, settings.transport_resource_id),
        "official_source": "https://morth.nic.in/",
        "note": "Check current central rules and state-specific implementation with the responsible authority.",
    }


def search_licence_registration(query: str):
    return {
        "api_results": domain_api_results("transport", query, settings.transport_resource_id),
        "official_source": "https://parivahan.gov.in/",
        "note": "This assistant does not access personal driving-licence or vehicle records unless an authorized provider API is configured.",
    }


def search_transport_documents(query: str):
    return retrieve("transport", query, limit=5)
