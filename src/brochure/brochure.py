import requests

from brochure.links import select_relevant_links
from brochure.llm import stream_text
from brochure.scraper import fetch_website_contents

SYSTEM_PROMPT = """
You are an assistant who analyses the contents of several relevant pages from a company website
and creates a short brochure about the company for prospective customers, investors and recruits.
Respond in markdown without code blocks.
Include details of company culture, customers and careers/jobs if you have the information.
"""
MAX_CHARS_PER_PAGE = 5_000


def fetch_page_and_all_relevant_links(url, fetch, select) -> str:
    landing = fetch(url)
    result = (
        f"## Landing Page:\n\n{landing.text[:MAX_CHARS_PER_PAGE]}\n## Relevant Links:\n"
    )
    for link in select(landing):
        try:
            page = fetch(link.url)
        except requests.RequestException:
            continue
        result += f"\n\n### Link: {link.type}\n{page.text[:MAX_CHARS_PER_PAGE]}"
    return result


def get_brochure_user_prompt(company_name, url, fetch, select) -> str:
    user_prompt = f"""
You are looking at a company called: {company_name}
Here are the contents of its landing page and other relevant pages;
use this information to build a short brochure of the company in markdown without code blocks.\n\n
"""
    user_prompt += fetch_page_and_all_relevant_links(url, fetch, select)
    return user_prompt[:5_000]  # Truncate if more than 5,000 characters


def stream_brochure(
    company_name,
    url,
    fetch=fetch_website_contents,
    select=select_relevant_links,
    stream=stream_text,
) -> str:
    prompt = get_brochure_user_prompt(company_name, url, fetch, select)
    yield from stream(SYSTEM_PROMPT, prompt)
