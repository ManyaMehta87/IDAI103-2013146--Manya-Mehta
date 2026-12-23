"""
Prompt library for ArtRestorer AI: 10 creative, user-focused restoration tasks,
plus the friendly extras (facts, tips, quotes) used by the interface.
"""

PROMPT_VERSION = "v1.1"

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


def build_prompt(feature, values, mode, kid_friendly):
    body = feature["template"].format(**values)
    if mode == "Public / Visitor":
        audience = "\nAudience: the general public. Use plain language and avoid jargon."
    else:
        audience = "\nAudience: students and conservation professionals. Use correct technical terms."
    if kid_friendly:
        audience += " Also explain it so a 10-year-old could understand."
    return body + audience + feature.get("format", COMMON_FORMAT)


# ----------------------------------------------------------------------------
# Friendly extras used by the interface
# ----------------------------------------------------------------------------
FEATURE_BY_ID = {f["id"]: f for f in FEATURES}

DETAILS = {
    "baroque": {
        "emoji": "🖼️",
        "fact": "Baroque masters such as Caravaggio and Rembrandt used chiaroscuro, a strong contrast of light and dark, to make scenes feel dramatic.",
        "tips": ["Say where the missing area is and how big it is.", "Mention which parts are still intact so I can match them.", "Tell me if you want to recreate light, colour or both."],
    },
    "mughal": {
        "emoji": "🌸",
        "fact": "Mughal miniatures were often a team effort, with different artists handling the drawing, the colouring and the fine details.",
        "tips": ["Describe the border or motifs that have faded.", "Mention whether gold or silver detailing is involved.", "Say which part of the painting is still clear."],
    },
    "sculpture": {
        "emoji": "🗿",
        "fact": "Many ancient stone sculptures around the world were once painted in bright colours that have worn away over the centuries.",
        "tips": ["Tell me which features are eroded: face, hands, crown.", "Name the deity or figure if you know it.", "Say if you want a drawing or a physical repair."],
    },
    "textile": {
        "emoji": "🧵",
        "fact": "Conservators often stabilise old textiles by stitching them gently onto a support fabric instead of replacing the original threads.",
        "tips": ["Describe the tear: its direction and length.", "Mention the fibres or threads if you know them.", "Point out any intact pattern I can use as a reference."],
    },
    "abstract": {
        "emoji": "🎨",
        "fact": "For Abstract Expressionists, the gesture of painting itself carried meaning, so texture and movement matter as much as colour.",
        "tips": ["Describe how the paint has cracked or flaked.", "Say which areas are still stable.", "Tell me what mood or energy the artwork should keep."],
    },
    "folk": {
        "emoji": "🪔",
        "fact": "Madhubani paintings from the Mithila region of Bihar traditionally decorated home walls and are known for fine lines and natural colours.",
        "tips": ["Describe what the stain or damage looks like.", "Mention your budget or who will do the work.", "Tell me which motifs belong to the design."],
    },
    "mural": {
        "emoji": "🏛️",
        "fact": "The Ajanta caves in Maharashtra hold some of the oldest surviving Indian wall paintings and are a UNESCO World Heritage Site.",
        "tips": ["Describe how much of the mural is covered.", "Mention the story shown in nearby panels.", "Say if cleaning or understanding is your first goal."],
    },
    "manuscript": {
        "emoji": "📜",
        "fact": "Illuminated manuscripts got their name because gold leaf made the pages seem to light up.",
        "tips": ["Say what the page is written on and with what ink.", "Describe which letters or decorations are lost.", "Tell me if this is for study only."],
    },
    "symbol": {
        "emoji": "🔍",
        "fact": "The Rosetta Stone carries the same text in three scripts, which helped scholars decode Egyptian hieroglyphs.",
        "tips": ["Describe the shape, lines and any worn script.", "Tell me where the object was found.", "Ask one clear question, like 'is it religious or decorative?'"],
    },
    "visitor": {
        "emoji": "🎧",
        "fact": "Museum labels work best when they are short and focused on one big idea that visitors can read at a glance.",
        "tips": ["Paste your restoration notes or summarise them.", "Tell me who the visitors are.", "Say what message the visitors should remember."],
    },
}

QUOTES = [
    "Every masterpiece started as a blank canvas and a brave first stroke.",
    "Careful hands and curious minds can save a thousand years of beauty.",
    "You are not just using an app, you are protecting a piece of history.",
    "Small, patient steps make the biggest restorations.",
    "Mistakes are just layers beneath your best work.",
    "Great conservators listen to the artwork before they touch it.",
    "Your curiosity is the most colourful thing in this room.",
    "Heritage survives because someone cared enough to look closer.",
]

CHEERS = [
    "You are doing amazing! Keep going!",
    "Look at you, a real art detective!",
    "That is the spirit of a future curator!",
    "Wow, you make restoration look easy!",
    "Every great artist once felt exactly like you. Keep creating!",
]

GUIDE_FACTS = {
    "palette": {
        "title": "🎨 Colour lesson",
        "text": "Conservators often retouch with watercolour-type paints so the repair can be removed later. Reversible means safe for the artwork!",
    },
    "brush": {
        "title": "🖌️ Golden rule",
        "text": "Restoration rule number one: do no harm. A good conservator would rather leave a gap than guess wrong.",
    },
}

STEP_TIPS = {
    0: ["Your name just makes me friendlier. 😊"],
    1: ["Tap a card to peek inside before you choose. Each mission has a fun fact and tips!",
        "Not sure where to start? Missions 1 and 2 are great warm-ups."],
    2: ["Be specific: where is the damage and how big is it? Specific questions get richer answers.",
        "Press 'Load an example' to see what a good description looks like.",
        "Details like region and period help me stay accurate."],
    3: ["Lower creativity gives safer, more factual answers. Higher gives more imaginative ones.",
        "Open 'Creativity controls' to tune the temperature."],
    4: ["Open each section to explore. Check the Confidence part: honest uncertainty is good conservation!",
        "Try the same mission again at a different temperature and compare."],
}
