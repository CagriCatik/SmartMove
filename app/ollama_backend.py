import httpx
import asyncio
from pathlib import Path

OLLAMA_API_URL = "http://localhost:11434/api/chat"

BASE_DIR = Path(__file__).parent
TEMPLATE_PATH = BASE_DIR / "prompt_template.txt"

with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
    _PROMPT_TEMPLATE = f.read()

async def classify_file(filename: str, model: str = "llama3") -> str:
    """
    Send a classification prompt to the Ollama API, using an external template.
    The template file must contain a placeholder {filename}.
    """
    # Safely inject the filename into the template
    prompt = _PROMPT_TEMPLATE.format(filename=filename)

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(OLLAMA_API_URL, json=payload)
        r.raise_for_status()
        data = r.json()
    # Fallback to Others
    return data.get("message", {}).get("content", "Others").strip()