import json
from pathlib import Path

folder = Path("data/evaluation_datasets")

print("DATASET MANIFEST")
print((folder / "dataset_manifest.json").read_text(encoding="utf-8"))

print("\nDATASET DETAILS")
for file in sorted(folder.glob("*.jsonl")):
    with file.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    print(f"\n{file.name}")
    print("Records:", len(rows))
    if rows:
        print("Fields:", list(rows[0].keys()))
