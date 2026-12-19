"""Evidence for the repair steps: which source backs each step of the plan (knowledge/evidence.json).

Every step the A* planner can choose either points to a source (where in it, and a short quote)
or is marked as our own addition with the reason. Wrong actions (the planner never picks them)
need no source. Sources are 'open' (a Creative Commons licence) or 'link_only' (copyrighted:
we keep only the link and a quote of at most 25 words).
"""
import json
from pathlib import Path

import planner

KB = Path(__file__).parent / "knowledge"
MAX_QUOTE_WORDS = 25


def load() -> dict:
    return json.loads((KB / "evidence.json").read_text(encoding="utf-8"))


def for_step(scenario_id: str, action_id: str, data: dict | None = None) -> dict | None:
    """The evidence of one step, with its source record joined in; None if the step has no entry."""
    data = data or load()
    e = data["steps"].get(scenario_id, {}).get(action_id)
    if not e:
        return None
    e = dict(e)
    if not e.get("own"):
        e["src"] = data["sources"][e["source"]]
    return e


def manual_for(scenario_id: str, data: dict | None = None) -> dict | None:
    """The manufacturer's manual shown with this repair (a typical one for this kind of object)."""
    data = data or load()
    key = data.get("manuals", {}).get(scenario_id)
    return data["sources"][key] if key else None


def plan_steps(scenario: dict) -> list[str]:
    """The action ids of the A* plan (the steps a user actually sees)."""
    plan, _ = planner.astar(scenario)
    return [a["id"] for a in plan or []]


def coverage(scenarios: list[dict], data: dict | None = None) -> dict:
    """How many plan steps are backed by a source, how many are our own additions, how many are missing."""
    data = data or load()
    out = {"backed": 0, "partial": 0, "manufacturer": 0, "own": 0, "missing": 0, "total": 0, "by_scenario": {}}
    for s in scenarios:
        row = {"backed": 0, "own": 0, "missing": 0, "total": 0}
        for aid in plan_steps(s):
            e = data["steps"].get(s["id"], {}).get(aid)
            key = "missing" if not e else "own" if e.get("own") else "backed"
            row[key] += 1
            row["total"] += 1
            if key == "backed" and e.get("match") == "partial":
                out["partial"] += 1
            if key == "backed" and data["sources"][e["source"]]["kind"] == "manufacturer":
                out["manufacturer"] += 1
        out["by_scenario"][s["id"]] = row
        for k in ("backed", "own", "missing", "total"):
            out[k] += row[k]
    return out


if __name__ == "__main__":
    c = coverage(list(planner.load_scenarios().values()))
    print(f"{c['backed']} nga {c['total']} hapa të planit kanë burim ({c['partial']} pjesërisht), "
          f"{c['own']} janë shtesa tonat, {c['missing']} pa asgjë. {c['manufacturer']} nga manuale prodhuesish.")
    for sid, r in c["by_scenario"].items():
        print(f"  {sid:15s} {r['backed']}/{r['total']} me burim, {r['own']} tonat")
