# Writer & Reviewer Multi-Agent - Core Spec

**Author / Course TA:** Eslam Ahmed (teaching assistant of the Computer Vision course)

## Goal
A web page that shows two agents working together to create one good exam question for the Computer Vision course: a **Writer** creates it and a **Reviewer** checks it.

## Tech
HTML + CSS + JavaScript only. No backend. JS calls the Gemini REST API with `fetch()`.
Run: `python -m http.server 8000`

## Config (`.env`)
```
GEMINI_API_KEY=
MODEL_NAME=
```

## Source Content
The Writer builds questions only from `docs/computer_vision_content.md` (loaded with `fetch`). The topic input is matched to a section of this file, and that section is sent to both agents so the Reviewer can check the answer against it.

## Screen (split in two halves)
- **Left half - Writer:** shows each version of the exam question and its model answer.
- **Right half - Reviewer:** shows the feedback for each version and its verdict (APPROVED / NEEDS REVISION).
- **Top bar:** a topic input (e.g. "convolution", "edge detection"), a difficulty selector (easy / medium / hard), and a "Generate" button.
- Each round appears as a card, so the two sides line up and the user sees the conversation: Writer v1 -> Reviewer feedback -> Writer v2 -> Reviewer feedback.
- Each card shows the agent's system prompt (collapsible), status (running / done), and the round number.

## Agents
**Writer:** writes one exam question and its model answer on the given topic and difficulty. When it gets feedback, it rewrites the question to fix every point.

**Reviewer:** checks three things: clear wording, exactly one correct answer, and the right difficulty level. It replies with a verdict (APPROVED or NEEDS REVISION) and short feedback.

## Flow
1. User enters topic and difficulty, then clicks Generate.
2. Writer creates the question (v1).
3. Reviewer reviews it.
4. If APPROVED, stop and show the final question.
5. If NEEDS REVISION, send the feedback to the Writer, who creates v2, and the Reviewer reviews again.
6. **Maximum 2 review rounds.** If the second review still fails, stop and show the last version marked "Not approved - needs human check" with the reviewer's last feedback.

## Final Result
A banner at the bottom shows the final question, the model answer, the number of review rounds used, and the final status.
