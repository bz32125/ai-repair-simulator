# AI Repair Assistant
Introduction to AI (ECS-609, SEEU) — individual project, Besnik Zeqiri

An **Albanian** assistant (repair terms also in Macedonian, in brackets, e.g. "sirtar (fioka)") that helps ordinary people fix simple broken
things at home (furniture, doors, cabinets, drawers, shelves) that would usually need a handyman.
The user describes the problem (and optionally uploads a photo); the assistant recognizes the
object, asks short clarifying questions, lists the tools and gives safe, ordered repair steps.

Inspired by iFixit FixBot (see [ROADMAP.md](ROADMAP.md)), but built as an **explainable AI pipeline**
instead of a large language model: every decision can be shown and tested.

## How it works
```
text + photo ─► safety gate ─► recognition ─────────► aggregation ─► 3-5 questions ─► tools ─► A* planner ─► steps ─► speech
                (rules)        text: TF-IDF            weighted avg /   (decision tree,  (rules)  (BFS for              (TTS)
                               photo: vision LLM + OCR product / vote   buttons)                  comparison)
                               or CNN (MobileNetV3)
manuals: built-in guides + uploaded PDFs ─► TF-IDF retrieval ─► LLM answer with citations (RAG)
voice:   microphone ─► speech-to-text (Google free / Whisper) ─► same pipeline; answers matched to buttons
         questions + steps ─► male neural voice (Edge TTS: sq-AL-Ilir)
```
A detailed explanation of every AI step is in [docs/how_ai_works_sq.md](docs/how_ai_works_sq.md) (Albanian), also shown in the app.
| Component | AI technique | File |
|---|---|---|
| Safety gate | Rule-based system | `app.py`, `knowledge/diagnosis.json` |
| Text recognition | TF-IDF + cosine similarity (from scratch), keyword baseline | `text_recognizer.py` |
| Photo recognition | CNN, transfer learning (MobileNetV3-Small, Keras/TensorFlow) | `train_classifier.py`, `photo_classifier.py` |
| Photo understanding, OCR, brand/model | Vision LLM with a JSON schema (structured output) | `llm.py` |
| Combining photo + text | Aggregation: weighted average, product (Naive Bayes), majority vote | `aggregate.py` |
| Clarifying questions | Decision tree, 3–5 questions | `knowledge/diagnosis.json` |
| Manual search | RAG: TF-IDF retrieval over guides and uploaded PDFs + LLM answer with citations | `manuals.py`, `llm.py` |
| Voice input | Speech-to-text: Google Web Speech (free, no key) or OpenAI Whisper (optional key); spoken answer → button by yes/no, ordinals and word overlap | `voice.py` |
| Voice output | Text-to-speech, male neural voice: Edge TTS `sq-AL-IlirNeural`; fallback gTTS (female, sq) and browser speech | `tts.py` |
| Repair steps | State-space search: BFS and A* (admissible heuristic) | `planner.py`, `scenarios.json` |
| Control questions after each step | Rules: one check per step + advice when the check fails (`check_sq`, `check_fail_sq`) | `scenarios.json`, `app.py` |
| Multimedia search (videos, photos, guides) | TF-IDF + cosine similarity over the media library and the steps | `media.py`, `knowledge/media.json` |
| AI search for general problems | LLM + web search tool with cited links (optional key); without a key: library + search links | `ai_search.py` |

## Current results
| Measure | Result |
|---|---|
| Text recognition, TF-IDF (leave-one-out, 20 Albanian sentences) | **100%** (keyword baseline: 90%) |
| A* vs BFS, states expanded (cabinet door) | **13 vs 38**, same plan length |
| Unsafe actions in generated plans | 0 (tested) |
| Automated tests | 55 passing |
| Photo classifier, MobileNetV3-Small, 7 classes (incl. "other"), frozen test set (91 unseen public photos) | **91.2%** (83/91) |
| Photo classifier, 5-fold cross-validation on the 361 training photos | **82.6% ± 2.0%** (the more realistic number) |
| Photo classifier on the user's own phone photos (19 test photos, split by object) | **14/19** after adding 17 own training photos (12/19 before; see [results/fotot_vetjake.md](results/fotot_vetjake.md)) |
| 20 frozen test cases, full system vs no-AI baseline | **19/20 vs 11/20** ([results/evaluation.md](results/evaluation.md)) |
| Text recognition on 40 unseen sentences written by another AI model (`python evaluate_text.py`) | **85%** TF-IDF vs 78% keyword baseline (not real users yet) |
| Steps checked against manufacturer guides | 14 match, 3 missing steps added, 3 without a source ([docs/verifikimi_me_manualet.md](docs/verifikimi_me_manualet.md)) |

## After the presentation of 2026-12-08 (professor's notes)
- **Multimedia material, so the system can search:** every step has a 🎬 video and 🖼️ photo search link, the scenario shows an
  example photo from our dataset (with author and licence) and the manufacturer guides; a new tab **🔎 Kërko & Video** searches
  the whole library with TF-IDF.
- **Specific control questions:** after the user ticks a step, the app asks a control question (e.g. "A ndalon pllaka e menteshës
  së lëvizuri?"). "Jo" shows what to do; the repair counts as finished only when every check is "Po". Each scenario also has
  1–2 checks before starting.
- **General problems get an AI search:** when the object is not one of ours or the case is not in the assistant, the user can press
  🔎 *Kërko me IA*: Claude searches the web and answers in Albanian with the links it used. Without an API key the app shows the
  library results and ready search links (YouTube, iFixit, Google). The safety gate runs first.
- **The user confirms the object (besnik's request):** after the photo/text recognition the app asks "E njoha objektin: X. A është ky?"
  with the confidence; only after "Po" do the diagnostic questions start; "Jo" opens the list of objects.
- **Real videos with thumbnails, tools as photo links (besnik's request):** `knowledge/videos.json` has 2 real YouTube videos per
  repair (found by web search), shown as clickable thumbnails with their title and on the step they show. When the app runs it
  checks each video with YouTube oEmbed (no key); a removed video falls back to a search link. Every tool is a link that opens photos of it.
- **"Focus on hyperloop" (unclear note):** read as *hyperlinks*: every step, guide and AI answer links to its source.
  To confirm with the professor.

## Voice assistant
The microphone (**🎙️ Fol me mikrofon**, on by default) lets the user describe the problem in Albanian
and answer the clarifying questions by voice ("po", "jo", "e dyta", or in your own words).
The assistant answers with a voice **only if the user turns on 🔊 Asistenti flet me zë** in the sidebar (off by default);
then it reads every question and the final steps aloud with a male voice. Buttons still work at any time.
Voice needs internet (both speech services are online) and microphone permission in the browser.

## Scope
- Objects the photo classifier knows (7 classes, `models/classes.json`): cabinet door, chair/table, door handle, drawer, glass railing, wall socket, and "other" (anything else, so the assistant asks instead of guessing)
- Repair plans (10 scenarios): door handle (lever on rose), cabinet door (concealed hinges), chair/table with bolts, glued wooden chair, office chair, drawer off roller runners, drawer off ball-bearing slides, glass railing clamps, wall-socket cover screw, wall shelf (reached by text only)
- Sections: Assistant, Tips & Tricks, Categories, Tools glossary (Albanian name + Macedonian name in brackets + English)
- **Technology tab:** phones, laptops, consoles, appliances… step-by-step guides live from the iFixit API (category → product → guide), translated into the user's language, shown with iFixit credit and CC BY-NC-SA 3.0. iFixit is a data source; the project's own AI methods are unchanged
- "Which one do you have?" questions with pictures (`static/pick/`, own drawings): handle type, hinge type, runner type, what part of the railing moves. Types the assistant cannot repair get advice instead of the wrong steps. Railings: only the clamp screws are DIY; a loose post, a balcony or anything anchored in concrete goes to a professional
- Electrical, gas and electronics repairs are **out of scope**: the assistant gives safety information only. One exception: tightening the **cover-plate screw** of a wall socket, with the breaker off and checked with a tester (scenario `socket_cover`); sparks, burning smell, a loose socket body or no power always go to an electrician
  and tells the user to call a professional

## Run
```
pip install -r requirements.txt
set ANTHROPIC_API_KEY=sk-ant-...        # optional (Windows; use export on Mac/Linux): vision, OCR, manual answers
set OPENAI_API_KEY=sk-...               # optional: Whisper speech-to-text (better Albanian); without it the free engine is used
streamlit run app.py                   # user view; open http://localhost:8501/?dev=1 for the developer view (how the AI works, engine status, keys)
python planner.py                      # BFS vs A* on every scenario
python text_recognizer.py              # TF-IDF accuracy and errors
python -m unittest discover tests      # automated tests
pip install tensorflow && python train_classifier.py --cv 5   # retrain the photo model (~3 min on CPU)
python evaluate.py                     # 20 test cases: AI system vs baseline
streamlit run baseline_app.py          # the no-AI baseline (pick object -> fixed checklist)
```

## Files
- `app.py` — Streamlit app (Albanian only, cream theme in `ui_style.py` and `.streamlit/config.toml`, voice assistant)
- `glossary.py`, `knowledge/glossary.json` — Macedonian names in brackets for parts and tools
- `voice.py`, `tts.py` — speech-to-text and the male text-to-speech voice
- `planner.py` — BFS, A*, step checker (supervisor)
- `text_recognizer.py` — TF-IDF recognizer and keyword baseline
- `train_classifier.py`, `photo_classifier.py` — photo classifier (training and use); trained model in `models/`
- `dataset/` — 435 public CC BY 2.0 photos (7 classes incl. "other") (Open Images), plus 99 uncropped versions of the door-handle and socket training photos (`publike_ctx/`) + folders for own photos; sources in `dataset/photo_sources_publike.csv`
- `baseline/`, `baseline_app.py` — no-AI baseline (fixed checklists)
- `evaluate.py`, `tests/test_cases.json`, `results/` — 20 frozen test cases and the comparison
- `scenarios.json` — repair knowledge base: actions, preconditions, effects, safety rules (sq/en)
- `knowledge/` — decision trees, tips, tools, categories, example sentences
- `knowledge/evidence.json`, `evidence.py` — the source behind every step of every plan (where in the source + a short quote), or the reason it is our own addition; `python evidence.py` prints the coverage
- `PEAS.md`, `DECISIONS.md`, `ROADMAP.md` — specification, decision log, plan

Every step of every plan is checked against a source or marked as our own addition: **45 of 73 plan steps are backed by a source** (5 of them partly), 28 are our own additions, each with its reason (`python evidence.py`). The user sees the source under each step, and every repair has a button to a real manufacturer's manual (a typical one for that kind of object; table in `docs/verifikimi_me_manualet.md`).
AI assistance is documented in the AI Use Log (`docs/AI_USE_LOG.md`).
