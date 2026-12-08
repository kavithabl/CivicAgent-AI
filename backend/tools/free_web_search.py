
"""Free, keyless web search using DDGS with fallback backends."""

from ddgs import DDGS

import time


DOMAIN_HINTS = {
    "education": "India official education scholarships NSP UGC AICTE site:gov.in",
    "transport": "India official transport driving licence Parivahan railway site:gov.in",
    "civic": "India official government welfare schemes UDID public services site:gov.in",
    "general": "India government official public information site:gov.in",
}

BACKENDS = ["auto", "html", "lite"]


def search_web(question: str, domain: str = "general", max_results: int = 5):
    query = f"{question} {DOMAIN_HINTS.get(domain, DOMAIN_HINTS['general'])}"
    errors = []

    for backend in BACKENDS:
        try:
            with DDGS(timeout=15) as ddgs:
                results = ddgs.text(
                    query,
                    max_results=max_results,
                    backend=backend,
                )

            cleaned = []

            for item in results or []:
                url = str(item.get("href", "")).strip()
                title = str(item.get("title", "")).strip()
                snippet = str(item.get("body", "")).strip()

                if url and (url.startswith("https://") or url.startswith("http://")):
                    cleaned.append({
                        "title": title[:300],
                        "snippet": snippet[:1200],
                        "url": url[:1000],
                    })

            if cleaned:
                return {
                    "available": True,
                    "provider": f"DDGS ({backend})",
                    "results": cleaned,
                }

            errors.append(f"{backend}: no results")

        except Exception as exc:
            errors.append(f"{backend}: {type(exc).__name__}")

        time.sleep(1)

    return {
        "available": False,
        "provider": "DDGS free web search",
        "results": [],
        "message": "All search attempts failed: " + "; ".join(errors),
    }
