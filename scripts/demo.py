from backend.graph.orchestrator import classify

questions = [
    "How can I apply for a scholarship?",
    "What are the common admission requirements for universities?",
    "Where can I find official entrance exam notices?",
    "How do I check train ticket availability?",
    "What should I know about road safety?",
    "How can I renew my driving licence?",
    "How do I complain about garbage collection?",
    "Where can I find government public services?",
    "How can I register a birth certificate?",
    "Explain object-oriented programming.",
    "What is photosynthesis?",
    "Calculate 25 * (12 + 8).",
]
for q in questions:
    print(f"{classify(q):10} | {q}")
