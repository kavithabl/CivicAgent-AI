import time
from google import genai
from google.genai import types
from backend.config import settings

_client = None

def client():
    global _client
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client

def generate(prompt: str, system_instruction: str = "") -> str:
    last_error = None
    for attempt in range(settings.gemini_max_retries):
        try:
            response = client().models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction or None,
                    temperature=0.3,
                ),
            )
            return response.text or "I could not generate a response. Please rephrase."
        except Exception as exc:
            last_error = exc
            if attempt + 1 < settings.gemini_max_retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Gemini request failed: {last_error}")
