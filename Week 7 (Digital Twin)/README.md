# Digital Twin

A Gradio chat app that answers visitors' questions about Eslam Ahmed's career, studies and projects. It uses Gemini models through the OpenAI-compatible SDK. When a visitor leaves contact details, or asks something the twin can't answer, the app can send a notification through Pushover.

## What visitors see

- A navy and blue page with a gold accent, in light and dark mode.
- Four suggested questions on the first screen.
- Replies in Arabic or English. Each paragraph is shown right-to-left or left-to-right to match its language.
- A clear message asking the visitor to try again if Gemini can't be reached, instead of an error screen.

## Project files

- `app.py`: Gradio UI, Gemini client setup and the chat and tool-call loop.
- `context.py`: reads `ESLAM_Cv.pdf` and `summary.txt` to build the assistant prompt.
- `tools.py`: the contact and unanswered-question tools, which send Pushover notifications.
- `styles.py`: theme, page styling, suggested questions and browser behaviour.
- `assets/`: the twin logo (used for the favicon and reply avatar) and the suggested-question icons.
- `ESLAM_Cv.pdf`, `summary.txt`: the profile the twin answers from.
- `.env.example`: template for the local `.env` file.
- `requirements.txt`: Python dependencies.

## Run locally on Windows

Tested with Python 3.10.10 and Gradio 6.34.0. The app needs Gradio 6 or later.

```powershell
cd "Week 7 (Digital Twin)"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy the template and fill in your keys:

```powershell
Copy-Item .env.example .env
```

| Variable | Required | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Gemini API key. The app stops at startup without it. |
| `BASE_URL` | No | OpenAI-compatible endpoint. Defaults to Gemini's. |
| `MODEL_NAME` | No | Defaults to `gemini-3.5-flash-lite`. |
| `PUSHOVER_USER`, `PUSHOVER_TOKEN` | No | Pushover notifications. Without valid values, chat still works but notifications fail without any warning. |

Start the app from inside the `Week 7` folder, because `context.py` opens the CV and summary by relative path:

```powershell
python app.py
```

Open <http://127.0.0.1:7860>.

## Privacy

The twin can repeat anything in `ESLAM_Cv.pdf` and `summary.txt` to any visitor. Before sharing the app publicly, remove personal details you don't want visitors to see, such as phone number or date of birth, from the copy the app reads.

## Design choice

Text direction is set for each block of content instead of forcing the whole chat to right-to-left. Arabic stays readable, while English code and technical names keep their left-to-right order.
