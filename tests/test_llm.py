"""The cached client wrapper, with a fake SDK client (no network)."""

import json

from intakeassist.llm import CachedAnthropic, response_text, tool_input


class _FakeMessage:
    def __init__(self, data):
        self._data = data

    def model_dump(self, **kwargs):
        return self._data


class _FakeSDK:
    def __init__(self):
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return _FakeMessage(
            {
                "content": [{"type": "text", "text": "hello"}],
                "usage": {"input_tokens": 10, "output_tokens": 2},
            }
        )


def _ask(client, text="hi", model="claude-haiku-5-5"):
    return client.create(
        model=model,
        max_tokens=50,
        system="sys",
        messages=[{"role": "user", "content": text}],
    )


def test_second_identical_call_comes_from_disk(tmp_path):
    sdk = _FakeSDK()
    client = CachedAnthropic(client=sdk, cache_dir=tmp_path)
    first = _ask(client)
    second = _ask(client)
    assert first == second
    assert len(sdk.calls) == 1
    files = list(tmp_path.glob("*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text(encoding="utf-8")) == first


def test_different_prompt_or_model_is_a_new_call(tmp_path):
    sdk = _FakeSDK()
    client = CachedAnthropic(client=sdk, cache_dir=tmp_path)
    _ask(client, "a")
    _ask(client, "b")
    _ask(client, "a", model="claude-sonnet-5-5")
    assert len(sdk.calls) == 3


def test_never_sends_temperature(tmp_path):
    sdk = _FakeSDK()
    _ask(CachedAnthropic(client=sdk, cache_dir=tmp_path))
    assert "temperature" not in sdk.calls[0]


def test_response_helpers():
    resp = {
        "content": [
            {"type": "text", "text": "Hi "},
            {"type": "tool_use", "id": "t", "name": "x", "input": {"a": 1}},
            {"type": "text", "text": "there"},
        ]
    }
    assert response_text(resp) == "Hi there"
    assert tool_input(resp, "x") == {"a": 1}
    assert tool_input(resp, "y") is None


def test_thinking_and_output_config_are_sent_and_part_of_the_cache_key(tmp_path):
    sdk = _FakeSDK()
    client = CachedAnthropic(client=sdk, cache_dir=tmp_path)
    base = dict(model="m", max_tokens=5, system="s", messages=[{"role": "user", "content": "x"}])
    client.create(**base)
    client.create(**base, thinking={"type": "disabled"})
    client.create(**base, output_config={"effort": "low"})
    assert len(sdk.calls) == 3
    assert "thinking" not in sdk.calls[0] and "output_config" not in sdk.calls[0]
    assert sdk.calls[1]["thinking"] == {"type": "disabled"}
    assert sdk.calls[2]["output_config"] == {"effort": "low"}
