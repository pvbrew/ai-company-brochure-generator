from dataclasses import dataclass
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class Page:
    url: str
    title: str
    text: str
    links: list[str]


def parse_html(html, url) -> Page:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""

    body = soup.body or soup
    for irrelevant in body(["script", "style", "noscript", "title"]):
        irrelevant.decompose()
    text = body.get_text(separator="\n", strip=True)

    links: dict[str, None] = {}

    for anchor in soup.find_all("a", href=True):
        try:
            link = urldefrag(urljoin(url, anchor["href"].strip())).url
            scheme = urlparse(link).scheme
        except ValueError:  # malformed href, such as an unclosed IPv6 bracket
            continue
        if scheme in ("http", "https"):
            links[link] = None

    return Page(url, title, text, list(links))


def fetch_website_contents(url) -> Page:
    response = requests.get(
        url,
        headers={"User-Agent": "brochure-generator/0.1"},
        timeout=15,
    )
    response.raise_for_status()
    return parse_html(response.content, response.url)
