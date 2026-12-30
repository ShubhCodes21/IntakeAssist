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


def create_session(base: str, patient_id: str | None) -> dict:
    return _call("POST", base, "/sessions", json={"patient_id": patient_id})


def send_message(base: str, thread_id: str, text: str) -> dict:
    return _call("POST", base, f"/sessions/{thread_id}/messages", json={"text": text})


def get_session(base: str, thread_id: str) -> dict:
    return _call("GET", base, f"/sessions/{thread_id}")


def get_queue(base: str) -> list[dict]:
    return _call("GET", base, "/queue")


def review(base: str, thread_id: str, final_summary: str) -> dict:
    return _call(
        "POST", base, f"/sessions/{thread_id}/review", json={"final_summary": final_summary}
    )
