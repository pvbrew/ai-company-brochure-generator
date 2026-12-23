from brochure.scraper import parse_html

URL = "https://acme.test/"

HTML = """
<html>
  <head><title> Acme </title></head>
  <body>
    <style>body { color: red }</style>
    <script>track()</script>
    <noscript>Enable JavaScript</noscript>
    <h1>We make anvils</h1>
    <a href="/about">About</a>
    <a href="/about#team">Team</a>
    <a href=" https://jobs.example.org/acme ">Jobs</a>
    <a href="mailto:hi@acme.test">Mail</a>
    <a href="http://[broken">Broken</a>
    <a>No href</a>
  </body>
</html>
"""


def test_extracts_title_and_visible_text():
    page = parse_html(HTML, URL)

    assert page.url == URL
    assert page.title == "Acme"
    assert "We make anvils" in page.text


def test_leaves_out_script_style_and_noscript():
    page = parse_html(HTML, URL)

    assert "track()" not in page.text
    assert "color: red" not in page.text
    assert "Enable JavaScript" not in page.text


def test_links_are_absolute_unique_web_links_in_page_order():
    page = parse_html(HTML, URL)

    assert page.links == ["https://acme.test/about", "https://jobs.example.org/acme"]


def test_handles_a_page_without_title_or_body():
    page = parse_html("<p>Hello</p>", URL)

    assert page.title == ""
    assert page.text == "Hello"
    assert page.links == []


def test_keeps_the_title_out_of_the_text_when_there_is_no_body():
    page = parse_html("<title>Acme</title><p>Hello</p>", URL)

    assert page.title == "Acme"
    assert page.text == "Hello"
