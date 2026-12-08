
from backend.tools.free_web_search import search_web
from backend.agents.base import answer
from backend.tools import education_tools as tools


def run(question, history=None):
    q = question.lower()

    tool_results = {}

    # 1. Always retrieve relevant local education documents.
    tool_results["education_documents"] = (
        tools.search_education_documents(question)
    )

    # 2. Search the web for current education information.
    tool_results["live_web_search"] = search_web(
        question,
        "education"
    )

    # 3. OTR and registration assistance.
    otr_keywords = [
        "otr",
        "one time registration",
        "forgot otr",
        "registration number",
        "scholarship login",
    ]

    if any(word in q for word in otr_keywords):
        tool_results["otr_help"] = tools.search_otr_help(
            question
        )

    # 4. Scholarship information.
    scholarship_keywords = [
        "scholarship",
        "nsp",
        "national scholarship",
        "financial assistance",
        "eligibility",
        "scholarship amount",
    ]

    if any(word in q for word in scholarship_keywords):
        tool_results["scholarship_lookup"] = (
            tools.search_scholarships(question)
        )

    # 5. Examination information.
    exam_keywords = [
        "exam",
        "entrance",
        "jee",
        "neet",
        "cuet",
        "admit card",
        "exam result",
    ]

    if any(word in q for word in exam_keywords):
        tool_results["exam_information"] = tools.search_exams(
            question
        )

    # 6. College and university information.
    college_keywords = [
        "college",
        "university",
        "institution",
        "ugc",
        "aicte",
    ]

    if any(word in q for word in college_keywords):
        tool_results["college_information"] = (
            tools.search_colleges(question)
        )

    # 7. Education scheme/public API discovery.
    # Run only for questions related to schemes or benefits.
    scheme_keywords = [
        "scheme",
        "government benefit",
        "financial assistance",
        "education benefit",
        "student benefit",
    ]

    if any(word in q for word in scheme_keywords):
        tool_results["education_public_api"] = (
            tools.search_education_schemes(question)
        )

    # 8. Generate and verify the final answer.
    return answer(
        "education",
        question,
        history,
        tool_results
    )
