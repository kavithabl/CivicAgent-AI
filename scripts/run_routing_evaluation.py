import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pathlib import Path
from backend.graph.orchestrator import classify

TEST_CASES = [
    # Education
    ("How can I apply for a national scholarship?", "education"),
    ("How do I recover my OTR number?", "education"),
    ("When will the NEET admit card be released?", "education"),
    ("What is the UGC scholarship scheme?", "education"),

    # Transport
    ("How can I apply for a driving licence?", "transport"),
    ("How do I check my vehicle registration?", "transport"),
    ("How can I book an IRCTC train ticket?", "transport"),
    ("Where can I pay my traffic challan?", "transport"),

    # Civic
    ("How do I register a public grievance?", "civic"),
    ("How can I get a UDID card?", "civic"),
    ("How do I complain about garbage collection?", "civic"),
    ("How can I apply for a birth certificate?", "civic"),

    # General
    ("Explain the difference between AI and machine learning.", "general"),
    ("What is cloud computing?", "general"),
    ("Explain object-oriented programming.", "general"),
    ("What are the advantages of renewable energy?", "general"),
]

correct = 0
details = []

for question, expected in TEST_CASES:
    predicted = classify(question)
    passed = predicted == expected
    correct += int(passed)

    details.append({
        "question": question,
        "expected": expected,
        "predicted": predicted,
        "passed": passed
    })

total = len(TEST_CASES)
accuracy = correct / total * 100

print("\nCIVICAGENT AI — ROUTING EVALUATION")
print("=" * 55)

for item in details:
    status = "PASS" if item["passed"] else "FAIL"
    print(f"\n[{status}] {item['question']}")
    print(f"Expected: {item['expected']} | Predicted: {item['predicted']}")

print("\n" + "=" * 55)
print(f"Correct routes: {correct}/{total}")
print(f"Routing accuracy: {accuracy:.2f}%")

output = Path("data/evaluation_datasets/routing_evaluation.json")
output.write_text(
    json.dumps({
        "total": total,
        "correct": correct,
        "accuracy_percent": accuracy,
        "details": details
    }, indent=4),
    encoding="utf-8"
)

print("Report saved:", output)
