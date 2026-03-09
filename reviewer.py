"""Simple LLM reviewer — deliberately basic. The point is the eval framework, not the reviewer."""

import os

from dotenv import load_dotenv

load_dotenv()

REVIEWER_PROMPT = """
You are a senior engineer reviewing a pull request.

Review this diff and provide feedback:
- Point out any issues (bugs, security, performance, maintainability)
- Be specific about line numbers and what to fix
- If the code looks good, say so briefly

Diff:
{diff}

Your review:
""".strip()


def review_diff(diff: str, provider: str = None, model: str = None) -> str:
    """Review a diff using the configured LLM provider.

    Args:
        diff: Unified diff string.
        provider: 'openai' or 'anthropic'. Defaults to REVIEW_PROVIDER env var.
        model: Model name. Defaults to REVIEW_MODEL env var.

    Returns:
        The review text.
    """
    provider = provider or os.environ.get("REVIEW_PROVIDER", "openai")
    model = model or os.environ.get("REVIEW_MODEL", "gpt-4o")
    prompt = REVIEWER_PROMPT.format(diff=diff)

    if provider == "openai":
        return _review_openai(prompt, model)
    elif provider == "anthropic":
        return _review_anthropic(prompt, model)
    else:
        raise ValueError(f"Unknown provider: {provider}")


def _review_openai(prompt: str, model: str) -> str:
    from openai import OpenAI

    client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return response.choices[0].message.content


def _review_anthropic(prompt: str, model: str) -> str:
    from anthropic import Anthropic

    client = Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text
