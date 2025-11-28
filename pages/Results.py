import streamlit as st
import sys
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from quiz_generator.evaluation import (
    get_questions_for_attempt,
    save_quiz_result
)
from config.gemini_client import generate_content

st.set_page_config(page_title="Quiz Results")

# -----------------------------------
# Access Control
# -----------------------------------
if st.session_state.get("force_results") != True:
    st.error("No quiz attempt found. Please start the quiz again.")
    st.stop()

resume_id = st.session_state.resume_id
attempt_id = st.session_state.attempt_id
answers = st.session_state.answers

if not answers:
    st.error("No answers recorded. Please take the quiz again.")
    st.stop()

st.title("Quiz Results")
st.subheader(f"Resume ID: {resume_id} | Attempt #{attempt_id}")

# -----------------------------------
# Load Questions
# -----------------------------------
questions = get_questions_for_attempt(resume_id, attempt_id)

if not questions:
    st.error("No questions found. Cannot calculate results.")
    st.stop()

# -----------------------------------
# Evaluate Answers
# -----------------------------------
correct = 0
incorrect_skills = {}

for q in questions:
    qid = q["id"]
    correct_ans = q["correct_answer"].strip().lower()

    user_ans = answers.get(qid, "").strip().lower()

    if user_ans == correct_ans:
        correct += 1
    else:
        incorrect_skills[q["skill"]] = incorrect_skills.get(q["skill"], 0) + 1

total_questions = len(questions)
score = round((correct / total_questions) * 100, 2)

weak_skills = list(incorrect_skills.keys())

# -----------------------------------
# Build AI Prompt
# -----------------------------------
improvement_prompt = f"""
You are an expert TECHNICAL trainer.

Weak Skills: {weak_skills}
Score: {score}%

For each skill, give:
- 2–3 exact technical study points
- 1–2 real certifications

Return ONLY JSON:
{{
  "improvement_plan": "- bullet\\n- bullet",
  "recommended_certs": "- cert1\\n- cert2"
}}
"""

# -----------------------------------
# AI Call
# -----------------------------------
try:
    ai_raw = generate_content(improvement_prompt)
    cleaned = ai_raw.replace("```json", "").replace("```", "").strip()

    try:
        ai_json = json.loads(cleaned)
    except:
        import re
        match = re.search(r"(\{.*\})", cleaned, re.S)
        ai_json = json.loads(match.group(1)) if match else {}

    improvement_plan = ai_json.get("improvement_plan", "AI generation failed.")
    certs = ai_json.get("recommended_certs", "AI generation failed.")

except Exception:
    improvement_plan = "AI generation failed."
    certs = "AI generation failed."

# -----------------------------------
# Save Result once
# -----------------------------------
if "results_saved" not in st.session_state:
    try:
        save_quiz_result(
            resume_id,
            attempt_id,
            score,
            json.dumps(weak_skills),
            json.dumps(str(improvement_plan)),
            json.dumps(str(certs))
        )
        st.session_state.results_saved = True
    except Exception as e:
        st.error(f"Failed to save quiz result: {e}")
        st.stop()

# -----------------------------------
# Display Output
# -----------------------------------
st.success(f"Your Score: **{score}%**")

st.write("### Correct Answers")
st.write(f"{correct} out of {total_questions}")

st.write("### Weak Areas")
st.write(", ".join(weak_skills) if weak_skills else "None")

st.write("### Improvement Plan")
st.write(improvement_plan)

st.write("### Recommended Certifications")
st.write(certs)

# -----------------------------------
# Restart Quiz
# -----------------------------------
if st.button("Start New Quiz"):
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    st.switch_page("Home.py")
