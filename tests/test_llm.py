from types import SimpleNamespace

import pytest

from brochure import llm


class FakeStream:
    def __init__(self, chunks, stop_reason):
        self.text_stream = iter(chunks)
        self.stop_reason = stop_reason

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def get_final_message(self):
        return SimpleNamespace(stop_reason=self.stop_reason)


class FakeClient:
    """Stands in for Anthropic() and records what each request was sent."""

    def __init__(self, content=(), chunks=(), stop_reason="end_turn"):
        self.messages = self
        self.content = list(content)
        self.chunks = list(chunks)
        self.stop_reason = stop_reason
        self.request = None

    def create(self, **request):
        self.request = request
        return SimpleNamespace(content=self.content, stop_reason=self.stop_reason)

    def stream(self, **request):
        self.request = request
        return FakeStream(self.chunks, self.stop_reason)


def text_block(text):
    return SimpleNamespace(type="text", text=text)


@pytest.fixture
def use_client(monkeypatch):
    monkeypatch.delenv("BROCHURE_MODEL", raising=False)

    def install(**kwargs):
        client = FakeClient(**kwargs)
        monkeypatch.setattr(llm, "Anthropic", lambda: client)
        return client

    return install


def test_extract_text_joins_text_blocks_and_skips_the_rest():
    response = SimpleNamespace(
        content=[
            SimpleNamespace(type="thinking"),
            text_block("Hello, "),
            text_block("world"),
        ]
    )

    assert llm.extract_text(response) == "Hello, world"


def test_generate_json_returns_the_text_and_sends_the_schema(use_client):
    schema = {"type": "object"}
    client = use_client(content=[text_block('{"links": []}')])

    reply = llm.generate_json("system", "prompt", schema)

    assert reply == '{"links": []}'
    assert client.request["model"] == llm.DEFAULT_MODEL
    assert client.request["system"] == "system"
    assert client.request["messages"] == [{"role": "user", "content": "prompt"}]
    assert client.request["output_config"]["format"] == {
        "type": "json_schema",
        "schema": schema,
    }


def test_generate_json_raises_when_the_reply_is_cut_off(use_client):
    use_client(content=[text_block('{"li')], stop_reason="max_tokens")

    with pytest.raises(llm.LLMError, match="max_tokens"):
        llm.generate_json("system", "prompt", {})


def test_stream_text_yields_chunks_without_a_json_format(use_client):
    client = use_client(chunks=["# Acme", " brochure"])

    assert list(llm.stream_text("system", "prompt")) == ["# Acme", " brochure"]
    assert "format" not in client.request["output_config"]


def test_stream_text_raises_after_the_last_chunk_when_cut_off(use_client):
    use_client(chunks=["# Ac"], stop_reason="max_tokens")
    stream = llm.stream_text("system", "prompt")

    assert next(stream) == "# Ac"
    with pytest.raises(llm.LLMError, match="max_tokens"):
        next(stream)


def test_brochure_model_overrides_the_default(use_client, monkeypatch):
    client = use_client(content=[text_block("{}")])
    monkeypatch.setenv("BROCHURE_MODEL", "another-model")

    llm.generate_json("system", "prompt", {})

    assert client.request["model"] == "another-model"
