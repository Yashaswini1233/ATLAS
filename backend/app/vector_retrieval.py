"""Small dependency-free vector retriever for ATLAS's curated knowledge base.

The project deliberately keeps trusted documents small in this milestone.  We
represent each document as a normalized weighted term vector and use cosine
similarity for retrieval.  This gives the RAG layer a real vector-search step
without forcing users to download a large local embedding model.  The Gemini
generation layer remains optional and receives only the retrieved evidence.
"""

from collections import Counter
from math import sqrt
import re

from .knowledge import KNOWLEDGE


TOKEN = re.compile(r"[a-z0-9]+")
ALIASES = {
    "earnings": "profit income",
    "sales": "revenue",
    "cashflow": "cash flow",
    "ownership": "stock share",
    "valuation": "value price earnings",
    "volatile": "risk volatility",
    "filings": "sec 10-k 10-q annual report",
}


def _vector(text: str) -> Counter[str]:
    normalized = text.lower()
    for word, expansion in ALIASES.items():
        if word in normalized:
            normalized += " " + expansion
    return Counter(TOKEN.findall(normalized))


def _cosine(left: Counter[str], right: Counter[str]) -> float:
    if not left or not right:
        return 0.0
    dot = sum(value * right.get(term, 0) for term, value in left.items())
    left_norm = sqrt(sum(value * value for value in left.values()))
    right_norm = sqrt(sum(value * value for value in right.values()))
    return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0


DOCUMENT_VECTORS = [
    _vector(f"{item['title']} {item['tags']} {item['text']}") for item in KNOWLEDGE
]


def retrieve_knowledge(query: str, top_k: int = 2) -> list[dict]:
    query_vector = _vector(query)
    scored = [
        (_cosine(query_vector, document_vector), index)
        for index, document_vector in enumerate(DOCUMENT_VECTORS)
    ]
    scored.sort(reverse=True)
    return [KNOWLEDGE[index] for score, index in scored[:top_k] if score > 0]

