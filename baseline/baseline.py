"""Baseline WITHOUT AI, for comparison (slide 5).

The user picks the object from a list and gets ONE fixed checklist for that object.
No photo, no text understanding, no clarifying questions, no planner, no safety gate.
Each checklist covers the most common problem of that object (the same steps the AI system
gives for that problem), so the comparison is fair: the baseline only loses when the real
problem is a different one, or when the repair is unsafe.
"""
import json
from pathlib import Path

DATA = Path(__file__).with_name("checklists.json")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def objects():
    return list(load()["objects"])


def checklist(object_id):
    """Return the fixed checklist dict for the chosen object (same for every problem)."""
    return load()["objects"][object_id]
