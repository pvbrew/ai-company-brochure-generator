import anthropic
import pytest
import requests

from brochure import cli
from brochure.llm import LLMError

ARGS = ["Acme", "https://acme.test/"]


@pytest.fixture(autouse=True)
def no_dotenv(monkeypatch):
    """Keep a real .env file out of the test environment."""
    monkeypatch.setattr(cli, "load_dotenv", lambda *args: None)


def failing_with(error: Exception):
    def stream(company, url):
        yield "# Acme"
        raise error

    return stream


def test_prints_the_chunks_in_order(capsys):
    calls = []

    def stream(company, url):
        calls.append((company, url))
        yield "# Acme"
        yield " brochure"

    assert cli.main(ARGS, stream=stream) == 0
    assert calls == [("Acme", "https://acme.test/")]
    assert capsys.readouterr().out == "# Acme brochure\n"


@pytest.mark.parametrize(
    "error",
    [
        requests.ConnectionError("cannot connect"),
        anthropic.AnthropicError("API failed"),
        LLMError("reply was cut off"),
    ],
)
def test_reports_a_known_error_on_stderr(error, capsys):
    assert cli.main(ARGS, stream=failing_with(error)) == 1
    assert f"Error: {error}" in capsys.readouterr().err


def test_explains_missing_credentials(capsys):
    error = TypeError("Could not resolve authentication method.")

    assert cli.main(ARGS, stream=failing_with(error)) == 1
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().err


def test_does_not_hide_other_type_errors():
    with pytest.raises(TypeError, match="something else"):
        cli.main(ARGS, stream=failing_with(TypeError("something else")))
