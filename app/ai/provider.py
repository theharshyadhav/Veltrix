"""
AIProvider abstraction.

The brief asks for Groq preferentially, with no single model hardcoded, and a
provider abstraction so the underlying vendor can change without touching
call sites. This module is that seam: routers and agents call `ai_provider.complete(...)`
and never talk to Groq's HTTP API directly.

Why an abstraction and not just "call Groq":
- Groq model availability/rate-limits shift; we try a fallback chain automatically.
- If you later add Anthropic/OpenAI as a secondary vendor, you add one class here
  and nothing else in the codebase changes.
"""
from __future__ import annotations
import abc
import httpx
from app.core.config import settings

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


class AIProvider(abc.ABC):
    @abc.abstractmethod
    async def complete(self, system: str, user: str, temperature: float = 0.4, max_tokens: int = 800) -> str:
        """Return the model's text completion for a system+user prompt pair."""
        raise NotImplementedError

    @abc.abstractmethod
    async def stream(self, system: str, user: str, temperature: float = 0.4):
        """Yield text chunks as they arrive, for streaming responses (AI Chat page)."""
        raise NotImplementedError


class GroqProvider(AIProvider):
    """
    Calls Groq's OpenAI-compatible chat completions endpoint.
    Walks settings.groq_model_chain in order; on a 429/5xx/timeout from one
    model, retries the next model in the chain before giving up.
    """

    def __init__(self, api_key: str, model_chain: list[str]):
        self.api_key = api_key
        self.model_chain = model_chain

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

    async def complete(self, system: str, user: str, temperature: float = 0.4, max_tokens: int = 800) -> str:
        last_error: Exception | None = None
        async with httpx.AsyncClient(timeout=30.0) as client:
            for model in self.model_chain:
                try:
                    resp = await client.post(
                        GROQ_API_URL,
                        headers=self._headers(),
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": system},
                                {"role": "user", "content": user},
                            ],
                            "temperature": temperature,
                            "max_tokens": max_tokens,
                        },
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        return data["choices"][0]["message"]["content"]
                    # 429 (rate limited) or 5xx -> try next model in the chain
                    if resp.status_code == 429 or resp.status_code >= 500:
                        last_error = RuntimeError(f"{model} returned {resp.status_code}: {resp.text}")
                        continue
                    resp.raise_for_status()
                except httpx.HTTPError as e:
                    last_error = e
                    continue
        raise RuntimeError(f"All Groq models in the fallback chain failed. Last error: {last_error}")

    async def stream(self, system: str, user: str, temperature: float = 0.4):
        async with httpx.AsyncClient(timeout=60.0) as client:
            for model in self.model_chain:
                try:
                    async with client.stream(
                        "POST",
                        GROQ_API_URL,
                        headers=self._headers(),
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": system},
                                {"role": "user", "content": user},
                            ],
                            "temperature": temperature,
                            "stream": True,
                        },
                    ) as resp:
                        if resp.status_code != 200:
                            continue
                        async for line in resp.aiter_lines():
                            if not line or not line.startswith("data: "):
                                continue
                            payload = line[len("data: "):]
                            if payload.strip() == "[DONE]":
                                return
                            import json
                            try:
                                chunk = json.loads(payload)
                                delta = chunk["choices"][0]["delta"].get("content")
                                if delta:
                                    yield delta
                            except Exception:
                                continue
                        return  # completed successfully on this model
                except httpx.HTTPError:
                    continue


class MockProvider(AIProvider):
    """Used automatically when GROQ_API_KEY is unset, so the app still runs end-to-end."""

    async def complete(self, system: str, user: str, temperature: float = 0.4, max_tokens: int = 800) -> str:
        return (
            "[MOCK AI RESPONSE — set GROQ_API_KEY in .env for real reasoning]\n"
            f"Would have reasoned about: {user[:200]}"
        )

    async def stream(self, system: str, user: str, temperature: float = 0.4):
        for word in self.complete.__doc__ or "mock stream".split():
            yield word + " "


def get_ai_provider() -> AIProvider:
    if settings.groq_api_key:
        return GroqProvider(settings.groq_api_key, settings.groq_model_chain)
    return MockProvider()


ai_provider = get_ai_provider()
