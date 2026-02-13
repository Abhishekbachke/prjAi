import json

import pytest

from app import workflow


class DummyResp:
    def __init__(self, content: str):
        self.choices = [{"message": {"content": content}}]


def test_generate_reply_with_damp_wall(monkeypatch):
    sample_message = (
        "Hi, I am getting damp patches on my bedroom wall after rains. What should I do?"
    )

    # Prepare a fake assistant JSON output
    fake_output = json.dumps(
        {
            "intent": "dampness",
            "reply": (
                "I understand how worrying damp patches can be — thank you for sharing. "
                "Could you tell me when you first noticed the patches and whether there is any indoor condensation? "
                "As a safe next step, consider checking for roof/gutter leaks and improving ventilation."
            ),
        }
    )

    def fake_create(*args, **kwargs):
        return DummyResp(fake_output)

    monkeypatch.setattr(workflow.openai.ChatCompletion, "create", fake_create, raising=False)
    # Also ensure API key check passes for tests
    monkeypatch.setenv("OPENAI_API_KEY", "DUMMY_API_KEY")

    result = workflow.generate_reply(sample_message)

    reply = result.get("reply", "")

    assert "understand" in reply.lower() or "sorry" in reply.lower()
    assert "?" in reply
    assert "we will fix this immediately" not in reply.lower()
