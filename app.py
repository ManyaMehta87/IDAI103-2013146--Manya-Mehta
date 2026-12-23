"""
ArtRestorer AI - a virtual art-conservation assistant powered by Google Gemini.
Built with Streamlit for the Generative AI summative assessment.
"""

import csv
import os
import time
from datetime import datetime
from pathlib import Path

import streamlit as st
from google import genai
from google.genai import types

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
APP_VERSION = "1.0"
PROMPT_VERSION = "v1.0"
DEFAULT_MODEL = "gemini-3.5-flash"  # change in the sidebar or via GEMINI_MODEL secret
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app_log.csv"
MAX_RETRIES = 2

st.set_page_config(page_title="ArtRestorer AI", page_icon="🎨", layout="centered")

# ----------------------------------------------------------------------------
# Prompt library (10 creative, user-focused features)
# ----------------------------------------------------------------------------
SYSTEM_INSTRUCTION = """You are ArtRestorer AI, an experienced art conservator and art historian
with deep knowledge of world art traditions, materials and restoration ethics.
Rules you always follow:
- Be specific to the artwork, period, culture and damage the user describes.
- Follow conservation ethics: prefer minimal, reversible interventions and clearly
  separate what is KNOWN from what is INFERRED or speculative.
- Never claim to be certain about lost details. State your confidence (High / Medium / Low).
- You give decision support only; you do not replace a professional conservator.
- Use clear headings and short paragraphs. Do not invent facts, names or dates."""

COMMON_FORMAT = """
Structure your answer with these headings:
1. Damage Assessment
2. Restoration Suggestions (visual and style details to recreate the missing or damaged area)
3. Materials and Techniques (period-appropriate)
4. Cultural and Historical Context
5. Confidence and Limitations (High/Medium/Low with a reason)"""

FEATURES = [
    {
        "id": "baroque",
        "title": "1. Baroque Painting: Missing Corner",
        "blurb": "Reconstruct a lost section using dramatic light and shadow.",
        "damage_label": "Describe the damage",
        "template": (
            "A {art_type} in the {period_style} style from {culture_region}, made with {medium_materials}, "
            "has the following damage: {damage}. Restoration goal: {goal}. Extra context: {extra_context}.\n"
            "Suggest how to visually reconstruct the missing section so that it matches the original "
            "chiaroscuro, composition and brushwork of the period."
        ),
        "example": {
            "art_type": "oil painting (portrait)", "period_style": "Baroque, 17th century",
            "culture_region": "Flanders", "medium_materials": "oil on canvas",
            "damage": "the upper-left corner is missing about 20 percent of the canvas, including part of a velvet curtain and background",
            "goal": "restore the lost corner while keeping the dramatic lighting",
            "extra_context": "the sitter's face and hands are intact",
        },
    },
    {
        "id": "mughal",
        "title": "2. Mughal Miniature: Faded Borders",
        "blurb": "Regenerate faded floral borders with authentic detailing.",
        "damage_label": "Describe the damage",
        "template": (
            "A {art_type} in the {period_style} tradition from {culture_region}, made with {medium_materials}, "
            "shows this damage: {damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Describe how to regenerate the faded decorative elements (borders, floral motifs, gold work) "
            "with authentic patterns, colour palette and line quality for this tradition."
        ),
        "example": {
            "art_type": "miniature painting with decorative border", "period_style": "Mughal, 17th century",
            "culture_region": "North India", "medium_materials": "opaque watercolour and gold on paper",
            "damage": "the floral border has faded to pale beige and the gold leaf has flaked off in patches",
            "goal": "recreate the border pattern and gold detailing authentically",
            "extra_context": "the central court scene is well preserved",
        },
    },
    {
        "id": "sculpture",
        "title": "3. Temple Sculpture: Eroded Face",
        "blurb": "Plausible reconstruction of weathered stone features.",
        "damage_label": "Describe the erosion or damage",
        "template": (
            "A {art_type} from the {period_style} period, {culture_region}, carved in {medium_materials}, has this damage: "
            "{damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Explain how to approach a plausible reconstruction of the eroded features using iconographic "
            "conventions of the tradition, and which parts should be left unreconstructed on ethical grounds."
        ),
        "example": {
            "art_type": "standing deity sculpture", "period_style": "Chola or Hoysala era, around 12th century",
            "culture_region": "South India", "medium_materials": "sandstone",
            "damage": "the face is heavily eroded, nose and lips are lost, and the crown is partly broken",
            "goal": "a documentation-quality reconstruction drawing, not a physical fill",
            "extra_context": "the body ornaments and posture are clearly visible",
        },
    },
    {
        "id": "textile",
        "title": "4. Silk Tapestry: Torn Emblem",
        "blurb": "Thread, weave and embroidery continuity for torn textiles.",
        "damage_label": "Describe the tear or damage",
        "template": (
            "A {art_type} from {culture_region} in the {period_style} style, made of {medium_materials}, has this damage: "
            "{damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Recommend how to restore pattern continuity near the damaged area, including thread type, "
            "stitch or weave technique, dye considerations and stabilisation steps."
        ),
        "example": {
            "art_type": "silk tapestry with a central heraldic emblem", "period_style": "Renaissance, 16th century",
            "culture_region": "France", "medium_materials": "silk and metallic thread",
            "damage": "a diagonal tear runs through the central emblem and the colours have faded unevenly",
            "goal": "stabilise the tear and recreate the missing emblem details",
            "extra_context": "the border pattern is intact and can be used as a reference",
        },
    },
    {
        "id": "abstract",
        "title": "5. Abstract Canvas: Lost Texture",
        "blurb": "Recreate brushstroke energy and impasto in modern art.",
        "damage_label": "Describe the damage",
        "template": (
            "An {art_type} in the {period_style} movement ({culture_region}), made with {medium_materials}, has this damage: "
            "{damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Explain how to recreate the lost texture and gesture of the original brushwork, how to match "
            "colour relationships, and where restoration risks flattening the artist's intent."
        ),
        "example": {
            "art_type": "large abstract canvas", "period_style": "Abstract Expressionism, mid-20th century",
            "culture_region": "United States", "medium_materials": "thick oil impasto on canvas",
            "damage": "heavy paint has cracked and flaked across the lower third, leaving flat patches",
            "goal": "bring back the gestural energy without overpainting the artist's hand",
            "extra_context": "the upper two thirds are stable",
        },
    },
    {
        "id": "folk",
        "title": "6. Folk Wall Painting: Water Stains",
        "blurb": "Colour palette and motif suggestions for folk art walls.",
        "damage_label": "Describe the damage",
        "template": (
            "A {art_type} in the {period_style} tradition from {culture_region}, painted with {medium_materials}, "
            "has this damage: {damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Suggest traditional colour palettes, natural pigment sources, motif completion and cleaning "
            "or stabilising steps suitable for a community-managed heritage site."
        ),
        "example": {
            "art_type": "village wall painting", "period_style": "Madhubani folk tradition",
            "culture_region": "Bihar, India", "medium_materials": "natural pigments on a mud-plastered wall",
            "damage": "monsoon water stains have washed out a fish and lotus border on the lower wall",
            "goal": "restore the border using traditional colours with community help",
            "extra_context": "limited budget, no professional conservator on site",
        },
    },
    {
        "id": "mural",
        "title": "7. Mural: Fire and Soot Damage",
        "blurb": "Recover lost narrative in a darkened mural.",
        "damage_label": "Describe the fire or soot damage",
        "template": (
            "A {art_type} in the {period_style} style from {culture_region}, made with {medium_materials}, "
            "has been damaged as follows: {damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Suggest safe cleaning priorities, what the lost section likely depicted based on the surrounding "
            "narrative, and how to present any inferred areas honestly (for example, tratteggio or documentation only)."
        ),
        "example": {
            "art_type": "cave mural showing a narrative scene", "period_style": "Ajanta-style, Gupta-Vakataka era",
            "culture_region": "Maharashtra, India", "medium_materials": "mineral pigments on lime-clay plaster",
            "damage": "an upper section is covered with black soot from lamps and old fire, hiding a group of figures",
            "goal": "understand the likely scene and plan a careful, reversible cleaning approach",
            "extra_context": "the neighbouring panels show a Jataka story",
        },
    },
    {
        "id": "manuscript",
        "title": "8. Medieval Manuscript: Ink Erosion",
        "blurb": "Reconstruct script style and margin art.",
        "damage_label": "Describe the damage",
        "template": (
            "A {art_type} from {culture_region} in the {period_style} tradition, written on {medium_materials}, "
            "has this damage: {damage}. Goal: {goal}. Extra context: {extra_context}.\n"
            "Describe the script style and layout conventions, how the missing text or marginal decoration "
            "could be reconstructed for study purposes, and preservation steps to stop further loss."
        ),
        "example": {
            "art_type": "illuminated prayer book page", "period_style": "Gothic, 14th century",
            "culture_region": "Western Europe", "medium_materials": "iron-gall ink and tempera on parchment",
            "damage": "ink has faded and flaked in the lower half and the illuminated initial is rubbed",
            "goal": "reconstruct the look of the initial and margin vine decoration for a catalogue",
            "extra_context": "digitised for study only, the original must not be touched",
        },
    },
    {
        "id": "symbol",
        "title": "9. Symbol and Inscription Interpreter",
        "blurb": "Possible meanings of unfamiliar symbols, with confidence levels.",
        "damage_label": "Describe the symbol or inscription",
        "template": (
            "On a {art_type} from the {period_style} period ({culture_region}), made of {medium_materials}, "
            "there is a symbol or inscription: {damage}. Question: {goal}. Extra context: {extra_context}.\n"
            "Offer two or three possible interpretations, the cultural and historical reasoning behind each, "
            "and clear confidence levels. Say what additional evidence an expert would need."
        ),
        "example": {
            "art_type": "carved stone panel", "period_style": "uncertain, possibly medieval",
            "culture_region": "Western India",
            "medium_materials": "basalt",
            "damage": "a circular design with a lotus in the centre, surrounded by eight small curved lines and a partly worn line of script",
            "goal": "what could this symbol mean and is it decorative or religious?",
            "extra_context": "found at the entrance of a ruined temple",
        },
        "format": """
Structure your answer with these headings:
1. What the Symbol Looks Like (as described)
2. Possible Interpretations (2 to 3, each with a confidence level)
3. Cultural and Historical Reasoning
4. What Evidence Would Confirm This
5. Limitations""",
    },
    {
        "id": "visitor",
        "title": "10. Visitor-Friendly Summary",
        "blurb": "Turn technical restoration notes into an engaging museum label.",
        "damage_label": "Paste restoration notes or describe the artwork",
        "template": (
            "Artwork: {art_type}, {period_style}, {culture_region}, {medium_materials}.\n"
            "Restoration notes: {damage}. Purpose: {goal}. Extra context: {extra_context}.\n"
            "Write a short, engaging museum label and a 30-second audio-guide script that explain the artwork, "
            "what was damaged, and what the restoration team did, in simple language for non-experts."
        ),
        "example": {
            "art_type": "oil portrait", "period_style": "Baroque, 17th century",
            "culture_region": "Flanders", "medium_materials": "oil on canvas",
            "damage": "the upper-left corner was reconstructed digitally for reference only; the original was cleaned and stabilised",
            "goal": "help visitors understand why we do not repaint missing parts",
            "extra_context": "visitors include school groups",
        },
        "format": """
Structure your answer with these headings:
1. Museum Label (maximum 80 words)
2. 30-Second Audio Guide Script
3. One Question to Spark Curiosity""",
    },
]

FEATURE_BY_TITLE = {f["title"]: f for f in FEATURES}
FIELDS = ["art_type", "period_style", "culture_region", "medium_materials", "damage", "goal", "extra_context"]


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def get_api_key():
    """Read the API key from Streamlit secrets or an environment variable. Never hard-code it."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY")


def get_default_model():
    try:
        if "GEMINI_MODEL" in st.secrets:
            return st.secrets["GEMINI_MODEL"]
    except Exception:
        pass
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL)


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


def build_prompt(feature, values, mode, kid_friendly):
    body = feature["template"].format(**values)
    if mode == "Public / Visitor":
        audience = "\nAudience: the general public. Use plain language and avoid jargon."
    else:
        audience = "\nAudience: students and conservation professionals. Use correct technical terms."
    if kid_friendly:
        audience += " Also explain it so a 10-year-old could understand."
    return body + audience + feature.get("format", COMMON_FORMAT)


def load_example(feature_id):
    feature = next(f for f in FEATURES if f["id"] == feature_id)
    for key, val in feature["example"].items():
        st.session_state[key] = val


def generate(client, model, prompt, image_part, temperature, top_p, top_k, max_tokens):
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        temperature=temperature,
        top_p=top_p,
        top_k=top_k,
        max_output_tokens=max_tokens,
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
                time.sleep(1.5 * attempt)  # simple backoff for temporary errors
    raise last_error


# ----------------------------------------------------------------------------
# UI
# ----------------------------------------------------------------------------
st.title("🎨 ArtRestorer AI")
st.caption("A virtual conservation assistant for damaged artworks, powered by Google Gemini.")

with st.sidebar:
    st.header("⚙️ Model settings")
    model_name = st.text_input("Gemini model", value=get_default_model(),
                               help="Use any current Gemini text model available to your API key.")
    temperature = st.slider("Temperature (creativity)", 0.0, 1.0, 0.7, 0.05,
                            help="Low = precise and consistent. High = more creative and varied.")
    top_p = st.slider("Top-p", 0.1, 1.0, 0.95, 0.05)
    top_k = st.slider("Top-k", 1, 100, 40, 1)
    max_tokens = st.slider("Max output tokens", 256, 4096, 2048, 128)
    mode = st.radio("Audience mode", ["Conservator / Student", "Public / Visitor"])
    kid_friendly = st.toggle("Kid-friendly explanation", value=False)
    st.divider()
    st.caption(f"App v{APP_VERSION} | Prompts {PROMPT_VERSION}")
    if LOG_FILE.exists():
        st.download_button("Download usage log (CSV)", LOG_FILE.read_bytes(),
                           file_name="app_log.csv", mime="text/csv")

st.info("Decision support only. ArtRestorer AI does not replace a qualified conservator. "
        "Always test any real treatment with a professional first.", icon="ℹ️")

feature_title = st.selectbox("Choose a restoration task", list(FEATURE_BY_TITLE.keys()))
feature = FEATURE_BY_TITLE[feature_title]
st.write(f"**{feature['blurb']}**")

st.button("✨ Load an example for this task", on_click=load_example, args=(feature["id"],))

col1, col2 = st.columns(2)
with col1:
    st.text_input("Artwork type", key="art_type", placeholder="e.g. oil painting, sculpture, manuscript")
    st.text_input("Period or style", key="period_style", placeholder="e.g. Baroque, Mughal, Gothic")
    st.text_input("Culture or region", key="culture_region", placeholder="e.g. Flanders, Rajasthan")
with col2:
    st.text_input("Medium and materials", key="medium_materials", placeholder="e.g. oil on canvas, sandstone")
    st.text_input("Restoration goal or question", key="goal", placeholder="What do you want to achieve?")
    st.text_input("Extra context (optional)", key="extra_context", placeholder="Anything else that helps")
st.text_area(feature["damage_label"], key="damage", height=110,
             placeholder="Be as specific as possible: where, how much, what is still visible.")

uploaded = st.file_uploader("Optional: upload a photo of the artwork", type=["png", "jpg", "jpeg", "webp"])
if uploaded:
    st.image(uploaded, caption="Uploaded image (used only to help the model describe the artwork)", use_container_width=True)

if st.button("🔍 Generate restoration guidance", type="primary"):
    values = {k: st.session_state.get(k, "").strip() for k in FIELDS}
    required = ["art_type", "damage"]
    missing = [k for k in required if not values[k]]
    api_key = get_api_key()

    if missing:
        st.warning("Please fill in at least the artwork type and the damage description.")
    elif not api_key:
        st.error("No API key found. Add GEMINI_API_KEY to .streamlit/secrets.toml (local) "
                 "or to the Secrets settings on Streamlit Cloud.")
    else:
        # Replace empty optional fields with a neutral phrase so prompts stay grammatical
        for k in FIELDS:
            if not values[k]:
                values[k] = "not specified"
        prompt = build_prompt(feature, values, mode, kid_friendly)
        image_part = None
        if uploaded:
            image_part = types.Part.from_bytes(data=uploaded.getvalue(), mime_type=uploaded.type)

        start = time.time()
        status, error_msg, output_chars, attempts = "success", "", 0, 0
        try:
            client = genai.Client(api_key=api_key)
            with st.spinner("The conservator is studying your artwork..."):
                text, attempts = generate(client, model_name, prompt, image_part,
                                          temperature, top_p, top_k, max_tokens)
            output_chars = len(text)
            st.success("Done!")
            st.markdown(text)
            st.download_button("Download this guidance (.txt)", text,
                               file_name="restoration_guidance.txt")
            with st.expander("See the exact prompt sent to the model"):
                st.code(prompt)
        except Exception as exc:  # noqa: BLE001
            status, error_msg = "error", f"{type(exc).__name__}: {exc}"
            st.error("Something went wrong while contacting the model. "
                     "Check your API key, model name and internet connection, then try again.")
            with st.expander("Technical details"):
                st.code(error_msg)
        finally:
            log_event({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "prompt_version": PROMPT_VERSION,
                "feature": feature["id"],
                "model": model_name,
                "temperature": temperature,
                "top_p": top_p,
                "top_k": top_k,
                "max_tokens": max_tokens,
                "mode": mode,
                "kid_friendly": kid_friendly,
                "image_uploaded": bool(uploaded),
                "attempts": attempts,
                "latency_s": round(time.time() - start, 2),
                "output_chars": output_chars,
                "status": status,
                "error": error_msg[:300],
            })
