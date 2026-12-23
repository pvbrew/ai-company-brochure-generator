import os
from collections.abc import Iterator

from anthropic import Anthropic

DEFAULT_MODEL = "claude-haiku-5-5"
MAX_TOKENS = 16000


class LLMError(RuntimeError):
    pass


def extract_text(response) -> str:
    return "".join(block.text for block in response.content if block.type == "text")


def generate_json(system: str, prompt: str, schema: dict) -> str:
    client = Anthropic()
    response = client.messages.create(
        model=os.getenv("BROCHURE_MODEL", DEFAULT_MODEL),
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_config={
            "effort": "medium",
            "format": {"type": "json_schema", "schema": schema},
        },
    )
    if response.stop_reason != "end_turn":
        raise LLMError(f"The model stopped early: {response.stop_reason}")
    return extract_text(response)


def stream_text(system: str, prompt: str) -> Iterator[str]:
    client = Anthropic()
    with client.messages.stream(
        model=os.getenv("BROCHURE_MODEL", DEFAULT_MODEL),
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_config={"effort": "medium"},
    ) as stream:
        yield from stream.text_stream
        stop_reason = stream.get_final_message().stop_reason

    if stop_reason != "end_turn":
        raise LLMError(f"The model stopped early: {stop_reason}")
