import hashlib
from typing import List, Dict

def normalize_text(s: str) -> str:
    return " ".join(s.strip().split())

def question_hash(q: str) -> str:
    """
    Simple hash to detect duplicate/near-duplicate questions.
    """
    return hashlib.sha256(normalize_text(q).lower().encode("utf-8")).hexdigest()

def unique_questions(questions: List[Dict]) -> List[Dict]:
    """
    Remove exact or text-duplicate questions based on hash.
    Keeps first occurrence.
    """
    seen = set()
    out = []
    for q in questions:
        h = question_hash(q.get("question", ""))
        if h in seen:
            continue
        seen.add(h)
        out.append(q)
    return out
