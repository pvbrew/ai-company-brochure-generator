from anthropic import transform_schema
from pydantic import BaseModel

from brochure.llm import generate_json
from brochure.scraper import Page


class Link(BaseModel):
    type: str
    url: str


class LinkSelection(BaseModel):
    links: list[Link]


SYSTEM_PROMPT = """
You are provided with a list of links found on a webpage.
You are able to decide which of the links would be most relevant to include in a brochure about the company,
such as links to an About page, or a Company page, or Careers/Jobs pages.
"""


def select_relevant_links(page: Page, generate=generate_json) -> list[Link]:
    if not page.links:
        return []

    user_prompt = (
        f"Here are the links on the website {page.url}.\n"
        "Choose the ones relevant for a brochure about the company.\n"
        "Do not include terms of service, privacy or email links.\n\n"
        + "\n".join(page.links)
    )
    reply = generate(SYSTEM_PROMPT, user_prompt, transform_schema(LinkSelection))
    return LinkSelection.model_validate_json(reply).links
