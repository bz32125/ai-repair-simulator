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
