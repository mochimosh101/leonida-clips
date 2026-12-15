"""Prompt caching for the Claude API calls (Anthropic alert 2026-12-15: a week of calls reused no cached prompt).

The big prompts here repeat inside one run: the story writer drafts 3 times on the same rules, the judge compares
pairs on the same rubric, and the visual reviewer scores the same frames 3 times. Marking the stable part with
cache_control lets the repeats read it from cache (about a tenth of the input price) for 5 minutes. A prefix under
the model's minimum cacheable size simply isn't cached, so this is safe on short prompts too."""

EPHEMERAL = {"type": "ephemeral"}


def cached_system(text: str) -> list[dict]:
    """A system prompt as one cached text block. Keep anything that changes per call out of it."""
    return [{"type": "text", "text": text, "cache_control": EPHEMERAL}]


def cache_last(content: list[dict]) -> list[dict]:
    """Mark the last block of a user message so an identical repeat request reads the whole prefix from cache."""
    if content:
        content[-1] = {**content[-1], "cache_control": EPHEMERAL}
    return content
