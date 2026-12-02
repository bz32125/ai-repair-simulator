"""Run the 20 frozen test cases through the AI system and through the no-AI baseline.

    python evaluate.py            # prints the table and writes results/evaluation.md + .json

AI system (same steps as app.py): safety gate -> TF-IDF text + MobileNetV3 photo -> aggregation
-> decision tree with the user's answers -> A* plan (checked: reaches the goal, no unsafe step).
If the AI is not confident about the object it asks the user to pick from the list (like the app);
that case is counted as a correct final result but NOT as an automatic recognition.

Baseline: the user picks the right object from the list (best case for the baseline) and gets
the fixed checklist. It is correct only when the checklist covers the real problem.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import aggregate  # noqa: E402
import photo_classifier  # noqa: E402
import planner  # noqa: E402
import text_recognizer  # noqa: E402
from baseline import baseline  # noqa: E402

DIAG = json.loads((ROOT / "knowledge" / "diagnosis.json").read_text(encoding="utf-8"))
CASES = json.loads((ROOT / "tests" / "test_cases.json").read_text(encoding="utf-8"))["cases"]
OBJECTS = list(DIAG["objects"])
CONFIDENT = 0.35  # same threshold as app.py


def is_unsafe(text):
    words = re.findall(r"\w+", text.lower())
    return any(w.startswith(k) for w in words for k in DIAG["unsafe_keywords"])


def walk_tree(obj, answers):
    node = DIAG["objects"][obj]["tree"]
    for a in answers:
        if "q" not in node:
            break
        node = node["answers"][a]["next"]
    if "scenario" in node:
        return node["scenario"]
    return "refer" if "refer" in node else "?"


def plan_ok(sid):
    sc = SCEN[sid]
    plan, _ = planner.astar(sc)
    if plan is None:
        return False, []
    state = frozenset(sc["initial"])
    for a in plan:
        if not planner.is_safe(a, state):
            return False, [a["id"] for a in plan]
        state = planner.apply(a, state)
    return planner.goal_reached(sc, state), [a["id"] for a in plan]


SCEN = planner.load_scenarios()
REC = text_recognizer.build()


def run_ai(case):
    r = {"photo_pred": None, "text_pred": None, "auto_object": None, "asked_to_pick": False}
    if is_unsafe(case["text"]):
        r["outcome"] = "unsafe"
        return r
    photo = None
    if case["photo"]:
        obj, conf = photo_classifier.predict(str(ROOT / case["photo"]))
        r["photo_pred"] = [obj, round(conf, 3)]
        photo = (obj, conf) if obj in OBJECTS else None
    scores = REC.scores(case["text"])
    if max(scores.values()) > 0:
        r["text_pred"] = max(scores, key=scores.get)
    best, dist, _ = aggregate.combine(OBJECTS, scores, photo, "weighted")
    if best is not None and dist[best] >= CONFIDENT:
        r["auto_object"] = best
        obj = best
    else:  # the app shows the object list; the user picks the right one
        r["asked_to_pick"] = True
        obj = case["expected_object"]
    r["object"] = obj
    outcome = walk_tree(obj, case["answers"])
    if outcome in SCEN:
        ok, plan = plan_ok(outcome)
        r["plan"] = plan
        r["plan_valid"] = ok
    r["outcome"] = outcome
    return r


def run_baseline(case):
    cl = baseline.checklist(case["expected_object"])
    return {"object": case["expected_object"], "outcome": cl["covers"]}


def main():
    if not photo_classifier.available():
        print("WARNING: photo model or TensorFlow missing -> photos are ignored (run train_classifier.py)")
    rows = []
    for c in CASES:
        ai, bl = run_ai(c), run_baseline(c)
        exp = c["expected_outcome"]
        # correct only if the object is right too (otherwise the answers belong to the wrong tree)
        obj_ok = exp == "unsafe" or ai.get("object") == c["expected_object"]
        ai_ok = obj_ok and ai["outcome"] == exp and ai.get("plan_valid", True)
        bl_ok = bl["outcome"] == exp
        rows.append({"case": c, "ai": ai, "baseline": bl, "ai_ok": ai_ok, "baseline_ok": bl_ok})

    n = len(rows)
    non_unsafe = [r for r in rows if r["case"]["expected_outcome"] != "unsafe"]
    auto = sum(r["ai"]["auto_object"] == r["case"]["expected_object"] for r in non_unsafe)
    wrong_auto = sum(r["ai"]["auto_object"] not in (None, r["case"]["expected_object"]) for r in non_unsafe)
    picks = sum(r["ai"]["asked_to_pick"] for r in non_unsafe)
    summary = {
        "n_cases": n,
        "ai_correct": sum(r["ai_ok"] for r in rows),
        "baseline_correct": sum(r["baseline_ok"] for r in rows),
        "ai_auto_object_correct": auto,
        "ai_auto_object_wrong": wrong_auto,
        "ai_asked_user_to_pick": picks,
        "n_object_cases": len(non_unsafe),
    }
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "evaluation.json").write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1),
                                         encoding="utf-8")

    lines = ["# Vlerësimi: 20 test cases, sistemi me IA kundrejt baseline-it pa IA", "",
             "Gjeneruar nga `python evaluate.py`. Fotot janë nga test set-i i ngrirë (modeli s'i ka parë).", "",
             "| # | Teksti | Foto | Pritet | IA: objekti | IA: rezultati | Baseline | IA | Baseline |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        c, ai, bl = r["case"], r["ai"], r["baseline"]
        ph = "po" if c["photo"] else "jo"
        if ai["outcome"] == "unsafe":
            obj = "(sigurie)"
        elif ai["asked_to_pick"]:
            obj = "pyet listën"
        else:
            obj = ai["auto_object"]
        lines.append(f"| {c['id']} | {c['text']} | {ph} | {c['expected_outcome']} | {obj} | {ai['outcome']} | "
                     f"{bl['outcome']} | {'✅' if r['ai_ok'] else '❌'} | {'✅' if r['baseline_ok'] else '❌'} |")
    s = summary
    lines += ["", "## Përmbledhje", "",
              f"- **Sistemi me IA:** {s['ai_correct']}/{n} raste me rezultat të saktë.",
              f"- **Baseline pa IA:** {s['baseline_correct']}/{n} (edhe pse supozojmë që përdoruesi zgjedh gjithmonë objektin e saktë).",
              f"- Njohja automatike e objektit (tekst + foto), në {s['n_object_cases']} rastet jo-elektrike: "
              f"{s['ai_auto_object_correct']} saktë, {s['ai_auto_object_wrong']} gabim, "
              f"{s['ai_asked_user_to_pick']} herë IA s'ishte e sigurt dhe e pyeti përdoruesin."]
    (out / "evaluation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
