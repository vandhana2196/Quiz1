import argparse
from config.config import DEFAULT_NUM_QUESTIONS, DEFAULT_DIFFICULTY
from quiz_generator.attempts import get_next_attempt_id
from quiz_generator.generator import generate_quiz_for_resume


def main():
    parser = argparse.ArgumentParser(description="Quiz Generator Module 1")
    parser.add_argument("--resume_id", type=int, required=True, help="Resume ID to generate quizzes for")
    parser.add_argument("--num_questions", type=int, default=DEFAULT_NUM_QUESTIONS, help="Number of questions per skill")
    parser.add_argument("--difficulty", type=str, default=DEFAULT_DIFFICULTY, choices=["beginner","intermediate","expert"])
    args = parser.parse_args()

    resume_id = args.resume_id
    num_questions = args.num_questions
    difficulty = args.difficulty

    try:
        attempt_id = get_next_attempt_id(resume_id)

        generate_quiz_for_resume(
            resume_id,
            num_questions,
            difficulty,
            attempt_id
        )

        print("Quiz generation complete.")
    except Exception as e:
        print(f"Error during quiz generation: {e}")

if __name__ == "__main__":
    main()
