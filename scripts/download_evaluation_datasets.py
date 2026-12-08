
import json
import requests
from pathlib import Path

OUTPUT = Path("data/evaluation_datasets")
OUTPUT.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({"User-Agent": "CivicAgent-AI/1.0"})

results = {}

def save_jsonl(name, rows):
    path = OUTPUT / f"{name}.jsonl"

    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    results[name] = len(rows)
    print(f"SUCCESS: {name}: {len(rows)} records")


def download_hf_sample(name, repo, config, split, limit):
    print(f"\nDownloading {name}...")

    url = "https://datasets-server.huggingface.co/rows"

    response = session.get(
        url,
        params={
            "dataset": repo,
            "config": config,
            "split": split,
            "offset": 0,
            "length": limit
        },
        timeout=90
    )
    response.raise_for_status()

    data = response.json()
    rows = [item["row"] for item in data["rows"]]

    if not rows:
        raise RuntimeError("No records returned")

    save_jsonl(name, rows)


# 1. MultiWOZ 2.2
print("\n[1/4] MultiWOZ 2.2")

try:
    url = (
        "https://raw.githubusercontent.com/"
        "budzianowski/multiwoz/master/data/"
        "MultiWOZ_2.2/dev/dialogues_001.json"
    )

    response = session.get(url, timeout=120)
    response.raise_for_status()

    dialogues = response.json()
    save_jsonl("multiwoz_2.2", dialogues[:30])

except Exception as e:
    results["multiwoz_2.2"] = 0
    print("FAILED MultiWOZ:", e)


# 2. HotpotQA
try:
    print("\n[2/4] HotpotQA")

    download_hf_sample(
        "hotpotqa",
        "hotpotqa/hotpot_qa",
        "distractor",
        "validation",
        30
    )

except Exception as e:
    results["hotpotqa"] = 0
    print("FAILED HotpotQA:", e)


# 3. XQuAD Hindi
try:
    print("\n[3/4] XQuAD Hindi")

    download_hf_sample(
        "xquad_hindi",
        "google/xquad",
        "xquad.hi",
        "validation",
        100
    )

except Exception as e:
    results["xquad_hindi"] = 0
    print("FAILED XQuAD:", e)


# 4. SQuAD 2.0
try:
    print("\n[4/4] SQuAD 2.0")

    download_hf_sample(
        "squad_v2",
        "rajpurkar/squad_v2",
        "plain_text",
        "validation",
        100
    )

except Exception as e:
    results["squad_v2"] = 0
    print("FAILED SQuAD:", e)


manifest = {
    "purpose": "CivicAgent AI evaluation",
    "datasets": results,
    "note": "Evaluation samples only, not government-service knowledge."
}

with (OUTPUT / "dataset_manifest.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(manifest, f, indent=4)

print("\n========== FINAL SUMMARY ==========")

for name, count in results.items():
    print(f"{name}: {count} records")

print("\nFolder:", OUTPUT.resolve())
