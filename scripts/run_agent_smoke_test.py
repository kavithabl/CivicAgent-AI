
import sys
import re
import time
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.graph.orchestrator import ask

question = "Explain object-oriented programming with a simple example."

print("CIVICAGENT AI — END-TO-END TEST")
print("Question:", question)
print("Qwen review setting:", os.getenv("CIVICAGENT_ENABLE_QWEN_REVIEW", "true"))
print("Calling existing agent pipeline...")

start = time.time()

try:
    result = ask(question)
    domain = result.get("domain", "unknown")
    answer = result.get("answer", "")

    print("\nSelected agent:", domain)
    print("Answer generated:", bool(answer))

    if isinstance(answer, str):
        print("Answer length:", len(answer), "characters")

        citations = re.findall(
            r"\[(?:Source|Web)\s+\d+(?:\s*,\s*(?:Source|Web)\s+\d+)*\]",
            answer,
            re.IGNORECASE
        )
        print("Citations found:", len(citations))

        print("\nVerification status:")
        if "Verification: Skipped in fast evaluation mode" in answer:
            print("Qwen review SKIPPED — fast evaluation mode")
        elif "Verification: Local Qwen evidence review completed" in answer:
            print("Qwen review COMPLETED")
        elif "Verification: Local Qwen review was unavailable" in answer:
            print("Qwen review UNAVAILABLE")
        else:
            print("Verification status not identified")

        print("\nANSWER PREVIEW")
        print(answer[:1500])

        print("\nFINAL VERIFICATION MESSAGE")
        print(answer[-400:])

    print("\nElapsed time:", round(time.time() - start, 2), "seconds")

except Exception as exc:
    print("\nTEST FAILED:", type(exc).__name__, str(exc))
    print("Elapsed time:", round(time.time() - start, 2), "seconds")
