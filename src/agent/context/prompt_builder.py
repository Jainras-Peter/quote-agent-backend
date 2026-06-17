"""Build the system prompt string from context parts."""

import json
from src.agent.prompts.planner_prompt import get_planner_system_prompt


def build_system_prompt(context: dict) -> str:
    """
    Convert the context dict into the final system prompt string.
    Injects master data, tools, pending state, last action into the template.
    """
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"[DEBUG prompt_builder] last_action: {context['last_action']}")
    return get_planner_system_prompt(
        master_data=context["master_data"],
        available_tools=context["available_tools"],
        summary=context["summary"],
        pending_state=context["pending_state"],
        last_action=context["last_action"],
    )


def build_llm_messages(context: dict) -> list[dict]:
    """
    Build the messages array for the LLM call.
    System prompt + recent conversation + current user message.
    """
    system_prompt = build_system_prompt(context)

    messages = [{"role": "system", "content": system_prompt}]

    # Add recent conversation history
    for msg in context["recent_messages"]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Add the current user message
    messages.append({"role": "user", "content": context["current_message"]})

    return messages
