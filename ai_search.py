"""AI search for general problems that the assistant does not know.

Professor's note (2026-12-08): "something that is general should have a search from AI".
Our own pipeline (TF-IDF -> decision tree -> A*) only knows 6 repairs. When the problem is general
(a washing machine, a window, a tap...) or the object is not recognized, the app searches:

1. Always: the local multimedia library (media.MediaIndex, TF-IDF) and the built-in guides.
2. With an Anthropic API key: Claude with the web search tool. It searches the internet, reads the
   pages and writes short steps in Albanian. Every claim comes with the link it came from (citations),
   so the user can open the source. Electricity, gas and water: safety advice only, call a professional.
3. Without a key: ready-made search links (YouTube, iFixit, Google) for the same question.

The safety gate (rules) in app.py runs before this, exactly as for the main assistant.
"""
from __future__ import annotations

import ifixit
import llm
import media
import translate

WEB_SEARCH_TOOL = {"type": "web_search_20260318", "name": "web_search", "max_uses": 3}

PROMPT = (
    "You are the search module of a home-repair assistant for ordinary people in North Macedonia and Kosovo. "
    "The user's problem is outside the assistant's own small library, so search the web.\n"
    "Answer in Albanian, in simple words:\n"
    "1. One sentence: what the problem most likely is.\n"
    "2. At most 6 short numbered steps a beginner can do safely, and the tools needed.\n"
    "3. Two or three control questions the user should check after the repair (e.g. 'A ...?').\n"
    "4. When to stop and call a professional.\n"
    "If the repair touches electricity, gas or water pipes, give NO repair steps: tell the user to switch "
    "off the power/gas/water and call a professional. Prefer manufacturer pages and iFixit. "
    "Search in English (most repair guides are in English): a good query is '{en}'. "
    "Keep it under 220 words.\n\nThe user's problem: {q}"
)


def available(api_key: str | None = None) -> bool:
    return llm.available(api_key)


def _parse(response) -> tuple[str, list[dict]]:
    """Text of the answer + the unique sources it cites (title, url)."""
    parts, sources, seen = [], [], set()
    for block in response.content:
        if getattr(block, "type", None) != "text":
            continue
        parts.append(block.text)
        for c in getattr(block, "citations", None) or []:
            url = getattr(c, "url", None)
            if url and url not in seen:
                seen.add(url)
                sources.append({"title": getattr(c, "title", None) or url, "url": url})
    return "".join(parts).strip(), sources


def web_answer(question: str, api_key: str | None = None, query_en: str | None = None) -> tuple[str, list[dict]]:
    """Claude + web search. Returns (answer in Albanian, cited sources)."""
    client = llm._client(api_key)
    messages = [{"role": "user", "content": PROMPT.format(q=question, en=query_en or question)}]
    for _ in range(3):  # a long search can pause the turn; continue it
        response = llm._create(client, max_tokens=4000, output_config={"effort": "low"},
                               tools=[WEB_SEARCH_TOOL], messages=messages)
        if response.stop_reason != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": response.content}]
    if response.stop_reason == "refusal":
        raise RuntimeError("The model declined this request.")
    return _parse(response)


def search(question: str, api_key: str | None = None, use_ai: bool = True, index=None,
           use_ifixit: bool = True) -> dict:
    """Everything the app shows for a general question.

    The question is first translated into English (translate.py): YouTube, iFixit and the AI web
    search use the English query, because most repair guides are in English.
    Returns {"local": [library hits], "links": [search links], "query_en": str, "translated_by": str,
             "answer": str | None,
             "sources": [cited web pages], "error": str | None, "mode": "ai" | "local"}
    """
    query_en, how = translate.to_english(question, api_key if use_ai else None)
    result = {"local": (index or media.MediaIndex()).search(question, k=4),
              "links": media.fallback_links(question, query_en),
              "query_en": query_en, "translated_by": how,
              "ifixit": ifixit.search_guides(query_en) if use_ifixit else [],
              "answer": None, "sources": [], "error": None, "mode": "local"}
    if use_ai and available(api_key):
        try:
            result["answer"], result["sources"] = web_answer(question, api_key, query_en)
            result["mode"] = "ai"
        except Exception as e:  # noqa: BLE001 - the local results are still shown
            result["error"] = str(e)
    return result
