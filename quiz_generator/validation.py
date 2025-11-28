import json
from typing import List, Dict

class InvalidGeminiResponse(Exception):
    pass

def validate_parsed_questions(parsed: List[Dict], expected_count: int):
    if not isinstance(parsed, list):
        raise InvalidGeminiResponse("Expected top-level JSON array of questions.")

    if len(parsed) != expected_count:
        raise InvalidGeminiResponse(f"Expected {expected_count} questions but got {len(parsed)}.")

    for idx, q in enumerate(parsed):
        if not isinstance(q, dict):
            raise InvalidGeminiResponse(f"Question at index {idx} is not an object.")
        if "question" not in q or not q["question"]:
            raise InvalidGeminiResponse(f"Missing 'question' at index {idx}.")
        if "options" not in q or not isinstance(q["options"], dict):
            raise InvalidGeminiResponse(f"Missing/invalid 'options' at index {idx}.")
        opts = q["options"]
        if set(opts.keys()) != {"a", "b", "c", "d"}:
            raise InvalidGeminiResponse(f"Options keys must be exactly a,b,c,d at index {idx}.")
        if any(not opts[k] for k in opts):
            raise InvalidGeminiResponse(f"One or more empty options at index {idx}.")
        if "correct_answer" not in q or q["correct_answer"] not in {"a","b","c","d"}:
            raise InvalidGeminiResponse(f"Invalid or missing 'correct_answer' at index {idx}.")
