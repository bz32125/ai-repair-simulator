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
        out.append({"title": r.get("title", "iFixit guide"), "url": r["url"], "thumb": _image(r.get("image")),
                    "difficulty": DIFFICULTY_SQ.get(diff.lower(), diff), "summary": r.get("summary", "")})
    return out


def search_guides(query_en: str, limit: int = 4) -> list[dict]:
    """English query -> iFixit guides. Returns [] when offline or when iFixit has nothing."""
    try:
        return parse_results(_get(f"/search/{quote(query_en)}?filter=guide&limit={limit}"))[:limit]
    except Exception:  # noqa: BLE001 - offline, blocked, rate-limited: the search links still work
        return []
