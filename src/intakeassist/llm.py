"""Thin Anthropic client wrapper with a disk cache.

Every response is cached in `.cache/llm/<sha256>.json`, keyed on the full request
(model, system prompt, messages, tools, tool_choice, max_tokens, thinking,
output_config), and reused on
the next identical request. Responses are plain dicts (the SDK message dumped to
JSON), so a cached response and a live one look the same.

Never pass `temperature` (CLAUDE.md). Unit tests replace the client with a fake via
`set_llm()`; the real client is only built on first real use.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Any, Protocol

from intakeassist.config import get_settings

log = logging.getLogger(__name__)


class LLM(Protocol):
    def create(
        self,
        *,
        model: str,
        max_tokens: int,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: dict[str, Any] | None = None,
        thinking: dict[str, Any] | None = None,
        output_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]: ...


class CachedAnthropic:
    def __init__(self, client: Any | None = None, cache_dir: Path | None = None) -> None:
        self._client = client
        self.cache_dir = Path(cache_dir or get_settings().llm_cache_dir)

    def _anthropic(self) -> Any:
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic(api_key=get_settings().anthropic_api_key)
        return self._client

    def create(
        self,
        *,
        model: str,
        max_tokens: int,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        tool_choice: dict[str, Any] | None = None,
        thinking: dict[str, Any] | None = None,
        output_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        request: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": messages,
        }
        if tools:
            request["tools"] = tools
        if tool_choice:
            request["tool_choice"] = tool_choice
        if thinking:
            request["thinking"] = thinking
        if output_config:
            request["output_config"] = output_config

        key = hashlib.sha256(
            json.dumps(request, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        path = self.cache_dir / f"{key}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))

        response = self._anthropic().messages.create(**request)
        data = response.model_dump(mode="json", exclude_none=True)
        usage = data.get("usage", {})
        log.info(
            "LLM call model=%s input_tokens=%s output_tokens=%s",
            model,
            usage.get("input_tokens"),
            usage.get("output_tokens"),
        )
        self._write(path, data)
        return data

    def _write(self, path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, path)


_llm: LLM | None = None


def get_llm() -> LLM:
    global _llm
    if _llm is None:
        _llm = CachedAnthropic()
    return _llm


def set_llm(llm: LLM | None) -> None:
    """Replace the client (tests). None = rebuild the real one on next use."""
    global _llm
    _llm = llm


# --- reading responses ---------------------------------------------------------


def response_text(response: dict[str, Any]) -> str:
    return "".join(
        b.get("text", "") for b in response.get("content", []) if b.get("type") == "text"
    ).strip()


def tool_uses(response: dict[str, Any]) -> list[dict[str, Any]]:
    return [b for b in response.get("content", []) if b.get("type") == "tool_use"]


def tool_input(response: dict[str, Any], name: str) -> dict[str, Any] | None:
    for block in tool_uses(response):
        if block.get("name") == name:
            return block.get("input") or {}
    return None
