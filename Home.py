import streamlit as st
import sys
from pathlib import Path
import time

# Ensure project root in import path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.append(str(PROJECT_ROOT))

from quiz_generator.attempts import get_next_attempt_id
from quiz_generator.generator import generate_quiz_for_resume

st.set_page_config(page_title="Start Quiz")

st.title("Candidate Quiz Portal")
st.subheader("Start Your Quiz")

# Input fields
resume_id = st.text_input("Enter Resume ID")
difficulty = st.selectbox("Select Difficulty", ["beginner", "intermediate", "expert"])
num_questions = st.number_input("Number of Questions", min_value=1, value=5)

if st.button("Start Quiz"):

    if not resume_id.strip().isdigit():
        st.error("Please enter a valid numeric Resume ID.")
        st.stop()

    resume_id_int = int(resume_id.strip())

    try:
        # NEW ATTEMPT ID
        attempt_id = get_next_attempt_id(resume_id_int)

        # Generate quiz questions
        generate_quiz_for_resume(
            resume_id_int,
            num_questions,
            difficulty,
            attempt_id
        )

        # -------------------------
        # TIMER SETTINGS
        # -------------------------
        if difficulty == "beginner":
            seconds_per_question = 30
        elif difficulty == "intermediate":
            seconds_per_question = 60
        else:
            seconds_per_question = 90

        total_quiz_seconds = seconds_per_question * num_questions

        st.session_state.quiz_end_time = time.time() + total_quiz_seconds
        st.session_state.total_quiz_seconds = total_quiz_seconds

        # -------------------------
        # STORE SESSION VARIABLES
        # -------------------------
        st.session_state.resume_id = resume_id_int
        st.session_state.attempt_id = attempt_id
        st.session_state.num_questions = num_questions
        st.session_state.difficulty = difficulty
        st.session_state.current_page = 0
        st.session_state.answers = {}
        st.session_state.force_results = False  # Reset result-access lock

        st.success(f"Quiz generated successfully for Attempt #{attempt_id}!")

        st.switch_page("pages/Quiz.py")

    except Exception as e:
        st.error(f"Failed to generate quiz: {e}")
