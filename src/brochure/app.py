import gradio as gr
from dotenv import find_dotenv, load_dotenv

from brochure.brochure import stream_brochure
from brochure.cli import EXPECTED_ERRORS


def generate_brochure(company, url, stream=stream_brochure):
    company, url = company.strip(), url.strip()
    if not company or not url:
        raise gr.Error("Enter a company name and a URL.")

    brochure = ""
    try:
        for chunk in stream(company, url):
            brochure += chunk
            yield brochure
    except EXPECTED_ERRORS as error:
        raise gr.Error(str(error)) from error
    except TypeError as error:
        # The SDK raises a plain TypeError when it finds no credentials.
        if "authentication" not in str(error):
            raise
        raise gr.Error(
            "No API credentials found. Set ANTHROPIC_API_KEY in .env."
        ) from error


def build_app():
    with gr.Blocks(title="AI Company Brochure Generator") as demo:
        gr.Markdown("# AI Company Brochure Generator")
        company = gr.Textbox(label="Company name", placeholder="Hugging Face")
        url = gr.Textbox(label="Website URL", placeholder="https://huggingface.co")
        button = gr.Button("Generate brochure", variant="primary")
        output = gr.Markdown()
        button.click(generate_brochure, inputs=[company, url], outputs=output)
    return demo


def main():
    load_dotenv(find_dotenv(usecwd=True))
    build_app().launch()


if __name__ == "__main__":
    main()
