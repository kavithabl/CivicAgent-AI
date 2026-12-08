from backend.tools.common import domain_api_results
from backend.config import settings
from backend.rag.store import retrieve


def search_scholarships(query: str):
    return {
        "tool": "scholarship_lookup",
        "api_results": domain_api_results("education", query, settings.education_resource_id),
        "official_sources": [
            "https://scholarships.gov.in/",
            "https://www.education.gov.in/",
            "https://www.ugc.gov.in/",
            "https://www.aicte-india.org/",
            "https://www.myscheme.gov.in/",
        ],
        "note": "No eligibility decision or application submission is performed. Verify scheme-specific rules on the official portal.",
    }


def search_otr_help(query: str):
    return {
        "tool": "nsp_otr_help",
        "official_source": "https://scholarships.gov.in/",
        "query": query,
        "note": "Use the current OTR recovery options and instructions on the official National Scholarship Portal.",
    }


def search_colleges(query: str):
    return {
        "tool": "college_information",
        "api_results": domain_api_results("education", query, settings.education_resource_id),
        "official_sources": ["https://www.ugc.gov.in/", "https://www.aicte-india.org/"],
    }


def search_education_schemes(query: str):
    return {
        "tool": "education_schemes",
        "api_results": domain_api_results("education", query, settings.education_resource_id),
        "official_sources": ["https://www.education.gov.in/", "https://www.myscheme.gov.in/"],
    }


def search_exams(query: str):
    return {
        "tool": "exam_information",
        "official_sources": [
            "https://www.nta.ac.in/",
            "https://jeemain.nta.nic.in/",
            "https://exams.nta.ac.in/",
        ],
        "query": query,
        "note": "No live exam date, result, admit-card or application-status API is queried unless a provider endpoint is configured.",
    }


def search_education_documents(query: str):
    return {"tool": "education_document_search", "results": retrieve("education", query, limit=5)}
