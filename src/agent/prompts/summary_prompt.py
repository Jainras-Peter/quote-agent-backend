"""Summary prompt — used to generate rolling conversation summaries."""


def get_summary_prompt(existing_summary: str, recent_messages: list[dict]) -> str:
    """Build a prompt to update the conversation summary."""
    messages_text = "\n".join(
        [f"{m['role'].upper()}: {m['content']}" for m in recent_messages]
    )

    return f"""You are a conversation summariser. Your job is to create a concise, rolling summary of a conversation about freight quote management.

## Existing Summary
{existing_summary if existing_summary else "No existing summary."}

## Recent Messages
{messages_text}

## Instructions
- Merge the recent messages into the existing summary
- Keep it concise (2-4 sentences max)
- Focus on: what operations were performed, what charges were added/removed, what the current state is
- Include specific values (charge names, amounts, legs) when mentioned
- Return ONLY the updated summary text, nothing else."""
