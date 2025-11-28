# quiz_generator/attempts.py

from config.db import get_connection


def get_next_attempt_id(resume_id: int) -> int:
    """
    Returns correct next attempt_id by checking BOTH quiz_results and quiz_output.
    Ensures no duplicate attempt numbers across modules.
    """

    conn = get_connection()
    try:
        cur = conn.cursor()

        # 1. Highest attempt in quiz_results
        cur.execute("""
            SELECT COALESCE(MAX(attempt_id), 0)
            FROM quiz_results
            WHERE resume_id = %s
        """, (resume_id,))
        res_attempt = cur.fetchone()[0]

        # 2. Highest attempt in quiz_output
        cur.execute("""
            SELECT COALESCE(MAX(attempt_id), 0)
            FROM quiz_output
            WHERE resume_id = %s
        """, (resume_id,))
        out_attempt = cur.fetchone()[0]

        # 3. Take the larger one, then +1
        last_attempt = max(res_attempt, out_attempt)

        return last_attempt + 1

    finally:
        conn.close()

