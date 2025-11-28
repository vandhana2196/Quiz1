import sys
from pathlib import Path

# Ensure root is in import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from config.db import get_connection



def save_quiz_result(resume_id, attempt_id, score, weak_skills, improvement, certs):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO quiz_results 
            (resume_id, attempt_id, score, weak_skills, improvement_plan, recommended_certs)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (resume_id, attempt_id, score, weak_skills, improvement, certs))
        conn.commit()
    finally:
        conn.close()

def get_questions_for_attempt(resume_id: int, attempt_id: int):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT id, skill, question,
                   option_a, option_b, option_c, option_d,
                   correct_answer
            FROM quiz_output
            WHERE resume_id = %s AND attempt_id = %s
            ORDER BY id
        """, (resume_id, attempt_id))
        return cur.fetchall()
    finally:
        conn.close()

