# AI Company Brochure Generator

A command-line tool and web page which write a short company brochure from the company's website.

## What it does

1. Scrapes the landing page with `requests` and BeautifulSoup.
2. Asks Claude which of its links are useful for a brochure, such as About or Careers pages. The reply follows a JSON schema and is validated with Pydantic.
3. Reads those pages, skipping any that fail to load.
4. Streams a Markdown brochure to the terminal or the web page, aimed at customers, investors and recruits.

## Example

```bash
uv run python -m brochure "Hugging Face" https://huggingface.co
```

Part of the output from a real run with `claude-haiku-5-5`:

```markdown
# Hugging Face: The AI Community Building the Future

**The collaboration platform for the machine learning community.** Hugging Face hosts models, datasets, and applications, and builds the open-source tools that many AI developers rely on.

## What We Offer

- **Models:** Over 2 million models to browse, including trending releases from leading labs. Hosting for public models, datasets, and applications is unlimited.
- **Datasets:** More than 500,000 datasets across text, image, video, audio, 3D, and tabular data.
- **Spaces:** Over 1 million applications, from interactive demos to agent tools, many running on free or paid GPU hardware.

[...]

## Our Customers

Over 400,000 organizations use Hugging Face, including:

- **Big tech and AI leaders:** Google, Microsoft, Amazon, Meta, NVIDIA, AMD, Anthropic, IBM, Qwen
- **Enterprises:** Shopify, Airbnb, Roblox, DoorDash, Salesforce AI Research, ServiceNow
- **Research and non-profits:** Ai2, IBM Research, Toyota Research Institute

[...]
```

## Setup

You need Python 3.13 or newer, [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

```bash
uv sync
cp .env.example .env
```

Then put your key in `.env`:

```text
ANTHROPIC_API_KEY=your-key-here
```

The default model is `claude-haiku-5-5`. To use another one, set `BROCHURE_MODEL` in `.env`.

## Usage

```bash
uv run python -m brochure "Company name" https://example.com
```

The URL needs to start with `http://` or `https://`. Each run makes billed API calls.

To save the brochure to a file:

```bash
uv run python -m brochure "Company name" https://example.com > brochure.md
```

## Web page

There is also a small web page, built with Gradio. Gradio is an optional dependency, so install and run it with:

```bash
uv run --extra ui python -m brochure.app
```

Then open the local address it prints, usually `http://127.0.0.1:7860`. Each brochure makes billed API calls.

![Web page showing the company name and URL fields with a generated brochure](docs/img.png)

## Tests

```bash
uv run --extra ui pytest
```

The tests use fakes in place of the model and the websites, so they need no API key or network. Without the `ui` extra, the web page test is skipped.

## Limitations

- Each page's text is cut to 5,000 characters, so anything further down a long page is left out.
- The links the model picks are not checked against the page, and their number is not capped.
- Pages which need JavaScript to show their text will not scrape well.

## Notes

This project started from the company brochure exercise in Ed Donner's LLM engineering course on Udemy. It has its own web scraper, is organised as a package with a command-line interface and a web page, and has a test suite.

## Licence

[MIT](LICENSE)
