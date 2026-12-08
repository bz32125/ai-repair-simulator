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

We do NOT store links to single YouTube videos: we could not check each one, and videos disappear.
A search link always works and always shows the newest videos.
"""
from __future__ import annotations

import csv
import json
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


def content_words(text: str) -> str:
    return " ".join(w for w in text.split() if w.lower().strip(".,!?;:") not in STOP)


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


def fallback_links(query: str) -> list[dict]:
    """Search links when nothing in our library fits: the user still gets somewhere useful."""
    return [
        {"type": "video", "title": "Video në YouTube", "url": youtube_url(query + " repair")},
        {"type": "guide", "title": "Udhëzues në iFixit", "url": ifixit_url(query)},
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
