"""Macedonian words in brackets for repair terms that many Albanians in North Macedonia know
only by their Macedonian name, e.g. "sirtari (fioka)", "mentesha (šarka)".

A term is annotated only the first time it appears in a text, or in a list of texts that
share the same `seen` set (for example all steps of one plan), so the screen stays readable.
"""
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "knowledge" / "glossary.json"
TERMS = [(re.compile(rf"\b({t['pattern']})", re.IGNORECASE), t["mk"], t["sq"])
         for t in json.loads(DATA.read_text(encoding="utf-8"))["terms"]]


def annotate(text, seen=None):
    """Add "(macedonian word)" after the first occurrence of each known term."""
    if not text:
        return text
    seen = set() if seen is None else seen
    taken = []  # character spans already annotated in this text (a longer term wins)
    for rx, mk, key in TERMS:
        if key in seen:
            continue
        for m in rx.finditer(text):
            if any(a <= m.start() < b for a, b, _ in taken):
                continue
            if text[m.end():m.end() + 2] == " (":  # already explained in the text itself
                break
            taken.append((m.start(), m.end(), mk))
            seen.add(key)
            break
    for start, end, mk in sorted(taken, key=lambda x: -x[0]):
        text = f"{text[:end]} ({mk}){text[end:]}"
    return text


def terms():
    return [{"sq": key, "mk": mk} for _, mk, key in TERMS]
