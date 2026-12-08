"""Frozen text test: 40 problem descriptions written by a different AI model that never saw our
training sentences (tests/text_holdout.json). Measures object recognition from text only.

    python evaluate_text.py
"""
import json
from collections import Counter
from pathlib import Path

import text_recognizer

ROOT = Path(__file__).parent
ITEMS = json.loads((ROOT / "tests" / "text_holdout.json").read_text(encoding="utf-8"))["items"]


def main():
    rec = text_recognizer.build()
    tf_ok, kw_ok, rows = 0, 0, []
    for it in ITEMS:
        tf, _ = rec.predict(it["text"])
        kw, _ = text_recognizer.keyword_baseline(it["text"])
        tf_ok += tf == it["object"]
        kw_ok += kw == it["object"]
        rows.append((it["object"], tf, kw, it["text"]))
    n = len(ITEMS)
    per = Counter(o for o, tf, _, _ in rows if tf == o)
    print(f"TF-IDF: {tf_ok}/{n} = {tf_ok / n:.0%}    keyword baseline: {kw_ok}/{n} = {kw_ok / n:.0%}")
    for o in sorted({r[0] for r in rows}):
        print(f"  {o:13s} TF-IDF {per[o]}/{sum(r[0] == o for r in rows)}")
    print("\nErrors (TF-IDF):")
    for o, tf, kw, t in rows:
        if tf != o:
            print(f"  true={o:13s} pred={str(tf):13s} | {t}")


if __name__ == "__main__":
    main()
