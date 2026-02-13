import logging
import os
import json
from typing import Dict

import openai

from .prompts import build_prompt
from .validator import validate_response
from .utils import extract_json_from_text, truncate_to_250_words

logger = logging.getLogger(__name__)


def generate_reply(user_message: str) -> Dict[str, str]:
    """Generate a structured reply for a customer enquiry.

    Returns a dict: { 'intent': str, 'reply': str }
    """
    if not user_message or not isinstance(user_message, str):
        raise ValueError("user_message must be a non-empty string")

    messages = build_prompt(user_message)

    # Ensure API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not set in environment")
        raise EnvironmentError("Missing OPENAI_API_KEY environment variable")

    try:
        openai.api_key = api_key

        logger.info("Calling OpenAI ChatCompletion API")
        resp = openai.ChatCompletion.create(
            model="gpt-4",
            messages=messages,
            temperature=0.3,
            max_tokens=500,
        )

        content = None
        # Support multiple returned formats (dict-like and object-like)
        try:
            if isinstance(resp, dict):
                choices = resp.get("choices")
                if choices and len(choices) > 0:
                    first = choices[0]
                    # first may be dict with 'message'
                    if isinstance(first, dict):
                        msg = first.get("message")
                        if isinstance(msg, dict):
                            content = msg.get("content")
                        else:
                            content = msg
                    else:
                        # unexpected shape; try str()
                        content = str(first)
            else:
                # object-like response
                choices = getattr(resp, "choices", None)
                if choices and len(choices) > 0:
                    first = choices[0]
                    if isinstance(first, dict):
                        msg = first.get("message")
                        if isinstance(msg, dict):
                            content = msg.get("content")
                        else:
                            content = msg
                    else:
                        msg_obj = getattr(first, "message", None)
                        if msg_obj is not None:
                            content = getattr(msg_obj, "content", None)
                        else:
                            # fallback to stringification
                            content = str(first)
        except Exception:
            content = None

        if not content:
            logger.error("No content returned from OpenAI")
            raise RuntimeError("No content returned from OpenAI")

        logger.debug("Raw assistant content: %s", content)

        parsed = extract_json_from_text(content)
        if not parsed:
            # fallback: wrap content
            logger.warning("Could not parse JSON from model output; using raw string as reply")
            parsed = {"intent": "unknown", "reply": content}

        validated = validate_response(parsed)

        reply = validated.get("reply", parsed.get("reply", ""))
        reply = truncate_to_250_words(reply)
        intent = validated.get("intent", parsed.get("intent", "unknown"))

        return {"intent": intent, "reply": reply}

    except Exception as exc:
        logger.exception("Error generating reply: %s", exc)
        # Defensive error response, user-friendly
        return {
            "intent": "error",
            "reply": (
                "Sorry — I couldn't process that request right now. "
                "Please try again later or contact support."
            ),
        }
