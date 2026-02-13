import json
import re
from typing import Optional


def extract_json_from_text(text: str) -> Optional[dict]:
    """Try to extract the first JSON object from `text` and return it as a dict.

    Falls back to None if parsing fails.
    """
    if not text:
        return None

    # Try a naive bracket-matching approach to find the first JSON object
    start = text.find("{")
    if start == -1:
        return None

    stack = []
    end = None
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "{":
            stack.append(i)
        elif ch == "}":
            stack.pop()
            if not stack:
                end = i
                break

    if end is None:
        return None

    candidate = text[start : end + 1]
    try:
        return json.loads(candidate)
    except Exception:
        # Try to sanitize common trailing commas
        candidate = re.sub(r",\s*\}", "}", candidate)
        try:
            return json.loads(candidate)
        except Exception:
            return None


def word_count(text: str) -> int:
    if not text:
        return 0
    return len(re.findall(r"\w+", text))


def truncate_to_250_words(text: str) -> str:
    words = re.findall(r"\S+", text)
    if len(words) <= 250:
        return text
    truncated = " ".join(words[:250])
    return truncated + "\n\n(Reply truncated to 250 words.)"
