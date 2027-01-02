---
title: deep_research
app_file: app.py
sdk: gradio
sdk_version: 6.34.0
---

# Multi-Agent Deep-Research Application

You enter a research question. The app plans a few searches and runs them in parallel. It then combines the results, writes a report with source links and emails it, or simulates the email. The whole run appears in one OpenAI trace.

If you ask in Arabic, the status messages and the report come back in Arabic, right-to-left.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # macOS/Linux: cp .env.example .env
```

Fill in `.env`:

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `PROVIDER` | no | `gemini` | `gemini` uses Gemini models and DuckDuckGo search. `openai` uses OpenAI models and OpenAI's hosted web search |
| `GEMINI_API_KEY` | with `gemini` | | Gemini API key |
| `MODEL_NAME` | no | `gemini-3.5-flash-lite` / `gpt-5.4-mini` | Model used by every agent. It must match the provider |
| `OPENAI_API_KEY` | with `openai`, and for tracing | | Runs OpenAI models and uploads the trace. Traces always go to OpenAI, with either provider. Without this key the app still runs but records no trace |
| `HOW_MANY_SEARCHES` | no | `3` | Maximum number of searches the planner creates |
| `USE_EMAIL` | no | `false` | `true` sends a real email over SMTP, `false` simulates it |
| `EMAIL_ADDRESS`, `EMAIL_APP_PASSWORD`, `EMAIL_SMTP_SERVER` | only if `USE_EMAIL=true` | | The report is sent to `EMAIL_ADDRESS` |

## Run

```bash
python app.py
```

Open the URL that Gradio prints, type a question and press **Research**. The status panel shows:

- the trace link,
- the planned searches,
- the result of each search,
- the email status.

The report appears below the status panel.

## Files

| File | Role |
|---|---|
| `app.py` | Web page (Gradio) |
| `research_manager.py` | Orchestrator: runs the stages in order and combines the evidence |
| `planner_agent.py` | Planner agent: question → a few distinct searches |
| `search_agent.py` | Search agent: one search → summary and sources (title, URL) |
| `provider.py` | Picks Gemini or OpenAI: the model, plus the search tool (DuckDuckGo or OpenAI web search) |
| `writer_agent.py` | Writer agent: evidence → report with source links, using only that evidence |
| `emailer.py` | Emailer: sends or simulates the email and returns the real status |
| `i18n.py` | Detects Arabic and holds the English and Arabic status messages |
| `styles.py` | Page style |

## The trace

Open the link shown at the top of the status panel, or go to https://platform.openai.com/traces and find **Research trace**. The trace contains:

- **Planner Agent**, with the plan it produced.
- One **Search Agent** per search. Each one contains its `web_search` tool call. The search spans overlap in time, which shows they ran in parallel. A failed search is marked as an error.
- **combine_evidence**, with the number of unique sources and the list of failed searches. This is the handoff to the writer.
- **Writer Agent**, with the report.
- **send_email**, with the real status: `sent`, `simulated` or `failed`.

Each agent call shows its own time and token usage.

## Design note

- **Why code orchestration:** the order of the stages never changes: plan, search, combine, write, email. So plain Python runs them in that order instead of letting an agent decide. Every run then follows the same path, and each stage shows up clearly in the trace.
- **Where the parallel part is:** `perform_searches` starts every search at once and awaits them all with `asyncio.gather(..., return_exceptions=True)`. A failed search comes back as an error instead of stopping the run. The report is written from the searches that succeeded, and the failures are passed to the writer so it can list them under Limitations.
- **Why these agents:**
  - The planner only decides *what* to search.
  - The search agent is the only one that browses, and it returns sources so the report can cite them.
  - The writer has no tools. It only sees the collected evidence, so it cannot add facts of its own.
  - The emailer is plain code, not an agent, so the email status it reports is always the real one.
  - Combining the evidence is plain code too: removing duplicate sources and recording failures needs no model.
