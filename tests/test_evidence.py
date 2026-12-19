"""Run: python -m unittest discover tests

Every step of every plan is backed by a source or marked as our own addition (knowledge/evidence.json)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import evidence  # noqa: E402
import planner  # noqa: E402

DATA = evidence.load()
SCEN = planner.load_scenarios()


class EvidenceTests(unittest.TestCase):
    def test_every_plan_step_has_evidence_or_is_own(self):
        for sid, s in SCEN.items():
            for aid in evidence.plan_steps(s):
                e = DATA["steps"].get(sid, {}).get(aid)
                assert e, f"{sid}/{aid}: no evidence and not marked as our own addition"
                if e.get("own"):
                    assert e.get("why"), f"{sid}/{aid}: own addition without a reason"
                else:
                    assert e["source"] in DATA["sources"], f"{sid}/{aid}: unknown source {e['source']}"
                    assert e.get("where"), f"{sid}/{aid}: no location in the source"


    def test_evidence_only_for_real_actions(self):
        for sid, steps in DATA["steps"].items():
            ids = {a["id"] for a in SCEN[sid]["actions"]}
            assert set(steps) <= ids, f"{sid}: evidence for unknown actions {set(steps) - ids}"


    def test_every_source_has_a_known_licence_tier(self):
        for k, s in DATA["sources"].items():
            assert s["tier"] in ("open", "link_only"), k
            assert s["url"].startswith("https://"), k
            assert s.get("licence"), k


    def test_link_only_quotes_are_short_and_present(self):
        for sid, steps in DATA["steps"].items():
            for aid, e in steps.items():
                if e.get("own"):
                    continue
                q = e.get("quote", "")
                if DATA["sources"][e["source"]]["tier"] == "link_only":
                    assert q, f"{sid}/{aid}: a copyrighted source needs a short quote"
                else:
                    assert q or e.get("note"), f"{sid}/{aid}: open source needs a quote or a paraphrase note"
                assert len(q.split()) <= evidence.MAX_QUOTE_WORDS, f"{sid}/{aid}: quote longer than 25 words"


    def test_every_repair_has_a_real_manufacturer_manual(self):
        for sid in SCEN:
            m = evidence.manual_for(sid, DATA)
            self.assertIsNotNone(m, f"{sid}: no manual")
            self.assertEqual(m["kind"], "manufacturer", sid)
            self.assertTrue(m["url"].startswith("https://"), sid)

    def test_coverage_counts_add_up(self):
        c = evidence.coverage(list(SCEN.values()))
        assert c["missing"] == 0
        assert c["backed"] + c["own"] == c["total"]
        assert c["backed"] >= 39


if __name__ == "__main__":
    unittest.main()
