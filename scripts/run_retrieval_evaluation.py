
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.rag.store import retrieve
from backend.graph.orchestrator import classify


TEST_CASES = [
    (
        "education",
        "How can I recover my forgotten OTR number on the National Scholarship Portal?"
    ),
    (
        "transport",
        "What is the procedure to apply for a driving licence in India?"
    ),
    (
        "civic",
        "How can I complain about garbage not being collected in my area?"
    ),
    (
        "general",
        "Explain object-oriented programming with a simple example."
    ),
]

results = []

print("\nCIVICAGENT AI — RAG RETRIEVAL EVALUATION")
print("=" * 65)

for expected_domain, question in TEST_CASES:
    predicted_domain = classify(question)

    try:
        documents = retrieve(expected_domain, question, limit=5)
        error = None
    except Exception as exc:
        documents = []
        error = str(exc)

    count = len(documents) if documents is not None else 0

    print(f"\nDomain: {expected_domain.upper()}")
    print(f"Question: {question}")
    print(f"Selected agent: {predicted_domain}")
    print(f"Retrieved documents: {count}")

    if error:
        print("Retrieval error:", error)

    document_details = []

    for index, doc in enumerate(documents or [], start=1):
        if isinstance(doc, dict):
            source = doc.get("source") or doc.get("path") or doc.get("file", "Unknown")
            score = doc.get("score", doc.get("similarity", "N/A"))
        else:
            source = str(doc)
            score = "N/A"

        print(f"  {index}. {source} | Score: {score}")

        document_details.append({
            "source": str(source),
            "score": str(score)
        })

    results.append({
        "expected_domain": expected_domain,
        "predicted_domain": predicted_domain,
        "routing_passed": predicted_domain == expected_domain,
        "question": question,
        "retrieved_count": count,
        "documents": document_details,
        "error": error
    })

routing_passes = sum(r["routing_passed"] for r in results)
retrieval_passes = sum(r["retrieved_count"] > 0 for r in results)

report_path = ROOT / "data" / "evaluation_datasets" / "retrieval_evaluation.json"
report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(
    json.dumps(results, indent=4),
    encoding="utf-8"
)

print("\n" + "=" * 65)
print(f"Routing: {routing_passes}/{len(results)}")
print(f"Queries with retrieved documents: {retrieval_passes}/{len(results)}")
print("Report saved:", report_path)
