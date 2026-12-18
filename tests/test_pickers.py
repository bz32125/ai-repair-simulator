"""Run: python -m unittest discover tests

"Which one do you have?" picture questions, the ball-bearing drawer, the stricter railing limits, iFixit names."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ifixit  # noqa: E402
import planner  # noqa: E402

TREES = json.loads((ROOT / "knowledge" / "diagnosis.json").read_text(encoding="utf-8"))["objects"]
SCEN = planner.load_scenarios()


def walk(obj, answers):
    node = TREES[obj]["tree"]
    for a in answers:
        node = node["answers"][a]["next"]
    return node


def all_answers(node):
    if "q" in node:
        for a in node["answers"]:
            yield a
            yield from all_answers(a["next"])


class PickerTests(unittest.TestCase):
    def test_every_picture_exists(self):
        for obj, o in TREES.items():
            for a in all_answers(o["tree"]):
                if a.get("img"):
                    self.assertTrue((ROOT / a["img"]).exists(), f"{obj}: {a['img']}")

    def test_hinge_runner_handle_railing_questions_have_pictures(self):
        for obj, path in [("cabinet_door", [0]), ("drawer", [0, 0]), ("door_handle", [0]), ("railing", [0])]:
            node = walk(obj, path)
            self.assertIn("q", node, obj)
            self.assertTrue(all(a.get("img") for a in node["answers"]), obj)

    def test_runner_type_picks_the_right_repair(self):
        self.assertEqual(walk("drawer", [0, 0, 0]), {"scenario": "drawer_runners"})
        self.assertEqual(walk("drawer", [0, 0, 1]), {"scenario": "drawer_ballbearing"})
        self.assertIn("refer", walk("drawer", [0, 0, 2]))   # undermount: not in the assistant yet

    def test_only_concealed_hinges_get_the_adjustment_steps(self):
        self.assertEqual(walk("cabinet_door", [0, 0]), {"scenario": "cabinet_door"})
        self.assertIn("refer", walk("cabinet_door", [0, 1]))

    def test_railing_post_balcony_or_concrete_goes_to_a_professional(self):
        self.assertEqual(walk("railing", [0, 0]), {"scenario": "railing_loose"})
        self.assertIn("profesionist", walk("railing", [0, 1])["refer"]["sq"])

    def test_ball_bearing_plan_presses_the_levers_before_pulling(self):
        plan = [a["id"] for a in planner.astar(SCEN["drawer_ballbearing"])[0]]
        self.assertLess(plan.index("press_levers"), plan.index("pull_out"))
        self.assertLess(plan.index("empty_drawer"), plan.index("pull_out"))
        self.assertLess(plan.index("retainer_front"), plan.index("push_closed"))
        self.assertNotIn("yank_out", plan)


class IfixitNamesTests(unittest.TestCase):
    def test_tool_names_and_time(self):
        self.assertIn("Thumba", ifixit.tool_sq("iFixit Opening Picks (Set of 6)"))
        self.assertIsNone(ifixit.tool_sq("Something new"))
        self.assertEqual(ifixit.time_sq("No estimate"), "pa vlerësim")
        self.assertEqual(ifixit.time_sq("15 - 45 minutes"), "15 - 45 minuta")
        self.assertEqual(ifixit.TOP["Phone"].split(" ", 1)[1], "Telefon")


if __name__ == "__main__":
    unittest.main()
