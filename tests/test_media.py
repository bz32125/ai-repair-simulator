"""Tests for the professor's 2026-12-08 notes: multimedia + search, control questions, AI search, links.
Run: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import ai_search  # noqa: E402
import media  # noqa: E402
import planner  # noqa: E402

SCEN = planner.load_scenarios()




def all_pages_app():
    """The app with every section on one page (?page=all), so a test can reach any section."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    at.query_params["page"] = "all"
    return at.run()

class ControlQuestionTests(unittest.TestCase):
    def test_every_planned_step_that_changes_the_object_has_a_control_question(self):
        for sid, sc in SCEN.items():
            for a in planner.astar(sc)[0]:
                if a["id"].startswith("get_") or a["id"] == "refill":
                    continue  # taking a tool or putting things back needs no check
                self.assertTrue(a.get("check_sq", "").endswith("?"), f"{sid}/{a['id']} has no control question")
                self.assertTrue(a.get("check_fail_sq"), f"{sid}/{a['id']} has no advice for a failed check")

    def test_every_scenario_has_prechecks(self):
        for sid, sc in SCEN.items():
            self.assertTrue(sc.get("prechecks_sq"), sid)


class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = media.MediaIndex()

    def test_step_media_gives_video_and_photo_links(self):
        a = next(x for x in SCEN["drawer_runners"]["actions"] if x["id"] == "align_wheels")
        links = media.step_media(a)
        self.assertEqual([x["type"] for x in links], ["video", "image"])
        self.assertTrue(all(x["url"].startswith("https://") for x in links))

    def test_search_finds_the_right_material(self):
        cases = {"sirtari doli nga shinat": "sirta", "dera e dollapit nuk mbyllet": "dollap",
                 "si ta përdor imbusin": "imbus"}
        for q, word in cases.items():
            hits = self.index.search(q, k=1)
            self.assertTrue(hits, q)
            self.assertIn(word, hits[0]["title_sq"].lower().replace("ë", "e"), q)

    def test_unknown_problem_finds_nothing_local_but_gets_links(self):
        self.assertEqual(self.index.search("lavatriçja nuk punon"), [])
        links = media.fallback_links("lavatriçja nuk punon")
        self.assertEqual(len(links), 4)
        self.assertTrue(all(x["url"].startswith("https://") for x in links))

    def test_sources_are_links(self):
        src = media.scenario_sources(SCEN["cabinet_door"])
        self.assertTrue(src and src[0]["url"].startswith("https://") and "PDF" in src[0]["title"])

    def test_example_photo_has_author_and_license(self):
        p = media.example_photo("drawer")
        if p:  # the dataset photos are in the repository; skip if someone removed them
            self.assertTrue(Path(p["path"]).exists())
            self.assertEqual(p["license"], "CC BY 2.0")


class VideoAndToolLinkTests(unittest.TestCase):
    def test_every_repair_has_real_videos_tied_to_its_steps(self):
        pending = json.loads((ROOT / "knowledge" / "videos.json").read_text(encoding="utf-8")).get("pending", {})
        for sid, sc in SCEN.items():
            vids = media.videos_for(sid)
            if sid not in pending:  # a new repair may wait for a checked video; it still has search links
                self.assertGreaterEqual(len(vids), 1, sid)
            ids = {a["id"] for a in sc["actions"]}
            for v in vids:
                self.assertIn(v["action"], ids, sid)
                self.assertTrue(v["thumb"].startswith("https://img.youtube.com/vi/" + v["id"]))

    def test_removed_video_is_detected(self):
        import urllib.error
        err = urllib.error.HTTPError("u", 404, "Not Found", {}, None)
        with mock.patch.object(media.urllib.request, "urlopen", side_effect=err):
            self.assertIsNone(media.check_video("x"))
        with mock.patch.object(media.urllib.request, "urlopen", side_effect=OSError("offline")):
            self.assertIs(media.check_video("x"), True)

    def test_tool_link_opens_photos(self):
        url = media.tool_photos_url({"en": "Allen key"})
        self.assertIn("tbm=isch", url)
        self.assertIn("Allen+key", url)


class AiSearchTests(unittest.TestCase):
    def test_without_key_it_falls_back_to_library_and_links(self):
        with mock.patch.object(ai_search, "available", return_value=False):
            res = ai_search.search("karrigia lëkundet")
        self.assertEqual(res["mode"], "local")
        self.assertIsNone(res["answer"])
        self.assertTrue(res["local"] and res["links"])

    def test_web_answer_keeps_cited_sources_once(self):
        cite = SimpleNamespace(url="https://www.ifixit.com/x", title="iFixit")
        resp = SimpleNamespace(stop_reason="end_turn", content=[
            SimpleNamespace(type="server_tool_use"),
            SimpleNamespace(type="text", text="1. Hapi ", citations=[cite]),
            SimpleNamespace(type="text", text="2. Hapi", citations=[cite]),
        ])
        with mock.patch.object(ai_search.llm, "_client"), mock.patch.object(ai_search.llm, "_create", return_value=resp):
            text, sources = ai_search.web_answer("rubineti pikon", "key")
        self.assertEqual(text, "1. Hapi 2. Hapi")
        self.assertEqual(sources, [{"title": "iFixit", "url": "https://www.ifixit.com/x"}])

    def test_ai_error_keeps_local_results(self):
        with mock.patch.object(ai_search, "available", return_value=True), \
             mock.patch.object(ai_search, "web_answer", side_effect=RuntimeError("no network")):
            res = ai_search.search("sirtari ngec")
        self.assertEqual(res["error"], "no network")
        self.assertTrue(res["links"])


if __name__ == "__main__":
    unittest.main()


class GenericWordsTest(unittest.TestCase):
    def test_generic_verbs_do_not_match_unrelated_items(self):
        ix = media.MediaIndex()
        self.assertEqual(ix.search("si vendoset nje tast ne tastiere, si riparohet tastiera"), [])
        self.assertTrue(ix.search("si vendoset raftin ne mur"))  # the object word still matches


class TranslateTest(unittest.TestCase):
    def setUp(self):
        import translate
        self.t = translate
        translate.to_english.cache_clear()

    def test_offline_word_list(self):
        self.assertEqual(self.t.offline("si riparohet tastiera"), "repair keyboard")
        self.assertIn("washing machine", self.t.offline("lavatriçja nuk punon"))

    def test_google_answer_is_joined(self):
        data = [[["How to repair ", "si riparohet ", None], ["the keyboard", "tastiera", None]], None, "sq"]
        self.assertEqual(self.t.parse_google(data), "How to repair the keyboard")

    def test_claude_first_then_google_then_offline(self):
        with mock.patch.object(self.t.llm, "available", return_value=True), \
             mock.patch.object(self.t, "_claude", return_value="how to replace a keyboard key"):
            self.assertEqual(self.t.to_english("si vendoset nje tast", "k"), ("how to replace a keyboard key", "ai"))
        with mock.patch.object(self.t.llm, "available", return_value=False), \
             mock.patch.object(self.t, "_google", return_value="How to put a key on a keyboard"):
            self.assertEqual(self.t.to_english("si vendoset nje tast")[1], "google")
        self.t.to_english.cache_clear()
        with mock.patch.object(self.t.llm, "available", return_value=False), \
             mock.patch.object(self.t, "_google", side_effect=OSError("offline")):
            self.assertEqual(self.t.to_english("si vendoset nje tast"), ("replace key", "offline"))

    def test_youtube_and_ifixit_use_english(self):
        links = media.fallback_links("si riparohet tastiera", "how to repair a keyboard")
        self.assertIn("how+to+repair+a+keyboard", links[0]["url"])
        self.assertIn("keyboard", links[1]["url"])
        self.assertIn("tastiera", links[3]["url"])  # Google keeps the user's own words


class IfixitTest(unittest.TestCase):
    SAMPLE = {"results": [
        {"dataType": "guide", "guideid": 1, "title": "Keyboard Key Replacement", "url": "https://www.ifixit.com/Guide/x/1",
         "image": {"thumbnail": "t.jpg", "standard": "s.jpg"}, "difficulty": "Easy", "summary": "Replace a key"},
        {"dataType": "wiki", "title": "Keyboard", "url": "https://www.ifixit.com/Device/Keyboard"}]}

    def test_only_guides_with_link_photo_and_difficulty(self):
        import ifixit
        guides = ifixit.parse_results(self.SAMPLE)
        self.assertEqual(len(guides), 1)
        self.assertEqual(guides[0]["thumb"], "s.jpg")
        self.assertEqual(guides[0]["difficulty"], "e lehtë")

    def test_offline_gives_empty_list(self):
        import ifixit
        with mock.patch.object(ifixit, "_get", side_effect=OSError("offline")):
            self.assertEqual(ifixit.search_guides("keyboard key"), [])

    def test_search_uses_the_english_query(self):
        import ifixit
        with mock.patch.object(ifixit, "_get", return_value=self.SAMPLE) as get, \
             mock.patch.object(ai_search.translate, "to_english", return_value=("replace keyboard key", "google")):
            res = ai_search.search("si vendoset nje tast", use_ai=False)
        self.assertIn("replace%20keyboard%20key", get.call_args[0][0])
        self.assertEqual(res["ifixit"][0]["title"], "Keyboard Key Replacement")


FAKE_GUIDE = {"guideid": 7, "title": "Keyboard Key Replacement", "url": "https://www.ifixit.com/Guide/x/7",
              "difficulty": "Easy", "time_required": "5 minutes", "introduction_raw": "Replace one key.",
              "tools": [{"text": "Plastic Opening Tool"}], "parts": [{"text": "Key cap"}],
              "steps": [{"title": "Remove the key", "lines": [{"text_raw": "Pry up the corner.", "level": 0}],
                         "media": {"type": "image", "data": [{"standard": "https://img/1.jpg"}]}},
                        {"title": "", "lines": [{"text_raw": "Press the new key in.", "level": 0},
                                                {"text_raw": "It clicks.", "level": 1}], "media": {"type": "image", "data": []}}]}


def fake_get(path, timeout=5):
    if path.startswith("/guides/"):
        return FAKE_GUIDE
    if path.endswith("/Computer%20Hardware"):
        return {"title": "Computer Hardware", "children": ["Keyboard"], "guides": []}
    if path.endswith("/Keyboard"):
        return {"title": "Keyboard", "children": [], "guides": [{"guideid": 7, "title": "Keyboard Key Replacement",
                                                                 "url": FAKE_GUIDE["url"], "image": None}]}
    raise OSError("not found")


class IfixitGuideTest(unittest.TestCase):
    def test_guide_texts_round_trip(self):
        import ifixit
        g = ifixit.parse_guide(FAKE_GUIDE)
        self.assertEqual(g["steps"][0]["images"], ["https://img/1.jpg"])
        texts = ifixit.guide_texts(g)
        back = ifixit.with_texts(g, [t.upper() for t in texts])
        self.assertEqual(back["steps"][1]["lines"][1]["text"], "IT CLICKS.")
        self.assertEqual(back["tools"], ["PLASTIC OPENING TOOL"])
        self.assertEqual(back["steps"][0]["images"], g["steps"][0]["images"])

    def test_category_children_and_guides(self):
        import ifixit
        with mock.patch.object(ifixit, "_get", side_effect=fake_get):
            self.assertEqual(ifixit.category("Computer Hardware")["children"], ["Keyboard"])
            self.assertEqual(ifixit.category("Keyboard")["guides"][0]["guideid"], 7)

    def test_translation_keeps_order_and_falls_back(self):
        import translate
        with mock.patch.object(translate.llm, "available", return_value=False), \
             mock.patch.object(translate, "detect", return_value="sq"), \
             mock.patch.object(translate, "_google_one", side_effect=lambda s, lang: s.upper()):
            self.assertEqual(translate.translate_texts(["a b", "c"], like="si"), (["A B", "C"], "google"))
        with mock.patch.object(translate.llm, "available", return_value=False), \
             mock.patch.object(translate, "detect", return_value="sq"), \
             mock.patch.object(translate, "_google_one", side_effect=OSError("offline")):
            self.assertEqual(translate.translate_texts(["a"], like="si"), (["a"], "none"))

    def test_technology_tab_shows_translated_steps(self):
        import ifixit
        import translate
        from streamlit.testing.v1 import AppTest
        with mock.patch.object(ifixit, "_get", side_effect=fake_get), \
             mock.patch.object(translate.llm, "available", return_value=False), \
             mock.patch.object(translate, "_google_one", side_effect=lambda s, lang: "\n".join("[sq] " + x for x in s.split("\n"))):
            at = all_pages_app()
            at.selectbox(key="tech_top").set_value("Computer Hardware").run()
            at.selectbox(key="tech_l0_Computer Hardware").set_value("Keyboard").run()
            at.selectbox(key="tech_g_Keyboard").set_value(7).run()
            self.assertFalse(at.exception)
            text = " ".join(m.value for m in at.markdown)
            self.assertIn("[sq] Pry up the corner.", text)
            self.assertIn("CC BY-NC-SA", " ".join(c.value for c in at.caption))  # short credit (licence)
            self.assertNotIn("Google Translate", " ".join(c.value for c in at.caption))  # no technical notes
            at.button(key="tech_yes_7").click().run()  # "Po, punon" -> the guide closes
            self.assertFalse(at.exception)
            self.assertIn("Bravo", " ".join(m.value for m in at.success))
            self.assertNotIn("[sq] Pry up the corner.", " ".join(m.value for m in at.markdown))
            self.assertIsNone(at.selectbox(key="tech_top").value)


class IfixitShorterQueriesTest(unittest.TestCase):
    def test_queries_go_from_sentence_to_key_words(self):
        import ifixit
        self.assertEqual(ifixit.queries("The sink faucet is dripping"),
                         ["The sink faucet is dripping", "sink faucet", "faucet", "sink"])

    def test_retries_until_found(self):
        import ifixit
        calls = []

        def get(path, timeout=5):
            calls.append(path)
            faucet = {"results": [{"dataType": "guide", "guideid": 2, "title": "Faucet Cartridge Replacement",
                                   "url": "https://www.ifixit.com/Guide/y/2"}]}
            return faucet if "/search/faucet?" in path else {"results": []}
        with mock.patch.object(ifixit, "_get", side_effect=get):
            self.assertEqual(len(ifixit.search_guides("The sink faucet is dripping")), 1)
        self.assertEqual(len(calls), 3)


class IfixitRelevanceTest(unittest.TestCase):
    def test_unrelated_guides_are_dropped(self):
        import ifixit
        q = "the towel rack came loose from the wall"
        self.assertTrue(ifixit.relevant({"title": "Towel Bar Replacement"}, q))
        self.assertFalse(ifixit.relevant({"title": "How to Wipe Samsung Galaxy S4 Data / Factory Reset"}, q))
