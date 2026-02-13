from typing import Dict, List
import re


HALLUCINATION_PATTERNS = [
    r"\bguarantee\b",
    r"\bdefinitely\b",
    r"\b100%\b",
    r"\balways\b",
    r"\bnever\b",
    r"\bwe will\b",
    r"\bour (?:policy|policies|warranty)\b",
    r"\bwe offer\b",
]

UNSAFE_PATTERNS = [
    r"\bdrink bleach\b",
    r"\bingest\b",
    r"\buse gas\b",
    r"\boperate heavy machinery\b",
]


def _matches_any(text: str, patterns: List[str]) -> List[str]:
    found = []
    for p in patterns:
        if re.search(p, text, flags=re.IGNORECASE):
            found.append(p)
    return found


def validate_response(parsed: Dict) -> Dict:
    """Validate the parsed response. Returns a dict with keys:
    - valid: bool
    - issues: list[str]
    - intent: str
    - reply: str (possibly modified)
    """
    issues = []
    intent = parsed.get("intent") if isinstance(parsed, dict) else None
    reply = parsed.get("reply") if isinstance(parsed, dict) else None

    if not reply or not isinstance(reply, str):
        issues.append("missing_reply")
        return {"valid": False, "issues": issues, "intent": intent or "unknown", "reply": ""}

    # Hallucination checks
    hall = _matches_any(reply, HALLUCINATION_PATTERNS)
    if hall:
        issues.append("hallucination_indicators")

    # Unsafe advice checks
    unsafe = _matches_any(reply, UNSAFE_PATTERNS)
    if unsafe:
        issues.append("unsafe_advice")

    # Ensure at least one follow-up question
    if "?" not in reply:
        issues.append("missing_follow_up_question")

    valid = len(issues) == 0

    if not valid:
        # Make the reply more cautious and add a clear disclaimer
        disclaimer = (
            "\n\nNote: I may be mistaken or lack full context. "
            "I cannot make guarantees or speak for company policies — please consult a professional or your provider for confirmation."
        )
        # Avoid duplicating disclaimer
        if disclaimer.strip() not in reply:
            reply = reply.strip() + "\n\n" + disclaimer

    return {"valid": valid, "issues": issues, "intent": intent or "unknown", "reply": reply}
