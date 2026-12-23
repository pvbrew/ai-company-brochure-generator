import pytest
import requests

from brochure.brochure import (
    MAX_CHARS_PER_PAGE,
    SYSTEM_PROMPT,
    fetch_page_and_all_relevant_links,
    get_brochure_user_prompt,
    stream_brochure,
)
from brochure.links import Link
from brochure.scraper import Page

URL = "https://acme.test/"
ABOUT = "https://acme.test/about"
GONE = "https://acme.test/gone"

PAGES = {
    URL: Page(URL, "Acme", "We make anvils", [ABOUT, GONE]),
    ABOUT: Page(ABOUT, "About", "Founded in 1949", []),
}


def fetch(url):
    if url not in PAGES:
        raise requests.HTTPError("404")
    return PAGES[url]


def select(page):
    return [Link(type="broken", url=GONE), Link(type="about", url=ABOUT)]


def test_prompt_contains_the_company_and_page_texts():
    prompt = get_brochure_user_prompt("Acme", URL, fetch, select)

    assert "a company called: Acme" in prompt
    assert "We make anvils" in prompt
    assert "### Link: about\nFounded in 1949" in prompt


def test_prompt_skips_a_page_that_fails_to_load():
    prompt = get_brochure_user_prompt("Acme", URL, fetch, select)

    assert "### Link: broken" not in prompt


def test_each_page_is_cut_to_the_per_page_limit():
    def long_fetch(url):
        letter = "x" if url == URL else "y"
        return Page(url, "Acme", letter * (MAX_CHARS_PER_PAGE + 1), [])

    result = fetch_page_and_all_relevant_links(
        URL, long_fetch, lambda page: [Link(type="about", url=ABOUT)]
    )

    assert result.count("x") == MAX_CHARS_PER_PAGE
    assert result.count("y") == MAX_CHARS_PER_PAGE


def test_a_long_landing_page_does_not_crowd_out_linked_pages():
    def long_fetch(url):
        text = "x" * 10_000 if url == URL else "Founded in 1949"
        return Page(url, "Acme", text, [])

    prompt = get_brochure_user_prompt(
        "Acme", URL, long_fetch, lambda page: [Link(type="about", url=ABOUT)]
    )

    assert "### Link: about\nFounded in 1949" in prompt


def test_fails_when_the_landing_page_cannot_be_loaded():
    with pytest.raises(requests.HTTPError):
        get_brochure_user_prompt("Acme", GONE, fetch, select)


def test_streams_the_model_reply():
    calls = []

    def stream(system, prompt):
        calls.append((system, prompt))
        yield "# Acme"
        yield " brochure"

    chunks = list(
        stream_brochure("Acme", URL, fetch=fetch, select=select, stream=stream)
    )

    assert chunks == ["# Acme", " brochure"]
    assert calls == [
        (SYSTEM_PROMPT, get_brochure_user_prompt("Acme", URL, fetch, select))
    ]
