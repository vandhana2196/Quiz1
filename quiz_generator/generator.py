import json
import os
import re
from pathlib import Path
from typing import List, Dict

from config.db import get_connection
from database.queries import SELECT_SKILLS_FOR_RESUME, INSERT_QUIZ_ITEM
from config.gemini_client import generate_content
from quiz_generator.utils import normalize_text
from quiz_generator.validation import validate_parsed_questions, InvalidGeminiResponse

# Always locate project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPT_PATH = os.path.join(BASE_DIR, "input_files", "prompt.txt")


# ---------------------------------------------------------
# Load prompt
# ---------------------------------------------------------
def read_prompt() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read().strip()


# ---------------------------------------------------------
# Fetch skills for this resume
# ---------------------------------------------------------
def get_skills(resume_id: int) -> List[str]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT DATABASE()")
        print("Connected to DB:", cur.fetchone())

        cur.execute("SHOW TABLES")
        print("Python sees tables:", cur.fetchall())

        cur.execute(SELECT_SKILLS_FOR_RESUME, (resume_id,))
        rows = cur.fetchall()

        return [r[0] for r in rows]
    finally:
        conn.close()


# ---------------------------------------------------------
# Fetch PREVIOUS QUESTIONS to avoid duplicates
# ---------------------------------------------------------
def get_existing_questions(resume_id: int, skill: str):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT question FROM quiz_output
            WHERE resume_id=%s AND skill=%s
        """, (resume_id, skill))

        rows = cur.fetchall()
        return {row[0].strip().lower() for row in rows}

    finally:
        conn.close()


# ---------------------------------------------------------
# FIX BROKEN JSON FROM GEMINI
# ---------------------------------------------------------
def fix_broken_json(raw: str) -> str:
    """
    Cleans common Gemini JSON mistakes:
    - Removes `json},`
    - Ensures options object closes before correct_answer
    """

    # Remove “json},”
    raw = raw.replace("json},", "},")

    # Fix missing } before "correct_answer"
    raw = re.sub(
        r'("options"\s*:\s*\{[^}]+)(\s*"correct_answer")',
        r'\1}\n\2',
        raw,
        flags=re.S,
    )

    return raw


# ---------------------------------------------------------
# CALL GEMINI FOR A SKILL
# ---------------------------------------------------------
def call_gemini_for_skill(skill: str, num_questions: int, difficulty: str, old_questions: set) -> List[Dict]:

    base_prompt = read_prompt()

    avoid_block = "\n".join(f"- {q}" for q in old_questions) if old_questions else "None"

    appended = f"""
Skill: {skill}
Number of questions: {num_questions}
Difficulty: {difficulty}

Avoid these previously asked questions:
{avoid_block}

Return ONLY a JSON ARRAY of question objects.
DO NOT add text, comments, or code fences.
"""

    full_prompt = base_prompt + appended

    raw = generate_content(full_prompt)
    raw = fix_broken_json(raw)  # 🔥 Apply JSON repair

    print("\n========= RAW FIXED GEMINI OUTPUT =========")
    print(raw)
    print("===========================================\n")

    # Try direct JSON
    try:
        parsed = json.loads(raw)
    except:
        # Extract first JSON array
        match = re.search(r"(\[.*\])", raw, re.S)
        if not match:
            raise InvalidGeminiResponse("Could not find JSON array.")

        parsed = json.loads(match.group(1))

    # ---------------------------------------------------------
    # Normalize option keys
    # ---------------------------------------------------------
    for q in parsed:

        # Normalize question
        q["question"] = normalize_text(q["question"])

        # Fix option keys
        original = q.get("options", {})
        clean = {}

        for k, v in original.items():
            kk = k.strip().lower()

            if kk in ["a", "option_a", "(a)", "1"]:
                clean["a"] = normalize_text(v)
            elif kk in ["b", "option_b", "(b)", "2"]:
                clean["b"] = normalize_text(v)
            elif kk in ["c", "option_c", "(c)", "3"]:
                clean["c"] = normalize_text(v)
            elif kk in ["d", "option_d", "(d)", "4"]:
                clean["d"] = normalize_text(v)

        # Ensure missing keys have default text
        for letter in ["a", "b", "c", "d"]:
            clean.setdefault(letter, f"Option {letter.upper()}")

        q["options"] = clean

        # Normalize correct answer
        ca = q.get("correct_answer", "").strip().lower()
        if ")" in ca:
            ca = ca.split(")")[0].strip()
        q["correct_answer"] = ca

    # Validate question count
    validate_parsed_questions(parsed, num_questions)

    # ---------------------------------------------------------
    # Remove duplicates
    # ---------------------------------------------------------
    final_list = []
    for q in parsed:
        norm_q = q["question"].strip().lower()
        if norm_q not in old_questions:
            final_list.append(q)

    if len(final_list) != num_questions:
        raise InvalidGeminiResponse(
            "Not enough NEW questions. Gemini repeated old ones."
        )

    return final_list


# ---------------------------------------------------------
# INSERT QUESTIONS INTO quiz_output
# ---------------------------------------------------------
def insert_quiz_items(resume_id, skill, questions, difficulty, attempt_id):

    conn = get_connection()
    try:
        cur = conn.cursor()

        for q in questions:
            opts = q["options"]
            params = (
                resume_id,
                skill,
                q["question"],
                opts["a"],
                opts["b"],
                opts["c"],
                opts["d"],
                q["correct_answer"],
                difficulty,
                attempt_id
            )

            cur.execute(INSERT_QUIZ_ITEM, params)

        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------
# MAIN QUIZ GENERATOR
# ---------------------------------------------------------
def generate_quiz_for_resume(resume_id, num_questions, difficulty, attempt_id):
    """
    Generate TOTAL 'num_questions' questions distributed across skills.
    Example:
        skills = ["Python", "SQL", "Docker"]
        num_questions = 5

        Order:
            Q1 → Python
            Q2 → SQL
            Q3 → Docker
            Q4 → Python
            Q5 → SQL
    """
    skills = get_skills(resume_id)
    if not skills:
        raise ValueError(f"No skills found for resume_id={resume_id}")

    skill_count = len(skills)
    generated_questions = 0
    skill_index = 0  # used for round-robin

    while generated_questions < num_questions:

        # Pick skill in round-robin order
        skill = skills[skill_index]
        skill_index = (skill_index + 1) % skill_count

        # Fetch previous questions for this skill (avoid duplicates)
        old_questions = get_existing_questions(resume_id, skill)

        # CALL GEMINI FOR ONLY 1 QUESTION
        questions = call_gemini_for_skill(
            skill=skill,
            num_questions=1,        # 🔥 Only one question each loop
            difficulty=difficulty,
            old_questions=old_questions
        )

        # Insert this one question
        insert_quiz_items(
            resume_id,
            skill,
            questions,
            difficulty,
            attempt_id
        )

        generated_questions += 1
        print(f"Inserted question {generated_questions}/{num_questions} for skill {skill}")
