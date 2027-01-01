import argparse
import sys

import anthropic
import pydantic
import requests
from dotenv import find_dotenv, load_dotenv

from brochure.brochure import stream_brochure
from brochure.llm import LLMError

EXPECTED_ERRORS = (
    requests.RequestException,
    anthropic.AnthropicError,
    pydantic.ValidationError,
    LLMError,
)


def main(argv=None, stream=stream_brochure) -> int:
    parser = argparse.ArgumentParser(
        prog="brochure", description="Write a company brochure from its website."
    )
    parser.add_argument("company", help="company name")
    parser.add_argument("url", help="company website, e.g. https://example.com")
    args = parser.parse_args(argv)

    load_dotenv(find_dotenv(usecwd=True))

    try:
        for chunk in stream(args.company, args.url):
            print(chunk, end="", flush=True)
        print()
    except EXPECTED_ERRORS as error:
        print(f"\nError: {error}", file=sys.stderr)
        return 1
    except TypeError as error:
        # The SDK raises a plain TypeError when it finds no credentials.
        if "authentication" not in str(error):
            raise
        print(
            "\nError: no API credentials found. Set ANTHROPIC_API_KEY in .env.",
            file=sys.stderr,
        )
        return 1
    return 0
