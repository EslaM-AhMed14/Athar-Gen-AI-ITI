# Course Policy RAG Assistant - Core Spec

**Author / Course TA:** Eslam Ahmed (teaching assistant of the Computer Vision course)

## Goal
A web page that shows how RAG works step by step.

## Tech
HTML + CSS + JavaScript only. No backend. JS calls the Gemini REST API with `fetch()`.
Run: `python -m http.server 8000`

## Config (`.env`)
```
GEMINI_API_KEY=
MODEL_NAME=
EMBEDDING_MODEL_NAME=
```

## Features
1. **Upload:** drag and drop 5-6 files (.md / .txt).
2. **Chat:** ask a question and get an answer.
3. **Pipeline viewer:** shows every stage, live:
   - **Ingest:** file names and text preview.
   - **Chunk:** all chunks with ids.
   - **Embed:** vector size and first few numbers.
   - **Retrieve:** similarity score of every chunk; top 3 marked as used.
   - **Generate:** the exact prompt sent to the chat model.
   - **Answer:** the reply with the source chunks it used.

## Rule
Answer only from the retrieved chunks. If not found, say: "I couldn't find this in the course documents."
