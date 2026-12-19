"""AI Repair Assistant: Streamlit prototype, in Albanian.

Repair terms that many people know only in Macedonian are explained in brackets,
e.g. "sirtari (fioka)", see glossary.py and knowledge/glossary.json.

Run:  pip install -r requirements.txt && streamlit run app.py
Optional: set ANTHROPIC_API_KEY (or paste it in the sidebar) to turn on the vision model,
OCR of labels and LLM answers from manuals.

Pipeline:
  text + photo -> safety gate (rules)
               -> object recognition: TF-IDF on the text + vision model / CNN on the photo
               -> aggregation (weighted average / product / majority vote)
               -> 3-5 clarifying questions (decision tree)
               -> tools (rules) -> repair steps (A*, BFS for comparison) -> text-to-speech
  voice assistant: microphone -> speech-to-text (Whisper / Google) -> same pipeline;
                   questions and steps are read aloud with a male voice (Edge TTS Ilir)
  manuals: built-in guides + uploaded PDFs -> TF-IDF retrieval -> LLM answer with citations (RAG)
"""
import json
import os
import re
import zlib
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import ai_search
import evidence as step_evidence
import aggregate
import auto_answer
import glossary
import ifixit
import llm
import manuals
import media
import explain
import photo_classifier
import planner
import text_recognizer
import translate
import tts
import ui_style
import voice

ROOT = Path(__file__).parent
KB = ROOT / "knowledge"

U = {
        "subtitle": "Ndihmë hap pas hapi për riparime të thjeshta në shtëpi. Prototip.",
        "menu": "Menyja", "back": "← Kthehu", "home": "🏠 Kreu",
        "home_title": "Rregulloje vetë, hap pas hapi",
        "home_steps": [("Trego problemin", "Një foto ose një fjali, me shkrim ose me zë"),
                       ("Përgjigju 2–4 pyetjeve", "Asistenti sqaron çka është prishur dhe a është e sigurt"),
                       ("Ndiq hapat", "Mjetet, hapat me video dhe kontrolli pas çdo hapi")],
        "home_sub": "Përshkruaje problemin ose ngarko një foto: IA e njeh objektin, të pyet çka ka ndodhur dhe të jep hapat, mjetet dhe videot.",
        "home_cta": "Fillo riparimin", "tile_open": "Hape", "tabs_home": "🛋️ Shtëpia", "tile_home": "Dyer, sirtarë, karrige, parmakë… dhe udhëzues iFixit për shtëpinë",
        "home_intro": "Riparimet e shtëpisë në një vend: objektet që i njeh IA jonë dhe udhëzuesit e iFixit për gjëra të tjera të shtëpisë.",
        "home_ours": "Objektet që i njeh asistenti ynë", "home_obj_desc": "Pyetje sqaruese → hapat, mjetet dhe videot",
        "home_obj_btn": "Fillo", "home_more": "Më shumë për shtëpinë (udhëzues nga iFixit)", "home_what": "Çfarë do të rregullosh?",
        "tile_ai": "Foto + përshkrim → pyetje → hapat e riparimit", "tile_search": "Video, foto dhe udhëzues për çdo problem",
        "tile_tech": "Telefon, laptop, konzolë, pajisje shtëpiake (iFixit)", "tile_man": "Pyet manualin e pajisjes sate",
        "tile_tips": "Truke të vogla dhe rregulla sigurie", "tile_cats": "Mobilje, brenda, jashtë, elektrike…",
        "tile_tools": "Emrat e mjeteve me foto", "tile_how": "Si punon IA (për zhvilluesit)",
        "tabs": ["🔧 Asistenti", "🔎 Kërko & Video", "📱 Teknologji", "📘 Manualet", "💡 Këshilla", "🗂️ Kategoritë", "🧰 Mjetet", "🧠 Si punon IA"],
        "describe": "Përshkruaje problemin dhe, nëse mundesh, ngarko një foto.",
        "photo": "Foto e objektit (opsionale)", "placeholder": "P.sh. 'Doreza e derës lëviz dhe varet poshtë'",
        "restart": "Fillo nga e para", "other": "Problem tjetër",
        "unknown": "Nuk jam i sigurt për objektin. Cili është?",
        "unknown_thing": "Këtë send nuk e njoh ende. Nëse është një nga këto, zgjidhe; përndryshe kërko me IA më poshtë.",
        "photo_tip": "📸 Këshillë: fotografoje pjesën e prishur nga afër, që të zërë së paku gjysmën e fotos. Kështu e njoh më lehtë.",
        "card_btn": "Shkarko listën e riparimit", "card_title": "Lista e riparimit", "card_problem": "Problemi",
        "card_answers": "Përgjigjet e tua", "card_steps": "Hapat", "card_check": "Kontrollo", "card_warn": "Kujdes",
        "card_note": "Krijuar nga AI Repair Assistant. Nëse diçka lidhet me rrymë, gaz ose ujë, thirr mjeshtrin.", "object": "Objekti",
        "tools": "Mjetet që të duhen (kliko për të parë foto):", "steps": "Hapat:", "dont": "⚠️ Mos bëj:",
        "how": "Si e njoha objektin?", "why": "Pse këta hapa? (si mendon AI)",
        "why_text": "Pyetjet diagnostikuese ({nq}, prej tyre {na_auto} të përgjigjura vetë nga teksti/foto) e çuan te skenari `{sid}`. Planner-i A* gjeti {n} hapa duke hapur {na} gjendje; BFS do të hapte {nb}. Hapat e rrezikshëm përjashtohen nga plani.",
        "kinds": {"safety": "🛡️ Siguri", "dangerous_myth": "⚠️ Mit i rrezikshëm", "trick": "💡 Truk"},
        "safe_only": "Shfaq vetëm këshillat e sigurta", "myth": "Mos e provo këtë. Shpjegohet vetëm që ta kuptosh pse është i rrezikshëm.",
        "source": "Burimi", "step_src": "Burimi", "manual_btn": "Manuali i prodhuesit",
        "manual_typical": "Manual tipik për këtë lloj objekti. Nëse ke markë tjetër, ngarko manualin tënd te 📘 Manualet.", "partial": "pjesërisht", "own_step": "Hap i shtuar nga ne",
        "coverage": "Hapat e planit me burim", "coverage_help": "{b} nga {t} hapa kanë burim ({p} pjesërisht); {o} janë shtesa tonat, secila me arsyen në knowledge/evidence.json.",
        "mode_assistant": "Asistenti jep hapa riparimi.", "mode_info": "Vetëm këshilla dhe informacion.",
        "search": "Kërko mjet", "done": "Bravo! Riparimi përfundoi. ✅", "listen": "Dëgjo hapat",
        "vision": "Analiza e fotos (vision model)", "brand": "Marka", "model_": "Modeli", "ocr": "Teksti i lexuar nga foto (OCR)",
        "damage": "Dëmtimi", "manual_add": "📘 Shto manualin (opsionale): PDF, foto e faqes ose tekst, në çdo gjuhë", "manual_paste": "…ose ngjit tekstin e manualit këtu", "from_manual": "📘 Nga manuali yt", "manual_no_ai": "Pa API key: tregoj pjesët më të ngjashme të manualit, por vetëm nëse manuali ka tekst dhe është në të njëjtën gjuhë me pyetjen.", "auto": "✔ nga teksti/foto, pa pyetur", "manual_found": "U gjet manuali në bibliotekë", "manual_link": "Kërko manualin zyrtar të këtij modeli", "no_key": "Pa API key: foto nuk analizohet nga vision model; njohja bëhet nga teksti.",
        "agg": "Bashkimi i rezultateve", "text_src": "Teksti (TF-IDF)", "photo_src": "Foto", "combined": "Rezultati",
        "man_intro": "Ngarko manualin PDF të pajisjes (opsionale) dhe bëj një pyetje. Kërkimi bëhet në udhëzuesit e aplikacionit dhe në manualet që ngarkon.",
        "man_upload": "Manuale (PDF, TXT, MD)", "man_q": "Pyetja jote", "man_answer": "Përgjigja e AI-së", "man_passages": "Pjesët e gjetura në manuale",
        "man_none": "Nuk u gjet asgjë e lidhur. Provo me fjalë të tjera ose ngarko manualin.",
        "settings": "Cilësimet e AI-së", "key": "Anthropic API key (opsionale)", "method": "Metoda e bashkimit",
        "methods": {"weighted": "Mesatare e peshuar", "product": "Prodhim (Naive Bayes)", "vote": "Votim i shumicës"},
        "ai_on": "Vision + LLM: aktiv", "ai_off": "Vision + LLM: joaktiv (vetëm algoritmet lokale)", "error": "Gabim nga AI",
        "voice": "🎙️ Asistenti me zë", "voice_on": "🎙️ Fol me mikrofon", "voice_out": "🔊 Asistenti flet me zë (zë burri)", "autoplay": "Lexoji pyetjet me zë automatikisht",
        "openai_key": "OpenAI API key (opsionale, për Whisper)", "stt_whisper": "Njohja e zërit: Whisper (OpenAI)",
        "stt_google": "Njohja e zërit: Google Web Speech (falas, pa key)",
        "mic_describe": "🎙️ Fol: përshkruaje problemin", "mic_answer": "🎙️ Përgjigju me zë",
        "heard": "🎙️ Dëgjova", "not_understood": "Nuk të kuptova mirë. Provo përsëri, ose shtyp një nga butonat.",
        "silence": "Nuk dëgjova asgjë. Fol pak më afër mikrofonit dhe provo përsëri.",
        "stt_error": "Njohja e zërit nuk punoi (duhet internet)", "voice_edge": "🔊 Zëri: {v} (mashkull, Edge TTS)",
        "voice_gtts": "🔊 Edge TTS nuk u arrit; po përdor gTTS (zë femre).",
        "voice_browser": "🔊 Asnjë shërbim zëri nuk u arrit; përdor zërin e browser-it.",
        "say": "Dëgjo", "found_obj": "E gjeta: {obj}.", "steps_intro": "Ja hapat.", "q_tools_say": "A i ke këto mjete: {t}?",
        "step1": "1 · Përshkruaje problemin", "step2": "2 · Pyetje të shkurtra", "step3": "3 · Hapat e riparimit",
        "advanced": "⚙️ Cilësime të avancuara", "glossary": "📖 Fjalorth: shqip → maqedonisht",
        "glossary_intro": "Shumë pjesë dhe mjete i njohim më shumë me emrin maqedonas. Në aplikacion, emri maqedonas del në kllapa.",
        "manual_more": "📘 Shto manualin e prodhuesit (opsionale)",
        "confirm_q": "E njoha objektin: **{obj}**. A është ky?", "confirm_conf": "Sa i sigurt jam: {p:.0%} (nga {src})",
        "confirm_yes": "✅ Po, është ky", "confirm_no": "❌ Jo, është tjetër", "confirm_say": "E njoha: {obj}. A është ky objekti?",
        "src_names": {"text": "teksti", "photo": "foto"},
        "why_title": "🔍 Pse mendova kështu?",
        "why_photo": "**Ku shikova në foto.** Pjesët me të kuqe ndikuan më shumë që ta njoh si *{obj}* (Grad-CAM).",
        "why_words": "**Fjalët që ndihmuan:**",
        "why_shares": "**Sa ndikoi secili burim:** foto {p:.0%}, teksti {t:.0%}.",
        "why_none": "Në tekst nuk gjeta fjalë që lidhen me këtë objekt; vendosi fotoja.",
        "prechecks": "✅ Para se të fillosh, kontrollo:", "check": "Kontroll", "check_ok": "Mirë, vazhdo me hapin tjetër.",
        "check_wait": "Përgjigju pyetjes së kontrollit që hapi të llogaritet i kryer.",
        "media_title": "📎 Më shumë: foto shembull, burimet, video të tjera", "videos": "🎬 Video për këtë riparim",
        "tool_photos": "🖼️ Shiko foto", "example_photo": "Shembull: si duket objekti",
        "photo_credit": "Foto: {a}, {l}", "sources": "📎 Burimet ku u kontrolluan hapat",
        "search_intro": "Kërko video, foto dhe udhëzues për çdo problem. Nëse problemi nuk është në librarinë tonë, IA kërkon në internet.",
        "search_q": "Çfarë do të rregullosh?", "search_ph": "P.sh. 'sirtari doli nga shinat' ose 'lavatriçja rrjedh ujë'",
        "search_local": "Nga libraria e aplikacionit", "search_links": "Kërko vetë në internet",
        "search_ai": "🤖 Përgjigja e IA-së (nga interneti)", "search_ai_src": "Burimet që përdori IA-ja",
        "search_no_ai": "Kërkimi me IA në internet është joaktiv (pa API key). Po të tregoj librarinë dhe linqet e kërkimit.",
        "tech_intro": "Udhëzime hap pas hapi nga iFixit për telefona, laptopë, konzola, pajisje shtëpiake… të përkthyera në gjuhën tënde.",
        "tech_top": "Çfarë pajisje ke?", "tech_level": "Zgjidh: {name}", "tech_guide": "Çfarë do të rregullosh?",
        "tech_choose": "— zgjidh —", "tech_offline": "Nuk u lidha me iFixit (pa internet ose i bllokuar). Hape direkt:",
        "tech_none": "Për këtë produkt iFixit s'ka ende udhëzues. Zgjidh një model më të saktë ose kërko te Kërko & Video.",
        "tech_tools": "Mjetet", "tech_parts": "Pjesët", "tech_step": "Hapi {n}", "tech_diff": "Vështirësia: {d}",
        "tech_time": "Koha: {t}", "tech_open": "📖 Hapat këtu", "tech_done": "A punon pajisja si duhet pas riparimit?",
        "tech_success": "🎉 Bravo! E rregullove: {title}.",
        "tech_not_fixed": "Provo edhe një herë hapat, ose shiko videot më poshtë. Nëse prapë nuk punon, dërgoje te servisi.",
        "tech_how": {"ai": "përkthyer nga IA (Claude)", "google": "përkthyer me Google Translate",
                     "none": "pa përkthim (s'ka key dhe s'u lidh me përkthyesin)"},
        "search_ifixit": "🔧 Udhëzues nga iFixit (hap pas hapi, me foto)",
        "ifixit_credit": "Udhëzuesit janë të iFixit.com, me licencë CC BY-NC-SA 3.0. Kliko për hapat e plotë.",
        "search_en": "🔤 Kërkova në anglisht (ka më shumë udhëzues): *{q}*",
        "search_none": "Nuk gjeta asgjë në librari për këtë problem.",
        "search_try_links": "Libraria jonë ka vetëm riparimet e aplikacionit. Provo këto linqe (me API key, IA kërkon vetë në internet):", "search_ai_btn": "🔎 Nuk është asnjë nga këto: kërko me IA",
        "search_refer_btn": "🔎 Kërko me IA për këtë rast", "general_note": "Ky problem nuk është në librarinë tonë të riparimeve. Kjo përgjigje vjen nga kërkimi.",
}
lang = "sq"


@st.cache_data
def load(name):
    return json.loads((KB / name).read_text(encoding="utf-8"))


@st.cache_resource
def recognizer():
    return text_recognizer.build()


DIAG = load("diagnosis.json")
TIPS = load("tips.json")["tips"]
TOOLS = {t["id"]: t for t in load("tools.json")["tools"]}
CATS = load("categories.json")["categories"]
SCENARIOS = planner.load_scenarios()
EVIDENCE = step_evidence.load()
OBJECTS = list(DIAG["objects"])
OBJ_ICON = {"door_handle": "🚪", "cabinet_door": "🗄️", "chair_table": "🪑", "drawer": "🗃️", "wall_shelf": "📚",
            "railing": "🪜", "wall_socket": "🔌"}
SOCKET = "wall_socket"  # the only electrical object: cover screw only, its own tree checks for danger first
PRE = DIAG["pre_questions"]


def is_unsafe(text):
    """Safety gate: rule-based check that runs before any other AI step."""
    words = re.findall(r"\w+", text.lower())
    return any(w.startswith(k) for w in words for k in DIAG["unsafe_keywords"])


def field(item, name, lang):
    return item.get(f"{name}_{lang}") or item.get(name, "")


def why_box(obj):
    """Explain the recognition to the user: where the photo model looked and which words counted."""
    agg = ss.get("agg") or {}
    with st.expander(U["why_title"]):
        if ss.get("photo") and photo_classifier.available():
            key = ("why_png", ss.obj)
            if ss.get("why_key") != key:
                try:
                    ss.why_png = explain.explain_photo(ss.photo[0], ss.obj)
                except Exception:  # noqa: BLE001 - the explanation is optional
                    ss.why_png = None
                ss.why_key = key
            if ss.get("why_png"):
                st.markdown(U["why_photo"].format(obj=obj["name"][lang]))
                st.image(ss.why_png, width=320)
        words = recognizer().contributions(ss.text, ss.obj)
        if words:
            st.markdown(U["why_words"])
            for w, share in words:
                st.progress(min(share, 1.0), text=f"{w} · {share:.0%}")
        elif ss.get("photo"):
            st.caption(U["why_none"])
        used = agg.get("used", [])
        if "photo" in used and "text" in used:
            p = 0.6 * (agg["photo"][1] if agg["photo"][0] == ss.obj else (1 - agg["photo"][1]) / (len(OBJECTS) - 1))
            t = 0.4 * (agg["text"] or {}).get(ss.obj, 0)
            if p + t > 0:
                st.markdown(U["why_shares"].format(p=p / (p + t), t=t / (p + t)))


def repair_card(sc, plan, obj, tool_names):
    """A plain-text list to keep on the phone or print: the problem, the answers, tools, steps with their checks."""
    ss_ = st.session_state
    lines = [f"{U['card_title']}: {field(sc, 'title', lang)}", f"{U['object']}: {obj['name'][lang]}",
             f"{U['card_problem']}: {ss_.get('text', '')}", ""]
    answers = [(q[lang], a[lang]) for q, a, _ in ss_.get("path", []) if isinstance(q, dict) and isinstance(a, dict)]
    if answers:
        lines += [f"{U['card_answers']}:"] + [f"- {q} {a}" for q, a in answers] + [""]
    if tool_names:
        lines += [f"{U['tools']}"] + [f"[ ] {t}" for t in tool_names] + [""]
    lines.append(f"{U['card_steps']}:")
    for i, a in enumerate(plan, 1):
        lines.append(f"[ ] {i}. {field(a, 'label', lang)}")
        if a.get("check_sq"):
            lines.append(f"      {U['card_check']}: {a['check_sq']}")
    warn = [a for a in sc["actions"] if a.get("safety_msg")]
    if warn:
        lines += ["", f"{U['card_warn']}:"] + [f"- {field(a, 'label', lang)}: {field(a, 'safety_msg', lang)}" for a in warn]
    lines += ["", U["card_note"]]
    return "\n".join(lines)


def tools_for(plan, lang):
    ids = list(dict.fromkeys(t for a in plan for t in a.get("tools", [])))
    return [TOOLS[i]["name"][lang] + f" ({TOOLS[i]['mk_term']})" for i in ids if i in TOOLS]


def tool_links(plan, lang):
    """(name, link to photos of the tool) for every tool the plan needs."""
    ids = list(dict.fromkeys(t for a in plan for t in a.get("tools", [])))
    return [(TOOLS[i]["name"][lang] + f" ({TOOLS[i]['mk_term']})", media.tool_photos_url(TOOLS[i])) for i in ids if i in TOOLS]


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def live_videos(scenario_id):
    """The repair's videos that still exist on YouTube (checked with oEmbed; offline = keep them)."""
    out = []
    for v in media.videos_for(scenario_id):
        info = media.check_video(v["id"])
        if info is None:
            continue  # removed from YouTube: the step falls back to a search link
        if isinstance(info, dict) and info["title"]:
            v = dict(v, title=info["title"])
        out.append(v)
    return out


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def tech_category(name):
    return ifixit.category(name)


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def tech_guide(guideid, like, key):
    """A full iFixit guide, translated into the user's language (cached: one translation per guide)."""
    g = ifixit.guide(guideid)
    texts, how = translate.translate_texts(ifixit.guide_texts(g), like=like, api_key=key)
    out = ifixit.with_texts(g, texts)
    out["tools"] = [ifixit.tool_sq(en) or tr for en, tr in zip(g["tools"], out["tools"])]  # fixed tool names
    out["time"] = ifixit.time_sq(g["time"])
    return out, how


def close_guide(title, where):
    """ "Po, punon": close the guide and clear the choices, so the page is clean for the next repair."""
    st.session_state["tech_success"] = (where, title)
    st.session_state.pop("ifx_open", None)
    for k in list(st.session_state):
        if isinstance(k, str) and (k.startswith(("tech_l", "tech_g_", "tech_failed_", "home_l", "home_g_"))):
            del st.session_state[k]
    st.session_state["tech_top"] = None


def show_success(where):
    done = st.session_state.get("tech_success")
    if done and done[0] == where:
        title = st.session_state.pop("tech_success")[1]
        st.success(U["tech_success"].format(title=title))
        st.balloons()


def show_ifixit_guide(guideid, like=None, top=None, where=None):
    """An iFixit guide inside our app: safety first, tools as photo links, steps with photos, credit."""
    try:
        with st.spinner("📖 …"):
            g, how = tech_guide(guideid, like, api_key)
    except Exception:  # noqa: BLE001 - offline: link to the guide instead
        st.warning(U["tech_offline"])
        st.markdown(f"[iFixit](https://www.ifixit.com/Guide/_/{int(guideid)})")
        return
    st.markdown(f"### 🔧 {g['title']}")
    info = [U["tech_diff"].format(d=g["difficulty"]) if g["difficulty"] else "",
            U["tech_time"].format(t=g["time"]) if g["time"] else "",
            f"[iFixit ↗]({g['url']}) · CC BY-NC-SA"]  # the licence requires a short credit; kept small
    st.caption(" · ".join(i for i in info if i))
    if top in ifixit.DANGER_SQ:
        st.error(ifixit.DANGER_SQ[top])
    st.warning(ifixit.BATTERY_SQ)
    if g["intro"]:
        st.write(g["intro"])
    if g["tools"]:
        st.markdown(f"**{U['tech_tools']}**")
        ui_style.link_chips([(t, media.images_url(t)) for t in g["tools"]])
    if g["parts"]:
        st.markdown(f"**{U['tech_parts']}:** " + ", ".join(g["parts"]))
    for n, step in enumerate(g["steps"], 1):
        st.markdown(f"**{U['tech_step'].format(n=n)}{': ' + step['title'] if step['title'] else ''}**")
        for ln in step["lines"]:
            st.markdown("    " * int(ln["level"] or 0) + "- " + ln["text"])
        if step["images"]:
            cols = st.columns(min(len(step["images"]), 3))
            for col, img in zip(cols, step["images"][:3]):
                col.image(img, width="stretch")
    ui_style.question(U["tech_done"])
    c1, c2 = st.columns(2)
    c1.button(DIAG["yes_no"][0][lang], key=f"tech_yes_{guideid}", type="primary", on_click=close_guide, args=(g["title"], where or like or ("home" if top == "Household" else "tech")))
    if c2.button(DIAG["yes_no"][1][lang], key=f"tech_no_{guideid}") or st.session_state.get(f"tech_failed_{guideid}"):
        st.session_state[f"tech_failed_{guideid}"] = True
        st.info(U["tech_not_fixed"])
    if DEV:
        st.caption(U["tech_how"][how])


def show_manual_guidance(manual, problem, sc, lang):
    """LLM reads the manual in any language; without a key, TF-IDF retrieval on its text."""
    if AI_ON:
        key = ("manual", problem, sc["id"], lang, tuple(m["name"] for m in manual))
        if key not in st.session_state:
            try:
                st.session_state[key] = llm.manual_guidance(manual, problem, field(sc, "title", lang), lang, api_key)
            except Exception as e:  # noqa: BLE001
                st.warning(f"{U['error']}: {e}")
                return
        st.write(st.session_state[key])
        return
    if DEV:
        st.caption(U["manual_no_ai"])
    chunks = []
    for m in manual:
        if m["kind"] == "pdf":
            chunks += manuals.pdf_chunks(m["data"], m["name"])
        elif m["kind"] == "text":
            chunks += [{"source": m["name"], "text": p.strip()} for p in re.split(r"\n\s*\n", m["data"]) if len(p.strip()) > 40]
    if chunks:
        query = " ".join([problem, sc.get("title_sq", ""), sc.get("title_mk", ""), sc.get("title", "")]
                         + [a.get("label", "") for a in sc["actions"]])
        for p in manuals.ManualIndex(chunks).search(query, k=3, min_score=0.0):
            with st.expander(p["source"]):
                st.write(p["text"])


def link_line(links):
    """Markdown hyperlinks in one line: 🎬 Video · 🖼️ Foto · 📄 Burimi"""
    return " · ".join(f"{media.ICON.get(x['type'], '🔗')} [{x['title']}]({x['url']})" for x in links)


@st.cache_resource
def media_index():
    return media.MediaIndex()


def show_search(question, use_ai=True):
    """General problem: library search (TF-IDF) + AI web search (with key) or search links (without)."""
    show_success(question)
    if is_unsafe(question):  # same safety gate as the assistant: no repair links for electricity/gas/water
        st.error(glossary.annotate(DIAG["unsafe_message"][lang]))
        return
    key = ("search", question, use_ai and AI_ON)
    if key not in st.session_state:
        with st.spinner("🔎 …"):
            st.session_state[key] = ai_search.search(question, api_key, use_ai=use_ai, index=media_index())
    res = st.session_state[key]
    if res.get("translated_by") not in (None, "none") and res["query_en"].lower() != question.strip().lower():
        st.caption(U["search_en"].format(q=res["query_en"]))
    if res["answer"]:
        st.markdown(f"**{U['search_ai']}**")
        st.write(res["answer"])
        if res["sources"]:
            st.caption(U["search_ai_src"])
            for src in res["sources"]:
                st.markdown(f"- [{src['title']}]({src['url']})")
    elif use_ai:
        if res["error"]:
            st.warning(f"{U['error']}: {res['error']}")
        elif DEV:
            st.caption(U["search_no_ai"])
    if res.get("ifixit"):  # live guides from iFixit (electronics and more), with credit and licence
        st.markdown(f"**{U['search_ifixit']}**")
        ui_style.guide_cards(res["ifixit"])
        cols = st.columns(min(len(res["ifixit"]), 3))
        for col, g in zip(cols, res["ifixit"][:3]):
            if g.get("guideid") and col.button(U["tech_open"], key=f"ifx_{g['guideid']}_{zlib.crc32(question.encode())}"):
                st.session_state["ifx_open"] = (g["guideid"], question)
        opened = st.session_state.get("ifx_open")
        if opened and opened[1] == question:
            show_ifixit_guide(opened[0], like=question)
    if not res["local"]:  # nothing of ours fits: put the internet links first
        if not res.get("ifixit"):
            st.info(U["search_none"] + ("" if res["answer"] else " " + U["search_try_links"]))
        st.markdown(link_line(res["links"]))
        return
    st.markdown(f"**{U['search_local']}**")
    if res["local"]:
        for h in res["local"]:
            st.markdown(f"{media.ICON.get(h['type'], '🔗')} [{h['title_sq']}]({h['url']})"
                        + (f"  ·  _{h['source']}_" if h.get("source") else "")
                        + (f"  ·  `{h['score']:.2f}`" if DEV else ""))
    else:
        st.caption(U["search_none"])
    st.markdown(f"**{U['search_links']}**")
    st.markdown(link_line(res["links"]))


def show_steps(sc, plan, seen):
    """Steps with a control question each, multimedia links and the source; returns True when all are verified."""
    if sc.get("prechecks_sq"):
        st.markdown(f"**{U['prechecks']}**")
        for i, q in enumerate(sc["prechecks_sq"]):
            st.checkbox(glossary.annotate(q, seen), key=f"pre_{sc['id']}_{i}")
    man = step_evidence.manual_for(sc["id"], EVIDENCE)
    if man:  # every repair is tied to a real manufacturer's manual
        st.link_button(f"📘 {U['manual_btn']}: {man['publisher'].split(' (')[0]}", man["url"])
        st.caption(U["manual_typical"])
    st.markdown(f"**{U['steps']}**")
    verified = []
    with st.container(border=True):
        for i, a in enumerate(plan, 1):
            done = st.checkbox(f"{i}. {glossary.annotate(field(a, 'label', lang), seen)}", key=f"step_{sc['id']}_{i}")
            links = media.step_media(a)
            vid = next((v for v in live_videos(sc["id"]) if v["action"] == a["id"]), None)
            if vid:  # a real video for this step: its title instead of a search link
                links = [{"type": "video", "title": vid["title"], "url": vid["url"]}] + [x for x in links if x["type"] != "video"]
            if links:
                st.caption(link_line(links))
            ev = step_evidence.for_step(sc["id"], a["id"], EVIDENCE)
            if ev and not ev.get("own"):  # every user sees where the step comes from
                part = f" ({U['partial']})" if ev.get("match") == "partial" else ""
                st.caption(f"📄 {U['step_src']}: [{ev['src']['publisher']}]({ev['src']['url']}) · {ev['where']}{part}"
                           + (f" · “{ev['quote']}”" if DEV and ev.get("quote") else ""))
            elif ev and DEV:
                st.caption(f"✋ {U['own_step']}: {ev['why']}")
            if done and a.get("check_sq"):
                ans = st.radio(f"🔍 {U['check']}: {glossary.annotate(a['check_sq'], seen)}",
                               [DIAG["yes_no"][0][lang], DIAG["yes_no"][1][lang]], index=None, horizontal=True,
                               key=f"check_{sc['id']}_{i}")
                if ans == DIAG["yes_no"][1][lang]:
                    st.warning(glossary.annotate(a["check_fail_sq"], seen))
                verified.append(ans == DIAG["yes_no"][0][lang])
            else:
                verified.append(done)
    if any(st.session_state.get(f"step_{sc['id']}_{i}") for i in range(1, len(plan) + 1)) and not all(verified):
        st.caption(U["check_wait"])
    return all(verified)


def show_media(sc, obj):
    """Example photo from our dataset + hyperlinks to the guides the steps were checked against."""
    vids = live_videos(sc["id"])
    if vids:
        st.markdown(f"**{U['videos']}**")
        ui_style.video_cards(vids)
    with st.expander(U["media_title"]):
        photo = media.example_photo(obj)
        if photo:
            st.image(photo["path"], caption=U["example_photo"], width=260)
            st.caption(U["photo_credit"].format(a=f"[{photo['author']}]({photo['url']})", l=photo["license"]))
        src = media.scenario_sources(sc)
        if src:
            st.markdown(f"**{U['sources']}**")
            for x in src:
                st.markdown(f"- 📄 [{x['title']}]({x['url']})")
        vids = media_index().search(field(sc, "title", lang), k=3, kinds=("video",))
        for h in vids:
            st.markdown(f"- 🎬 [{h['title_sq']}]({h['url']})")


def reset():
    for k in ("stage", "obj", "node", "path", "text", "pre", "tools_ok", "vision", "agg", "ai_error", "manual", "photo", "llm_answers",
              "heard", "voice_miss", "spoken", "general"):
        st.session_state.pop(k, None)


@st.cache_data(show_spinner=False)
def _speech_cached(text, lang):
    audio, engine = tts.synthesize(text, lang, "male")
    if audio is None:
        raise RuntimeError("no TTS engine")  # exceptions are not cached, so we retry next time
    return audio, engine


def speech_mp3(text, lang):
    try:
        return _speech_cached(text, lang)
    except RuntimeError:
        return None, None


def speak(text, lang, label, autoplay=False):
    """Male voice (Edge TTS) when available, then gTTS, then the browser's own speech engine.

    Nothing is spoken or shown unless the user turned on voice answers in the sidebar.
    autoplay plays a text only the first time it is shown, so a rerun does not repeat it.
    """
    if not VOICE_OUT:
        return
    audio, engine = speech_mp3(text, lang)
    if audio:
        spoken = st.session_state.setdefault("spoken", set())
        play = autoplay and AUTOPLAY and (lang, text) not in spoken
        spoken.add((lang, text))
        st.audio(audio, format="audio/mp3", autoplay=play)
        st.session_state.voice_engine = engine
        return
    st.session_state.voice_engine = "browser"
    html = tts.browser_speech_html(text, lang, label)  # built from our own texts and the user's own words only
    if hasattr(st, "iframe"):
        st.iframe(html, height=50)
    else:
        components.html(html, height=50)


def listen(label, key):
    """Microphone widget -> text. Returns the new transcript once per recording, else None."""
    if not VOICE_ON or not hasattr(st, "audio_input"):
        return None
    rec = st.audio_input(label, key=key)
    if rec is None:
        return None
    wav = rec.getvalue()
    done = st.session_state.setdefault("heard_ids", set())
    rid = (key, hash(wav))
    if rid in done:
        return None
    done.add(rid)
    try:
        with st.spinner("🎙️ …"):
            text, _ = voice.transcribe(wav, lang, openai_key)
    except Exception as e:  # noqa: BLE001
        st.warning(f"{U['stt_error']}: {e}")
        return None
    if not text:
        st.session_state.voice_miss = U["silence"]
        return None
    return text


def voice_pick(key, options, yes_no=False):
    """Mic for one clarifying question: index of the option the user said, or None."""
    heard = listen(U["mic_answer"], key)
    if heard is None:
        return None
    st.session_state.heard = heard
    i = voice.match_option(heard, options, lang, yes_no)
    st.session_state.voice_miss = None if i is not None else f"«{heard}». {U['not_understood']}"
    return i


def voice_feedback():
    """Show (and say) what the microphone heard, or that it did not understand."""
    ss_ = st.session_state
    if ss_.get("voice_miss"):
        st.info(ss_.voice_miss)
        speak(U["not_understood"], lang, U["say"], autoplay=True)
        ss_.voice_miss = None
    elif ss_.get("heard"):
        st.caption(f"{U['heard']}: «{ss_.heard}»")


# ---------------------------------------------------------------- page, sidebar
st.set_page_config(page_title="AI Repair Assistant", page_icon="🔧", layout="centered")
ui_style.apply()
# Developer view (?dev=1): shows how the AI works, engine status and keys. Normal users never see it.
DEV = st.query_params.get("dev") == "1"
MENU = st.sidebar.container()  # filled below; the menu comes first in the sidebar
st.sidebar.markdown(f'<div class="voice-title">{U["voice"]}</div>', unsafe_allow_html=True)
VOICE_ON = st.sidebar.toggle(U["voice_on"], value=True)  # microphone input
VOICE_OUT = st.sidebar.toggle(U["voice_out"], value=False)  # spoken answers only when the user chooses them
AUTOPLAY = st.sidebar.toggle(U["autoplay"], value=True, disabled=not VOICE_OUT)
api_key, method, openai_key = None, "weighted", os.environ.get("OPENAI_API_KEY") or None
if DEV:
    with st.sidebar.expander(U["advanced"]):
        api_key = st.text_input(U["key"], type="password") or None
        method = st.selectbox(U["method"], list(U["methods"]), format_func=lambda m: U["methods"][m])
        openai_key = (st.text_input(U["openai_key"], type="password", disabled=not VOICE_ON)
                      or openai_key)
AI_ON = llm.available(api_key)  # also reads ANTHROPIC_API_KEY from the environment
if DEV:
    st.sidebar.caption(U["ai_on"] if AI_ON else U["ai_off"])
if DEV and VOICE_ON:
    st.sidebar.caption(U["stt_whisper"] if openai_key else U["stt_google"])
if DEV and VOICE_OUT:
    eng = st.session_state.get("voice_engine")
    if eng == "gtts":
        st.sidebar.caption(U["voice_gtts"])
    elif eng == "browser":
        st.sidebar.caption(U["voice_browser"])
    else:
        st.sidebar.caption(U["voice_edge"].format(v=tts.edge_voice(lang).split("-")[2].replace("Neural", "")))

# ---------------------------------------------------------------- header, menu, pages
# Every section is its own page (like the category pages of a repair website). The menu is in the
# sidebar (☰ opens/closes it); the home page shows the same sections as tiles.
PAGES = {  # id: (tab label, short description for the home tile)
    "ai": (U["tabs"][0], U["tile_ai"]), "home_repairs": (U["tabs_home"], U["tile_home"]),
    "search": (U["tabs"][1], U["tile_search"]),
    "tech": (U["tabs"][2], U["tile_tech"]), "man": (U["tabs"][3], U["tile_man"]),
    "tips": (U["tabs"][4], U["tile_tips"]), "cats": (U["tabs"][5], U["tile_cats"]),
    "tools": (U["tabs"][6], U["tile_tools"]),
}
if DEV:
    PAGES["how"] = (U["tabs"][7], U["tile_how"])
if "page" not in st.session_state:
    st.session_state.page = st.query_params.get("page", "home")


def go(page):
    if page != st.session_state.page:
        st.session_state.setdefault("history", []).append(st.session_state.page)
    st.session_state.page = page
    st.query_params["page"] = page


def back():
    """← Kthehu: the page you came from (or the home page)."""
    hist = st.session_state.get("history") or []
    page = hist.pop() if hist else "home"
    st.session_state.page = page
    st.query_params["page"] = page


PAGE = st.session_state.page
ALL = PAGE == "all"  # ?page=all: every section on one page (tests, printing)
ui_style.header("AI Repair Assistant", U["subtitle"])
MENU.markdown(f'<div class="menu-title">{U["menu"]}</div>', unsafe_allow_html=True)
for pid, (label, _) in [("home", (U["home"], ""))] + list(PAGES.items()):
    MENU.button(label, key=f"nav_{pid}", on_click=go, args=(pid,), width="stretch",
                      type="primary" if pid == PAGE else "secondary")
if PAGE == "home":
    with st.container(key="herobox"):
        ui_style.hero(U["home_title"], U["home_sub"], U["home_steps"])
        st.button(U["home_cta"], key="home_cta", type="primary", on_click=go, args=("ai",))
    ui_style.divider_title(U["home_what"])
    items = list(PAGES.items())
    for row in range(0, len(items), 3):
        cols = st.columns(3)
        for col, (pid, (label, desc)) in zip(cols, items[row:row + 3]):
            with col:
                icon, title = label.split(" ", 1)
                ui_style.tile(pid, icon, title, desc, U["tile_open"], go, (pid,))
elif not ALL:
    with st.container(key="crumbrow", horizontal=True, vertical_alignment="center", gap="medium"):
        st.button(U["back"], key="back", on_click=back)
        ui_style.breadcrumb(U["home"], PAGES.get(PAGE, (PAGE, ""))[0])


def show(page):
    return ALL or PAGE == page


# ---------------------------------------------------------------- assistant
if show("ai"):
    ss = st.session_state
    ss.setdefault("stage", "describe")

    if ss.stage == "describe":
        with st.container(border=True):
            ui_style.section(U["step1"], U["describe"])
            text = st.chat_input(U["placeholder"])
            photo = st.file_uploader(U["photo"], type=["jpg", "jpeg", "png", "webp"])
            if DEV and photo and not AI_ON and not photo_classifier.available():
                st.caption(U["no_key"])
            spoken_text = listen(U["mic_describe"], "mic_describe")
        with st.expander(U["manual_more"]):
            manual_files = st.file_uploader(U["manual_add"], type=["pdf", "jpg", "jpeg", "png", "webp", "txt", "md"],
                                            accept_multiple_files=True)
            manual_text = st.text_area(U["manual_paste"], height=80)
        if spoken_text:
            text, ss.heard = spoken_text, spoken_text
        voice_feedback()
        if text:
            ss.text, ss.path, ss.pre, ss.tools_ok = text, [], 0, None
            ss.manual = []
            for f in manual_files or []:
                kind = "pdf" if f.type == "application/pdf" else "image" if f.type.startswith("image/") else "text"
                data = f.getvalue() if kind != "text" else f.getvalue().decode("utf-8", errors="ignore")
                ss.manual.append({"kind": kind, "data": data, "media_type": f.type, "name": f.name})
            if manual_text.strip():
                ss.manual.append({"kind": "text", "data": manual_text, "media_type": "text/plain", "name": "tekst"})
            photo_pred, ss.vision, ss.ai_error, ss.llm_answers = None, None, None, None
            ss.photo_low, ss.unknown_thing = False, False
            ss.photo = (photo.getvalue(), photo.type) if photo is not None else None
            if photo is not None:
                if AI_ON:
                    try:
                        ss.vision = llm.analyze_photo(photo.getvalue(), photo.type, text, lang, api_key)
                        if ss.vision["object"] != "other":
                            photo_pred = (ss.vision["object"], ss.vision["confidence"])
                    except Exception as e:  # noqa: BLE001 - show the error, keep the local pipeline working
                        ss.ai_error = str(e)
                if photo_pred is None:
                    obj, conf = photo_classifier.predict(photo)
                    photo_pred = (obj, conf) if obj in OBJECTS else None
                    ss.photo_low = conf is not None and conf < photo_classifier.MIN_CONFIDENCE
            # a socket photo is electrical by nature: its own tree sends every real electrical problem to the electrician
            unsafe = is_unsafe(text) or bool(ss.vision and ss.vision["involves_electricity_gas_or_water"]
                                             and ss.vision["object"] != SOCKET)
            if unsafe:
                ss.stage = "unsafe"
            else:
                text_scores = recognizer().scores(text)
                best, dist, used = aggregate.combine(OBJECTS, text_scores, photo_pred, method)
                ss.agg = {"text": aggregate.normalize(text_scores) if max(text_scores.values()) > 0 else None,
                          "photo": photo_pred, "combined": dist, "used": used}
                confident = best is not None and dist[best] >= 0.35
                # text only, and it names something the model does not know (e.g. a towel bar): ask, do not guess
                ss.unknown_thing = photo_pred is None and text_recognizer.names_unknown_thing(recognizer(), text)
                confident = confident and not ss.unknown_thing
                ss.obj = best if confident else None
                ss.node = DIAG["objects"][best]["tree"] if confident else None
                ss.stage = "confirm" if confident else "pick"  # the user confirms the object first
            st.rerun()

    if "text" in ss:
        with st.chat_message("user"):
            st.write(ss.text)
    if ss.get("ai_error"):
        st.warning(f"{U['error']}: {ss.ai_error}")

    if ss.stage == "unsafe":
        with st.chat_message("assistant"):
            st.error(glossary.annotate(DIAG["unsafe_message"][lang]))
            speak(DIAG["unsafe_message"][lang], lang, U["say"], autoplay=True)
        st.button(U["restart"], on_click=reset, type="primary")

    elif ss.stage == "confirm":  # human in the loop: the user confirms the recognized object before any question
        obj = DIAG["objects"][ss.obj]
        with st.chat_message("assistant"):
            if ss.get("photo"):
                st.image(ss.photo[0], width=220)
            st.markdown(U["confirm_q"].format(obj=glossary.annotate(obj["name"][lang])))
            if ss.get("photo_low"):
                st.info(U["photo_tip"])
            agg = ss.get("agg") or {}
            if agg.get("combined"):
                src = " + ".join(U["src_names"][x] for x in agg.get("used", []))
                st.caption(U["confirm_conf"].format(p=agg["combined"][ss.obj], src=src))
            why_box(obj)
            speak(U["confirm_say"].format(obj=obj["name"][lang]), lang, U["say"], autoplay=True)
            c1, c2 = st.columns(2)
            choice = 0 if c1.button(U["confirm_yes"], key="confirm_yes", type="primary", width="stretch") else None
            if c2.button(U["confirm_no"], key="confirm_no", width="stretch"):
                choice = 1
            if choice is None:
                choice = voice_pick("mic_confirm", [U["confirm_yes"], U["confirm_no"]], yes_no=True)
            voice_feedback()
            if choice == 0:
                ss.stage = "diagnose"
                st.rerun()
            if choice == 1:
                ss.obj, ss.node, ss.stage = None, None, "pick"
                st.rerun()

    elif ss.stage == "pick":
        with st.chat_message("assistant"):
            st.write(U["unknown_thing"] if ss.get("unknown_thing") else U["unknown"])
            if ss.get("photo_low"):
                st.info(U["photo_tip"])
            names = [o["name"][lang] for o in DIAG["objects"].values()]
            speak(U["unknown"] + " " + ", ".join(names) + "?", lang, U["say"], autoplay=True)
            picked = None
            with st.container(horizontal=True, gap="small", key="picklist"):  # the objects as a row of choices
                for i, (oid, obj) in enumerate(DIAG["objects"].items()):
                    if st.button(f"{OBJ_ICON.get(oid, '')} {obj['name'][lang]}".strip(), key=f"pick_{oid}"):
                        picked = i
            vi = voice_pick("mic_pick", names)
            voice_feedback()
            if st.button(U["search_ai_btn"], key="pick_search",
                         type="primary" if ss.get("unknown_thing") else "secondary") or ss.get("general"):
                ss.general = True
                st.info(U["general_note"])
                show_search(ss.text)
            if picked is None:
                picked = vi
            if picked is not None:
                oid = OBJECTS[picked]
                ss.obj, ss.node, ss.stage = oid, DIAG["objects"][oid]["tree"], "diagnose"
                st.rerun()

    elif ss.stage == "diagnose":
        obj = DIAG["objects"][ss.obj]
        with st.chat_message("assistant"):
            st.markdown(f"#### {U['step2']}")
            st.write(f"{U['object']}: **{glossary.annotate(obj['name'][lang])}**")
            if DEV:
                with st.expander(U["how"]):
                    v = ss.get("vision")
                    if v:
                        st.write(f"**{U['vision']}**")
                        st.write(f"{U['brand']}: {v['brand'] or '–'} · {U['model_']}: {v['model'] or '–'}")
                        st.write(f"{U['ocr']}: {v['ocr_text'] or '–'}")
                        st.write(f"{U['damage']}: {v['damage'] or '–'}")
                        lib = manuals.library_chunks()
                        found = manuals.match_manuals(lib, v["ocr_text"], v["brand"], v["model"])
                        if found:
                            st.success(f"📘 {U['manual_found']}: {', '.join(found)}")
                            own = [c for c in lib if c.get("file") in found]
                            for p in manuals.ManualIndex(own).search(ss.text + " " + obj["name"]["sq"], k=2, min_score=0.0):
                                st.caption(p["source"])
                                st.write(p["text"])
                        url = manuals.manufacturer_search_url(v["brand"], v["model"])
                        if url:
                            st.link_button(U["manual_link"], url)
                    agg = ss.get("agg")
                    if agg and agg["combined"]:
                        st.write(f"**{U['agg']}** ({U['methods'][method]})")
                        rows = []
                        for o in OBJECTS:
                            rows.append({U["object"]: DIAG["objects"][o]["name"][lang],
                                         U["text_src"]: round(agg["text"][o], 2) if agg["text"] else None,
                                         U["photo_src"]: (round(agg["photo"][1], 2) if agg["photo"] and agg["photo"][0] == o else None),
                                         U["combined"]: round(agg["combined"][o], 2)})
                        st.dataframe(rows, hide_index=True)
            # answer automatically every question the text/photo/manual already answers
            evidence = ss.text + " " + ((ss.get("vision") or {}).get("damage") or "")
            if AI_ON and ss.get("llm_answers") is None and (ss.get("photo") or ss.get("manual")):
                qs = [{"id": pq["id"], "question": pq["q"]["sq"], "options": [y["sq"] for y in DIAG["yes_no"]]} for pq in PRE]
                qs += [{"id": n["q"]["sq"], "question": n["q"]["sq"], "options": [a["text"]["sq"] for a in n["answers"]]}
                       for n in auto_answer.question_nodes(obj["tree"])]
                try:
                    with st.spinner("…"):
                        ss.llm_answers = llm.answer_questions(qs, ss.text, ss.get("photo"), ss.get("manual"), api_key)
                except Exception as e:  # noqa: BLE001
                    ss.llm_answers = {}
                    st.warning(f"{U['error']}: {e}")
            llm_ans = ss.get("llm_answers") or {}
            if ss.obj == SOCKET:  # the general "electricity?" question would always say yes: the socket tree asks instead
                ss.pre = max(ss.pre, len(PRE))
                st.warning(glossary.annotate(DIAG["socket_warning"][lang]))
            while True:
                if ss.pre < len(PRE):
                    pq = PRE[ss.pre]
                    if pq["id"] in llm_ans:
                        guess = "yes" if llm_ans[pq["id"]] == 0 else "no"
                    else:
                        guess = (auto_answer.safety(ss.get("vision")) if pq["id"] == "safety"
                                 else auto_answer.broken(ss.text, ss.get("vision")))
                    if guess is None:
                        break
                    if guess == "yes" and pq["yes"].get("unsafe"):
                        ss.stage = "unsafe"
                        st.rerun()
                    ss.path.append((pq["q"], DIAG["yes_no"][0 if guess == "yes" else 1], "auto"))
                    if guess == "yes":
                        ss.node, ss.pre = pq["yes"], len(PRE)
                    else:
                        ss.pre += 1
                elif "q" in ss.node:
                    i = llm_ans.get(ss.node["q"]["sq"])
                    if i is None:
                        i = auto_answer.choose_answer(evidence, ss.node["answers"], lang)
                    if i is None:
                        break
                    ss.path.append((ss.node["q"], ss.node["answers"][i]["text"], "auto"))
                    ss.node = ss.node["answers"][i]["next"]
                else:
                    break

            for q, a, src in ss.path:
                tag = f" _({U['auto']})_" if src == "auto" else ""
                st.write(f"• {glossary.annotate(q[lang])} → *{a[lang]}*{tag}")
            voice_feedback()

            # the first spoken question also says which object was recognized
            intro = "" if any(p[2] is None for p in ss.path) else U["found_obj"].format(obj=obj["name"][lang]) + " "
            node = ss.node
            if ss.pre < len(PRE):  # general questions first: safety, broken parts
                pq = PRE[ss.pre]
                ui_style.question(glossary.annotate(pq['q'][lang]))
                speak(intro + pq["q"][lang], lang, U["say"], autoplay=True)
                c1, c2 = st.columns(2)
                choice = 0 if c1.button(DIAG["yes_no"][0][lang], key=f"pre_{ss.pre}_yes", width="stretch") else None
                if c2.button(DIAG["yes_no"][1][lang], key=f"pre_{ss.pre}_no", width="stretch"):
                    choice = 1
                if choice is None:
                    choice = voice_pick(f"mic_pre_{ss.pre}", [y[lang] for y in DIAG["yes_no"]], yes_no=True)
                if choice == 0:
                    ss.path.append((pq["q"], DIAG["yes_no"][0], None))
                    if pq["yes"].get("unsafe"):
                        ss.stage = "unsafe"
                    else:
                        ss.node, ss.pre = pq["yes"], len(PRE)
                    st.rerun()
                if choice == 1:
                    ss.path.append((pq["q"], DIAG["yes_no"][1], None))
                    ss.pre += 1
                    st.rerun()
            elif "q" in node:
                ui_style.question(glossary.annotate(node['q'][lang]))
                opts = [a["text"][lang] for a in node["answers"]]
                speak(intro + node["q"][lang] + " " + "; ".join(opts) + "?", lang, U["say"], autoplay=True)
                choice = None
                pics = any(a.get("img") for a in node["answers"])  # "which one do you have?" picture buttons
                cols = st.columns(len(node["answers"])) if pics else [st.container()] * len(node["answers"])
                for i, ans in enumerate(node["answers"]):
                    with cols[i]:
                        if ans.get("img") and (ROOT / ans["img"]).exists():
                            st.image(str(ROOT / ans["img"]), width="stretch")
                        if ans.get("hint"):
                            st.caption(glossary.annotate(ans["hint"][lang]))
                        if st.button(glossary.annotate(ans["text"][lang]), key=f"ans_{len(ss.path)}_{i}", width="stretch"):
                            choice = i
                if choice is None:
                    choice = voice_pick(f"mic_ans_{len(ss.path)}", opts)
                if choice is not None:
                    ans = node["answers"][choice]
                    ss.path.append((node["q"], ans["text"], None))
                    ss.node = ans["next"]
                    st.rerun()
            elif "refer" in node:
                st.info(glossary.annotate(node["refer"][lang]))
                speak(node["refer"][lang], lang, U["say"], autoplay=True)
                if st.button(U["search_refer_btn"], key="refer_search") or ss.get("general"):
                    ss.general = True
                    show_search(f"{obj['name']['sq']}: {ss.text}. {ss.path[-1][1][lang] if ss.path else ''}")
            else:
                sc = SCENARIOS[node["scenario"]]
                plan, n_astar = planner.astar(sc)
                _, n_bfs = planner.bfs(sc)
                tool_names = tools_for(plan, lang)
                if ss.tools_ok is None and tool_names:  # last question: does the user have the tools?
                    ui_style.question(DIAG['tools_question'][lang])
                    ui_style.link_chips(tool_links(plan, lang))
                    short = ", ".join(t.split(" (")[0] for t in tool_names)
                    speak(intro + U["q_tools_say"].format(t=short), lang, U["say"], autoplay=True)
                    choice = None
                    for i, ans in enumerate(DIAG["tools_answers"]):
                        if st.button(ans[lang], key=f"tools_{i}"):
                            choice = i
                    if choice is None:
                        choice = voice_pick("mic_tools", [a[lang] for a in DIAG["tools_answers"]], yes_no=True)
                    if choice is not None:
                        ss.path.append((DIAG["tools_question"], DIAG["tools_answers"][choice], None))
                        ss.tools_ok = choice == 0
                        st.rerun()
                else:
                    st.markdown(f"#### {U['step3']}")
                    seen = set()
                    st.success(glossary.annotate(field(sc, "title", lang), seen))
                    if ss.tools_ok is False:
                        st.info(DIAG["tools_missing"][lang])
                    if tool_names:
                        st.markdown(f"**{U['tools']}**")
                        ui_style.link_chips(tool_links(plan, lang))
                    labels = [field(a, "label", lang) for a in plan]
                    st.download_button(U["card_btn"], repair_card(sc, plan, obj, tool_names), key="card_dl",
                                       file_name=f"riparimi_{sc['id']}.txt", mime="text/plain", type="primary",
                                       icon=":material/download:")
                    if show_steps(sc, plan, seen):
                        st.balloons()
                        st.success(U["done"])
                    numbered = " ".join(f"{i}. {lab}." for i, lab in enumerate(labels, 1))
                    speak(f"{field(sc, 'title', lang)}. {U['steps_intro']} {numbered}", lang, U["listen"], autoplay=True)
                    warnings = [a for a in sc["actions"] if a.get("safety_msg")]
                    if warnings:
                        st.write(U["dont"])
                        for a in warnings:
                            st.warning(f"**{glossary.annotate(field(a, 'label', lang), seen)}**: {field(a, 'safety_msg', lang)}")
                    show_media(sc, ss.obj)
                    if ss.get("manual"):
                        st.subheader(U["from_manual"])
                        show_manual_guidance(ss.manual, ss.text, sc, lang)
                    if DEV:
                        with st.expander(U["why"]):
                            st.write(U["why_text"].format(nq=len(ss.path), na_auto=sum(1 for p in ss.path if p[2] == "auto"), sid=sc["id"], n=len(plan), na=n_astar, nb=n_bfs))
        st.button(U["other"], on_click=reset, type="primary")

# ---------------------------------------------------------------- search: multimedia + AI
if show("search"):
    ui_style.section(U["tabs"][1], U["search_intro"])
    sq = st.text_input(U["search_q"], placeholder=U["search_ph"], key="search_tab_q")
    if sq:
        show_search(sq)

# ---------------------------------------------------------------- technology: iFixit guides
def ifixit_browser(top, prefix):
    """iFixit drill-down: category -> sub-category … -> guide -> the guide's steps in our app."""
    name, node = top, None
    for level in range(5):  # Phone -> iPhone -> iPhone 12 -> ...
        try:
            node = tech_category(name)
        except Exception:  # noqa: BLE001
            st.warning(U["tech_offline"])
            st.markdown(f"[iFixit: {name}](https://www.ifixit.com/Device/{name.replace(' ', '_')})")
            return
        if not node["children"]:
            break
        shown = ifixit.TOP[name].split(" ", 1)[1] if name in ifixit.TOP else (node["title"] or name)  # "Phone" -> "Telefon"
        sub = st.selectbox(U["tech_level"].format(name=shown), node["children"], index=None,
                           placeholder=U["tech_choose"], key=f"{prefix}l{level}_{name}")
        if not sub:
            break
        name = sub
    if node["guides"]:
        titles = {g["guideid"]: g["title"] for g in node["guides"]}
        gid = st.selectbox(U["tech_guide"], list(titles), index=None, format_func=titles.get,
                           placeholder=U["tech_choose"], key=f"{prefix}g_{name}")
        if gid:
            show_ifixit_guide(gid, top=top)
    elif not node["children"]:
        st.info(U["tech_none"])


def start_object(oid):
    """'Fillo' on one of our own objects: open the assistant at its first question, without typing."""
    reset()
    ss = st.session_state
    ss.text, ss.path, ss.pre, ss.tools_ok, ss.manual, ss.photo = DIAG["objects"][oid]["name"][lang], [], 0, None, [], None
    ss.vision, ss.ai_error, ss.llm_answers = None, None, None
    ss.obj, ss.node, ss.stage = oid, DIAG["objects"][oid]["tree"], "diagnose"
    go("ai")


if show("home_repairs"):
    ui_style.section(U["tabs_home"], U["home_intro"])
    ui_style.divider_title(U["home_ours"])
    objs = list(DIAG["objects"].items())
    for row in range(0, len(objs), 3):
        cols = st.columns(3)
        for col, (oid, obj) in zip(cols, objs[row:row + 3]):
            with col:
                ui_style.tile(f"obj_{oid}", OBJ_ICON.get(oid, "🔧"), obj["name"][lang], U["home_obj_desc"],
                              U["home_obj_btn"], start_object, (oid,))
    ui_style.divider_title(U["home_more"])
    show_success("home")
    ifixit_browser("Household", "home_")

if show("tech"):
    ui_style.section(U["tabs"][2], U["tech_intro"])
    show_success("tech")
    top = st.selectbox(U["tech_top"], [t for t in ifixit.TOP if t != "Household"], index=None,
                       format_func=ifixit.TOP.get, placeholder=U["tech_choose"], key="tech_top")
    if top:
        ifixit_browser(top, "tech_")

# ---------------------------------------------------------------- manuals (RAG)
if show("man"):
    ui_style.section("📘 " + U["tabs"][3].split(" ", 1)[1], U["man_intro"])
    pdfs = st.file_uploader(U["man_upload"], type=["pdf", "txt", "md"], accept_multiple_files=True)
    chunks = manuals.builtin_chunks() + manuals.library_chunks()
    for f in pdfs or []:
        try:
            if f.name.lower().endswith(".pdf"):
                chunks += manuals.pdf_chunks(f.getvalue(), f.name)
            else:
                text = f.getvalue().decode("utf-8", errors="ignore")
                chunks += [{"source": f.name, "lang": "any", "text": p.strip()}
                           for p in re.split(r"\n\s*\n", text) if len(p.strip()) > 40]
        except Exception as e:  # noqa: BLE001
            st.warning(f"{f.name}: {e}")
    question = st.text_input(U["man_q"])
    if question:
        if is_unsafe(question):
            st.error(DIAG["unsafe_message"][lang])
        passages = manuals.ManualIndex(chunks).search(question, k=4)
        if not passages:
            st.info(U["man_none"])
        else:
            if AI_ON:
                try:
                    st.write(f"**{U['man_answer']}**")
                    st.write(llm.answer_from_manual(question, passages, lang, api_key))
                except Exception as e:  # noqa: BLE001
                    st.warning(f"{U['error']}: {e}")
            st.write(f"**{U['man_passages']}**")
            for i, p in enumerate(passages, 1):
                with st.expander(f"[{i}] {p['source']} · {p['score']:.2f}"):
                    st.write(p["text"])

# ---------------------------------------------------------------- tips, categories, tools
if show("tips"):
    ui_style.section(U["tabs"][4], U["tile_tips"])
    safe_only = st.toggle(U["safe_only"])
    for tip in TIPS:
        if safe_only and tip["kind"] == "dangerous_myth":
            continue
        with st.expander(f"{U['kinds'].get(tip['kind'], '')} · {tip['title'][lang]}"):
            if tip["kind"] == "dangerous_myth":
                st.error(U["myth"])
            st.write(glossary.annotate(tip["body"][lang]))
            st.caption(f"{U['source']}: {tip['source']}")

if show("cats"):
    ui_style.section(U["tabs"][5], U["tile_cats"])
    for c in CATS:
        with st.container(border=True):
            st.markdown(f"#### {glossary.annotate(c['name'][lang])}")
            if c.get("warning"):
                st.warning(c["warning"][lang])
            st.caption(U["mode_assistant"] if c["mode"] == "assistant" else U["mode_info"])
            for tip in (t for t in TIPS if t["category"] == c["id"]):
                st.write(f"- {tip['title'][lang]}")

if show("tools"):
    ui_style.section(U["tabs"][6], U["tile_tools"])
    q = st.text_input(U["search"]).lower()
    for t in TOOLS.values():
        if not q or q in (t["name"]["sq"] + t["mk_term"] + t["en"]).lower():
            with st.container(border=True):
                st.markdown(f"**{t['name'][lang]}** ({t['mk_term']}) · [{U['tool_photos']}]({media.tool_photos_url(t)})")
                st.write(glossary.annotate(t["use"][lang]))
                st.caption(f"English: {t['en']}")
    with st.expander(U["glossary"]):
        st.caption(U["glossary_intro"])
        st.dataframe([{"Shqip": g["sq"], "Maqedonisht": g["mk"]} for g in glossary.terms()], hide_index=True,
                     width="stretch")

if DEV and show("how"):
    if True:
        cov = step_evidence.coverage(list(SCENARIOS.values()), EVIDENCE)
        st.metric(U["coverage"], f"{cov['backed']} / {cov['total']}")
        st.caption(U["coverage_help"].format(b=cov["backed"], t=cov["total"], p=cov["partial"], o=cov["own"]))
        doc = ROOT / "docs" / f"how_ai_works_{lang}.md"
        if doc.exists():
            st.markdown(doc.read_text(encoding="utf-8"))
