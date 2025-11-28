import os
import json
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Try to import the modern google-genai client first, fallback to older generative ai if needed.
try:
    # Modern unified Google GenAI SDK style (recommended)
    from google import genai
    client = genai.Client()  # picks up GEMINI_API_KEY from env automatically if set
    def generate_content(prompt: str, model: str = GEMINI_MODEL):
        resp = client.models.generate_content(model=model, contents=prompt)
        # response produces text blocks, join or access .text
        # resp may be an object with `.text` attr or `.output[0].content`.
        try:
            return getattr(resp, "text", None) or json.dumps(resp)
        except Exception:
            return str(resp)
except Exception:
    try:
        # Fallback to legacy google.generativeai package (older naming)
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        def generate_content(prompt: str, model: str = GEMINI_MODEL):
            resp = genai.generate_text(model=model, prompt=prompt)
            # many legacy responses contain 'candidates' or 'text'
            if isinstance(resp, dict) and resp.get("candidates"):
                return resp["candidates"][0].get("content", resp)
            return getattr(resp, "text", str(resp))
    except Exception as e:
        raise ImportError(
            "No compatible Gemini/GenAI client found. Install 'google-genai' or the older "
            "'google-generativeai' package and make sure GEMINI_API_KEY is set."
        )
