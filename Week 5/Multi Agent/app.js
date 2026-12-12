const topicInput = document.querySelector("#topicInput");
const difficultySelect = document.querySelector("#difficultySelect");
const generateButton = document.querySelector("#generateButton");
const roundsContainer = document.querySelector("#rounds");
const finalResult = document.querySelector("#finalResult");
const errorBanner = document.querySelector("#errorBanner");
const statistics = document.querySelector("#statistics");
const dropZone = document.querySelector("#dropZone");
const sourceFileInput = document.querySelector("#sourceFileInput");
const sourceFilesContainer = document.querySelector("#sourceFiles");
const ragInspector = document.querySelector("#ragInspector");
const ragStepsContainer = document.querySelector("#ragSteps");

const WRITER_PROMPT = `You are the Writer agent for a Computer Vision exam.
Use only the supplied course section. Write exactly one exam question and one model answer.
Match the requested difficulty. Return valid JSON with keys "question", "modelAnswer", and
"sourceReference" (a short exact quote or precise reference from the supplied course section).`;

const REVIEWER_PROMPT = `You are the Reviewer agent for a Computer Vision exam.
Check the question for clear wording, exactly one correct answer, and the requested difficulty.
Use only the supplied course section to verify factual accuracy. Return valid JSON with keys
"verdict" (exactly "APPROVED" or "NEEDS REVISION") and "feedback" (short, actionable text).`;

let config = null;
const additionalSources = [];

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function parseEnv(text) {
  const values = {};
  for (const line of text.split(/\r?\n/)) {
    const match = line.match(/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$/);
    if (match) values[match[1]] = match[2].replace(/^["']|["']$/g, "");
  }
  return values;
}

async function loadConfig() {
  if (config) return config;

  if (window.location.protocol === "file:") {
    throw new Error("Open this app through the local server, not as a file: run `python -m http.server 8000` in the project folder and visit http://localhost:8000/.");
  }

  let response;
  try {
    response = await fetch(new URL(".env", document.baseURI), { cache: "no-store" });
  } catch {
    throw new Error("Could not reach .env. Run `python -m http.server 8000` from the Multi Agent project folder and open http://localhost:8000/.");
  }
  if (!response.ok) {
    throw new Error(`Could not load .env (HTTP ${response.status}). Make sure the server is running from the Multi Agent project folder.`);
  }

  const env = parseEnv(await response.text());
  if (!env.GEMINI_API_KEY || !env.MODEL_NAME) {
    throw new Error("Set GEMINI_API_KEY and MODEL_NAME in .env.");
  }

  config = env;
  return config;
}

async function loadSourceDocuments() {
  const response = await fetch("docs/computer_vision_content.md", { cache: "no-store" });
  if (!response.ok) throw new Error("Could not load docs/computer_vision_content.md.");
  const documents = [{
    name: "docs/computer_vision_content.md",
    content: await response.text()
  }];
  return documents.concat(additionalSources);
}

async function extractPdfText(file) {
  const pdfjs = await import("https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.10.38/pdf.min.mjs");
  pdfjs.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/4.10.38/pdf.worker.min.mjs";

  const buffer = await file.arrayBuffer();
  const pdf = await pdfjs.getDocument({ data: buffer }).promise;
  const pages = [];

  for (let pageNumber = 1; pageNumber <= pdf.numPages; pageNumber += 1) {
    const page = await pdf.getPage(pageNumber);
    const textContent = await page.getTextContent();
    pages.push(textContent.items.map((item) => item.str || "").join(" "));
  }

  return pages.join("\n\n");
}

async function extractSourceFile(file) {
  const name = file.name.toLowerCase();
  if (name.endsWith(".pdf")) return extractPdfText(file);
  if (name.endsWith(".md") || name.endsWith(".markdown") || name.endsWith(".txt") || file.type.startsWith("text/")) {
    return file.text();
  }
  throw new Error(`Unsupported file type: ${file.name}`);
}

function renderSourceFiles() {
  sourceFilesContainer.replaceChildren();

  for (const [index, source] of additionalSources.entries()) {
    const chip = document.createElement("div");
    chip.className = "source-file";
    chip.innerHTML = `
      <span class="source-file-name" title="${escapeHtml(source.name)}">${escapeHtml(source.name)}</span>
      <button type="button" aria-label="Remove ${escapeHtml(source.name)}">x</button>
    `;
    chip.querySelector("button").addEventListener("click", () => {
      additionalSources.splice(index, 1);
      renderSourceFiles();
    });
    sourceFilesContainer.appendChild(chip);
  }
}

async function addSourceFiles(fileList) {
  clearError();
  const files = Array.from(fileList);

  for (const file of files) {
    if (additionalSources.some((source) => source.name === file.name)) continue;
    if (file.size > 10 * 1024 * 1024) {
      showError(`${file.name} is larger than the 10 MB limit.`);
      continue;
    }

    try {
      const content = (await extractSourceFile(file)).trim();
      if (!content) throw new Error(`${file.name} contains no readable text.`);
      additionalSources.push({
        name: file.name,
        content: content.slice(0, 100000)
      });
    } catch (error) {
      showError(error instanceof Error ? error.message : `Could not read ${file.name}.`);
    }
  }

  renderSourceFiles();
  sourceFileInput.value = "";
}

function normalize(value) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

function sourceLinkMarkup(sectionTitle) {
  if (sectionTitle.includes("docs/computer_vision_content.md")) {
    return ` — <a href="docs/computer_vision_content.md" target="_blank" rel="noreferrer">View course source</a>`;
  }
  return " — Uploaded source (details in RAG process)";
}

function chunkDocuments(documents) {
  const chunks = [];

  for (const document of documents) {
    const text = document.content.trim();
    const hasHeadings = /^#{1,3}\s+/m.test(text);
    const parts = hasHeadings
      ? text.split(/(?=^#{1,3}\s+)/m).filter((part) => part.trim())
      : text.split(/\n\s*\n/).filter((part) => part.trim());

    for (const [index, part] of parts.entries()) {
      const heading = part.match(/^#{1,3}\s+([^\n]+)/)?.[1]?.trim();
      const firstLine = part.trim().split(/\r?\n/, 1)[0].replace(/^#+\s*/, "").trim();
      chunks.push({
        source: document.name,
        title: heading || firstLine.slice(0, 90) || `Section ${index + 1}`,
        content: part.trim()
      });
    }
  }

  return chunks;
}

function retrieveRelevantChunks(topic, chunks) {
  const queryTerms = Array.from(new Set(normalize(topic).split(" ").filter((term) => term.length > 1)));
  if (!queryTerms.length) return { queryTerms, ranked: [], selected: [] };

  const ranked = chunks.map((chunk) => {
    const searchable = normalize(`${chunk.title} ${chunk.content}`);
    const matchedTerms = queryTerms.filter((term) => searchable.includes(term));
    const score = Math.round((matchedTerms.length / queryTerms.length) * 100);
    return { ...chunk, matchedTerms, score };
  }).sort((left, right) => right.score - left.score);

  return {
    queryTerms,
    ranked,
    selected: ranked.filter((chunk) => chunk.score > 0).slice(0, 4)
  };
}

function extractJson(text) {
  const fenced = text.match(/```(?:json)?\s*([\s\S]*?)```/i);
  const candidate = fenced ? fenced[1] : text;
  const start = candidate.indexOf("{");
  const end = candidate.lastIndexOf("}");
  if (start === -1 || end === -1) throw new Error("Gemini did not return JSON.");
  return JSON.parse(candidate.slice(start, end + 1));
}

async function callGemini(systemPrompt, userPrompt) {
  const currentConfig = await loadConfig();
  const endpoint =
    `https://generativelanguage.googleapis.com/v1beta/models/` +
    `${encodeURIComponent(currentConfig.MODEL_NAME)}:generateContent` +
    `?key=${encodeURIComponent(currentConfig.GEMINI_API_KEY)}`;

  const startedAt = performance.now();
  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: systemPrompt }] },
      contents: [{ role: "user", parts: [{ text: userPrompt }] }],
      generationConfig: {
        temperature: 0.4,
        responseMimeType: "application/json"
      }
    })
  });

  if (!response.ok) {
    const details = await response.text();
    throw new Error(`Gemini API error (${response.status}). ${details.slice(0, 300)}`);
  }

  const data = await response.json();
  const text = data.candidates?.[0]?.content?.parts?.map((part) => part.text || "").join("");
  if (!text) throw new Error("Gemini returned no answer.");
  return {
    data: extractJson(text),
    usage: data.usageMetadata || {},
    latencyMs: Math.round(performance.now() - startedAt),
    finishReason: data.candidates?.[0]?.finishReason || "UNKNOWN"
  };
}

function createWriterCard(round, status, prompt, writer = null, metadata = null, sectionTitle = "") {
  return `
    <article class="card writer-card">
      <div class="card-header">
        <strong>Writer · v${round}</strong>
        <span class="status ${status}">${status}</span>
      </div>
      <div class="card-body">
        ${
          writer
            ? `<span class="label">Exam question</span><p>${escapeHtml(writer.question)}</p>
               <span class="label" style="margin-top:14px">Model answer</span><p>${escapeHtml(writer.modelAnswer)}</p>
               <div class="source-reference">
                 <strong>Reference:</strong>
                 ${escapeHtml(writer.sourceReference || sectionTitle)}
                 ${sourceLinkMarkup(sectionTitle)}
               </div>
               ${metadata ? `<div class="source-reference"><strong>Generation:</strong> ${metadata.latencyMs} ms · ${metadata.usage.promptTokenCount || 0} prompt tokens · ${metadata.usage.candidatesTokenCount || 0} output tokens · finish: ${escapeHtml(metadata.finishReason)}</div>` : ""}`
            : `<p>Writing exam question...</p>`
        }
      </div>
      <details class="prompt">
        <summary>System prompt</summary>
        <pre>${escapeHtml(prompt)}</pre>
      </details>
    </article>
  `;
}

function createReviewerCard(round, status, prompt, review = null, metadata = null) {
  return `
    <article class="card reviewer-card">
      <div class="card-header">
        <strong>Reviewer · Round ${round}</strong>
        <span class="status ${status}">${status}</span>
      </div>
      <div class="card-body">
        ${
          review
            ? `<span class="verdict ${review.verdict === "APPROVED" ? "approved" : "needs-revision"}">${escapeHtml(review.verdict)}</span>
               <p>${escapeHtml(review.feedback)}</p>
               ${metadata ? `<div class="source-reference"><strong>Review stats:</strong> ${metadata.latencyMs} ms · ${metadata.usage.promptTokenCount || 0} prompt tokens · ${metadata.usage.candidatesTokenCount || 0} output tokens · finish: ${escapeHtml(metadata.finishReason)}</div>` : ""}`
            : `<p>Checking wording, uniqueness, and difficulty...</p>`
        }
      </div>
      <details class="prompt">
        <summary>System prompt</summary>
        <pre>${escapeHtml(prompt)}</pre>
      </details>
    </article>
  `;
}

function addRound(round, writerPrompt, reviewerPrompt) {
  const row = document.createElement("div");
  row.className = "round-row";
  row.id = `round-${round}`;
  row.innerHTML =
    createWriterCard(round, "running", writerPrompt) +
    createReviewerCard(round, "running", reviewerPrompt);
  roundsContainer.appendChild(row);
  return row;
}

function updateCard(row, writer, review, round) {
  row.innerHTML =
    createWriterCard(round, "done", WRITER_PROMPT, writer, writer.metadata, writer.sectionTitle) +
    createReviewerCard(round, "done", REVIEWER_PROMPT, review, review.metadata);
}

function showFinal(writer, review, roundsUsed, topic, difficulty, sectionTitle) {
  const approved = review?.verdict === "APPROVED";
  finalResult.hidden = false;
  finalResult.className = `final-result ${approved ? "approved" : "not-approved"}`;
  finalResult.innerHTML = `
    <h2>${approved ? "Approved final question" : "Not approved - needs human check"}</h2>
    <div class="final-meta">
      <span>Topic: ${escapeHtml(topic)}</span>
      <span>Difficulty: ${escapeHtml(difficulty)}</span>
      <span>Generated from: ${escapeHtml(sectionTitle)}</span>
      <span>Review rounds used: ${roundsUsed}</span>
      <span>Status: ${approved ? "APPROVED" : "NEEDS HUMAN CHECK"}</span>
    </div>
    <span class="label">Exam question</span>
    <p>${escapeHtml(writer.question)}</p>
    <span class="label" style="margin-top:14px">Model answer</span>
    <p>${escapeHtml(writer.modelAnswer)}</p>
    <div class="source-reference">
      <strong>Answer reference:</strong>
      ${escapeHtml(writer.sourceReference || sectionTitle)}
      ${sourceLinkMarkup(sectionTitle)}
    </div>
  `;
}

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.hidden = false;
}

function resetRagProcess() {
  ragInspector.hidden = false;
  ragStepsContainer.replaceChildren();
}

function setRagStep(id, title, status, description, details = "") {
  let step = ragStepsContainer.querySelector(`[data-step-id="${id}"]`);
  if (!step) {
    step = document.createElement("li");
    step.className = "rag-step";
    step.dataset.stepId = id;
    ragStepsContainer.appendChild(step);
  }

  step.className = `rag-step ${status}`;
  step.innerHTML = `
    <div class="rag-step-title">
      <span>${escapeHtml(title)}</span>
      <span class="rag-step-status">${escapeHtml(status)}</span>
    </div>
    <p>${escapeHtml(description)}</p>
    ${details ? `<details><summary>View process details</summary><pre class="rag-chunk">${escapeHtml(details)}</pre></details>` : ""}
  `;
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.hidden = true;
}

async function generate() {
  const topic = topicInput.value.trim();
  if (!topic) {
    showError("Enter a topic first.");
    topicInput.focus();
    return;
  }

  const difficulty = difficultySelect.value;
  generateButton.disabled = true;
  clearError();
  roundsContainer.replaceChildren();
  finalResult.hidden = true;
  resetRagProcess();
  statistics.hidden = false;
  document.querySelector("#statTopic").textContent = topic;
  document.querySelector("#statDifficulty").textContent = difficulty;
  document.querySelector("#statRounds").textContent = "0";
  document.querySelector("#statCalls").textContent = "0";
  document.querySelector("#statPromptTokens").textContent = "0";
  document.querySelector("#statOutputTokens").textContent = "0";
  document.querySelector("#statTotalTokens").textContent = "0";
  document.querySelector("#statElapsed").textContent = "0 ms";
  let apiCalls = 0;
  let promptTokens = 0;
  let outputTokens = 0;
  let totalTokens = 0;
  const startedAt = performance.now();

  try {
    setRagStep("sources", "Load source documents", "running", "Loading course content and any uploaded files.");
    const sourceDocuments = await loadSourceDocuments();
    const sourceDetails = sourceDocuments
      .map((document) => `${document.name} — ${document.content.length.toLocaleString()} characters`)
      .join("\n");
    setRagStep(
      "sources",
      "Load source documents",
      "done",
      `${sourceDocuments.length} source document(s) ready.`,
      sourceDetails
    );

    setRagStep("chunk", "Split documents into searchable chunks", "running", "Creating heading- or paragraph-based chunks.");
    const chunks = chunkDocuments(sourceDocuments);
    setRagStep(
      "chunk",
      "Split documents into searchable chunks",
      "done",
      `${chunks.length} chunks prepared for retrieval.`
    );

    setRagStep("retrieve", "Retrieve context for topic", "running", `Matching "${topic}" against source chunks.`);
    const retrieval = retrieveRelevantChunks(topic, chunks);
    const candidateDetails = retrieval.ranked.slice(0, 8).map((chunk, index) =>
      `${index + 1}. ${chunk.source} → ${chunk.title}\n   Score: ${chunk.score}% | Matched terms: ${chunk.matchedTerms.join(", ") || "none"}`
    ).join("\n\n");
    setRagStep(
      "retrieve",
      "Retrieve context for topic",
      "done",
      `${retrieval.selected.length} relevant chunk(s) selected from ${chunks.length}; lexical keyword matching (not vector search).`,
      `Query terms: ${retrieval.queryTerms.join(", ") || "none"}\n\nRanked candidates:\n${candidateDetails || "No candidates."}`
    );

    if (!retrieval.selected.length) {
      setRagStep("context", "Build grounded context", "error", "No chunks matched the topic. Add a matching source or use a topic found in the content.");
      throw new Error("No source content matched that topic, so generation was stopped to avoid an ungrounded question.");
    }

    const section = retrieval.selected
      .map((chunk) => `[Source: ${chunk.source} | Section: ${chunk.title} | Match: ${chunk.score}%]\n${chunk.content}`)
      .join("\n\n---\n\n");
    const sectionTitle = Array.from(new Set(retrieval.selected.map((chunk) =>
      `${chunk.title} (${chunk.source})`
    ))).join("; ");
    const contextDetails = retrieval.selected.map((chunk, index) =>
      `Retrieved chunk ${index + 1}\nSource: ${chunk.source}\nSection: ${chunk.title}\nMatch score: ${chunk.score}%\n\n${chunk.content}`
    ).join("\n\n====================\n\n");
    setRagStep(
      "context",
      "Build grounded context",
      "done",
      `${retrieval.selected.length} selected chunk(s), ${section.length.toLocaleString()} characters. This exact context goes to both agents.`,
      contextDetails
    );
    document.querySelector("#statSection").textContent = sectionTitle;
    document.querySelector("#statModel").textContent = (await loadConfig()).MODEL_NAME;

    let writer = null;
    let review = null;
    let feedback = "";

    for (let round = 1; round <= 2; round += 1) {
      const row = addRound(round, WRITER_PROMPT, REVIEWER_PROMPT);

      const writerPrompt = feedback
        ? `Course section:\n${section}\n\nTopic: ${topic}\nDifficulty: ${difficulty}\n
Reviewer feedback from round ${round - 1}:\n${feedback}\n
Rewrite the question and model answer to fix every feedback point.`
        : `Course section:\n${section}\n\nTopic: ${topic}\nDifficulty: ${difficulty}\n
Create the exam question and model answer.`;

      const writerStepId = `writer-${round}`;
      setRagStep(
        writerStepId,
        `Writer generation · round ${round}`,
        "running",
        "Sending retrieved context and question instructions to Gemini.",
        `System prompt:\n${WRITER_PROMPT}\n\nUser prompt:\n${writerPrompt}`
      );
      const writerResult = await callGemini(WRITER_PROMPT, writerPrompt);
      writer = writerResult.data;
      writer.metadata = writerResult;
      writer.sectionTitle = sectionTitle;
      apiCalls += 1;
      promptTokens += writerResult.usage.promptTokenCount || 0;
      outputTokens += writerResult.usage.candidatesTokenCount || 0;
      totalTokens += writerResult.usage.totalTokenCount || 0;
      setRagStep(
        writerStepId,
        `Writer generation · round ${round}`,
        "done",
        `Response received in ${writerResult.latencyMs} ms; ${writerResult.usage.totalTokenCount || 0} tokens.`,
        `Response:\n${JSON.stringify(writerResult.data, null, 2)}\n\nFinish reason: ${writerResult.finishReason}`
      );
      if (!writer.question || !writer.modelAnswer) {
        throw new Error("The Writer returned an incomplete question.");
      }

      row.innerHTML =
        createWriterCard(round, "done", WRITER_PROMPT, writer) +
        createReviewerCard(round, "running", REVIEWER_PROMPT);

      const reviewerPrompt =
        `Course section:\n${section}\n\nTopic: ${topic}\nDifficulty: ${difficulty}\n\n` +
        `Question:\n${writer.question}\n\nModel answer:\n${writer.modelAnswer}\n\n` +
        `Review whether the wording is clear, exactly one answer is correct, and the difficulty is appropriate.`;

      const reviewerStepId = `reviewer-${round}`;
      setRagStep(
        reviewerStepId,
        `Reviewer check · round ${round}`,
        "running",
        "Sending the same retrieved context with the generated question and answer.",
        `System prompt:\n${REVIEWER_PROMPT}\n\nUser prompt:\n${reviewerPrompt}`
      );
      const reviewerResult = await callGemini(REVIEWER_PROMPT, reviewerPrompt);
      review = reviewerResult.data;
      review.metadata = reviewerResult;
      apiCalls += 1;
      promptTokens += reviewerResult.usage.promptTokenCount || 0;
      outputTokens += reviewerResult.usage.candidatesTokenCount || 0;
      totalTokens += reviewerResult.usage.totalTokenCount || 0;
      setRagStep(
        reviewerStepId,
        `Reviewer check · round ${round}`,
        "done",
        `Verdict: ${review.verdict || "Invalid"}; response received in ${reviewerResult.latencyMs} ms.`,
        `Response:\n${JSON.stringify(reviewerResult.data, null, 2)}\n\nFinish reason: ${reviewerResult.finishReason}`
      );
      if (!review.verdict || !["APPROVED", "NEEDS REVISION"].includes(review.verdict)) {
        throw new Error("The Reviewer returned an invalid verdict.");
      }
      if (!review.feedback) review.feedback = "No feedback was provided.";

      updateCard(row, writer, review, round);
      document.querySelector("#statRounds").textContent = String(round);
      document.querySelector("#statCalls").textContent = String(apiCalls);
      document.querySelector("#statPromptTokens").textContent = String(promptTokens);
      document.querySelector("#statOutputTokens").textContent = String(outputTokens);
      document.querySelector("#statTotalTokens").textContent = String(totalTokens);
      document.querySelector("#statElapsed").textContent = `${Math.round(performance.now() - startedAt)} ms`;

      if (review.verdict === "APPROVED") break;
      feedback = review.feedback;
    }

    showFinal(
      writer,
      review,
      review.verdict === "APPROVED" ? roundsUsed(review, roundsContainer) : 2,
      topic,
      difficulty,
      sectionTitle
    );
  } catch (error) {
    for (const step of ragStepsContainer.querySelectorAll(".rag-step.running")) {
      step.classList.replace("running", "error");
      step.querySelector(".rag-step-status").textContent = "error";
      const description = step.querySelector("p");
      description.textContent = `${description.textContent} ${error instanceof Error ? error.message : ""}`.trim();
    }
    showError(error instanceof Error ? error.message : "An unexpected error occurred.");
  } finally {
    document.querySelector("#statElapsed").textContent = `${Math.round(performance.now() - startedAt)} ms`;
    generateButton.disabled = false;
  }
}

function roundsUsed(review, container) {
  return container.querySelectorAll(".round-row").length;
}

generateButton.addEventListener("click", generate);
topicInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") generate();
});

dropZone.addEventListener("click", () => sourceFileInput.click());
dropZone.addEventListener("keydown", (event) => {
  if (event.key === "Enter" || event.key === " ") {
    event.preventDefault();
    sourceFileInput.click();
  }
});
sourceFileInput.addEventListener("change", () => addSourceFiles(sourceFileInput.files));

for (const eventName of ["dragenter", "dragover"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.add("dragging");
  });
}

for (const eventName of ["dragleave", "drop"]) {
  dropZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropZone.classList.remove("dragging");
  });
}

dropZone.addEventListener("drop", (event) => addSourceFiles(event.dataTransfer.files));
