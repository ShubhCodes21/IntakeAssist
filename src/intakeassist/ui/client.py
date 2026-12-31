"""Thin HTTP client for the IntakeAssist API, used by the Streamlit pages."""

from __future__ import annotations

from typing import Any

import httpx

DEFAULT_API_URL = "http://127.0.0.1:8001"
TIMEOUT = httpx.Timeout(90.0, connect=5.0)  # a turn can make several LLM calls


class ApiError(RuntimeError):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(f"{status}: {detail}")
        self.status, self.detail = status, detail


def _call(method: str, base: str, path: str, **kwargs: Any) -> Any:
    try:
        r = httpx.request(method, base.rstrip("/") + path, timeout=TIMEOUT, **kwargs)
    except httpx.HTTPError as exc:
        raise ApiError(0, f"cannot reach the API at {base} ({type(exc).__name__})") from exc
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        raise ApiError(r.status_code, str(detail))
    return r.json()


def _headers(owner: str | None) -> dict[str, str]:
    return {"X-Owner-Id": owner} if owner else {}


def create_session(base: str, patient_id: str | None, owner: str | None = None) -> dict:
    return _call("POST", base, "/sessions", json={"patient_id": patient_id},
                 headers=_headers(owner))  # fmt: skip


def send_message(base: str, thread_id: str, text: str, owner: str | None = None) -> dict:
    return _call("POST", base, f"/sessions/{thread_id}/messages", json={"text": text},
                 headers=_headers(owner))  # fmt: skip


def get_session(base: str, thread_id: str, owner: str | None = None) -> dict:
    return _call("GET", base, f"/sessions/{thread_id}", headers=_headers(owner))


def get_queue(base: str, owner: str | None = None) -> list[dict]:
    return _call("GET", base, "/queue", headers=_headers(owner))


def review(base: str, thread_id: str, final_summary: str, owner: str | None = None) -> dict:
    return _call("POST", base, f"/sessions/{thread_id}/review",
                 json={"final_summary": final_summary}, headers=_headers(owner))  # fmt: skip
