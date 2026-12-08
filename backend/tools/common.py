from urllib.parse import urlparse
import requests

from backend.config import settings

DATA_GOV_URL = "https://api.data.gov.in/resource/{resource_id}"


def _safe_endpoint(url):
    """Accept only explicit HTTP(S) API endpoints configured by the project owner."""
    parsed = urlparse(url or "")
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def search_data_gov(query: str, resource_id: str):
    if not settings.data_gov_in_api_key or not resource_id:
        return {
            "available": False,
            "kind": "data.gov.in",
            "message": "Not configured: a free data.gov.in API key and this dataset's resource ID are required. The agent will use its official-document knowledge base instead."
        }
    try:
        response = requests.get(
            DATA_GOV_URL.format(resource_id=resource_id),
            params={
                "api-key": settings.data_gov_in_api_key,
                "format": "json",
                "limit": 10,
                "filters[search]": query,
            },
            timeout=12,
        )
        response.raise_for_status()
        payload = response.json()
        return {
            "available": True,
            "kind": "data.gov.in",
            "source": "https://data.gov.in/",
            "records": payload.get("records", []),
            "record_count": len(payload.get("records", [])),
        }
    except (requests.RequestException, ValueError) as exc:
        return {"available": False, "kind": "data.gov.in", "message": f"Dataset API request failed: {exc}"}


def call_configured_public_api(domain: str, query: str):
    """
    Call a user-configured domain REST API. This is deliberately opt-in:
    API Setu does not expose one universal endpoint; each provider API has
    its own URL, authentication and request contract.
    """
    url = getattr(settings, f"{domain}_api_url", "")
    key = getattr(settings, f"{domain}_api_key", "")
    if not url:
        return {
            "available": False,
            "kind": "configured_rest_api",
            "message": f"No {domain} REST endpoint configured. Use official-document RAG fallback.",
        }
    if not _safe_endpoint(url):
        return {"available": False, "kind": "configured_rest_api", "message": "Configured API URL must be a valid HTTP(S) URL."}
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    try:
        response = requests.get(
            url,
            params={settings.api_query_parameter: query},
            headers=headers,
            timeout=12,
        )
        response.raise_for_status()
        try:
            data = response.json()
        except ValueError:
            data = response.text[:12000]
        return {
            "available": True,
            "kind": "configured_rest_api",
            "endpoint": url,
            "data": data,
        }
    except requests.RequestException as exc:
        return {"available": False, "kind": "configured_rest_api", "message": f"Configured API request failed: {exc}"}


def domain_api_results(domain: str, query: str, resource_id: str = ""):
    """Try configured provider API and Data.gov.in; unavailable sources are explicit."""
    configured = call_configured_public_api(domain, query)
    dataset = search_data_gov(query, resource_id)
    return {
        "configured_api": configured,
        "data_gov_in": dataset,
        "fallback": "Use the agent's official-document RAG results for any unavailable API.",
    }
