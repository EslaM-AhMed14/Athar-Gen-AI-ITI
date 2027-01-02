"""Look and feel for the deep research app, in the same style as the Week 7 digital twin:
navy header band, blue and gold accents, a doubled initial as the logo, rounded tiles.

Colours, fonts and radii live in THEME (light value, then `_dark` value).
CSS only handles layout and the few things the theme can't reach.
Gradio splits CSS selectors at every comma when it scopes them, so don't use `:is(a, b)`.
"""

import gradio as gr

EXAMPLES = [
    "Most popular AI Agent frameworks in 2026",
    "Most commercially successful Agentic AI implementations in 2026",
    "Celebrities who don't like cheese",
    "ما أبرز تطبيقات الذكاء الاصطناعي في التعليم في الدول العربية؟",
]

HEADER_HTML = """
<div class="dr-band">
  <div class="dr-mark" aria-hidden="true"><span>R</span><span>R</span></div>
  <div>
    <h1>Deep Research</h1>
    <p>Plans the searches, runs them in parallel and writes a report with sources</p>
  </div>
</div>
"""

THEME = gr.themes.Base(
    font=[gr.themes.GoogleFont("Schibsted Grotesk", weights=(400, 600, 800)), "Segoe UI", "system-ui", "sans-serif"],
    font_mono=["Cascadia Code", "Consolas", "monospace"],
).set(
    body_background_fill="#f5f8fc",
    body_background_fill_dark="#0a1424",
    body_text_color="#0f2138",
    body_text_color_dark="#e9f1fa",
    body_text_color_subdued="#52627a",
    body_text_color_subdued_dark="#a3b4ca",
    background_fill_primary="#ffffff",
    background_fill_primary_dark="#122038",
    background_fill_secondary="#e4edf6",
    background_fill_secondary_dark="#1a2b47",
    border_color_primary="#c8d6e6",
    border_color_primary_dark="#2b3f5e",
    block_background_fill="transparent",
    block_background_fill_dark="transparent",
    block_border_width="0px",
    block_shadow="none",
    input_background_fill="#ffffff",
    input_background_fill_dark="#122038",
    input_placeholder_color="#66768c",
    input_placeholder_color_dark="#8a9bb3",
    link_text_color="#12678f",
    link_text_color_dark="#6cc3ec",
    link_text_color_hover="#0c4a68",
    link_text_color_hover_dark="#a3daf4",
    link_text_color_visited="#12678f",
    link_text_color_visited_dark="#6cc3ec",
)

CSS = """
footer { display: none !important; }

/* ---------- Palette the theme has no slots for (same as Week 7) ---------- */
.gradio-container {
  --band: #0f2a4a;
  --band-soft: #c6dbef;
  --twin-back: #7cc8ee;
  --accent: #ecad0a;
  --tile: #dcecf8;
  --tile-hover: #c2def3;
  --tile-text: #0f2a4a;
  --heading: #145a91;
  --marker: #b98500;
  --tint: #e3eef8;
  --focus: #1a7fb5;
  --send: #ecad0a;
  --send-hover: #ffc531;
  --send-text: #0a1d33;
  max-width: 860px !important;
  margin: 0 auto !important;
  padding: 24px 16px 48px !important;
}
.dark .gradio-container, .dark.gradio-container {
  --band: #12305a;
  --tile: #133352;
  --tile-hover: #1b4570;
  --tile-text: #d6ecfb;
  --heading: #8fcff2;
  --marker: #ecad0a;
  --tint: #16304e;
  --focus: #4cb8ea;
}
.html-container { padding: 0 !important; }

/* ---------- Header band with the doubled initial ---------- */
.dr-band {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px 28px;
  border-radius: 16px;
  background: var(--band);
}
.dr-mark { position: relative; flex: 0 0 52px; height: 52px; }
.dr-mark span {
  position: absolute;
  left: 0;
  top: -4px;
  font-size: 54px;
  font-weight: 800;
  line-height: 52px;
  color: transparent;
  -webkit-text-stroke: 1.5px var(--twin-back);
}
.dr-mark span + span { left: 8px; top: 1px; color: var(--accent); -webkit-text-stroke: 0; }
.dr-band h1 { margin: 0 !important; color: #ffffff !important; font-size: 26px; font-weight: 800; line-height: 1.2; }
.dr-band p { margin: 4px 0 0; color: var(--band-soft); font-size: 15px; line-height: 1.4; }

/* ---------- Question box and gold button ---------- */
.dr-query-row {
  gap: 8px !important;
  margin-top: 20px;
  padding: 6px;
  border: 1px solid var(--border-color-primary);
  border-radius: 16px;
  background: var(--input-background-fill);
  align-items: stretch !important;
}
.dr-query-row:focus-within { border-color: var(--focus); box-shadow: 0 0 0 1px var(--focus); }
#dr-query textarea, #dr-query input {
  min-height: 44px;
  padding: 10px 12px;
  border: 0 !important;
  background: transparent !important;
  box-shadow: none !important;
  font-size: 16px;
  line-height: 24px;
  resize: none;
  unicode-bidi: plaintext;
  text-align: start;
}
#dr-run {
  min-width: 130px;
  border: 0;
  border-radius: 10px;
  background: var(--send);
  color: var(--send-text);
  font-weight: 600;
  font-size: 15px;
}
#dr-run:hover { background: var(--send-hover); }

/* ---------- Example tiles ---------- */
.dr-section-label { margin: 24px 0 8px; color: var(--body-text-color-subdued); font-size: 14px; font-weight: 600; }
#dr-examples .label { display: none !important; }
#dr-examples table, #dr-examples tbody { border: 0 !important; background: transparent !important; }
#dr-examples thead { display: none !important; }
#dr-examples tr { display: grid !important; grid-template-columns: 1fr 1fr; gap: 8px; border: 0 !important; background: transparent !important; }
#dr-examples td, #dr-examples button {
  min-height: 56px;
  padding: 12px 14px !important;
  border: 0 !important;
  border-radius: 10px !important;
  background: var(--tile) !important;
  color: var(--tile-text) !important;
  font-size: 15px;
  font-weight: 600;
  line-height: 1.35;
  text-align: start !important;
  unicode-bidi: plaintext;
  transition: background-color 0.15s ease;
}
#dr-examples td:hover, #dr-examples button:hover { background: var(--tile-hover) !important; }

/* ---------- Run status ---------- */
#dr-status { margin-top: 24px; }
/* Gradio nests a .prose inside a .prose, so the card goes on the inner span only */
#dr-status span.md:not(:empty) {
  display: block;
  padding: 16px 20px;
  border-radius: 12px;
  background: var(--tint);
  font-size: 15px;
  line-height: 1.6;
}
#dr-status p { margin: 0 0 6px; }
#dr-status ol { margin: 4px 0 10px; }
#dr-status code { border: 0; background: var(--background-fill-primary); color: var(--heading); }
#dr-status li::marker { color: var(--marker); }

/* ---------- Report ---------- */
#dr-report { margin-top: 24px; }
#dr-report .prose { font-size: 16px; line-height: 1.7; }
#dr-report h1 { margin: 8px 0 12px; color: var(--heading); font-size: 28px; font-weight: 800; line-height: 1.25; }
#dr-report h2 { margin: 28px 0 8px; color: var(--heading); font-size: 20px; font-weight: 600; }
#dr-report h3 { margin: 20px 0 6px; color: var(--heading); font-size: 17px; font-weight: 600; }
#dr-report a { color: var(--link-text-color); text-decoration: underline; text-underline-offset: 3px; }
#dr-report li::marker { color: var(--marker); }
#dr-report thead th { background: var(--tint); color: var(--heading); }
#dr-report code { border: 0; background: var(--tint); color: var(--heading); }

/* ---------- Arabic: right-to-left panels ---------- */
#dr-report[dir="rtl"], #dr-status[dir="rtl"] { text-align: right; }
#dr-report[dir="rtl"] p, #dr-report[dir="rtl"] li { line-height: 1.95; }
#dr-report[dir="rtl"] a { unicode-bidi: isolate; }
#dr-status[dir="rtl"] code { direction: ltr; unicode-bidi: isolate; }

.gradio-container button:focus-visible, .gradio-container a:focus-visible {
  outline: 2px solid var(--link-text-color);
  outline-offset: 2px;
}

@media (max-width: 640px) {
  #dr-examples tr { grid-template-columns: 1fr; }
  .dr-query-row { flex-direction: column !important; }
  #dr-run { min-height: 44px; }
}
"""

JS = """
() => {
  document.title = 'Deep Research';
  const focus = () => {
    const el = document.querySelector('#dr-query textarea, #dr-query input');
    if (el) { el.setAttribute('dir', 'auto'); el.focus(); return true; }
    return false;
  };
  if (!focus()) {
    let tries = 0;
    const i = setInterval(() => { if (focus() || ++tries > 20) clearInterval(i); }, 100);
  }
}
"""
