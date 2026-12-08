
import json
import re
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from backend.config import settings


DOMAINS = ("education", "transport", "civic", "general")
MODEL_NAME = "all-MiniLM-L6-v2"
_model = None

SUPPORTED_FILES = {".txt", ".md", ".pdf"}


def get_embedding_model():
    global _model

    if _model is None:
        print(f"Loading embedding model: {MODEL_NAME}")
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def create_embedding(text):
    model = get_embedding_model()
    vector = model.encode(text, normalize_embeddings=True)
    return vector.tolist()


def _chunks(text, size=900, overlap=120):
    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return []

    output = []
    start = 0

    while start < len(text):
        end = min(len(text), start + size)
        output.append(text[start:end])

        if end == len(text):
            break

        start = max(start + 1, end - overlap)

    return output


def _files():
    """Find supported knowledge-base files, excluding README placeholders."""
    for domain in DOMAINS:
        folder = settings.data_dir / domain
        folder.mkdir(parents=True, exist_ok=True)

        for path in folder.rglob("*"):
            if (
                path.is_file()
                and path.suffix.lower() in SUPPORTED_FILES
                and path.name.lower() not in {
                    "readme.md",
                    "readme.txt",
                    "readme.pdf"
                }
            ):
                yield domain, path


def load_documents():
    """Read documents and create searchable text chunks."""
    from pypdf import PdfReader

    records = []

    for domain, path in _files():
        try:
            if path.suffix.lower() == ".pdf":
                text = "\n".join(
                    page.extract_text() or ""
                    for page in PdfReader(str(path)).pages
                )
            else:
                text = path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

            for index, chunk in enumerate(_chunks(text)):
                records.append({
                    "domain": domain,
                    "source": str(
                        path.relative_to(settings.data_dir)
                    ),
                    "chunk": index,
                    "text": chunk
                })

        except Exception as exc:
            print(f"Skipping {path}: {exc}")

    settings.storage_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = settings.storage_dir / "documents.json"

    output_file.write_text(
        json.dumps(records, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    # Remove old embedding cache after re-indexing.
    cache_file = settings.storage_dir / "embedding_cache.json"

    if cache_file.exists():
        cache_file.unlink()

    print(f"Indexed {len(records)} document chunks.")
    return len(records)


def _cosine(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)



def retrieve(domain, query, limit=4):
    """Retrieve relevant chunks while filtering weak matches."""

    MIN_SIMILARITY = 0.30

    documents_file = settings.storage_dir / "documents.json"

    if not documents_file.exists():
        load_documents()

    try:
        records = json.loads(
            documents_file.read_text(encoding="utf-8")
        )
    except Exception as exc:
        print(f"Could not read document index: {exc}")
        return []

    records = [
        record for record in records
        if record.get("domain") == domain
        and Path(record.get("source", "")).name.lower()
        not in {"readme.md", "readme.txt", "readme.pdf"}
    ]

    if not records:
        return []

    # Remove common words before checking keyword relevance.
    stopwords = {
        "the", "is", "are", "a", "an", "and", "or", "of",
        "to", "in", "for", "with", "on", "what", "how",
        "why", "when", "where", "explain", "describe",
        "tell", "me", "about", "please", "can", "you",
        "give", "show", "simple", "example"
    }

    query_terms = {
        word for word in re.findall(r"\w+", query.lower())
        if len(word) > 2 and word not in stopwords
    }

    def has_keyword_match(text):
        document_terms = set(
            re.findall(r"\w+", text.lower())
        )
        return bool(query_terms & document_terms)

    cache_file = settings.storage_dir / "embedding_cache.json"

    try:
        if cache_file.exists():
            cache = json.loads(
                cache_file.read_text(encoding="utf-8")
            )
        else:
            cache = {}

        query_vector = create_embedding(query)
        scored = []

        for record in records:
            cache_key = (
                f"{MODEL_NAME}:"
                f"{record['source']}:"
                f"{record['chunk']}"
            )

            if cache_key not in cache:
                cache[cache_key] = create_embedding(
                    record["text"]
                )

            score = _cosine(
                query_vector,
                cache[cache_key]
            )

            # Require both semantic similarity and keyword relevance.
            if (
                score >= MIN_SIMILARITY
                and has_keyword_match(record["text"])
            ):
                scored.append((score, record))

        cache_file.write_text(
            json.dumps(cache),
            encoding="utf-8"
        )

        ranked = sorted(
            scored,
            key=lambda item: item[0],
            reverse=True
        )

        return [
            record for score, record in ranked[:limit]
        ]

    except Exception as exc:
        print(f"Embedding retrieval failed: {exc}")

        # Safe lexical fallback: do not return unrelated documents.
        scored = []

        for record in records:
            document_terms = set(
                re.findall(r"\w+", record["text"].lower())
            )

            overlap = query_terms & document_terms

            if overlap:
                score = len(overlap) / max(1, len(query_terms))
                scored.append((score, record))

        ranked = sorted(
            scored,
            key=lambda item: item[0],
            reverse=True
        )

        return [
            record for score, record in ranked[:limit]
        ]
