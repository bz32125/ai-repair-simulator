# Decision Log

| Date | Decision | Why |
|---|---|---|
| 2026-10-21 | Initial proposal: repair game with an AI supervisor (replaced on 2026-10-30) | Own idea; teaches home repairs and fits search/planning topics |
| 2026-10-28 | Repair knowledge stored as data (actions, preconditions, effects, safety rules) | One engine can handle any repair; still used in the assistant to plan the repair steps |
| 2026-10-28 | Start with 3 scenarios: door handle, cabinet door, wall shelf | Common, low-risk repairs; easy to verify |
| 2026-10-30 | Change direction from a game to a photo-based repair assistant (approved by the professor) | More practical for real users; the professor suggested photo input |
| 2026-10-30 | Build own pipeline: image classifier + decision tree + planner, not only an external LLM API | Each AI component can be explained, tested and modified |
| 2026-10-30 | MVP limited to 5 object types; markers on reference images | Keeps the scope feasible for the Week 7 MVP |
| 2026-11-05 | Use iFixit FixBot as related work; differ by Albanian language, home-repair domain, explainable pipeline and hard safety rules | Same goal as an existing product, so the project needs clear differences to present |
| 2026-11-05 | Clarifying questions as buttons inside a chat UI, free text only for the first description | Buttons map exactly to decision-tree answers; the chat keeps the conversational feel |
| 2026-11-05 | Add Tips & Tricks, Categories and Tools glossary; Electrical/Electronics sections give safety info only | Useful for users, but electrical/gas repairs stay out of scope because mistakes can be fatal |
| 2026-11-05 | App in two languages: Albanian and Macedonian | Users in North Macedonia speak both; a clear difference from English-only tools |
| 2026-11-05 | TF-IDF text recognizer written from scratch, keyword matching kept as baseline | Explainable and measurable: 98% vs 88% (leave-one-out, 40 sentences) |
| 2026-11-05 | Added chair/table (bolted, glued) and drawer scenarios; MobileNetV3-Small for photos | Covers the 4 chosen objects; small model trains on a laptop CPU |
| 2026-11-17 | Add a vision LLM (Claude) for photos: object, brand/model, OCR, damage, safety flag, as structured JSON | Professor's feedback; works now, before the photo dataset exists; CNN stays for offline use |
| 2026-11-17 | Combine photo and text with aggregation (weighted average default; product and majority vote selectable) | Two noisy sources give a better decision than either alone; methods can be compared |
| 2026-11-17 | 3–5 clarifying questions: safety, broken parts, 1–2 object questions, tools | Professor's feedback; safety and part-replacement cases are caught early |
| 2026-11-17 | Manuals with RAG: TF-IDF retrieval + LLM answer only from retrieved passages, with citations | Answers grounded in the real manual; retrieval works without an API key |
| 2026-11-17 | Text-to-speech: gTTS for Albanian, browser speech for Macedonian | gTTS has no Macedonian voice |
| 2026-11-25 | Voice assistant: male voice Edge TTS `sq-AL-IlirNeural` / `mk-MK-AleksandarNeural` | Only male neural voices that exist for Albanian/Macedonian; free, no key. gTTS is female; OpenAI TTS has no Albanian-native voice (English accent) |
| 2026-11-25 | Speech-to-text: free Google Web Speech by default, Whisper only if an OpenAI key is given | Works without any extra key; Whisper is better for Albanian when a key exists |
| 2026-11-25 | Spoken answers are matched to the existing buttons (yes/no, ordinals, word overlap); unclear → ask again | The decision tree stays exact; voice never picks a branch by guessing |
| 2026-11-17 | The app works without an API key (local algorithms only) | Offline demo, no cost, safety never depends on the LLM |
| 2026-11-17 | Skip clarifying questions the text or photo already answers (shown with ✔ so the user can check) | Fewer questions; the AI asks only what it does not know |
| 2026-11-17 | Let the user add the manual (PDF, photo of a page, or text) next to the object photo; the LLM reads any language and translates the relevant steps | Manuals are often in English/German/Swedish; TF-IDF alone cannot match across languages |
| 2026-11-25 | Spoken answers are off by default; the user turns on "Asistenti flet me zë" to hear them (microphone stays available) | The user asked that the system should not always answer with a voice, only when the user chooses it |
| 2026-12-02 | Albanian only; Macedonian removed. Macedonian names of parts and tools shown in brackets, e.g. "sirtar (fioka)", "menteshë (šarka)" | Professor: do not spend time on basic features like language support. Many Albanians in North Macedonia know these parts only by the Macedonian name. Latin script so everyone can read it |
| 2026-12-02 | New UI: Warm Milk / Cream background #FFF6E9, tabs as pills, sections as cards, outlined buttons that fill on hover | besnik: the old UI looked too compact |
| 2026-12-02 | Photo classifier in Keras/TensorFlow instead of PyTorch | PyTorch weight downloads were blocked in the cloud environment; Keras MobileNetV3 weights worked |
| 2026-12-08 | Steps get video/photo search links and a multimedia library searched with TF-IDF | Professor: "multimedia material, so the system can search"; search links never break, single videos do |
| 2026-12-08 | A control question after every step that changes the object; repair finished only when all checks pass | Professor: "add specific control questions"; the plan assumes each step works, the check verifies it |
| 2026-12-08 | General/unknown problems: Claude + web search with cited links; library + search links without a key | Professor: "something general should have a search from AI"; our 6 repairs cannot cover everything |
| 2026-12-08 | "Focus on hyperloop" read as hyperlinks to sources everywhere (to confirm with the professor) | Note was unclear; links to sources fit the other notes |
| 2026-12-08 | Add railing (glass balustrade) and wall_socket classes from Open Images; water-pipe access door handled as a cabinet door | besnik: these are basic objects in homes; same hinge/screw mechanism for the pipe door |
| 2026-12-08 | Wall socket: only the cover-plate screw, after breaker off + tester; every other socket problem goes to an electrician; the general "electricity?" question is skipped for sockets, the socket tree asks instead | besnik chose "cover only, breaker off"; screwing the cover is a common safe DIY task, anything behind it is not |
| 2026-12-08 | Search: translate the question to English before YouTube/iFixit (Claude with a key, else free Google Translate, else a small offline word list); Google web search and photos keep the user's words | besnik: most repair guides are in English; Google's own AI overview already worked well in Albanian |
| 2026-12-08 | Technology repairs: live iFixit guides (API v2.0) in the search tab, with credit and CC BY-NC-SA 3.0 licence; only title/photo/difficulty/link shown, nothing copied or used for training | besnik asked to use iFixit for tech repairs; their licence is non-commercial + attribution and their terms forbid AI training on their content |
| 2026-12-08 | New tab "Teknologji": category → product → guide dropdowns from the iFixit API; the guide's steps, photos and tools shown in the app, translated into the user's language (Claude with a key, else Google Translate), with credit and CC BY-NC-SA licence; Medical Device left out; extra safety notes (batteries, 230 V, microwave, airbags) | besnik wants technology repairs at a bigger scale; iFixit is a data source (retrieval), our own AI stays TF-IDF + CNN + decision tree + A* |
| 2026-12-08 | New look: website layout in Streamlit (navy header with ☰ menu toggle, home page with a tile per section, each section its own page), 3 colours 60/30/10 (light #F4F6F9, navy #14213D, orange #FCA311 only for main buttons, microphone and active menu) | besnik: the old look felt 'made overnight', wants an iFixit-like site; CSS on Streamlit keeps all AI code, voice and tests; Flask stays an option |
| 2026-12-08 | Section "Shtëpia": our 7 objects as cards (start the assistant without typing) + iFixit "Household" guides; Household removed from the Technology list; app name centred in the header so it never covers the ☰ button | besnik: iFixit Household = our own kind of objects; the name covered the menu button |
