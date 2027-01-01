from functools import partial

import pytest

pytest.importorskip("gradio")

from brochure.app import generate_brochure
from brochure.brochure import stream_brochure
from brochure.scraper import Page


def test_generate_brochure_yields_the_text_so_far():
    def fake_fetch(url):
        return Page(url, "Acme", "We make anvils.", [])

    def fake_model(system, prompt):
        assert "We make anvils." in prompt
        yield "# Acme"
        yield "\nAnvils."

    stream = partial(
        stream_brochure, fetch=fake_fetch, select=lambda page: [], stream=fake_model
    )

    outputs = list(generate_brochure("Acme", "https://acme.test", stream=stream))

    assert outputs == ["# Acme", "# Acme\nAnvils."]