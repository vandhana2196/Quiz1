# SQL helper queries

SELECT_SKILLS_FOR_RESUME = """
SELECT skill FROM primary_skills WHERE resume_id = %s;
"""

INSERT_QUIZ_ITEM = """
INSERT INTO quiz_output
(resume_id, skill, question, option_a, option_b, option_c, option_d, correct_answer, difficulty, attempt_id)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
"""
