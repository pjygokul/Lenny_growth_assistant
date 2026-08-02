"""Unified LLM client.

This is the "LLM toggle switch" required by the assignment: one interface,
two backends. Callers never need to know whether they're talking to Claude
in the cloud or Llama on the evaluator's laptop via Ollama.

Usage:
    llm = get_llm_service(provider="local", model="llama3.1")
    text = await llm.complete(system="...", messages=[{"role": "user", "content": "hi"}])
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Literal

import httpx

from app.config import settings

Provider = Literal["cloud", "local"]


class LLMError(RuntimeError):
    """Raised when the configured LLM backend can't be reached or fails."""


@dataclass
class LLMResponse:
    text: str
    provider: Provider
    model: str


class LLMService:
    def __init__(self, provider: Provider, model: str | None = None):
        self.provider = provider
        self.model = model or (settings.anthropic_model if provider == "cloud" else settings.ollama_model)

    async def complete(
        self,
        system: str,
        messages: list[dict],
        max_tokens: int = 2000,
        temperature: float = 0.4,
    ) -> LLMResponse:
        if self.provider == "cloud":
            return await self._complete_anthropic(system, messages, max_tokens, temperature)
        return await self._complete_ollama(system, messages, max_tokens, temperature)

    # -- Cloud: Anthropic ------------------------------------------------
    async def _complete_anthropic(
        self, system: str, messages: list[dict], max_tokens: int, temperature: float
    ) -> LLMResponse:
        if not settings.anthropic_api_key:
            raise LLMError(
                "ANTHROPIC_API_KEY is not set. Add it to your .env file or switch "
                "llm_provider to 'local' to use Ollama instead."
            )
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise LLMError("The 'anthropic' package is not installed. Run: pip install anthropic") from e

        client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        try:
            resp = await client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system,
                messages=messages,
            )
        except Exception as e:  # noqa: BLE001
            raise LLMError(f"Anthropic API call failed: {e}") from e

        text = "".join(block.text for block in resp.content if getattr(block, "type", None) == "text")
        return LLMResponse(text=text, provider="cloud", model=self.model)

    # -- Local: Ollama -----------------------------------------------------
    async def _complete_ollama(
        self, system: str, messages: list[dict], max_tokens: int, temperature: float
    ) -> LLMResponse:
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, *messages],
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        }
        url = f"{settings.ollama_host.rstrip('/')}/api/chat"
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
        except httpx.ConnectError as e:
            raise LLMError(
                f"Could not reach Ollama at {settings.ollama_host}. Is 'ollama serve' running "
                f"and have you pulled the model with `ollama pull {self.model}`?"
            ) from e
        except httpx.HTTPStatusError as e:
            raise LLMError(f"Ollama returned an error: {e.response.text}") from e
        except httpx.TimeoutException as e:
            raise LLMError("Ollama timed out. Try a smaller/faster model.") from e

        data = resp.json()
        text = data.get("message", {}).get("content", "")
        return LLMResponse(text=text, provider="local", model=self.model)


def get_llm_service(provider: Provider | None = None, model: str | None = None) -> LLMService:
    return LLMService(provider=provider or settings.llm_provider, model=model)
