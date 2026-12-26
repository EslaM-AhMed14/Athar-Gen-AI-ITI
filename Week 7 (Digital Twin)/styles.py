"""Look and feel for the digital twin Gradio app.

Colours, fonts and radii live in THEME (light value, then `_dark` value).
CSS only handles layout and the few things the theme can't reach.

Gradio splits CSS selectors at every comma when it scopes them, so don't use
`:is(a, b)` here: write the selectors out in full instead.
Inside `@media` it also nests every rule under the page content, so selectors
there can't start from `.gradio-container`.
"""

from pathlib import Path

import gradio as gr

ASSETS = Path(__file__).parent / "assets"
TWIN_MARK = str(ASSETS / "twin.svg")  # tab icon and reply avatar

NAVY = "#0f2a4a"  # the header band and the visitor's messages
BLUE = "#209dd7"  # the questions, links and the twin outline
GOLD = "#ecad0a"  # the accent: logo letter, send button, list bullets

EXAMPLES = [
    "Tell me about your background and experience.",
    "What kinds of projects are you working on now?",
    "What are your strongest technical skills?",
    "How can I get in touch with you?",
]
EXAMPLE_ICONS = [str(ASSETS / f"{name}.svg") for name in ("background", "projects", "skills", "contact")]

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

/* ---------- Palette the theme has no slots for ---------- */
.gradio-container {
  --band: #0f2a4a;
  --band-soft: #c6dbef;
  --twin-back: #7cc8ee;
  --accent: #ecad0a;
  --user-bubble: #0f2a4a;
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
  /* Centres a 760px column while backgrounds and scrolling run full width */
  --gutter: max(clamp(16px, 4vw, 24px), calc((100% - 760px) / 2));
}
.dark .gradio-container, .dark.gradio-container {
  --band: #12305a;
  --user-bubble: #1b4a80;
  --tile: #133352;
  --tile-hover: #1b4570;
  --tile-text: #d6ecfb;
  --heading: #8fcff2;
  --marker: #ecad0a;
  --tint: #16304e;
  --focus: #4cb8ea;
}

/* ---------- Page: band, conversation and composer fill the window ---------- */
.gradio-container {
  width: 100%;
  height: 100dvh;
  max-width: none !important;
  margin: 0 !important;
}
.gradio-container > .main {
  height: 100%;
  max-width: none !important;
  padding: 0 !important;
}
.gradio-container .main > .wrap,
.gradio-container main.contain,
.gradio-container main.contain > .column,
.gradio-container main.contain > .column > .column {
  display: flex;
  flex: 1 1 0 !important;
  flex-direction: column;
  flex-wrap: nowrap;
  min-height: 0 !important;
}
.gradio-container main.contain > .column > .column { gap: 0; }
.gradio-container main.contain > .column > .column > * { flex-shrink: 0; }

/* ---------- Header: a doubled initial stands in for the twin ---------- */
.gradio-container .hide-container {
  overflow: visible !important;
  margin: 0 !important;
  padding: 0 var(--gutter) 18px !important;
  border-radius: 0 !important;
  background: var(--band) !important;
}
.gradio-container .hide-container:first-child {
  position: relative;
  z-index: 1; /* keeps the logo above the subtitle's background */
  padding: 18px var(--gutter) 0 !important;
}
.gradio-container h1 {
  position: relative;
  margin: 0 !important;
  padding-left: 60px;
  text-align: left !important;
  color: #ffffff !important;
  font-size: 22px;
  font-weight: 600;
  line-height: 26px;
}
.gradio-container h1::before,
.gradio-container h1::after {
  content: "E" / "";
  position: absolute;
  left: 0;
  top: -2px;
  color: var(--twin-back);
  font-size: 54px;
  font-weight: 800;
  line-height: 48px;
}
.gradio-container h1::before { color: transparent; -webkit-text-stroke: 1.5px var(--twin-back); }
.gradio-container h1::after { left: 8px; top: 3px; color: var(--accent); }
.gradio-container .hide-container p {
  margin: 0;
  padding-left: 60px;
  color: var(--band-soft);
  font-size: 15px;
  line-height: 22px;
}

/* ---------- Conversation ---------- */
#twin-chat {
  flex: 1 1 0 !important;
  height: auto !important;
  min-height: 0 !important;
  margin: 0;
  border-radius: 0;
}
#twin-chat .bubble-wrap { background: transparent; }
#twin-chat .wrapper { box-sizing: border-box; }
#twin-chat .wrapper:has(.top-panel) { padding-top: 36px; } /* room for clear / copy */
#twin-chat .top-panel { top: 8px; right: var(--gutter); }
#twin-chat .message-wrap { padding: 8px var(--gutter); box-sizing: border-box; }
#twin-chat .progress-text { display: none; } /* the typing dots already say this */
#twin-chat .pending { margin: 0; }
#twin-chat .message-row { margin-left: 0; margin-right: 0; }
#twin-chat .message, #twin-chat .message .prose { opacity: 1; }
#twin-chat .prose { font-size: 16px; line-height: 1.6; }
#twin-chat .prose {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose p {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose h1 {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose h2 {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose h3 {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose h4 {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose li {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose blockquote {
  text-align: start;
  unicode-bidi: plaintext;
}
#twin-chat .prose code {
  direction: ltr;
  unicode-bidi: isolate;
}
#twin-chat .message .prose h1,
#twin-chat .message .prose h2,
#twin-chat .message .prose h3,
#twin-chat .message .prose h4 {
  margin: 20px 0 6px;
  padding: 0;
  color: var(--heading);
  font-size: 18px;
  font-weight: 600;
  line-height: 1.4;
}
#twin-chat .prose h1::before, #twin-chat .prose h1::after { content: none; }
#twin-chat .prose a { color: var(--link-text-color); text-decoration: underline; text-underline-offset: 3px; }
#twin-chat .prose li::marker { color: var(--marker); }
#twin-chat .prose thead th { background: var(--tint); color: var(--heading); }
#twin-chat .bot-row .prose code { border: 0; background: var(--tint); color: var(--heading); }
#twin-chat .prose table { width: auto; max-width: 100%; }
#twin-chat .prose th, #twin-chat .prose td { word-break: normal; overflow-wrap: normal; }

#twin-chat .user-row .user.message {
  padding: 10px 16px;
  border: 0;
  border-radius: 18px 18px 4px 18px;
  background: var(--user-bubble);
  box-shadow: none;
}
#twin-chat .user-row .prose, #twin-chat .user-row .prose * { color: #ffffff; }

/* Replies are read, not glanced at, so they sit on the page without a bubble. */
#twin-chat .bot-row, #twin-chat .bot-row .flex-wrap { max-width: 100%; }
#twin-chat .bot.message {
  padding: 0;
  border: 0;
  background: transparent;
  box-shadow: none;
}

#twin-chat .avatar-container {
  width: 32px;
  height: 32px;
  margin: 0 12px 0 0;
  border: 0;
  border-radius: 9px;
}
#twin-chat .avatar-container img { padding: 0; border-radius: 0; }

/* Message actions: plain icons, lined up with the text they belong to */
#twin-chat .icon-button-wrapper { border: 0; background: transparent; }
#twin-chat .message-buttons .icon-button-wrapper { margin: 0; }
#twin-chat .icon-button { color: var(--body-text-color-subdued) !important; }
#twin-chat .icon-button:hover { color: var(--link-text-color) !important; }
#twin-chat .top-panel { background: var(--body-background-fill); }

/* ---------- First screen: the band grows to hold the headline ---------- */
#twin-chat .bubble-wrap:has(.placeholder-content) { padding: 0; }
#twin-chat .placeholder-content {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 0;
  min-height: 100%;
  height: auto;
  padding: 0;
}
#twin-chat .placeholder {
  position: relative;
  display: flex;
  flex: 1 0 auto;
  flex-direction: column;
  justify-content: flex-end;
  align-items: flex-start;
  height: auto;
  padding: 32px var(--gutter) 36px;
  box-sizing: border-box;
  overflow: hidden;
  background: var(--band);
  text-align: left;
}
#twin-chat .placeholder .prose h2, #twin-chat .placeholder h2 {
  margin: 0;
  color: #ffffff;
  text-align: left;
  font-size: clamp(32px, 5vw, 48px);
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.1;
}
#twin-chat .placeholder .prose p {
  max-width: 30em;
  margin: 14px 0 0;
  color: var(--band-soft);
  font-size: 17px;
  line-height: 1.5;
}
#twin-chat .examples {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 24px var(--gutter) 0;
  box-sizing: border-box;
}
#twin-chat .example {
  min-width: 0;
  width: 100%;
  min-height: 60px;
  padding: 12px 14px;
  border: 0;
  border-radius: 10px;
  background: var(--tile);
  box-shadow: none;
  transform: none;
  transition: background-color 0.15s ease;
}
#twin-chat .example:hover { background: var(--tile-hover); }
#twin-chat .example .example-content {
  display: flex;
  flex-direction: row !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 12px;
}
#twin-chat .example .example-text-content { flex: 1 1 auto; min-width: 0; text-align: left !important; }
#twin-chat .example-image-container { flex: 0 0 32px; width: 32px; height: 32px; border-radius: 8px; }
#twin-chat .example-text {
  color: var(--tile-text);
  font-size: 15px;
  font-weight: 600;
  line-height: 1.35;
  text-align: left;
}

/* Wide windows: the logo moves out of the header and fills the band's right side */
@media (min-width: 1200px) and (min-height: 640px) {
  .column:has(> #twin-chat .placeholder-content) > .hide-container h1,
  .column:has(> #twin-chat .placeholder-content) > .hide-container p { padding-left: 0 !important; }
  .column:has(> #twin-chat .placeholder-content) > .hide-container h1::before,
  .column:has(> #twin-chat .placeholder-content) > .hide-container h1::after { content: none !important; }
  #twin-chat .placeholder::before, #twin-chat .placeholder::after {
    content: "E" / "";
    position: absolute;
    right: calc(3vw + 28px);
    bottom: 0;
    color: var(--twin-back);
    font-size: 400px;
    font-weight: 800;
    line-height: 0.86;
  }
  #twin-chat .placeholder::before { color: transparent; -webkit-text-stroke: 5px var(--twin-back); }
  #twin-chat .placeholder::after { right: 3vw; bottom: -28px; color: var(--accent); }
}

/* ---------- Composer ---------- */
.gradio-container .gr-group,
.gradio-container .gr-group .styler,
.gradio-container .gr-group .form {
  border: 0;
  background: transparent !important;
  box-shadow: none;
  overflow: visible !important;
}
.gradio-container main.contain > .column > .column > .gr-group { padding: 16px var(--gutter) 24px; box-sizing: border-box; }
#twin-input { padding: 0; overflow: visible !important; }
#twin-input .input-container {
  align-items: flex-end;
  gap: 8px;
  padding: 6px;
  border: 1px solid var(--border-color-primary);
  border-radius: 16px;
  background: var(--input-background-fill);
}
#twin-input .input-container:focus-within {
  border-color: var(--focus);
  box-shadow: 0 0 0 1px var(--focus);
}
#twin-input textarea {
  min-height: 44px;
  padding: 10px 12px;
  border: 0;
  background: transparent;
  box-shadow: none;
  font-size: 16px;
  line-height: 24px;
}
#twin-input .submit-button, #twin-input .stop-button {
  position: static;
  flex: 0 0 44px;
  width: 44px;
  height: 44px;
  margin: 0;
  border: 0;
  border-radius: 10px;
  background: var(--send);
  color: var(--send-text);
}
#twin-input .submit-button:hover, #twin-input .stop-button:hover { background: var(--send-hover); }
#twin-input .stop-button svg { fill: currentColor; stroke: currentColor; }

.gradio-container button:focus-visible, .gradio-container a:focus-visible {
  outline: 2px solid var(--link-text-color);
  outline-offset: 2px;
}

@media (max-width: 640px) {
  #twin-chat .examples { grid-template-columns: 1fr; padding-top: 16px; }
  #twin-chat .placeholder { padding-bottom: 24px; }
  .column > .column > .gr-group { padding-bottom: 16px !important; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
"""

JS = """
() => {
  document.title = 'Eslam Ahmed, digital twin';

  const touchScreen = window.matchMedia('(pointer: coarse)').matches;

  const focusInput = () => {
    if (touchScreen) return;
    const areas = document.querySelectorAll('textarea');
    if (areas.length) areas[areas.length - 1].focus();
  };
  setTimeout(focusInput, 300);

  const applyTextDirection = () => {
    const arabicText = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]/;
    document.querySelectorAll(
      '#twin-chat .prose, #twin-chat .prose p, #twin-chat .prose h1, ' +
      '#twin-chat .prose h2, #twin-chat .prose h3, #twin-chat .prose h4, ' +
      '#twin-chat .prose ul, #twin-chat .prose ol, #twin-chat .prose li, ' +
      '#twin-chat .prose blockquote'
    ).forEach((element) => {
      const direction = arabicText.test(element.textContent) ? 'rtl' : 'ltr';
      if (element.getAttribute('dir') !== direction) element.setAttribute('dir', direction);
    });

    document.querySelectorAll('#twin-chat .prose code').forEach((element) => {
      if (element.getAttribute('dir') !== 'ltr') element.setAttribute('dir', 'ltr');
    });

    const input = document.querySelector('#twin-input textarea');
    if (input && input.getAttribute('dir') !== 'auto') input.setAttribute('dir', 'auto');
  };

  // Re-focus the message field whenever Gradio re-enables it
  // (i.e. after the assistant finishes responding).
  const watchTextarea = (area) => {
    if (area.dataset.twinWatched) return;
    area.dataset.twinWatched = '1';
    let wasDisabled = area.disabled || area.readOnly;
    new MutationObserver(() => {
      const isDisabled = area.disabled || area.readOnly;
      if (wasDisabled && !isDisabled) area.focus();
      wasDisabled = isDisabled;
    }).observe(area, { attributes: true, attributeFilter: ['disabled', 'readonly'] });
  };

  const scan = () => {
    document.querySelectorAll('textarea').forEach(watchTextarea);
    applyTextDirection();
  };
  setTimeout(scan, 500);
  new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
}
"""
