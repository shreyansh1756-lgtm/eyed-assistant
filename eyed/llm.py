"""Thin client for any OpenAI-compatible chat endpoint (Groq free tier, OpenRouter, or a local Ollama).
Configured only through environment variables / .env, so no key ever lives in the repo."""
import os

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class LLM:
    def __init__(self, base_url=None, model=None, api_key=None):
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
        self.api_key = api_key if api_key is not None else os.getenv("LLM_API_KEY", "")

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def chat(self, messages, temperature=0.0, max_tokens=400) -> str:
        r = requests.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens},
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
