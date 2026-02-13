"""Demo runner that mocks OpenAI and prints a sample reply."""
import os
import json

# Ensure project package is importable
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("OPENAI_API_KEY", "DUMMY_API_KEY")

import openai
from app import workflow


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


class DummyResp:
    def __init__(self, content: str):
        self.choices = [{"message": {"content": content}}]


def fake_create(*args, **kwargs):
    return DummyResp(fake_output)


openai.ChatCompletion.create = fake_create


if __name__ == "__main__":
    sample = (
        "Hi, I am getting damp patches on my bedroom wall after rains. What should I do?"
    )
    result = workflow.generate_reply(sample)
    print(json.dumps(result, indent=2, ensure_ascii=False))
