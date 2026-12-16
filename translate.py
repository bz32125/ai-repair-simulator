"""Translate the user's problem into a short English search query.

besnik (2026-12-08): most repair videos and iFixit guides are in English, so a search in Albanian
(or Macedonian, or any language) finds little. Before searching YouTube and iFixit we translate.

Three levels, best first:
1. With an Anthropic API key: Claude turns the sentence (any language) into a short English search query.
2. Without a key: the free Google Translate web endpoint (language detected automatically).
3. Offline: a small Albanian -> English word list (knowledge/sq_en.json). Better than nothing.
If everything fails, the original text is used, so the links always work.
"""
from __future__ import annotations

import json
import re
import urllib.request
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import llm

KB = Path(__file__).parent / "knowledge"
WORDS = json.loads((KB / "sq_en.json").read_text(encoding="utf-8"))["words"]
PREFIXES = sorted(WORDS, key=len, reverse=True)  # "tastier" (keyboard) before "tast" (key)

PROMPT = ("Turn this home-repair problem, written in any language, into one short English web search query "
          "(at most 10 words, like a person would type into YouTube). Reply with the query only.\n\nProblem: {q}")


def _claude(text: str, api_key: str | None) -> str:
    response = llm._create(llm._client(api_key), max_tokens=100, output_config={"effort": "low"},
                           messages=[{"role": "user", "content": PROMPT.format(q=text)}])
    return llm._text(response).strip().strip('"')


def _google(text: str, timeout: float = 4) -> str:
    url = ("https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=en&dt=t&q="
           + quote(text))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https host
        data = json.loads(r.read().decode("utf-8"))
    return parse_google(data)


def parse_google(data) -> str:
    """The endpoint answers [[["English", "original", ...], ...], ..., "sq", ...]: join the pieces."""
    return "".join(part[0] for part in data[0] if part and part[0]).strip()


def offline(text: str) -> str:
    """Word by word with the small list; unknown words are dropped (they are mostly Albanian grammar words)."""
    out = []
    for w in re.findall(r"\w+", text.lower()):
        en = next((WORDS[p] for p in PREFIXES if w.startswith(p) and len(w) - len(p) <= 4), None)
        if en and en not in out:
            out.append(en)
    return " ".join(out)


@lru_cache(maxsize=256)
def to_english(text: str, api_key: str | None = None) -> tuple[str, str]:
    """Returns (English query, method): method is "ai", "google", "offline" or "none"."""
    text = text.strip()
    if not text:
        return text, "none"
    if llm.available(api_key):
        try:
            return _claude(text, api_key), "ai"
        except Exception:  # noqa: BLE001 - fall through to the free translator
            pass
    try:
        en = _google(text)
        if en:
            return en, "google"
    except Exception:  # noqa: BLE001 - offline or blocked
        pass
    en = offline(text)
    return (en, "offline") if en else (text, "none")


# ------------------------------------------------------------------ guides: English -> the user's language
LANGS = {"sq": "Albanian", "mk": "Macedonian", "en": "English", "de": "German", "tr": "Turkish", "sr": "Serbian"}
TEXTS_SCHEMA = {"type": "object", "properties": {"t": {"type": "array", "items": {"type": "string"}}},
                "required": ["t"], "additionalProperties": False}


def detect(text: str) -> str:
    """Language code of the user's text (Google detects it); "sq" when we cannot ask."""
    try:
        url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=en&dt=t&q=" + quote(text[:300])
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as r:  # noqa: S310 - fixed https host
            return json.loads(r.read().decode("utf-8"))[2] or "sq"
    except Exception:  # noqa: BLE001
        return "sq"


def _claude_texts(texts: list[str], target: str, api_key: str | None) -> list[str]:
    prompt = ("Translate every string of this JSON array from English into " + target + ". Plain, simple words "
              "for a beginner. Keep brand names, model names and part numbers as they are; after a technical part "
              "or tool name add the English word in brackets the first time. Return {\"t\": [...]} with exactly "
              f"{len(texts)} strings in the same order.\n\n" + json.dumps(texts, ensure_ascii=False))
    response = llm._create(llm._client(api_key), max_tokens=16000,
                           output_config={"effort": "low", "format": {"type": "json_schema", "schema": TEXTS_SCHEMA}},
                           messages=[{"role": "user", "content": prompt}])
    out = json.loads(llm._text(response))["t"]
    if len(out) != len(texts):
        raise ValueError("translation changed the number of texts")
    return out


def _google_one(text: str, lang: str) -> str:
    url = (f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl={lang}&dt=t&q=" + quote(text))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=6) as r:  # noqa: S310 - fixed https host
        return parse_google(json.loads(r.read().decode("utf-8")))


def _google_texts(texts: list[str], lang: str, max_chars: int = 1500) -> list[str]:
    """Translate in batches: texts joined with new lines, split again; one by one if a batch loses a line."""
    out, batch = [], []

    def flush():
        if not batch:
            return
        joined = _google_one("\n".join(t.replace("\n", " ") for t in batch), lang).split("\n")
        out.extend(joined if len(joined) == len(batch) else [_google_one(t, lang) if t else t for t in batch])
        batch.clear()

    for t in texts:
        if sum(len(b) + 1 for b in batch) + len(t) > max_chars:
            flush()
        batch.append(t)
    flush()
    return [o.strip() for o in out]


def translate_texts(texts: list[str], like: str | None = None, target: str = "sq",
                    api_key: str | None = None) -> tuple[list[str], str]:
    """English texts -> the user's language. `like` = the user's own sentence: we answer in its language.
    Returns (texts, method); method "none" = left in English (no key and no internet)."""
    if not texts:
        return texts, "none"
    if llm.available(api_key):
        try:
            where = f"the same language as this text: «{like}»" if like else LANGS.get(target, target)
            return _claude_texts(texts, where, api_key), "ai"
        except Exception:  # noqa: BLE001
            pass
    try:
        lang = detect(like) if like else target
        if lang == "en":
            return texts, "none"
        return _google_texts(texts, lang), "google"
    except Exception:  # noqa: BLE001
        return texts, "none"
