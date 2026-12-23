import json

import pydantic
import pytest

from brochure.links import SYSTEM_PROMPT, Link, select_relevant_links
from brochure.scraper import Page

URL = "https://acme.test/"
ABOUT = "https://acme.test/about"
JOBS = "https://acme.test/jobs"


def page_with(links: list[str]) -> Page:
    return Page(URL, "Acme", "", links)


def test_returns_the_links_the_model_chose():
    def fake(system, prompt, schema):
        return json.dumps({"links": [{"type": "about", "url": ABOUT}]})

    links = select_relevant_links(page_with([ABOUT, JOBS]), generate=fake)

    assert links == [Link(type="about", url=ABOUT)]


def test_sends_the_page_url_links_and_schema_to_the_model():
    calls = []

    def fake(system, prompt, schema):
        calls.append((system, prompt, schema))
        return '{"links": []}'

    select_relevant_links(page_with([ABOUT, JOBS]), generate=fake)

    [(system, prompt, schema)] = calls
    assert system == SYSTEM_PROMPT
    assert f"website {URL}" in prompt
    assert f"{ABOUT}\n{JOBS}" in prompt
    assert "links" in schema["properties"]


def test_does_not_call_the_model_when_there_are_no_links():
    def fake(system, prompt, schema):
        raise AssertionError("the model should not be called")

    assert select_relevant_links(page_with([]), generate=fake) == []


def test_rejects_a_reply_that_does_not_match_the_schema():
    def fake(system, prompt, schema):
        return '{"nope": 1}'

    with pytest.raises(pydantic.ValidationError):
        select_relevant_links(page_with([ABOUT]), generate=fake)
