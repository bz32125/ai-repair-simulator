"""Live repair guides from iFixit (electronics, tools, appliances), for the "Kërko & Video" tab.

besnik (2026-12-08): "for technology repairs, can we take them from iFixit?" Yes, live and with credit:
- iFixit API v2.0, https://www.ifixit.com/api/2.0 (public reads; free for personal/non-commercial use,
  "reasonable rate limits"). From 2027-01-01 iFixit says API calls need a key: set IFIXIT_API_KEY.
- Content licence: CC BY-NC-SA 3.0, so every guide is shown with its title, a link to iFixit and the
  licence; nothing is copied into our dataset and nothing is used to train our models (iFixit's terms
  forbid training AI models on its content).
We only show the title, photo, difficulty and link; the steps stay on iFixit.
"""
from __future__ import annotations

import json
import os
import urllib.request
from urllib.parse import quote

API = "https://www.ifixit.com/api/2.0"
LICENSE = ("CC BY-NC-SA 3.0", "https://creativecommons.org/licenses/by-nc-sa/3.0/")
DIFFICULTY_SQ = {"very easy": "shumë e lehtë", "easy": "e lehtë", "moderate": "mesatare",
                 "difficult": "e vështirë", "very difficult": "shumë e vështirë"}


def _get(path: str, timeout: float = 5):
    headers = {"User-Agent": "AI-Repair-Assistant/0.5 (student project)", "Accept": "application/json"}
    key = os.environ.get("IFIXIT_API_KEY")
    if key:
        headers["Authorization"] = f"api {key}"
    req = urllib.request.Request(API + path, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https host
        return json.loads(r.read().decode("utf-8"))


def _image(img) -> str | None:
    if isinstance(img, dict):
        return next((img[k] for k in ("standard", "medium", "thumbnail", "original") if img.get(k)), None)
    return img if isinstance(img, str) else None


def parse_results(data) -> list[dict]:
    """Search results -> [{title, url, thumb, difficulty, summary}], guides only."""
    results = data.get("results", []) if isinstance(data, dict) else data or []
    out = []
    for r in results:
        if r.get("dataType", "guide") != "guide" or not r.get("url"):
            continue
        diff = (r.get("difficulty") or "").strip()
        out.append({"guideid": r.get("guideid"), "title": r.get("title", "iFixit guide"), "url": r["url"], "thumb": _image(r.get("image")),
                    "difficulty": DIFFICULTY_SQ.get(diff.lower(), diff), "summary": r.get("summary", "")})
    return out


# Words that make iFixit's search fail: it only returns guides that contain ALL the words,
# so "The sink faucet is dripping" finds nothing, while "faucet" finds the faucet guides.
FILLER = {"the", "a", "an", "is", "are", "my", "of", "in", "on", "to", "how", "do", "does", "i", "it", "its",
          "and", "or", "with", "from", "not", "doesn't", "won't", "can't", "fix", "repair", "replace", "replacement",
          "broken", "dripping", "leaking", "leaky", "leaks", "drips", "loose", "stuck", "working", "work", "what",
          "why", "when", "for", "this", "that", "there", "has", "have", "be", "will", "at", "out", "up",
          "came", "come", "comes", "fell", "off", "got", "get", "very", "anymore"}


def key_words(query_en: str) -> list[str]:
    words = [w.strip(".,!?;:()\"'").lower() for w in query_en.split()]
    return [w for w in words if w and w not in FILLER]


def relevant(guide: dict, query_en: str) -> bool:
    """iFixit's search sometimes returns guides that share no word with the question
    (e.g. "towel rack came loose from the wall" -> "Wipe Samsung Galaxy S4 data").
    Keep a guide only if its title or summary contains at least one key word (first 4 letters,
    so "towels" matches "towel")."""
    text = (guide.get("title", "") + " " + guide.get("summary", "")).lower()
    return any(w[:4] in text for w in key_words(query_en) if len(w) > 2)


def queries(query_en: str) -> list[str]:
    """From the full sentence down to its key words, e.g. "The sink faucet is dripping" ->
    ["The sink faucet is dripping", "sink faucet", "faucet", "sink"] (longest words first)."""
    key = key_words(query_en)
    out = [query_en.strip()]
    if key:
        out.append(" ".join(key))
        out += sorted(dict.fromkeys(key), key=len, reverse=True)
    return list(dict.fromkeys(q for q in out if q))


def search_guides(query_en: str, limit: int = 4, max_calls: int = 4) -> list[dict]:
    """English query -> iFixit guides, trying shorter queries until something is found.
    Returns [] when offline or when iFixit has nothing."""
    for q in queries(query_en)[:max_calls]:
        try:
            found = [g for g in parse_results(_get(f"/search/{quote(q)}?filter=guide&limit={limit + 2}"))
                     if relevant(g, query_en)][:limit]
        except Exception:  # noqa: BLE001 - offline, blocked, rate-limited: the search links still work
            return []
        if found:
            return found
    return []


# ------------------------------------------------------------------ "📱 Teknologji" tab
# Top categories as on ifixit.com/Guide. "Medical Device" is left out on purpose (safety).
TOP = {
    "Phone": "📱 Telefon", "PC Laptop": "💻 Laptop", "Mac": "🖥️ Mac", "Tablet": "📲 Tablet",
    "Game Console": "🎮 Konzolë lojërash", "Computer Hardware": "🖱️ Pjesë kompjuteri (tastierë, mi…)",
    "Electronics": "🔌 Elektronikë", "Camera": "📷 Kamerë", "Appliance": "🏠 Pajisje shtëpiake",
    "Power Tool": "🛠️ Vegla elektrike", "Household": "🛋️ Shtëpi", "Car and Truck": "🚗 Veturë",
    "Apparel": "👕 Veshje",
}
# Extra warning for categories where a mistake can hurt (mains voltage, capacitors, airbags).
DANGER_SQ = {
    "Appliance": "Pajisjet shtëpiake punojnë me 230 V. Hiqe nga priza para se ta hapësh. Mikrovalën mos e hap kurrë: kondensatori mban rrymë vdekjeprurëse edhe kur është i fikur.",
    "Car and Truck": "Te vetura: hiqe kabllon negative të baterisë. Mos e prek airbag-un (jastëkun e ajrit).",
    "Power Tool": "Hiqe nga priza ose hiqe baterinë para se ta hapësh.",
}
BATTERY_SQ = ("Siguria me bateritë: nëse bateria është e fryrë, e shpuar ose nxehet, ndalo dhe dërgoje te servisi. "
              "Mos e shpo dhe mos e përkul baterinë e litiumit: mund të marrë zjarr.")

# Machine translation gets iFixit tool names wrong ("Opening Picks" -> "zgjedhjet"); these names are fixed by hand.
TOOLS_SQ = {
    "ifixit opening picks": "Thumba plastike për hapje (iFixit Opening Picks)",
    "opening picks": "Thumba plastike për hapje (Opening Picks)",
    "opening pick": "Thumb plastik për hapje (Opening Pick)",
    "spudger": "Spudger (levë plastike)",
    "halberd spudger": "Spudger Halberd (levë plastike)",
    "suction handle": "Dorezë me vakum (Suction Handle)",
    "tweezers": "Piskatore",
    "heat gun": "Pistoletë me ajër të nxehtë",
    "iopener": "iOpener (jastëk ngrohës)",
    "p2 pentalobe screwdriver iphone": "Kaçavidë Pentalobe P2 (iPhone)",
    "tri-point y000 screwdriver": "Kaçavidë me tri maja Y000",
    "packing tape": "Shirit ngjitës paketimi",
}
TIME_SQ = {"no estimate": "pa vlerësim"}


def tool_sq(name_en: str) -> str | None:
    """The hand-made Albanian name of an iFixit tool, or None (then machine translation is used)."""
    key = name_en.lower().split(" (")[0].strip()
    return TOOLS_SQ.get(key) or TOOLS_SQ.get(name_en.lower().strip())


def time_sq(t: str) -> str:
    """'No estimate' -> 'pa vlerësim'; '15 - 30 minutes' -> '15 - 30 minuta'."""
    if not t:
        return t
    if t.strip().lower() in TIME_SQ:
        return TIME_SQ[t.strip().lower()]
    for en, sq in (("minutes", "minuta"), ("minute", "minutë"), ("hours", "orë"), ("hour", "orë")):
        t = t.replace(en, sq)
    return t


def _children(data) -> list[str]:
    kids = data.get("children") or data.get("subcategories") or []
    return [k if isinstance(k, str) else (k.get("title") or k.get("display_title") or "") for k in kids if k]


def _guide_brief(g: dict) -> dict:
    return {"guideid": g.get("guideid"), "title": g.get("title", ""), "url": g.get("url", ""),
            "thumb": _image(g.get("image")), "difficulty": DIFFICULTY_SQ.get((g.get("difficulty") or "").lower(),
                                                                            g.get("difficulty") or ""),
            "subject": g.get("subject", "")}


def parse_category(data: dict) -> dict:
    """A category page -> {title, children: [names], guides: [brief guides]}."""
    guides = [_guide_brief(g) for g in data.get("guides", []) if isinstance(g, dict) and g.get("guideid")]
    return {"title": data.get("display_title") or data.get("title", ""), "children": _children(data),
            "guides": guides, "url": data.get("url", "")}


def category(name: str) -> dict:
    """One device category (e.g. "Phone", "iPhone", "iPhone 12"): its sub-categories and its guides."""
    try:
        return parse_category(_get(f"/wikis/CATEGORY/{quote(name)}"))
    except Exception:  # noqa: BLE001 - older path name
        return parse_category(_get(f"/categories/{quote(name)}"))


def parse_guide(data: dict) -> dict:
    """A full guide -> {title, url, intro, difficulty, time, tools, parts, steps: [{title, lines, images}]}."""
    steps = []
    for s in data.get("steps", []):
        lines = [{"text": ln.get("text_raw") or ln.get("text") or "", "level": ln.get("level", 0),
                  "bullet": ln.get("bullet", "black")} for ln in s.get("lines", [])]
        media = s.get("media") or {}
        images = [_image(m) for m in media.get("data", [])] if media.get("type", "image") == "image" else []
        steps.append({"title": s.get("title", ""), "lines": [ln for ln in lines if ln["text"]],
                      "images": [i for i in images if i]})
    names = lambda items: [i.get("text") or i.get("name") or "" for i in items or [] if isinstance(i, dict)]  # noqa: E731
    return {"guideid": data.get("guideid"), "title": data.get("title", ""), "url": data.get("url", ""),
            "intro": data.get("introduction_raw") or data.get("summary") or "",
            "difficulty": DIFFICULTY_SQ.get((data.get("difficulty") or "").lower(), data.get("difficulty") or ""),
            "time": data.get("time_required") or "", "tools": [t for t in names(data.get("tools")) if t],
            "parts": [p for p in names(data.get("parts")) if p], "steps": steps}


def guide(guideid: int) -> dict:
    return parse_guide(_get(f"/guides/{int(guideid)}"))


def guide_texts(g: dict) -> list[str]:
    """Every text of a guide in a fixed order, so it can be translated in one batch and put back."""
    out = [g["title"], g["intro"]] + g["tools"] + g["parts"]
    for s in g["steps"]:
        out.append(s["title"])
        out += [ln["text"] for ln in s["lines"]]
    return out


def with_texts(g: dict, texts: list[str]) -> dict:
    """The same guide with its texts replaced (the inverse of guide_texts)."""
    it = iter(texts)
    new = dict(g, title=next(it), intro=next(it))
    new["tools"] = [next(it) for _ in g["tools"]]
    new["parts"] = [next(it) for _ in g["parts"]]
    new["steps"] = []
    for s in g["steps"]:
        title = next(it)
        new["steps"].append(dict(s, title=title, lines=[dict(ln, text=next(it)) for ln in s["lines"]]))
    return new
