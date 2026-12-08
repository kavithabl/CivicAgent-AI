
import requests
from backend.config import settings


def generate(prompt: str, system_instruction: str = "") -> str:
    """Generate a response using the local Ollama model."""

    url = f"{settings.ollama_base_url}/api/chat"

    messages = []

    if system_instruction:
        messages.append({
            "role": "system",
            "content": system_instruction
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    payload = {
        "model": settings.ollama_model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.3
        }
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=settings.ollama_timeout
        )
        response.raise_for_status()

        result = response.json()
        return result["message"]["content"].strip()

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running."
        )
    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Ollama request timed out. Try again."
        )
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Ollama request failed: {exc}")
    except (KeyError, ValueError) as exc:
        raise RuntimeError(f"Unexpected Ollama response: {exc}")
