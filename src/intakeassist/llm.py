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
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

from intakeassist.config import get_settings
from intakeassist.tracing import get_tracer

log = logging.getLogger(__name__)


# USD per million tokens (input, output), from Anthropic's pricing page on 30 Dec 2026
# (Haiku 5.5: prompts up to 100k tokens, which covers every call here); the values live
# in config.Settings so the demo's spend cap and the eval meter use the same numbers.
def prices() -> dict[str, tuple[float, float]]:
    """USD per million tokens (input, output) by model, from the settings."""
    return get_settings().prices()


class LLMCallRefused(RuntimeError):
    """A call was refused before reaching the API (cache-only mode, the eval's cost
    cap). Nodes that tolerate a failed LLM call must re-raise this, never swallow it."""


class CacheMiss(LLMCallRefused):
    """cache_only=True and the request is not in .cache/llm (no API call was made)."""


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> dict[str, float]:
    p_in, p_out = prices().get(model, (0.0, 0.0))
    return {"input": input_tokens * p_in / 1e6, "output": output_tokens * p_out / 1e6}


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
    def __init__(
        self,
        client: Any | None = None,
        cache_dir: Path | None = None,
        cache_only: bool = False,
        on_usage: Callable[[str, int, int, float], None] | None = None,
    ) -> None:
        self._client = client
        self.cache_dir = Path(cache_dir or get_settings().llm_cache_dir)
        self.cache_only = cache_only  # replay: never call the API
        # Called after every uncached call with (model, input, output tokens, USD); the
        # public demo records it in llm_usage for the daily spend cap.
        self.on_usage = on_usage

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
        params: dict[str, Any] = {"max_tokens": max_tokens}
        if thinking:
            params["thinking"] = str(thinking.get("type"))
        if output_config and "effort" in output_config:
            params["effort"] = str(output_config["effort"])

        with get_tracer().generation(
            "anthropic.messages.create",
            model=model,
            input={"system": system, "messages": messages},
            model_parameters=params,
        ) as gen:
            cached = path.exists()
            if cached:
                data = json.loads(path.read_text(encoding="utf-8"))
            elif self.cache_only:
                raise CacheMiss(f"not in {self.cache_dir}: {key[:12]}")
            else:
                response = self._anthropic().messages.create(**request)
                data = response.model_dump(mode="json", exclude_none=True)
                self._write(path, data)
            usage = data.get("usage", {})
            tin, tout = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
            if not cached:
                log.info("LLM call model=%s input_tokens=%s output_tokens=%s", model, tin, tout)
            # A cache hit costs nothing; its tokens are what the original call used.
            cost = {"input": 0.0, "output": 0.0} if cached else cost_usd(model, tin, tout)
            if not cached and self.on_usage is not None:
                self.on_usage(model, tin, tout, cost["input"] + cost["output"])
            gen.update(
                output=data.get("content"),
                usage_details={"input": tin, "output": tout},
                cost_details=cost,
                metadata={"cached": cached, "stop_reason": data.get("stop_reason")},
            )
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
        on_usage = None
        if get_settings().demo_mode:
            from intakeassist import store

            on_usage = store.record_llm_usage
        _llm = CachedAnthropic(on_usage=on_usage)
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
