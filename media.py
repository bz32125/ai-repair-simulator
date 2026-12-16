"""Multimedia material for the repair steps, and a search over it.

Professor's note (2026-12-08 presentation): "multimedia material, so that the system can search".
So every repair step can show:
  - a video search link (YouTube) built from a short English query written for that step (`media_q`
    in scenarios.json), because most repair videos are in English;
  - an image search link (to see what the part looks like);
  - the written guide / manufacturer PDF the step was checked against (hyperlink to the source);
  - an example photo of the object from our own dataset (Open Images, CC BY 2.0, with the author).

The media library (knowledge/media.json + the steps of every scenario) is searched with the same
TF-IDF + cosine similarity we use for the text recognizer, so "search" here is an AI step too:
the user types a question in Albanian and gets the closest guides, steps and videos.

Videos: knowledge/videos.json has real YouTube videos for every repair (title + thumbnail are shown).
Videos can disappear, so when the app runs it asks YouTube's public oEmbed service whether each video
still exists (no API key needed); a removed video is replaced by a search link, which always works.
Tools: every tool is a hyperlink that opens photos of that tool (image search with its English name).
"""
from __future__ import annotations

import csv
import json
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote_plus

from text_recognizer import TfidfRecognizer

ROOT = Path(__file__).parent
KB = ROOT / "knowledge"
DATASET = ROOT / "dataset"


def youtube_url(query: str) -> str:
    return "https://www.youtube.com/results?search_query=" + quote_plus(query)


def images_url(query: str) -> str:
    return "https://www.google.com/search?tbm=isch&q=" + quote_plus(query)


def web_url(query: str) -> str:
    return "https://www.google.com/search?q=" + quote_plus(query)


def ifixit_url(query: str) -> str:
    return "https://www.ifixit.com/Search?query=" + quote_plus(query)


def video_url(video_id: str) -> str:
    return "https://www.youtube.com/watch?v=" + video_id


def thumbnail_url(video_id: str) -> str:
    return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"


def videos_for(scenario_id: str) -> list[dict]:
    """The curated videos of one repair, with their watch link and thumbnail."""
    data = json.loads((KB / "videos.json").read_text(encoding="utf-8"))["videos"].get(scenario_id, [])
    return [dict(v, url=video_url(v["id"]), thumb=thumbnail_url(v["id"])) for v in data]


def check_video(video_id: str, timeout: float = 3.0) -> dict | None | bool:
    """Ask YouTube oEmbed whether the video still exists.

    Returns {"title", "author"} when it exists, None when YouTube says it is gone (404/401/403),
    and True when we could not ask (no internet): then we keep the stored title.
    """
    url = "https://www.youtube.com/oembed?format=json&url=" + quote_plus(video_url(video_id))
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - fixed https host
            data = json.loads(r.read().decode("utf-8"))
        return {"title": data.get("title", ""), "author": data.get("author_name", "")}
    except urllib.error.HTTPError as e:
        return None if e.code in (400, 401, 403, 404) else True
    except Exception:  # noqa: BLE001 - offline, timeout, proxy
        return True


def tool_photos_url(tool: dict) -> str:
    """A hyperlink that opens photos of the tool (image search with its English name)."""
    return images_url(tool["en"] + " tool")


def step_media(action: dict) -> list[dict]:
    """Links for one repair step: video search, image search and the step's source, if any."""
    links = []
    q = action.get("media_q")
    if q:
        links.append({"type": "video", "title": "Video", "url": youtube_url(q)})
        links.append({"type": "image", "title": "Foto", "url": images_url(q)})
    src = action.get("source_url")
    if src:
        links.append({"type": "guide", "title": "Burimi", "url": src})
    return links


def scenario_sources(scenario: dict) -> list[dict]:
    """The manufacturer guides / PDFs a scenario was checked against, as clickable links."""
    out = []
    for url in scenario.get("sources") or []:
        host = url.split("/")[2].replace("www.", "") if "://" in url else url
        kind = "PDF" if url.lower().endswith(".pdf") else "faqe"
        out.append({"type": "guide", "title": f"{host} ({kind})", "url": url})
    return out


def load_library() -> list[dict]:
    """knowledge/media.json + one entry per scenario step that has a video query."""
    items = json.loads((KB / "media.json").read_text(encoding="utf-8"))["items"]
    scen = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]
    for s in scen:
        for a in s["actions"]:
            if a.get("media_q"):
                items.append({"type": "video", "title_sq": f"{s['title_sq']}: {a['label_sq']}",
                              "url": youtube_url(a["media_q"]), "scenario": s["id"],
                              "tags": a["media_q"] + " " + a.get("check_sq", ""), "source": "YouTube (kërkim)"})
        for url in s.get("sources") or []:
            items.append({"type": "guide", "title_sq": f"Udhëzues i prodhuesit: {s['title_sq']}", "url": url,
                          "scenario": s["id"], "tags": s.get("description_sq", ""), "source": url.split("/")[2]})
    return items


# Common Albanian words that say nothing about the object ("nuk punon", "si ta bëj"): without this
# list "lavatriçja nuk punon" would match "dera nuk mbyllet" only because both contain "nuk".
STOP = {"nuk", "eshte", "është", "kam", "ka", "kemi", "nje", "një", "per", "për", "dhe", "por", "nga", "mund",
        "punon", "shume", "shumë", "mire", "mirë", "kur", "qe", "që", "si", "te", "të", "me", "ta", "se", "sa",
        "edhe", "duhet", "bej", "bëj", "beje", "bëje", "rregulloj", "rregullo", "prishur", "problem", "problemi",
        "how", "the", "fix", "repair", "and", "with", "what", "cka", "çka", "pse", "ku", "mua", "im", "ime", "tim"}


# Generic repair verbs ("vendoset", "riparohet", "rregullohet"): they appear in almost every title, so alone
# they made "si riparohet tastiera" match IKEA furniture. Removed by prefix, so every verb form goes.
GENERIC = ("vendos", "ripar", "rregull", "ndreq", "ndrequ", "hiq", "install", "ne", "në", "mbi", "nje", "një")


def content_words(text: str) -> str:
    words = (w.lower().strip(".,!?;:()\"'") for w in text.split())
    return " ".join(w for w in words if w and w not in STOP and not any(w == g or (len(g) > 3 and w.startswith(g))
                                                                    for g in GENERIC))


class MediaIndex:
    """TF-IDF search over the multimedia library (titles + tags, Albanian and English words)."""

    def __init__(self, items: list[dict] | None = None):
        self.items = items if items is not None else load_library()
        docs = {str(i): [f"{it['title_sq']} {it.get('tags', '')}"] for i, it in enumerate(self.items)}
        self.model = TfidfRecognizer(docs, min_score=0.0)

    def search(self, query: str, k: int = 5, min_score: float = 0.08, kinds: tuple[str, ...] | None = None):
        scores = self.model.scores(content_words(query))
        ranked = sorted(scores, key=scores.get, reverse=True)
        hits = []
        for i in ranked:
            it = self.items[int(i)]
            if scores[i] < min_score:
                break
            if kinds and it["type"] not in kinds:
                continue
            hits.append(dict(it, score=round(scores[i], 3)))
            if len(hits) == k:
                break
        return hits


def fallback_links(query: str, query_en: str | None = None) -> list[dict]:
    """Search links when nothing in our library fits: the user still gets somewhere useful.

    YouTube and iFixit get the English query (most repair guides are in English); photos and the
    web search keep the user's own words (Google understands Albanian and gives local results)."""
    en = query_en or query
    return [
        {"type": "video", "title": "Video në YouTube", "url": youtube_url(en if "repair" in en.lower() or "fix" in en.lower()
                                                                         else en + " repair")},
        {"type": "guide", "title": "Udhëzues në iFixit", "url": ifixit_url(en)},
        {"type": "image", "title": "Foto", "url": images_url(query)},
        {"type": "guide", "title": "Kërko në internet", "url": web_url(query + " how to fix")},
    ]


def example_photo(obj: str) -> dict | None:
    """One photo of the object from our own dataset, with its author and licence (CC BY 2.0)."""
    path = DATASET / "photo_sources_publike.csv"
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["klasa"] == obj and (DATASET / row["file"]).exists():
                return {"path": str(DATASET / row["file"]), "author": row["autori"], "url": row["url_origjinal"],
                        "license": row["licenca"]}
    return None


ICON = {"video": "🎬", "image": "🖼️", "guide": "📄", "manual": "📘"}
