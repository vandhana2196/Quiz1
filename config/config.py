from dotenv import load_dotenv
import os

load_dotenv()

DEFAULT_NUM_QUESTIONS = int(os.getenv("DEFAULT_NUM_QUESTIONS", 10))
DEFAULT_DIFFICULTY = os.getenv("DEFAULT_DIFFICULTY", "intermediate")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
