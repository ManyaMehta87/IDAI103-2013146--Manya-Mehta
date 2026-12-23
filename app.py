"""
ArtRestorer AI - an interactive, 3D-guided art-conservation assistant powered by Google Gemini.
Meet Frame-y, a living masterpiece who guides you step by step.
"""

import csv
import os
import random
import re
import time
from datetime import datetime
from pathlib import Path

import streamlit as st
from google import genai
from google.genai import types

from guide3d import build_guide_html
from prompts import (
    CHEERS, DETAILS, FEATURE_BY_ID, FEATURES, FIELDS, GUIDE_FACTS, PROMPT_VERSION,
    QUOTES, STEP_TIPS, SYSTEM_INSTRUCTION, build_prompt,
)

APP_VERSION = "2.0"
DEFAULT_MODEL = "gemini-3.5-flash"  # change in Creativity controls or via the GEMINI_MODEL secret
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app_log.csv"
MAX_RETRIES = 2
GUIDE_HEIGHT = 440

st.set_page_config(page_title="ArtRestorer AI", page_icon="🎨", layout="centered")


# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=Poppins:wght@400;500;600&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Poppins', system-ui, sans-serif; }
.stApp {
  background: linear-gradient(-45deg, #170c3a, #2a1766, #4b1f78, #1b0f45);
  background-size: 400% 400%; animation: bgshift 22s ease infinite;
}
@keyframes bgshift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.5rem; max-width: 820px; }

.hero { text-align:center; padding: 6px 0 14px; }
.hero h1 { font-family:'Playfair Display', serif; font-size: clamp(2.1rem, 6vw, 3.4rem); margin:0;
  background: linear-gradient(90deg,#f2c94c,#fff1b8,#d4a017); -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color: transparent; text-shadow: 0 0 30px rgba(242,201,76,.25); }
.hero p { margin:.2rem 0 0; color:#e8dcff; font-size: clamp(.9rem, 2.6vw, 1.05rem); }

.steps { display:flex; justify-content:space-between; gap:6px; margin: 14px 0 6px; }
.step { flex:1; text-align:center; padding:8px 4px; border-radius:14px; font-size:.72rem; font-weight:600;
  background: rgba(255,255,255,.06); border:1px solid rgba(212,160,23,.25); color:#cdbfef; transition:all .3s; }
.step b { display:block; font-size:1.05rem; }
.step.done { background: rgba(6,214,160,.15); border-color:#06d6a0; color:#b8ffe9; }
.step.now { background: linear-gradient(135deg,#d4a017,#f2c94c); color:#2b1a05; border-color:#fff1b8;
  box-shadow: 0 0 18px rgba(242,201,76,.55); transform: translateY(-2px); animation: pulse 1.8s ease-in-out infinite; }
@keyframes pulse { 0%,100%{box-shadow:0 0 12px rgba(242,201,76,.4)} 50%{box-shadow:0 0 26px rgba(242,201,76,.8)} }

h2, h3 { font-family:'Playfair Display', serif !important; color:#fff1b8 !important; }

[data-testid="stVerticalBlockBorderWrapper"] { background: rgba(255,255,255,.06); border:1px solid rgba(212,160,23,.35) !important;
  border-radius: 20px !important; backdrop-filter: blur(6px); transition: transform .2s, box-shadow .2s; }
[data-testid="stVerticalBlockBorderWrapper"]:hover { box-shadow: 0 8px 28px rgba(0,0,0,.35); }

.stButton > button, .stDownloadButton > button { border-radius: 14px; border: 1.5px solid #d4a017; font-weight:600;
  transition: transform .15s, box-shadow .15s; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-2px) scale(1.02); box-shadow: 0 6px 18px rgba(212,160,23,.45); }
[data-testid="stBaseButton-primary"] { background: linear-gradient(135deg,#d4a017,#f2c94c) !important; color:#2b1a05 !important;
  border: none !important; font-size:1.05rem; padding:.6rem 1rem; }

.card-title { font-weight:700; font-size:1.02rem; color:#fff1b8; margin:0 0 2px; }
.card-blurb { font-size:.85rem; color:#d9ccf5; margin:0 0 8px; }
.picked { display:inline-block; font-size:.72rem; font-weight:700; background:#06d6a0; color:#05382c; border-radius:999px; padding:2px 10px; margin-bottom:6px; }
.mission-banner { background: linear-gradient(90deg, rgba(212,160,23,.25), rgba(212,160,23,.05)); border-left:4px solid #f2c94c;
  border-radius: 12px; padding: 8px 12px; font-weight:600; margin-bottom: 8px; }
.welcome-list { color:#e8dcff; font-size:.95rem; line-height:1.7; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Helpers (API key, logging, generation, guide)
# ----------------------------------------------------------------------------
def get_secret(name, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name, default)


def log_event(row: dict):
    """Append one row to the CSV log (prompt version, settings, outcome, errors)."""
    try:
        LOG_DIR.mkdir(exist_ok=True)
        new_file = not LOG_FILE.exists()
        with open(LOG_FILE, "a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(row.keys()))
            if new_file:
                writer.writeheader()
            writer.writerow(row)
    except Exception:
        pass  # logging must never crash the app


def generate(client, model, prompt, image_part, temperature, top_p, top_k, max_tokens):
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION, temperature=temperature,
        top_p=top_p, top_k=top_k, max_output_tokens=max_tokens,
    )
    contents = [image_part, prompt] if image_part is not None else prompt
    last_error = None
    for attempt in range(1, MAX_RETRIES + 2):
        try:
            response = client.models.generate_content(model=model, contents=contents, config=config)
            text = getattr(response, "text", None)
            if not text:
                raise ValueError("The model returned an empty or blocked response. Try rewording your description.")
            return text, attempt
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt <= MAX_RETRIES:
                time.sleep(1.5 * attempt)
    raise last_error


def embed_html(html: str, height: int):
    """st.iframe is the current Streamlit API; fall back to the older one if needed."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(html, height=height)


def render_guide(slot, *, step, mood, message, tips):
    """Show Frame-y. The 3D scene only restarts (jumps again) when the situation really changes."""
    ss = st.session_state
    sig = (step, mood, message)
    if ss.get("guide_sig") != sig:
        ss.guide_sig = sig
        ss.guide_ev = ss.get("guide_ev", 0) + 1
    labels = {0: "Welcome", 1: "Pick a mission", 2: "Describe the art", 3: "Restore", 4: "Explore"}
    state = {
        "chip": ("Step %d of 4 · %s" % (step, labels[step])) if step else "Hello there!",
        "message": message, "mood": mood, "tips": tips, "quotes": QUOTES, "cheers": CHEERS,
        "facts": GUIDE_FACTS, "ev": ss.guide_ev,
    }
    with slot.container():
        embed_html(build_guide_html(state), GUIDE_HEIGHT)


def step_tracker(current):
    """Draw the four-step progress bar."""
    names = [("🎯", "Pick"), ("✍️", "Describe"), ("✨", "Restore"), ("🔍", "Explore")]
    cells = []
    for i, (icon, label) in enumerate(names, start=1):
        cls = "done" if i < current else ("now" if i == current else "")
        cells.append(f'<div class="step {cls}"><b>{icon}</b>{label}</div>')
    st.markdown('<div class="steps">' + "".join(cells) + "</div>", unsafe_allow_html=True)


def split_sections(text):
    """Split the model's numbered answer into (title, body) sections for the click-to-open cards."""
    pattern = re.compile(r"^\s*(?:#{1,6}\s*)?\*{0,2}\s*(\d)\.\s*(.+?)\s*\*{0,2}\s*:?\s*$")
    sections, current = [], None
    for line in text.splitlines():
        m = pattern.match(line)
        if m and len(m.group(2)) < 70:
            current = [m.group(2).strip(" *#"), []]
            sections.append(current)
        elif current is not None:
            current[1].append(line)
        elif line.strip():
            current = ["Overview", [line]]
            sections.append(current)
    return [(t, "\n".join(b).strip()) for t, b in sections if "\n".join(b).strip()]


SECTION_ICONS = [("assess", "🔎"), ("restor", "🖌️"), ("material", "🧪"), ("cultur", "🏛️"),
                 ("confid", "⚖️"), ("interpret", "💭"), ("label", "🪧"), ("audio", "🎧"),
                 ("look", "👀"), ("evidence", "📚"), ("limit", "⚖️"), ("question", "❓")]


def icon_for(title):
    low = title.lower()
    for key, icon in SECTION_ICONS:
        if key in low:
            return icon
    return "📌"


def select_feature(fid):
    ss = st.session_state
    ss.feature_id, ss.result, ss.error = fid, None, None
    ss.toast = "✨ " + random.choice(QUOTES)


def load_example(fid):
    for key, val in FEATURE_BY_ID[fid]["example"].items():
        st.session_state[key] = val


@st.dialog("Mission details")
def show_details(fid):
    f, d = FEATURE_BY_ID[fid], DETAILS[fid]
    st.markdown(f"### {d['emoji']} {f['title'].split('. ', 1)[1]}")
    st.write(f["blurb"])
    st.markdown("**🌟 Did you know?**")
    st.info(d["fact"])
    st.markdown("**📝 What to tell me**")
    for tip in d["tips"]:
        st.markdown(f"- {tip}")
    st.markdown("**🎯 Example of what you could type**")
    example_text = f["example"]["damage"]
    st.caption(example_text[0].upper() + example_text[1:] + ".")
    if st.button("Choose this mission ✨", type="primary", key=f"choose_{fid}"):
        select_feature(fid)
        st.rerun()


# ----------------------------------------------------------------------------
# State and hero
# ----------------------------------------------------------------------------
ss = st.session_state
for key, val in {"name": "", "feature_id": None, "result": None, "error": None}.items():
    ss.setdefault(key, val)

if ss.get("toast"):
    st.toast(ss.pop("toast"))

st.markdown(
    '<div class="hero"><h1>🎨 ArtRestorer AI</h1>'
    "<p>Bring damaged masterpieces back to life, guided by Frame-y, your living painting.</p></div>",
    unsafe_allow_html=True,
)
guide_slot = st.empty()

# ----------------------------------------------------------------------------
# Welcome screen: ask for the name first
# ----------------------------------------------------------------------------
if not ss.name:
    render_guide(
        guide_slot, step=0, mood="wave", tips=STEP_TIPS[0],
        message="Hello, young artist! I'm Frame-y, a living masterpiece! 🎨 What's your name so I can guide you?",
    )
    with st.container(border=True):
        st.markdown("### Welcome to the studio ✨")
        st.markdown(
            '<div class="welcome-list">🖼️ Pick one of <b>10 restoration missions</b><br>'
            "✍️ Describe a damaged artwork<br>🤖 Get expert-style guidance from Gemini<br>"
            "🎉 Learn about heritage along the way</div>",
            unsafe_allow_html=True,
        )
        name_in = st.text_input("What should Frame-y call you?", max_chars=24, placeholder="Your first name")
        if st.button("Start my restoration journey 🚀", type="primary"):
            clean = re.sub(r"[^\w\s\-']", "", name_in, flags=re.UNICODE).strip()
            if clean:
                ss.name = clean
                ss.toast = f"Welcome, {clean}! 🎉"
                st.rerun()
            else:
                st.warning("Please type your name so Frame-y can greet you.")
    st.stop()

# ----------------------------------------------------------------------------
# Work out which step the user is on
# ----------------------------------------------------------------------------
fid = ss.feature_id
feature = FEATURE_BY_ID.get(fid)
filled = {k: str(ss.get(k, "")).strip() for k in FIELDS}
ready = bool(feature and filled["art_type"] and filled["damage"])
has_result = bool(ss.result and ss.result["feature"] == fid)

if not feature:
    step = 1
elif has_result:
    step = 4
elif ready:
    step = 3
else:
    step = 2

name = ss.name
if step == 1:
    mood, msg = "idle", f"Nice to meet you, {name}! Step 1: pick a restoration mission below. Tap any card to peek inside!"
elif step == 2:
    mood, msg = "idle", f"Great pick, {name}! Step 2: describe the artwork. Tap 'Load an example' for a head start."
elif step == 3 and ss.error:
    mood, msg = "sad", "Oops, a crack in the canvas! Check your API key and model name, then try again. You've got this!"
elif step == 3:
    mood, msg = "cheer", f"All set, {name}! Step 3: press the golden button and let's restore!"
else:
    mood, msg = "happy", f"Ta-da, {name}! 🎉 Here's your guidance. Open each card to explore!"

render_guide(guide_slot, step=step, mood=mood, message=msg, tips=STEP_TIPS[step])
tracker_slot = st.empty()
with tracker_slot.container():
    step_tracker(step)

# ----------------------------------------------------------------------------
# Step 1: mission cards
# ----------------------------------------------------------------------------
if step == 1:
    st.markdown("## 🎯 Choose your mission")
    cols = st.columns(2)
    for i, f in enumerate(FEATURES):
        d = DETAILS[f["id"]]
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(
                    f'<p class="card-title">{d["emoji"]} {f["title"]}</p><p class="card-blurb">{f["blurb"]}</p>',
                    unsafe_allow_html=True,
                )
                if st.button("Peek inside 🔍", key=f"peek_{f['id']}"):
                    show_details(f["id"])

# ----------------------------------------------------------------------------
# Steps 2 to 4: describe, restore, explore
# ----------------------------------------------------------------------------
else:
    d = DETAILS[fid]
    top1, top2 = st.columns([3, 1])
    with top1:
        st.markdown(f'<div class="mission-banner">{d["emoji"]} Mission: {feature["title"]}</div>', unsafe_allow_html=True)
    with top2:
        if st.button("Change mission"):
            ss.feature_id, ss.result, ss.error = None, None, None
            st.rerun()

    with st.container(border=True):
        st.markdown("### ✍️ Describe the artwork")
        st.button("✨ Load an example", on_click=load_example, args=(fid,))
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Artwork type", key="art_type", placeholder="e.g. oil painting, sculpture, manuscript")
            st.text_input("Period or style", key="period_style", placeholder="e.g. Baroque, Mughal, Gothic")
            st.text_input("Culture or region", key="culture_region", placeholder="e.g. Flanders, Rajasthan")
        with c2:
            st.text_input("Medium and materials", key="medium_materials", placeholder="e.g. oil on canvas, sandstone")
            st.text_input("Restoration goal or question", key="goal", placeholder="What do you want to achieve?")
            st.text_input("Extra context (optional)", key="extra_context", placeholder="Anything else that helps")
        st.text_area(feature["damage_label"], key="damage", height=110,
                     placeholder="Be specific: where is it, how big, and what is still visible?")
        uploaded = st.file_uploader("Optional: upload a photo of the artwork", type=["png", "jpg", "jpeg", "webp"])
        if uploaded:
            st.image(uploaded, caption="Your artwork (used only to help the model describe it)")

    with st.expander("🎛️ Creativity controls (temperature, top-p, top-k)"):
        model_name = st.text_input("Gemini model", value=get_secret("GEMINI_MODEL", DEFAULT_MODEL),
                                   help="Use any current Gemini text model available to your API key.")
        temperature = st.slider("Temperature (creativity)", 0.0, 1.0, 0.7, 0.05,
                                help="Low = precise and consistent. High = more imaginative and varied.")
        top_p = st.slider("Top-p", 0.1, 1.0, 0.95, 0.05)
        top_k = st.slider("Top-k", 1, 100, 40, 1)
        max_tokens = st.slider("Max output tokens", 256, 4096, 2048, 128)
        mode = st.radio("Audience mode", ["Conservator / Student", "Public / Visitor"], horizontal=True)
        kid_friendly = st.toggle("Kid-friendly explanation", value=False)

    go = st.button("🎨 Restore with AI ✨", type="primary")

    if go:
        values = {k: str(ss.get(k, "")).strip() for k in FIELDS}
        api_key = get_secret("GEMINI_API_KEY")
        if not values["art_type"] or not values["damage"]:
            st.warning("Please fill in at least the artwork type and the damage description.")
        elif not api_key:
            ss.error = "no_key"
            st.error("No API key found. Add GEMINI_API_KEY in .streamlit/secrets.toml (local) "
                     "or in the Secrets settings on Streamlit Cloud.")
        else:
            for k in FIELDS:
                if not values[k]:
                    values[k] = "not specified"
            prompt = build_prompt(feature, values, mode, kid_friendly)
            image_part = types.Part.from_bytes(data=uploaded.getvalue(), mime_type=uploaded.type) if uploaded else None

            render_guide(guide_slot, step=3, mood="think", tips=STEP_TIPS[3],
                         message="Hmm... studying the brushstrokes and the cracks... 🔍")
            start = time.time()
            status, error_msg, output_chars, attempts = "success", "", 0, 0
            try:
                client = genai.Client(api_key=api_key)
                with st.spinner("Frame-y is consulting the conservation experts..."):
                    text, attempts = generate(client, model_name, prompt, image_part,
                                              temperature, top_p, top_k, max_tokens)
                output_chars = len(text)
                ss.result = {"text": text, "prompt": prompt, "feature": fid}
                ss.error = None
                render_guide(guide_slot, step=4, mood="happy", tips=STEP_TIPS[4],
                             message=f"Ta-da, {name}! 🎉 Here's your guidance. Open each card to explore!")
                with tracker_slot.container():
                    step_tracker(4)
                st.toast("🎉 Restoration guidance is ready!")
                st.balloons()
                has_result = True
            except Exception as exc:  # noqa: BLE001
                status, error_msg = "error", f"{type(exc).__name__}: {exc}"
                ss.error = error_msg
                render_guide(guide_slot, step=3, mood="sad", tips=STEP_TIPS[3],
                             message="Oops, a crack in the canvas! Check your API key and model name, then try again. You've got this!")
                st.error("Something went wrong while contacting the model. "
                         "Check your API key, model name and internet connection, then try again.")
                with st.expander("Technical details"):
                    st.code(error_msg)
            finally:
                log_event({
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "prompt_version": PROMPT_VERSION, "feature": fid, "model": model_name,
                    "temperature": temperature, "top_p": top_p, "top_k": top_k, "max_tokens": max_tokens,
                    "mode": mode, "kid_friendly": kid_friendly, "image_uploaded": bool(uploaded),
                    "attempts": attempts, "latency_s": round(time.time() - start, 2),
                    "output_chars": output_chars, "status": status, "error": error_msg[:300],
                })

    # ------------------------------------------------------------------------
    # Result cards
    # ------------------------------------------------------------------------
    if ss.result and ss.result["feature"] == fid:
        st.markdown("## 🖼️ Your restoration guidance")
        st.caption("Tap each card to open it. Pop-up details are just a click away.")
        sections = split_sections(ss.result["text"])
        if len(sections) >= 2:
            for i, (title, body) in enumerate(sections):
                with st.expander(f"{icon_for(title)} {title}", expanded=(i == 0)):
                    st.markdown(body)
        else:
            st.markdown(ss.result["text"])
        r1, r2 = st.columns(2)
        with r1:
            st.download_button("⬇️ Download guidance", ss.result["text"], file_name="restoration_guidance.txt")
        with r2:
            if st.button("🔄 Start a new mission"):
                ss.feature_id, ss.result, ss.error = None, None, None
                st.rerun()
        with st.expander("👀 See the exact prompt sent to the model"):
            st.code(ss.result["prompt"])

# ----------------------------------------------------------------------------
# Footer
# ----------------------------------------------------------------------------
st.caption("ArtRestorer AI is decision support only and does not replace a qualified conservator. "
           f"App v{APP_VERSION} · Prompts {PROMPT_VERSION}")
if LOG_FILE.exists():
    with st.expander("📒 Usage log (for testing evidence)"):
        st.download_button("Download usage log (CSV)", LOG_FILE.read_bytes(), file_name="app_log.csv", mime="text/csv")
