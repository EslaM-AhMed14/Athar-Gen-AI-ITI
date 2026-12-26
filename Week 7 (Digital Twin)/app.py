from openai import OpenAI, OpenAIError
from context import TWIN_SYSTEM_PROMPT
from tools import tools, handle_tool_calls
from styles import CSS, JS, EXAMPLES, EXAMPLE_ICONS, THEME, TWIN_MARK
from dotenv import load_dotenv
import gradio as gr
import os

load_dotenv(override=True)

MODEL_NAME = os.getenv("MODEL_NAME") or "gemini-3.5-flash-lite"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BASE_URL = os.getenv(
    "BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
)

if not GEMINI_API_KEY:
    raise RuntimeError("Set GEMINI_API_KEY in the environment or .env file.")

openai = OpenAI(api_key=GEMINI_API_KEY, base_url=BASE_URL)

system = [{"role": "system", "content": TWIN_SYSTEM_PROMPT}]


def answer(message, history):
    messages = system + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = handle_tool_calls(tool_calls)
        messages.append(message.model_dump(exclude_none=True))
        messages.extend(results)
        response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    return response.choices[0].message.content


def chat(message, history):
    try:
        return answer(message, history)
    except OpenAIError as error:
        print(f"Model request failed: {error}", flush=True)
        return "I couldn't reach the AI service, so your question wasn't answered. Wait a moment, then send it again."


if __name__ == "__main__":
    gr.ChatInterface(
        chat,
        examples=EXAMPLES,
        example_icons=EXAMPLE_ICONS,
        cache_examples=False,
        title="Eslam Ahmed",
        description="Software engineer and computer science teaching assistant",
        chatbot=gr.Chatbot(
            elem_id="twin-chat",
            show_label=False,
            placeholder=(
                "## I'm Eslam's AI twin.<br>What would you like to know?\n\n"
                "Ask about my studies, projects or teaching. My answers come from my CV and profile."
            ),
            avatar_images=(None, TWIN_MARK),
            buttons=["copy", "copy_all"],
        ),
        textbox=gr.Textbox(
            elem_id="twin-input",
            label="Your question",
            show_label=False,
            container=False,
            placeholder="Ask about my work",
            submit_btn=True,
            stop_btn=True,
        ),
    ).launch(css=CSS, js=JS, theme=THEME, favicon_path=TWIN_MARK)
