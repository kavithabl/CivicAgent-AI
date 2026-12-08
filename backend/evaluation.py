import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data/evaluation_datasets")


def load_jsonl(filename):
    path = DATA_DIR / filename
    if not path.exists():
        return []

    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def evaluate_datasets():
    results = {}

    # HotpotQA: multi-hop reasoning dataset
    hotpot = load_jsonl("hotpotqa.jsonl")
    results["hotpotqa"] = {
        "records": len(hotpot),
        "questions": sum(bool(x.get("question")) for x in hotpot),
        "answers": sum(bool(x.get("answer")) for x in hotpot),
        "supporting_evidence": sum(bool(x.get("supporting_facts")) for x in hotpot),
        "purpose": "Multi-hop reasoning and evidence evaluation"
    }

    # MultiWOZ: multi-turn dialogue dataset
    multiwoz = load_jsonl("multiwoz_2.2.jsonl")
    results["multiwoz_2.2"] = {
        "records": len(multiwoz),
        "dialogues": len(multiwoz),
        "turns": sum(len(x.get("turns", [])) for x in multiwoz),
        "services": dict(Counter(
            service
            for x in multiwoz
            for service in x.get("services", [])
        )),
        "purpose": "Conversation continuity and dialogue evaluation"
    }

    # SQuAD 2.0: answerability evaluation
    squad = load_jsonl("squad_v2.jsonl")
    results["squad_v2"] = {
        "records": len(squad),
        "questions": sum(bool(x.get("question")) for x in squad),
        "answerable": sum(bool(x.get("answers", {}).get("text", [])) for x in squad),
        "unanswerable": sum(not bool(x.get("answers", {}).get("text", [])) for x in squad),
        "purpose": "Answerability and abstention evaluation"
    }

    # XQuAD Hindi: multilingual evaluation
    xquad = load_jsonl("xquad_hindi.jsonl")
    results["xquad_hindi"] = {
        "records": len(xquad),
        "questions": sum(bool(x.get("question")) for x in xquad),
        "contexts": sum(bool(x.get("context")) for x in xquad),
        "answers": sum(bool(x.get("answers", {}).get("text", [])) for x in xquad),
        "purpose": "Hindi question-answering evaluation"
    }

    print("\nCIVICAGENT AI — DATASET EVALUATION REPORT")
    print("=" * 48)

    total = 0
    for name, data in results.items():
        total += data["records"]
        print(f"\n{name.upper()}")
        for key, value in data.items():
            print(f"{key}: {value}")

    print("\n" + "=" * 48)
    print("TOTAL RECORDS:", total)
    print("Evaluation data is separate from government RAG knowledge.")

    output = Path("data/evaluation_datasets/evaluation_report.json")
    output.write_text(json.dumps(results, indent=4, ensure_ascii=False), encoding="utf-8")
    print("Report saved:", output)


if __name__ == "__main__":
    evaluate_datasets()
