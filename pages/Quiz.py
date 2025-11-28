import streamlit as st
import sys
import time
from pathlib import Path
import math

# Add root project directory to import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from quiz_generator.evaluation import get_questions_for_attempt

st.set_page_config(page_title="Quiz")

# -----------------------------------
# Safety Check
# -----------------------------------
if "resume_id" not in st.session_state or "attempt_id" not in st.session_state:
    st.error("No quiz in progress. Please start from the Home page.")
    st.stop()

resume_id = st.session_state.resume_id
attempt_id = st.session_state.attempt_id

if "answers" not in st.session_state:
    st.session_state.answers = {}

# -----------------------------------
# Load Questions
# -----------------------------------
questions = get_questions_for_attempt(resume_id, attempt_id)

if not questions:
    st.error("No questions found for this attempt.")
    st.stop()

total_questions = len(questions)
page_size = 5
total_pages = math.ceil(total_questions / page_size)

if "current_page" not in st.session_state:
    st.session_state.current_page = 0

current_page = st.session_state.current_page
start = current_page * page_size
end = start + page_size
page_questions = questions[start:end]

# -----------------------------------
# TIMER CHECK
# -----------------------------------
# -------------------- TIMER CHECK --------------------
if "quiz_end_time" not in st.session_state:
    st.error("Timer not initialized. Please restart quiz.")
    st.stop()

remaining = int(st.session_state.quiz_end_time - time.time())

# Auto-submit when time ends
if remaining <= 0:
    st.warning("⏳ Time is up! Auto-submitting your quiz...")
    st.session_state.auto_submit = True
    st.switch_page("pages/Results.py")
    st.stop()

# Calculate time
minutes = remaining // 60
seconds = remaining % 60

# Flash red when <= 5 seconds
if remaining <= 5:
    st.markdown(
        f"""
        <style>
        @keyframes flash {{
            0%   {{ color: red; }}
            50%  {{ color: #ffffff; }}
            100% {{ color: red; }}
        }}
        .flash-timer {{
            font-size: 28px;
            font-weight: bold;
            animation: flash 0.7s infinite;
        }}
        </style>

        <div class="flash-timer">⏳ {minutes:02d}:{seconds:02d}</div>
        """,
        unsafe_allow_html=True
    )
else:
    st.markdown(f"### ⏳ Time Left: **{minutes:02d}:{seconds:02d}**")


# -----------------------------------
# Title, Header
# -----------------------------------
st.title("Quiz")
st.subheader(f"Resume ID: {resume_id} | Attempt #{attempt_id}")
st.write(f"Showing questions {start + 1} to {min(end, total_questions)}")

# -----------------------------------
# Render Questions
# -----------------------------------
for index, q in enumerate(page_questions):
    qid = q["id"]
    question_number = start + index + 1

    st.write(f"### Q{question_number}. {q['question']}")

    options = {
        "a": q["option_a"],
        "b": q["option_b"],
        "c": q["option_c"],
        "d": q["option_d"]
    }

    st.radio(
        f"Answer for Q{qid}",
        options=list(options.keys()),
        format_func=lambda x: f"{x}) {options[x]}",
        key=f"q_{qid}"
    )

# -----------------------------------
# Save Answers
# -----------------------------------
def save_answers():
    for q in page_questions:
        qid = q["id"]
        sel = st.session_state.get(f"q_{qid}")
        if sel:
            st.session_state.answers[qid] = sel

# -----------------------------------
# Navigation Buttons
# -----------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    if current_page > 0 and st.button("Previous"):
        save_answers()
        st.session_state.current_page -= 1
        st.rerun()

with col2:
    st.write(f"Page {current_page + 1}/{total_pages}")

with col3:
    if current_page < total_pages - 1:
        if st.button("Next"):
            save_answers()
            st.session_state.current_page += 1
            st.rerun()
    else:
        if st.button("Submit Quiz"):
            save_answers()
            st.session_state.force_results = True
            st.switch_page("pages/Results.py")



# ---- Automatic refresh every 1 second for timer ----
time.sleep(1)
st.rerun()

