# 🎨 ArtRestorer AI

> A Streamlit web app that uses Google Gemini as a virtual art-conservation assistant, helping museums, students and communities plan the restoration of damaged artworks.

**Live app:** https://idai103-2013146--manya-mehta-iv3q4fmjbxomtlirr8tt45.streamlit.app/
**Author:** Manya Dhwaneet Mehta| **Candidate registration no.:** 100670| **CRS:** Artificial Intelligence | **Course:** Generative AI | **School:** Udgam School for Children

---

## 1. Problem Statement and Real-World Need

Cultural heritage is deteriorating faster than it can be restored. Paintings fade, stone sculptures erode, textiles tear and manuscripts lose their ink. Professional conservation is expensive, slow and concentrated in a few large institutions, so small museums, community temples and private collectors often have no access to expert guidance.

**Who it helps:** small museums and heritage sites, art and conservation students, families caring for inherited artworks, and curators writing visitor-friendly explanations.

**Social good:** it widens access to expert-style guidance, supports preservation of cultural identity and teaches the public why careful, honest restoration matters.

## 2. Research Findings

> **Fill this in after reading the reference links in the assignment brief and your own sources. Aim for 4 to 6 findings, each with a citation in Section 12.**

- Finding 1: [e.g. a statistic or study on heritage loss or conservation costs] [1]
- Finding 2: [e.g. a principle of ethical conservation such as minimal and reversible intervention] [2]
- Finding 3: [e.g. how AI is already used in art restoration or cultural heritage] [3]
- Finding 4: [e.g. a limitation or risk of AI in this area] [4]

## 3. Solution Overview

ArtRestorer AI takes a structured description of an artwork (type, period, culture, materials, damage and goal), optionally a photo, and returns structured guidance: damage assessment, restoration suggestions, period-appropriate materials and techniques, cultural context, and an honest **confidence and limitations** section.

## 4. The 10 Prompt Features

| # | Feature | Art form and challenge |
|---|---------|------------------------|
| 1 | Baroque Painting: Missing Corner | Oil on canvas, reconstruct lost section with chiaroscuro |
| 2 | Mughal Miniature: Faded Borders | Regenerate floral borders and gold work |
| 3 | Temple Sculpture: Eroded Face | Stone erosion, plausible reconstruction and ethics |
| 4 | Silk Tapestry: Torn Emblem | Textile tear, thread and weave continuity |
| 5 | Abstract Canvas: Lost Texture | Impasto and gestural brushwork |
| 6 | Folk Wall Painting: Water Stains | Natural pigments, community-led restoration |
| 7 | Mural: Fire and Soot Damage | Cleaning priorities and likely lost narrative |
| 8 | Medieval Manuscript: Ink Erosion | Script style and margin art |
| 9 | Symbol and Inscription Interpreter | Multiple interpretations with confidence levels |
| 10 | Visitor-Friendly Summary | Museum label and audio-guide script for the public |

Each prompt is built from a reusable template: **Role** (expert conservator in the system instruction), **Context** (period, culture, materials), **Damage**, **Task**, **Constraints** (minimal, reversible, state uncertainty) and **Output format** (fixed headings). The exact prompts are in `prompts.py` (the `FEATURES` list) and each can be inspected in the app under "See the exact prompt sent to the model".

Extra creative features: a 3D animated guide, Conservator vs Public audience mode, kid-friendly toggle, optional image upload, one-click examples, click-to-open result cards, downloadable output and a downloadable usage log.

## 5. Model and Hyperparameters

| Setting | Value | Why |
|---------|-------|-----|
| Model | Gemini (default `gemini-3.5-flash`, editable in the sidebar) | [Explain: fast, good quality, supports images. The assignment mentions Gemini 1.5 Pro, which has been retired, so a current Gemini model is used.] |
| Temperature | 0.7 default (slider 0.0 to 1.0) | Balance between accurate and creative. Tested at 0.3, 0.7, 0.9 (see Section 7). |
| Top-p | 0.95 | [Your reasoning after testing] |
| Top-k | 40 | [Your reasoning after testing] |
| Max output tokens | 2048 | Long enough for five structured sections |

## 6. Output Quality and Validation

- A system instruction fixes the persona, ethics rules and "never invent facts" constraint.
- Fixed headings make every output consistent and easy to check.
- Every answer ends with a **Confidence and Limitations** section.
- **Validation:** [Describe how you checked outputs against real sources, e.g. compared the Mughal miniature advice with museum or encyclopedia sources, and note any corrections you made.]

## 7. Testing and Tuning

Full tables are in [`TESTING_LOG.md`](TESTING_LOG.md). Summary:

- **Temperature:** [e.g. 0.3 was precise but repetitive, 0.9 was vivid but sometimes invented details, 0.7 was the best balance]
- **Top-p / Top-k:** [your findings]
- **Prompt refinements:** [e.g. Prompt 3 originally invented dates, so I added "separate KNOWN from INFERRED" and "state your confidence"]
- **Before and after example:** [paste a short before/after of one improved prompt]

## 8. Error Handling and Logging

- Input validation (artwork type and damage are required).
- Missing API key message instead of a crash.
- `try/except` around every model call, with up to 2 automatic retries and backoff.
- Empty or blocked responses are detected and explained to the user.
- Every request is written to `logs/app_log.csv` with timestamp, prompt version, feature, model, temperature, top-p, top-k, latency, output length, status and error text. A sample log is included in the repo as evidence.

## 9. Interactive Design and Usability

- **Frame-y, a 3D guide** (three.js): a living golden picture frame with a painted portrait, a red beret, arms and legs. It guides the user through 4 steps (Pick, Describe, Restore, Explore), jumps, waves, thinks while the AI works, celebrates with confetti, shakes its head on errors, and its eyes follow your cursor.
- **Click to discover:** tapping Frame-y gives positive quotes and cheers, the floating palette and brush open pop-up art-conservation facts, and every mission card opens a pop-up with a fun fact, tips and an example.
- **Name welcome screen**, an animated gradient background, a glowing step tracker, toasts and balloons on success.
- **Click-to-open result cards** for each section of the AI answer, plus a download button.
- **Responsive:** the 3D scene re-arranges itself for phones (guide centred, speech bubble on top) and cards stack on narrow screens. If WebGL is unavailable, a friendly 2D fallback keeps the app usable.
- Clear error messages, a one-click example for each mission and a visible disclaimer.

[Add screenshots of desktop and mobile views.]

## 10. Setup and Deployment

**Run locally**
```bash
git clone [YOUR REPO URL]
cd [YOUR REPO NAME]
pip install -r requirements.txt
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then paste your API key
streamlit run app.py
```

**Deploy on Streamlit Community Cloud**
1. Push the repo to GitHub (the API key file is excluded by `.gitignore`).
2. Go to share.streamlit.io, create a new app and select the repo, branch `main` and file `app.py`.
3. In **Advanced settings → Secrets**, paste `GEMINI_API_KEY = "your key"`.
4. Deploy, then test the live link.

**API key:** created in Google AI Studio (screenshot in `screenshots/api_key_setup.png`, key blurred).

## 11. Sample Outputs and Screenshots

> Add at least one validated sample output per art form, plus screenshots of the app.

- `screenshots/api_key_setup.png`
- `screenshots/app_home.png`
- `screenshots/sample_baroque.png`
- `screenshots/sample_mughal.png`
- `screenshots/mobile_view.png`

**Results summary:** [2 to 3 sentences on how well the app performed across the 10 prompts.]

## 12. References

> Add only sources you actually read, in a consistent format (author, year, title, link).

1. [Reference 1]
2. [Reference 2]
3. [Reference 3]
4. [Reference 4]

## 13. Ethics and Limitations

- The app gives decision support and does not replace professional conservators.
- AI may suggest plausible but historically inaccurate details, so reconstructions should be treated as hypotheses.
- Physical interventions should be minimal, reversible and documented.
- Images you upload are sent to the Gemini API and are not stored by this app.

## 14. Project Process

[Short timeline: idea and research, API key setup, first prototype, prompt writing, testing and tuning, deployment, README. Mention one challenge you faced and how you solved it.]

## 15. Repository Structure

```
├── app.py                         # Streamlit interface, API call, logging, error handling
├── prompts.py                     # the 10 prompt templates, system instruction, facts and quotes
├── guide3d.py                     # Frame-y, the 3D guide (three.js)
├── requirements.txt
├── README.md
├── TESTING_LOG.md                 # temperature / prompt testing evidence
├── .gitignore
├── .streamlit/config.toml         # dark gold theme
├── .streamlit/secrets.toml.example
├── logs/app_log.csv               # sample usage log (generated by the app)
└── screenshots/
```
