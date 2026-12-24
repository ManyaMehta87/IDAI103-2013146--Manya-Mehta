
def render_restoration_detective():
    """Display an educational conservation mini-quiz."""

    st.markdown("---")
    st.subheader("🕵️ The Restoration Detective")

    st.caption(
        "Case #001 | Test your understanding of art conservation."
    )

    st.info(
        "An old oil painting has water stains and fading "
        "near its lower-right corner. What should a "
        "conservator prioritise first?"
    )

    with st.form("restoration_detective_form"):

        answer = st.radio(
            "Choose your answer:",
            [
                "A. Immediately repaint the faded area.",
                "B. Document the condition and investigate "
                "the materials and damage.",
                "C. Apply a new protective coating immediately."
            ]
        )

        submitted = st.form_submit_button(
            "🔍 Check my answer"
        )

    if submitted:

        if answer.startswith("B."):

            st.success(
                "Excellent! You solved the case. "
                "Documentation and assessment help establish "
                "what is known before intervention."
            )

            st.balloons()

        else:

            st.warning(
                "Not quite! Think about why understanding "
                "the artwork's condition is important before "
                "deciding on restoration."
            )

import streamlit as st
import json

def render_progress(step: int):
    """Display a four-stage restoration journey."""

    stages = [
        "Discover",
        "Investigate",
        "Restore",
        "Understand"
    ]

    step = max(1, min(step, 4))

    st.markdown("""
    <style>
    .journey-title {
        color: #D8B46A;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .journey-stage {
        text-align: center;
        font-size: 12px;
        padding: 7px 2px;
        border-radius: 9px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(216,180,106,0.2);
    }
    .journey-active {
        background: rgba(216,180,106,0.18);
        border: 1px solid #D8B46A;
        color: #F5D58F;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="journey-title">Your restoration journey</div>',
        unsafe_allow_html=True
    )

    st.progress(step / 4, text=f"Stage {step} of 4")

    cols = st.columns(4)

    for index, stage in enumerate(stages):
        with cols[index]:
            css_class = (
                "journey-stage journey-active"
                if index == step - 1
                else "journey-stage"
            )

            symbol = "✦" if index < step else "○"

            st.markdown(
                f'<div class="{css_class}">'
                f'{symbol}<br>{stage}</div>',
                unsafe_allow_html=True
            )
from ux_addons import render_progress

# Before the mission selection
render_progress(1)

# Before the artwork description
render_progress(2)

# Before the AI restoration process
render_progress(3)

# Before displaying the final results
render_progress(4)
def render_conservation_lens():
    """Let users select the AI's restoration approach."""

    st.subheader("🔍 Choose your Conservation Lens")

    choices = {
        "Conservative": (
            "Prioritise historical evidence, minimal intervention, "
            "material compatibility and clearly stated uncertainty. "
            "Avoid inventing missing historical details."
        ),
        "Balanced": (
            "Balance historically informed restoration suggestions "
            "with creative digital reconstruction possibilities. "
            "Explain which suggestions are evidence-based."
        ),
        "Exploratory": (
            "Explore multiple imaginative digital restoration "
            "possibilities. Clearly distinguish creative hypotheses "
            "from historically supported conclusions."
        )
    }

    selection = st.selectbox(
        "How should the AI approach this artwork?",
        list(choices.keys()),
        index=1,
        key="conservation_lens"
    )

    st.caption(choices[selection])

    return (
        f"\nCONSERVATION APPROACH: {selection}\n"
        f"{choices[selection]}"
    )
from ux_addons import render_conservation_lens

lens_instruction = render_conservation_lens()
def render_conservation_lens():
    """Let users select the AI's restoration approach."""

    st.subheader("🔍 Choose your Conservation Lens")

    choices = {
        "Conservative": (
            "Prioritise historical evidence, minimal intervention, "
            "material compatibility and clearly stated uncertainty. "
            "Avoid inventing missing historical details."
        ),
        "Balanced": (
            "Balance historically informed restoration suggestions "
            "with creative digital reconstruction possibilities. "
            "Explain which suggestions are evidence-based."
        ),
        "Exploratory": (
            "Explore multiple imaginative digital restoration "
            "possibilities. Clearly distinguish creative hypotheses "
            "from historically supported conclusions."
        )
    }

    selection = st.selectbox(
        "How should the AI approach this artwork?",
        list(choices.keys()),
        index=1,
        key="conservation_lens"
    )

    st.caption(choices[selection])

    return (
        f"\nCONSERVATION APPROACH: {selection}\n"
        f"{choices[selection]}"
    )
def render_evidence_panel(artwork_details, ai_response):
    """Separate supplied information from AI-generated interpretation."""

    st.markdown("---")
    st.subheader("🧭 Understanding the Restoration")

    st.caption(
        "Explore the difference between the information you supplied "
        "and the possibilities suggested by AI."
    )

    left, right = st.columns(2)

    with left:
        st.markdown("### 📜 Your Evidence")
        st.info(
            "The following information was supplied by the user."
        )

        for key, value in artwork_details.items():
            if value:
                st.markdown(f"**{key}**")
                st.write(str(value))

    with right:
        st.markdown("### ✨ AI Interpretation")
        st.warning(
            "These are AI-generated suggestions, not verified "
            "historical facts."
        )

        st.write(ai_response)

    st.markdown(
        """
        **Remember:** AI-generated interpretations should be
        cross-checked against reliable historical records and
        reviewed by qualified conservation professionals.
        """
    )
from ux_addons import render_evidence_panel

artwork_details = {
    "Artwork type": artwork_type,
    "Historical period": art_period,
    "Artist": artist,
    "Materials": materials,
    "Damage": damage_description,
}

render_evidence_panel(
    artwork_details,
    response_text
)
def render_artwork_passport(artwork_details, ai_response):
    """Create a downloadable JSON conservation passport."""

    st.markdown("---")
    st.subheader("📁 Your Digital Artwork Passport")

    passport = {
        "project": "ArtRestorer AI",
        "record_type": "AI-assisted digital conservation report",
        "artwork_information": artwork_details,
        "conservation_approach": st.session_state.get(
            "conservation_lens",
            "Balanced"
        ),
        "ai_generated_restoration_report": ai_response,
        "important_notice": (
            "AI-generated decision support only. "
            "Not a substitute for professional conservation."
        )
    }

    passport_json = json.dumps(
        passport,
        indent=4,
        ensure_ascii=False,
        default=str
    )

    st.download_button(
        label="📥 Download Artwork Passport",
        data=passport_json,
        file_name="ArtRestorer_Artwork_Passport.json",
        mime="application/json",
        width="stretch",
        key="download_artwork_passport"
    )

    with st.expander("Preview your passport"):
        st.json(passport)

def render_restoration_detective():
    """Display an educational conservation mini-quiz."""

    st.markdown("---")
    st.subheader("🕵️ The Restoration Detective")

    st.caption(
        "Case #001 | Test your understanding of art conservation."
    )

    st.info(
        "An old oil painting has water stains and fading "
        "near its lower-right corner. What should a "
        "conservator prioritise first?"
    )

    with st.form("restoration_detective_form"):

        answer = st.radio(
            "Choose your answer:",
            [
                "A. Immediately repaint the faded area.",
                "B. Document the condition and investigate "
                "the materials and damage.",
                "C. Apply a new protective coating immediately."
            ]
        )

        submitted = st.form_submit_button(
            "🔍 Check my answer"
        )

    if submitted:

        if answer.startswith("B."):

            st.success(
                "Excellent! You solved the case. "
                "Documentation and assessment help establish "
                "what is known before intervention."
            )

            st.balloons()

        else:

            st.warning(
                "Not quite! Think about why understanding "
                "the artwork's condition is important before "
                "deciding on restoration."
            )

from ux_addons import render_restoration_detective

render_restoration_detective()
