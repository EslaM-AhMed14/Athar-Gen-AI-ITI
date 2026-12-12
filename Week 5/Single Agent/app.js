const state = {
  files: [],
  chunks: [],
  embeddings: [],
  scores: [],
  answers: [],
  config: { apiKey: "", modelName: "", embeddingModelName: "" },
  busy: false
};

const els = {
  fileInput: document.querySelector("#fileInput"),
  dropZone: document.querySelector("#dropZone"),
  fileList: document.querySelector("#fileList"),
  fileCount: document.querySelector("#fileCount"),
  statusText: document.querySelector("#statusText"),
  messages: document.querySelector("#messages"),
  chatForm: document.querySelector("#chatForm"),
  questionInput: document.querySelector("#questionInput"),
  sendButton: document.querySelector("#sendButton"),
  clearChat: document.querySelector("#clearChat"),
  stageContent: document.querySelector("#stageContent"),
  stageTitle: document.querySelector("#stageTitle"),
  pipeline: document.querySelector("#pipeline")
};

async function loadConfig() {
  try {
    const response = await fetch(".env");
    if (response.ok) {
      const text = await response.text();
      const values = Object.fromEntries(text.split(/\r?\n/).filter(Boolean).map(line => {
        const i = line.indexOf("=");
        return i >= 0 ? [line.slice(0, i).trim(), line.slice(i + 1).trim()] : [line.trim(), ""];
      }));
      state.config.apiKey = values.GEMINI_API_KEY || "";
      state.config.modelName = values.MODEL_NAME || "gemini-2.0-flash";
      state.config.embeddingModelName = values.EMBEDDING_MODEL_NAME || "text-embedding-004";
    }
  } catch (_) {}
}

async function loadDefaultDocuments() {
  const names = [
    "01_attendance_policy.md",
    "02_grading_policy.md",
    "03_late_submission_policy.md",
    "04_lab_policy.md",
    "05_office_hours.md"
  ];
  const loaded = await Promise.all(names.map(async name => {
    try {
      const res = await fetch(`docs/${name}`);
      if (!res.ok) return null;
      return { name, text: await res.text(), size: (await res.text()).length };
    } catch (_) { return null; }
  }));
  state.files = loaded.filter(Boolean);
  renderFiles();
  buildChunks();
  els.statusText.textContent = `${state.files.length} documents ready`;
  showStage("ingest");
}

function renderFiles() {
  els.fileCount.textContent = state.files.length;
  els.fileList.innerHTML = state.files.map((file, i) => `
    <div class="file-item">
      <span class="file-icon">${file.name.split(".").pop().toUpperCase()}</span>
      <span class="file-name" title="${escapeHtml(file.name)}">${escapeHtml(file.name)}</span>
      <button class="file-remove" type="button" data-remove="${i}" title="Remove">×</button>
    </div>
  `).join("");
}

function buildChunks() {
  state.chunks = [];
  state.files.forEach((file, fileIndex) => {
    const lines = file.text.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    let current = "";
    for (const line of lines) {
      if (line.startsWith("# ") || line.startsWith("## ") || (!current && line.startsWith("-"))) {
        if (current.trim()) state.chunks.push(makeChunk(file, fileIndex, current));
        current = line;
      } else if (line.startsWith("|")) {
        current += `\n${line}`;
      } else {
        current += current ? `\n${line}` : line;
      }
    }
    if (current.trim()) state.chunks.push(makeChunk(file, fileIndex, current));
  });
  state.embeddings = [];
  showStage("chunk");
}

function makeChunk(file, fileIndex, text) {
  return { id: `C${String(state.chunks.length + 1).padStart(2, "0")}`, fileName: file.name, fileIndex, text: text.trim() };
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;" }[char]));
}

async function getEmbedding(text) {
  if (state.config.apiKey) {
    try {
      const model = encodeURIComponent(state.config.embeddingModelName);
      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:embedContent?key=${encodeURIComponent(state.config.apiKey)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: { parts: [{ text }] } })
      });
      if (response.ok) {
        const data = await response.json();
        const values = data.embedding?.values;
        if (values?.length) return values;
      }
    } catch (_) {}
  }
  return hashEmbedding(text, 32);
}

function hashEmbedding(text, size) {
  const vector = new Array(size).fill(0);
  const words = text.toLowerCase().match(/[a-z0-9]+/g) || [];
  words.forEach((word, index) => {
    let hash = 2166136261;
    for (let i = 0; i < word.length; i++) hash = Math.imul(hash ^ word.charCodeAt(i), 16777619);
    vector[Math.abs(hash) % size] += 1 / (1 + index * 0.01);
  });
  return normalize(vector);
}

function normalize(vector) {
  const norm = Math.sqrt(vector.reduce((sum, value) => sum + value * value, 0)) || 1;
  return vector.map(value => value / norm);
}

function cosine(a, b) {
  if (!a?.length || a.length !== b?.length) return 0;
  let dot = 0;
  for (let i = 0; i < a.length; i++) dot += a[i] * b[i];
  return dot;
}

async function prepareEmbeddings() {
  state.embeddings = [];
  for (let i = 0; i < state.chunks.length; i++) {
    state.embeddings.push(await getEmbedding(state.chunks[i].text));
  }
  showStage("embed");
}

async function handleQuestion(question) {
  if (!question.trim() || state.busy) return;
  if (!state.files.length) {
    appendMessage("assistant", "Please upload at least one course document before asking a question.");
    return;
  }
  state.busy = true;
  els.sendButton.disabled = true;
  appendMessage("user", question);
  els.questionInput.value = "";
  const loading = appendLoading();

  setStage("ingest");
  await delay(350);
  setStage("chunk");
  await delay(350);
  await prepareEmbeddings();
  setStage("embed");
  await delay(350);

  setStage("retrieve");
  const queryEmbedding = await getEmbedding(question);
  state.scores = state.chunks.map((chunk, i) => ({
    chunk,
    score: cosine(queryEmbedding, state.embeddings[i] || [])
  })).sort((a, b) => b.score - a.score);
  const top = state.scores.slice(0, 3);
  showStage("retrieve");
  await delay(600);

  setStage("generate");
  const prompt = buildPrompt(question, top);
  showStage("generate", prompt);
  await delay(500);

  setStage("answer");
  const answer = await generateAnswer(prompt, top);
  loading.remove();
  appendMessage("assistant", answer.text, answer.sources);
  state.answers.push({
    question,
    text: answer.text,
    sources: answer.sources,
    scores: state.scores.map(item => ({ chunk: item.chunk, score: item.score })),
    promptLength: prompt.length,
    contextLength: getRetrievedContext(top).length,
    answerLength: answer.text.length,
    embeddingDimension: queryEmbedding.length,
    generationMethod: answer.method
  });
  showStage("answer");

  els.sendButton.disabled = false;
  state.busy = false;
}

function buildPrompt(question, retrieved) {
  const context = getRetrievedContext(retrieved);
  return `Answer only from the retrieved course-document chunks below. If the answer is not supported by them, say exactly: "I couldn't find this in the course documents."

Retrieved chunks:
${context}

Question: ${question}`;
}

function getRetrievedContext(retrieved) {
  return retrieved.map((item, i) =>
    `[Source ${i + 1}: ${item.chunk.fileName} — ${item.chunk.id}]\n${item.chunk.text}`
  ).join("\n\n");
}

async function generateAnswer(prompt, top) {
  if (state.config.apiKey) {
    try {
      const model = encodeURIComponent(state.config.modelName);
      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(state.config.apiKey)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          contents: [{ role: "user", parts: [{ text: prompt }] }],
          generationConfig: { temperature: 0.2 }
        })
      });
      if (response.ok) {
        const data = await response.json();
        const text = data.candidates?.[0]?.content?.parts?.map(p => p.text).join("")?.trim();
        if (text) return { text, sources: top.map(item => item.chunk), method: "Gemini API" };
      }
    } catch (_) {}
  }

  const best = top[0];
  if (!best || best.score < 0.12) {
    return { text: "I couldn't find this in the course documents.", sources: [], method: "Local fallback" };
  }
  return { text: best.chunk.text, sources: top.slice(0, 2).map(item => item.chunk), method: "Local fallback" };
}

function appendMessage(role, text, sources = []) {
  const welcome = document.querySelector(".welcome-message");
  if (welcome) welcome.remove();
  const message = document.createElement("div");
  message.className = `message ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = formatAnswer(text);
  if (role === "assistant" && sources.length) {
    const sourceRow = document.createElement("div");
    sourceRow.className = "sources";
    sources.forEach(source => {
      const chip = document.createElement("span");
      chip.className = "source-chip";
      chip.textContent = `${source.fileName} · ${source.id}`;
      sourceRow.appendChild(chip);
    });
    bubble.appendChild(sourceRow);
  }
  message.appendChild(bubble);
  els.messages.appendChild(message);
  els.messages.scrollTop = els.messages.scrollHeight;
  return message;
}

function appendLoading() {
  const message = document.createElement("div");
  message.className = "message assistant";
  message.innerHTML = `<div class="bubble"><div class="loading-dots"><i></i><i></i><i></i></div></div>`;
  els.messages.appendChild(message);
  els.messages.scrollTop = els.messages.scrollHeight;
  return message;
}

function formatAnswer(text) {
  const safe = escapeHtml(text);
  if (safe.includes("\n- ") || safe.includes("\n")) {
    const lines = safe.split(/\r?\n/).filter(Boolean);
    if (lines.every(line => line.startsWith("- ") || line.startsWith("* "))) {
      return `<ul>${lines.map(line => `<li>${line.replace(/^[-*]\s*/, "")}</li>`).join("")}</ul>`;
    }
  }
  return safe.replace(/\n/g, "<br>");
}

function setStage(stage) {
  els.pipeline.queryAll = null;
  document.queryAll = null;
  const stages = ["ingest", "chunk", "embed", "retrieve", "generate", "answer"];
  const index = stages.indexOf(stage);
  els.pipeline.querySelectorAll(".pipeline-step").forEach((step, i) => {
    step.classList.toggle("active", i === index);
    step.classList.toggle("done", i < index);
  });
  els.stageTitle.textContent = stage.charAt(0).toUpperCase() + stage.slice(1);
  showStage(stage);
}

function showStage(stage, extra) {
  const names = { ingest:"Ingest", chunk:"Chunk", embed:"Embed", retrieve:"Retrieve", generate:"Generate", answer:"Answer" };
  els.stageTitle.textContent = names[stage] || stage;
  const stages = ["ingest","chunk","embed","retrieve","generate","answer"];
  const index = stages.indexOf(stage);
  els.pipeline.querySelectorAll(".pipeline-step").forEach((step, i) => {
    step.classList.toggle("active", i === index);
  });

  if (stage === "ingest") {
    els.stageContent.innerHTML = state.files.length ? state.files.map(file => `
      <article class="stage-card">
        <div class="stage-card-header"><span>${escapeHtml(file.name)}</span><span class="stage-card-meta">${file.text.length} chars</span></div>
        <div class="preview">${escapeHtml(file.text.slice(0, 280))}${file.text.length > 280 ? "…" : ""}</div>
      </article>`).join("") : `<div class="stage-empty">No documents loaded</div>`;
  } else if (stage === "chunk") {
    els.stageContent.innerHTML = state.chunks.map(chunk => `
      <article class="stage-card">
        <div class="stage-card-header"><span class="chunk-id">${chunk.id}</span><span class="stage-card-meta">${escapeHtml(chunk.fileName)}</span></div>
        <div class="chunk-text">${escapeHtml(chunk.text)}</div>
      </article>`).join("") || `<div class="stage-empty">No chunks created</div>`;
  } else if (stage === "embed") {
    els.stageContent.innerHTML = `<div class="metric-grid">
      <div class="metric"><span>Chunks</span><strong>${state.chunks.length}</strong></div>
      <div class="metric"><span>Vector size</span><strong>${state.embeddings[0]?.length || 0}</strong></div>
    </div>` + state.chunks.map((chunk, i) => `
      <article class="stage-card">
        <div class="stage-card-header"><span class="chunk-id">${chunk.id}</span><span class="stage-card-meta">${escapeHtml(chunk.fileName)}</span></div>
        <div class="vector-row">${(state.embeddings[i] || []).slice(0, 6).map(n => `<code>${n.toFixed(4)}</code>`).join("")}</div>
      </article>`).join("");
  } else if (stage === "retrieve") {
    const usedIds = new Set(state.scores.slice(0, 3).map(item => item.chunk.id));
    els.stageContent.innerHTML = `<div class="metric-grid">
      <div class="metric"><span>Chunks scored</span><strong>${state.scores.length}</strong></div>
      <div class="metric"><span>Top used</span><strong>3</strong></div>
    </div>` + state.scores.map(item => `
      <div class="score-row ${usedIds.has(item.chunk.id) ? "used" : ""}">
        <span class="score-name">${escapeHtml(item.chunk.id)} · ${escapeHtml(item.chunk.fileName)}</span>
        <span class="score-value">${item.score.toFixed(3)} ${usedIds.has(item.chunk.id) ? "✓" : ""}</span>
        <div class="score-track"><div class="score-fill" style="width:${Math.max(3, item.score * 100)}%"></div></div>
      </div>`).join("");
  } else if (stage === "generate") {
    els.stageContent.innerHTML = `<div class="stage-card"><div class="stage-card-header"><span>Exact prompt</span><span class="stage-card-meta">${escapeHtml(extra?.length ? `${extra.length} chars` : "")}</span></div>
      <div class="prompt-box">${escapeHtml(extra || "")}</div></div>`;
  } else if (stage === "answer") {
    els.stageContent.innerHTML = state.answers.length ? [...state.answers].reverse().map((answer, answerIndex) => {
      const usedIds = new Set(answer.sources.map(source => source.id));
      const answerNumber = state.answers.length - answerIndex;
      return `<article class="stage-card answer-card">
        <div class="stage-card-header"><span>Answer ${answerNumber}</span><span class="stage-card-meta">${escapeHtml(answer.generationMethod)}</span></div>
        <div class="answer-question">${escapeHtml(answer.question)}</div>
        <div class="metric-grid answer-metrics">
          <div class="metric"><span>Prompt</span><strong>${answer.promptLength} chars</strong></div>
          <div class="metric"><span>Context</span><strong>${answer.contextLength} chars</strong></div>
          <div class="metric"><span>Answer</span><strong>${answer.answerLength} chars</strong></div>
          <div class="metric"><span>Embedding</span><strong>${answer.embeddingDimension} dimensions</strong></div>
        </div>
        <div class="answer-stat-label">Retrieved chunks &amp; similarity</div>
        ${answer.scores.map(item => `<div class="score-row ${usedIds.has(item.chunk.id) ? "used" : ""}">
          <span class="score-name">${escapeHtml(item.chunk.id)} · ${escapeHtml(item.chunk.fileName)}</span>
          <span class="score-value">${item.score.toFixed(3)} ${usedIds.has(item.chunk.id) ? "✓" : ""}</span>
          <div class="score-track"><div class="score-fill" style="width:${Math.max(3, item.score * 100)}%"></div></div>
        </div>`).join("")}
        <div class="answer-stat-label">Final answer</div>
        <div class="chunk-text">${formatAnswer(answer.text)}</div>
        <div class="answer-stat-label">Source chunks used</div>
        ${answer.sources.length ? answer.sources.map(source => `<div class="answer-source"><span class="chunk-id">${escapeHtml(source.id)} · ${escapeHtml(source.fileName)}</span><div class="chunk-text">${escapeHtml(source.text)}</div></div>`).join("") : `<div class="chunk-text">No source chunks used.</div>`}
      </article>`;
    }).join("") : `<div class="stage-empty">Ask a question to see answer statistics</div>`;
  }
}

function delay(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }

els.fileInput.addEventListener("change", event => addFiles([...event.target.files]));
["dragenter", "dragover"].forEach(name => els.dropZone.addEventListener(name, event => {
  event.preventDefault();
  els.dropZone.classList.add("dragging");
}));
["dragleave", "drop"].forEach(name => els.dropZone.addEventListener(name, event => {
  event.preventDefault();
  els.dropZone.classList.remove("dragging");
}));
els.dropZone.addEventListener("drop", event => addFiles([...event.dataTransfer.files]));

async function addFiles(files) {
  const accepted = files.filter(file => /\.(md|txt)$/i.test(file.name)).slice(0, 6);
  for (const file of accepted) {
    if (state.files.some(existing => existing.name === file.name)) continue;
    state.files.push({ name: file.name, text: await file.text(), size: file.size });
  }
  if (state.files.length > 6) state.files = state.files.slice(0, 6);
  renderFiles();
  buildChunks();
  els.statusText.textContent = `${state.files.length} documents ready`;
}

els.fileList.addEventListener("click", event => {
  const button = event.target.closest("[data-remove]");
  if (!button) return;
  state.files.splice(Number(button.dataset.remove), 1);
  renderFiles();
  buildChunks();
  els.statusText.textContent = `${state.files.length} documents ready`;
});

els.chatForm.addEventListener("submit", event => {
  event.preventDefault();
  handleQuestion(els.questionInput.value);
});

els.questionInput.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    els.chatForm.requestSubmit();
  }
});

document.querySelectorAll("[data-question]").forEach(button => {
  button.addEventListener("click", () => handleQuestion(button.dataset.question));
});

els.pipeline.addEventListener("click", event => {
  const step = event.target.closest("[data-stage]");
  if (step) showStage(step.dataset.stage);
});

els.clearChat.addEventListener("click", () => {
  els.messages.innerHTML = "";
  els.messages.innerHTML = `<div class="welcome-message">
    <div class="assistant-avatar"><svg viewBox="0 0 24 24"><path d="M12 3 4.5 6.4v5.2c0 4.7 3.2 7.8 7.5 9.4 4.3-1.6 7.5-4.7 7.5-9.4V6.4L12 3Z"/></svg></div>
    <div class="welcome-copy"><h3>How can I help?</h3><p>Ask me anything about attendance, grading, deadlines, labs, or office hours.</p>
    <div class="suggestions"><button data-question="What is the attendance requirement?">Attendance requirement</button><button data-question="How are course grades calculated?">Grade breakdown</button><button data-question="What happens if I submit work late?">Late submissions</button></div></div>
  </div>`;
  els.messages.querySelectorAll("[data-question]").forEach(button => {
    button.addEventListener("click", () => handleQuestion(button.dataset.question));
  });
});

(async () => {
  await loadConfig();
  await loadDefaultDocuments();
})();
