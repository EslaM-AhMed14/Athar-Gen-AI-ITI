import gradio as gr
from dotenv import load_dotenv
from research_manager import ResearchManager
from i18n import detect_language
from styles import CSS, JS, EXAMPLES, HEADER_HTML, THEME

load_dotenv(override=True)


async def run(query: str):
    rtl = detect_language(query) == "ar"  # Arabic questions get right-to-left panels
    async for status_update, report_text in ResearchManager().run(query):
        yield gr.update(value=status_update, rtl=rtl), gr.update(value=report_text, rtl=rtl)


with gr.Blocks(title="Deep Research") as ui:
    gr.HTML(HEADER_HTML)

    with gr.Row(elem_classes="dr-query-row"):
        query_textbox = gr.Textbox(
            placeholder="Type a research question…  ·  اكتب سؤالك البحثي…",
            show_label=False,
            container=False,
            autofocus=True,
            elem_id="dr-query",
            scale=5,
        )
        run_button = gr.Button("Research", variant="primary", elem_id="dr-run", scale=1)

    gr.HTML('<div class="dr-section-label">Try one</div>')
    gr.Examples(examples=EXAMPLES, inputs=query_textbox, elem_id="dr-examples")

    status = gr.Markdown(elem_id="dr-status")
    report = gr.Markdown(elem_id="dr-report")

    run_button.click(run, inputs=query_textbox, outputs=[status, report])
    query_textbox.submit(run, inputs=query_textbox, outputs=[status, report])


if __name__ == "__main__":
    ui.launch(css=CSS, js=JS, theme=THEME)
