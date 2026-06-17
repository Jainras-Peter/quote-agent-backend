"""Thin orchestration layer over the Groq LLM client."""

import json
import re
from src.config.llm import get_llm_client, get_gemini_client
from src.config.settings import get_settings
from src.config.logging import get_logger

logger = get_logger(__name__)


def _extract_json(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown fences if present."""
    # Try direct parse first
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code fences
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Try finding first { to last }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass

    logger.error(f"Failed to parse LLM response as JSON: {text[:200]}")
    # Return a safe fallback
    return {
        "type": "GENERAL",
        "missing_fields": [],
        "instruction": {
            "operation": None,
            "charge_name": None,
            "amount": None,
            "leg": None,
            "ratecards": None,
        },
        "status": "General",
        "assistant_message": "I'm sorry, I had trouble understanding that. Could you please rephrase your request?",
    }


async def call_planner_llm(messages: list[dict], model: str | None = None) -> dict:
    """
    Send messages to the selected LLM and parse the structured JSON response.
    Returns the classified state dict.
    """
    settings = get_settings()

    if model == "gemini":
        client = get_gemini_client()
        model_name = settings.GEMINI_MODEL
        logger.info(f"Routing to Gemini: calling LLM ({model_name}) with {len(messages)} messages")
    else:
        client = get_llm_client()
        model_name = settings.LLM_MODEL
        logger.info(f"Routing to Groq: calling LLM ({model_name}) with {len(messages)} messages")

    for m in messages:
        if m["role"] == "system":
            logger.info(f"[DEBUG System Prompt] {m['content']}")

    response = await client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=settings.LLM_TEMPERATURE,
        max_tokens=1024,
    )

    raw_content = response.choices[0].message.content
    logger.info(f"LLM raw response: {raw_content[:300]}")

    return _extract_json(raw_content)


async def call_summary_llm(prompt: str) -> str:
    """Call LLM to generate a conversation summary. Returns plain text."""
    settings = get_settings()
    client = get_llm_client()

    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=256,
    )

    return response.choices[0].message.content.strip()
