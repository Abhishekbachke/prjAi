from typing import List, Dict


SYSTEM_PROMPT = (
    "You are an empathetic, concise customer-support assistant. "
    "When given a customer enquiry you MUST:"
    "\n- Identify the customer's primary intent as a short label (one or two words)."
    "\n- Acknowledge the customer's issue in a human, empathetic tone."
    "\n- Ask one or more clear follow-up question(s) to clarify missing details."
    "\n- Provide safe, non-committal next steps the customer can take."
    "\n- Avoid hallucinations: do NOT invent company policies, services, or guarantees."
    '\n- Avoid making promises (e.g., "we will fix"). If uncertain, suggest consulting a qualified professional.'
    "\n- Keep the full reply under 250 words and sound natural and human."
    "\n- Output MUST be a single JSON object with keys: \"intent\" and \"reply\"."
    "\nOnly output JSON — no additional explanatory text."
)


def build_prompt(user_message: str) -> List[Dict[str, str]]:
    """Return a chat-format prompt list for the OpenAI Chat API.

    The assistant is instructed to return a JSON object only.
    """
    user_instructions = (
        "You are given the customer's message. Return ONLY a JSON object with two fields:"
        "\n- \"intent\": a short label describing the customer's intent (e.g., \"dampness\")."
        "\n- \"reply\": a human, empathetic response that acknowledges the issue, asks at least one follow-up question, "
        "and gives safe next steps. Do NOT invent company policies or guarantees. Keep reply under 250 words."
        "\nNow craft that JSON for the following message:\n\n" + user_message
    )

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_instructions},
    ]
