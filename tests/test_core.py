"""Run: python -m unittest discover tests"""
import json
import sys
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import aggregate  # noqa: E402
import manuals  # noqa: E402
import planner  # noqa: E402
import text_recognizer  # noqa: E402

DIAG = json.loads((ROOT / "knowledge" / "diagnosis.json").read_text(encoding="utf-8"))
SCEN = planner.load_scenarios()


def leaves(node):
    if "q" in node:
        for a in node["answers"]:
            yield from leaves(a["next"])
    else:
        yield node




def all_pages_app():
    """The app with every section on one page (?page=all), so a test can reach any section."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    at.query_params["page"] = "all"
    return at.run()

class PlannerTests(unittest.TestCase):
    def test_every_scenario_is_solvable_and_optimal(self):
        for sid, sc in SCEN.items():
            p_bfs, _ = planner.bfs(sc)
            p_ast, _ = planner.astar(sc)
            self.assertIsNotNone(p_ast, sid)
            self.assertEqual(len(p_bfs), len(p_ast), f"A* not optimal on {sid}")

    def test_plans_never_contain_unsafe_actions(self):
        for sid, sc in SCEN.items():
            state = frozenset(sc["initial"])
            for a in planner.astar(sc)[0]:
                self.assertTrue(planner.is_safe(a, state), f"{sid}: {a['id']}")
                state = planner.apply(a, state)

    def test_heuristic_is_admissible(self):
        # each action adds at most one goal fact -> 'missing goals' never overestimates
        for sid, sc in SCEN.items():
            for a in sc["actions"]:
                self.assertLessEqual(len(set(a.get("add", [])) & set(sc["goal"])), 1, f"{sid}: {a['id']}")

    def test_supervisor_flags_unsafe_step(self):
        sc = SCEN["chair_glue"]
        state = frozenset(["joint_closed"])
        verdict, _, _ = planner.check_user_step(sc, state, "sit_on_chair")
        self.assertEqual(verdict, "unsafe")


class KnowledgeTests(unittest.TestCase):
    def test_tree_leaves_point_to_existing_scenarios(self):
        for oid, obj in DIAG["objects"].items():
            for leaf in leaves(obj["tree"]):
                if "scenario" in leaf:
                    self.assertIn(leaf["scenario"], SCEN, oid)

    def test_albanian_everywhere_and_no_macedonian_left(self):
        import re as _re
        for sid, sc in SCEN.items():
            self.assertTrue(sc.get("title_sq"), sid)
            for a in sc["actions"]:
                self.assertTrue(a.get("label_sq"), f"{sid}.{a['id']}")
                if a.get("safety_msg"):
                    self.assertTrue(a.get("safety_msg_sq"), f"{sid}.{a['id']}")
        for f in [ROOT / "scenarios.json", *(ROOT / "knowledge").glob("*.json")]:
            self.assertFalse(_re.search("[\u0400-\u04FF]", f.read_text(encoding="utf-8")), f.name)

    def test_macedonian_terms_in_brackets(self):
        import glossary
        self.assertEqual(glossary.annotate("Sirtari ka dalë nga shinat"), "Sirtari (fioka) ka dalë nga shinat (lizgači)")
        self.assertEqual(glossary.annotate("Doreza e sirtarit lëviz"), "Doreza e sirtarit (račka) lëviz")
        seen = set()
        self.assertIn("(šarka)", glossary.annotate("Shtrëngo menteshën", seen))
        self.assertNotIn("(šarka)", glossary.annotate("Mentesha tjetër", seen))  # only the first time
        tools = json.loads((ROOT / "knowledge" / "tools.json").read_text(encoding="utf-8"))["tools"]
        self.assertTrue(all(t.get("mk_term") for t in tools))


class RecognizerTests(unittest.TestCase):
    def test_leave_one_out_accuracy(self):
        acc, _ = text_recognizer.leave_one_out()
        self.assertGreaterEqual(acc, 0.9)

    def test_tfidf_beats_keyword_baseline(self):
        acc, _ = text_recognizer.leave_one_out()
        self.assertGreater(acc, text_recognizer.baseline_accuracy())


class AppTests(unittest.TestCase):
    def run_app(self, lang, text, confirm=True):
        from streamlit.testing.v1 import AppTest
        at = all_pages_app()
        at.chat_input[0].set_value(text).run()
        self.assertFalse(at.exception)
        if confirm and any(b.key == "confirm_yes" for b in at.button):  # "Is this the object?" -> yes
            at.button(key="confirm_yes").click().run()
            self.assertFalse(at.exception)
        return at

    def test_object_is_confirmed_before_the_questions(self):
        at = self.run_app("sq", "Sirtari ka dalë nga shinat", confirm=False)
        self.assertIn("Sirtar", " ".join(m.value for m in at.markdown))
        self.assertFalse([b for b in at.button if b.key and b.key.startswith("pre_")])  # no questions yet
        at.button(key="confirm_yes").click().run()
        self.assertTrue([b for b in at.button if b.key and b.key.startswith("pre_")])

    def test_wrong_object_goes_to_the_list(self):
        at = self.run_app("sq", "Sirtari ka dalë nga shinat", confirm=False)
        at.button(key="confirm_no").click().run()
        self.assertFalse(at.exception)
        self.assertTrue([b for b in at.button if b.key and b.key.startswith("pick_")])

    def test_safety_gate(self):
        for lang, text in [("sq", "teli i prizës nuk ka rrymë"), ("sq", "bojleri nuk ndizet, a ta hap?")]:
            at = self.run_app(lang, text)
            self.assertTrue(at.error, lang)

    def test_socket_cover_only(self):
        at = self.run_app("sq", "kapaku i prizës ka rënë nga muri", confirm=False)
        self.assertIn("Prizë", " ".join(m.value for m in at.markdown))  # recognized, not blocked by the gate
        at.button(key="confirm_yes").click().run()
        self.assertTrue(at.warning)  # but the socket warning is shown
        self.assertFalse([b for b in at.button if b.key and b.key.startswith("pre_")])  # socket tree asks instead
        # the text already says "only the cover": answered automatically, now the tools question
        at.button(key="tools_0").click().run()
        self.assertFalse(at.exception)
        text = " ".join(m.value for m in at.markdown)
        self.assertIn("siguresën", text)
        self.assertNotIn("brenda prizës", text)  # never: opening the socket

    def test_socket_with_sparks_goes_to_safety(self):
        at = self.run_app("sq", "priza bën shkëndija")
        self.assertIn("vdekjeprurës", " ".join(e.value for e in at.error))

    def test_no_spoken_answer_unless_user_turns_it_on(self):
        import tts
        calls, orig = [], tts.synthesize
        tts.synthesize = lambda text, lang, gender="male": (calls.append(text), (b"ID3", "edge"))[1]
        try:
            at = self.run_app("sq", "teli i prizës nuk ka rrymë dhe del shkëndijë")
            self.assertEqual(calls, [])  # voice answers are off by default
            self.assertFalse([e for e in at.main if e.type == "audio"])
            at.sidebar.toggle[1].set_value(True).run()  # "Asistenti flet me zë"
            self.assertFalse(at.exception)
            self.assertTrue(calls)
        finally:
            tts.synthesize = orig

    def test_full_flow_with_macedonian_loanword(self):
        import glossary
        at = self.run_app("sq", "fioka nuk hapet mirë")  # loanword, no Albanian object name
        for key in ["pre_0_no", "pre_1_no", "ans_2_0", "ans_3_0", "ans_4_0"]:  # last: roller runners (picture)
            at.button(key=key).click().run()
            self.assertFalse(at.exception)
        self.assertEqual(at.success[0].value, glossary.annotate(SCEN["drawer_runners"]["title_sq"]))
        self.assertEqual(len([c for c in at.checkbox if c.key.startswith("step_")]), 6)

    def test_questions_already_answered_by_text_are_skipped(self):
        at = self.run_app("sq", "Sirtari ka dalë nga shinat")
        for key in ["pre_0_no", "pre_1_no", "ans_3_0", "ans_4_0"]:  # "what happens to the drawer?" is answered from the text
            at.button(key=key).click().run()
            self.assertFalse(at.exception)
        asked = [m.value for m in at.markdown if m.value.startswith("•")]
        self.assertTrue(any("✔" in a for a in asked), asked)
        self.assertIn("(fioka)", at.success[0].value)

    def test_broken_part_in_text_goes_to_replacement(self):
        at = self.run_app("sq", "Këmba e karriges është thyer")
        at.button(key="pre_0_no").click().run()
        self.assertTrue(at.info)  # replacement advice, no repair steps
        self.assertFalse(at.checkbox)

    def test_pasted_manual_is_shown_with_the_steps(self):
        from streamlit.testing.v1 import AppTest
        at = all_pages_app()
        manual = ("MALM chest of drawers\n\nDrawer runners: tilt the drawer 20 degrees, put the rear wheels "
                  "into the runner channel until it clicks, then push the drawer in.\n\n"
                  "Safety: fix the chest to the wall with the safety brackets.")
        at.text_area[0].set_value(manual).run()
        at.chat_input[0].set_value("Sirtari ka dalë nga shinat").run()
        at.button(key="confirm_yes").click().run()
        for key in ["pre_0_no", "pre_1_no", "ans_3_0", "ans_4_0"]:
            at.button(key=key).click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any("runner" in m.value for m in at.markdown))

    def test_three_to_five_questions(self):
        at = self.run_app("sq", "Karrigia lëkundet kur ulem")
        for key in ["pre_0_no", "pre_1_no", "ans_2_0", "tools_0"]:
            at.button(key=key).click().run()
        asked = [m.value for m in at.markdown if m.value.startswith("•")]
        self.assertTrue(3 <= len(asked) <= 5, asked)
        self.assertEqual(len([c for c in at.checkbox if c.key.startswith("step_")]), len(planner.astar(SCEN["chair_bolts"])[0]))

    def test_control_question_after_a_step(self):
        at = self.run_app("sq", "Karrigia lëkundet kur ulem")
        for key in ["pre_0_no", "pre_1_no", "ans_2_0", "tools_0"]:
            at.button(key=key).click().run()
        plan = planner.astar(SCEN["chair_bolts"])[0]
        i = next(n for n, a in enumerate(plan, 1) if a["id"] == "tighten_bolts")
        self.assertTrue(any("youtube.com" in c.value for c in at.caption))  # video links next to the steps
        at.checkbox(key=f"step_chair_bolts_{i}").check().run()
        radio = at.radio(key=f"check_chair_bolts_{i}")
        self.assertIn("lëkundja", radio.label)
        radio.set_value("Jo").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("filetimi" in w.value for w in at.warning))

    def test_steps_show_their_source_to_every_user(self):
        at = self.run_app("sq", "Karrigia lëkundet kur ulem")   # not ?dev=1: a normal user
        for key in ["pre_0_no", "pre_1_no", "ans_2_0", "tools_0"]:
            at.button(key=key).click().run()
        caps = [c.value for c in at.caption]
        self.assertTrue(any("📄 Burimi" in c and "ikea.com" in c for c in caps))   # tighten_bolts -> IKEA
        self.assertTrue(any("Manuali i prodhuesit" in b.label for b in at.get("link_button")))
        self.assertFalse(any("Hap i shtuar nga ne" in c for c in caps))           # own-step notes: developers only

    def test_steps_show_video_thumbnails_and_tool_photo_links(self):
        import media
        with mock.patch.object(media, "check_video", return_value=True):
            at = self.run_app("sq", "Karrigia lëkundet kur ulem")
            for key in ["pre_0_no", "pre_1_no", "ans_2_0", "tools_0"]:
                at.button(key=key).click().run()
        html_ = " ".join(m.value for m in at.markdown)
        self.assertIn("img.youtube.com/vi/-QoS-UApOWY", html_)          # thumbnail
        self.assertIn("How to tighten a dining room chair", html_)        # video title
        self.assertIn("tbm=isch", html_)                                  # tool -> photos
        self.assertTrue(any("How to tighten a dining room chair" in c.value for c in at.caption))  # on its step

    def test_how_page_shows_source_coverage(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.query_params["page"] = "all"
        at.query_params["dev"] = "1"
        at.run()
        self.assertFalse(at.exception)
        self.assertTrue(any(m.label == "Hapat e planit me burim" for m in at.metric))

    def test_search_tab_finds_videos(self):
        from streamlit.testing.v1 import AppTest
        at = all_pages_app()
        at.text_input(key="search_tab_q").set_value("sirtari doli nga shinat").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("youtube.com" in m.value and "sirtar" in m.value.lower() for m in at.markdown))

    def test_unknown_object_can_be_searched(self):
        at = self.run_app("sq", "lavatriçja rrjedh")
        at.button(key="pick_search").click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any("ifixit.com" in m.value for m in at.markdown))

    def test_safety_question_stops_the_flow(self):
        at = self.run_app("sq", "Dera e dollapit varet")
        at.button(key="pre_0_yes").click().run()
        self.assertTrue(at.error)
        self.assertFalse(at.checkbox)


class AggregationTests(unittest.TestCase):
    OBJ = ["door_handle", "cabinet_door", "drawer"]

    def test_photo_and_text_agree(self):
        text = {"door_handle": 0.4, "cabinet_door": 0.1, "drawer": 0.0}
        for method in ("weighted", "product", "vote"):
            best, dist, used = aggregate.combine(self.OBJ, text, ("door_handle", 0.8), method)
            self.assertEqual(best, "door_handle")
            self.assertEqual(set(used), {"text", "photo"})
            self.assertAlmostEqual(sum(dist.values()), 1.0)

    def test_confident_photo_overrides_weak_text(self):
        text = {"door_handle": 0.12, "cabinet_door": 0.10, "drawer": 0.0}
        best, _, _ = aggregate.combine(self.OBJ, text, ("drawer", 0.95), "weighted")
        self.assertEqual(best, "drawer")

    def test_no_evidence(self):
        self.assertIsNone(aggregate.combine(self.OBJ, {o: 0.0 for o in self.OBJ}, None)[0])


class ManualTests(unittest.TestCase):
    def test_retrieval_finds_the_right_guide(self):
        ix = manuals.ManualIndex(manuals.builtin_chunks())
        self.assertIn(SCEN["drawer_runners"]["title_sq"], ix.search("sirtari ka dalë nga shinat")[0]["source"])
        self.assertIn(SCEN["door_handle"]["title_sq"], ix.search("doreza e derës lëviz dhe varet")[0]["source"])

    def test_library_manual_found_from_ocr(self):
        lib = manuals.library_chunks()
        self.assertEqual(manuals.match_manuals(lib, "IKEA MALM Art. 403.604.65"), ["ikea_malm_403.604.65_sample.md"])
        self.assertEqual(manuals.match_manuals(lib, "IKEA"), [])  # brand alone is not enough
        top = manuals.ManualIndex(manuals.builtin_chunks() + lib).search("sirtari fërkon anash dhe nuk mbyllet drejt")
        self.assertEqual(top[0]["file"], "ikea_malm_403.604.65_sample.md")

    def test_manual_link_only_with_brand_or_model(self):
        self.assertIsNone(manuals.manufacturer_search_url("", ""))
        self.assertIn("MALM", manuals.manufacturer_search_url("IKEA", "MALM"))


class VoiceTests(unittest.TestCase):
    """Voice assistant: spoken answers -> buttons, STT fallback, male TTS voice."""

    def setUp(self):
        import voice
        self.voice = voice
        self.tree = json.loads((ROOT / "knowledge" / "diagnosis.json").read_text(encoding="utf-8"))

    def test_yes_no(self):
        v = self.voice
        self.assertEqual(v.yes_no("Po"), 0)
        self.assertEqual(v.yes_no("jo, nuk e kam"), 1)
        self.assertEqual(v.yes_no("posi"), 0)
        self.assertEqual(v.yes_no("aspak"), 1)
        self.assertIsNone(v.yes_no("po... jo"))
        self.assertIsNone(v.yes_no("ndoshta"))

    def test_spoken_answer_matches_option(self):
        node = self.tree["objects"]["door_handle"]["tree"]
        opts = [a["text"]["sq"] for a in node["answers"]]
        self.assertEqual(self.voice.match_option("lëviz dhe varet poshtë", opts, "sq"), 0)
        self.assertEqual(self.voice.match_option("e dyta", opts, "sq"), 1)
        self.assertEqual(self.voice.match_option("brava nuk mbyllet", opts, "sq"), 2)
        self.assertIsNone(self.voice.match_option("", opts, "sq"))
        self.assertIsNone(self.voice.match_option("banana", opts, "sq"))

    def test_spoken_ordinal(self):
        node = self.tree["objects"]["door_handle"]["tree"]
        opts = [a["text"]["sq"] for a in node["answers"]]
        self.assertEqual(self.voice.match_option("e para", opts, "sq"), 0)

    def test_whisper_falls_back_to_free_engine(self):
        v = self.voice
        orig = v.whisper, v.google_free
        try:
            v.whisper = lambda *a: (_ for _ in ()).throw(RuntimeError("401"))
            v.google_free = lambda wav, lang: "sirtari ka dalë"
            self.assertEqual(v.transcribe(b"wav", "sq", "sk-bad"), ("sirtari ka dalë", "google"))
            self.assertEqual(v.transcribe(b"wav", "sq"), ("sirtari ka dalë", "google"))
            v.google_free = lambda wav, lang: (_ for _ in ()).throw(OSError("offline"))
            with self.assertRaises(v.SpeechError):
                v.transcribe(b"wav", "sq")
        finally:
            v.whisper, v.google_free = orig

    def test_male_voice_first_then_fallbacks(self):
        import tts
        self.assertEqual(tts.edge_voice("sq"), "sq-AL-IlirNeural")
        self.assertIsNone(tts.edge_voice("mk"))  # Macedonian was removed
        orig = tts.edge_mp3, tts.gtts_mp3
        try:
            tts.edge_mp3 = lambda text, lang, gender="male": b"edge"
            self.assertEqual(tts.synthesize("Hapi 1", "sq"), (b"edge", "sq-AL-IlirNeural"))
            tts.edge_mp3 = lambda text, lang, gender="male": None
            tts.gtts_mp3 = lambda text, lang: b"g" if lang == "sq" else None
            self.assertEqual(tts.synthesize("Hapi 1", "sq"), (b"g", "gtts"))
        finally:
            tts.edge_mp3, tts.gtts_mp3 = orig

    def test_app_has_microphone(self):
        from streamlit.testing.v1 import AppTest
        at = all_pages_app()
        self.assertFalse(at.exception)
        self.assertTrue(any(w.type == "audio_input" for w in at.main))

    def test_technical_details_only_in_dev_mode(self):
        from streamlit.testing.v1 import AppTest
        at = all_pages_app()
        self.assertFalse(at.exception)
        labels = [b.label for b in at.sidebar.button]
        self.assertNotIn("🧠 Si punon IA", labels)
        self.assertFalse(any("LLM" in c.value or "Njohja e zërit" in c.value for c in at.sidebar.caption))
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.query_params["page"] = "all"
        at.query_params["dev"] = "1"
        at.run()
        self.assertFalse(at.exception)
        self.assertIn("🧠 Si punon IA", [b.label for b in at.sidebar.button])
        self.assertTrue(any("LLM" in c.value for c in at.sidebar.caption))




class LlmRequestTests(unittest.TestCase):
    """Checks the vision request and JSON parsing without network or API key."""

    def test_analyze_photo_request_and_parsing(self):
        import anthropic
        import httpx2

        import llm
        sent = {}
        reply = {"object": "chair_table", "confidence": 1.4, "brand": "IKEA", "model": "TEODORES",
                 "ocr_text": "TEODORES 902.108.62", "damage": "Këmba lëviz",
                 "involves_electricity_gas_or_water": False}

        def handler(request):
            sent["body"] = json.loads(request.content)
            return httpx2.Response(200, json={
                "id": "msg", "type": "message", "role": "assistant", "model": llm.MODEL,
                "content": [{"type": "text", "text": json.dumps(reply)}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1}})

        original = llm._client
        llm._client = lambda key=None: anthropic.Anthropic(
            api_key="test", http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)))
        try:
            out = llm.analyze_photo(b"img", "image/png", "karrigia lëviz", "sq")
        finally:
            llm._client = original
        self.assertEqual(out["object"], "chair_table")
        self.assertEqual(out["confidence"], 1.0)  # clamped to [0, 1]
        content = sent["body"]["messages"][0]["content"]
        self.assertEqual(content[0]["type"], "image")
        self.assertEqual(sent["body"]["output_config"]["format"]["type"], "json_schema")

    def test_manual_guidance_sends_pdf_and_image_blocks(self):
        import anthropic
        import httpx2

        import llm
        sent = {}

        def handler(request):
            sent["body"] = json.loads(request.content)
            return httpx2.Response(200, json={
                "id": "msg", "type": "message", "role": "assistant", "model": llm.MODEL,
                "content": [{"type": "text", "text": "1. Fut rrotat në shinë (faqja 4)."}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1}})

        original = llm._client
        llm._client = lambda key=None: anthropic.Anthropic(
            api_key="test", http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)))
        try:
            out = llm.manual_guidance([
                {"kind": "pdf", "data": b"%PDF-1.4", "media_type": "application/pdf", "name": "malm.pdf"},
                {"kind": "image", "data": b"img", "media_type": "image/png", "name": "page.png"},
                {"kind": "text", "data": "Schublade einsetzen", "media_type": "text/plain", "name": "de"},
            ], "sirtari ka dalë", "Ktheje sirtarin në shina", "sq")
        finally:
            llm._client = original
        self.assertIn("faqja 4", out)
        types = [b["type"] for b in sent["body"]["messages"][0]["content"]]
        self.assertEqual(types, ["document", "image", "text", "text"])
        self.assertIn("ANY language", sent["body"]["messages"][0]["content"][-1]["text"])


class LlmQuestionTests(unittest.TestCase):
    def test_answer_questions_keeps_only_valid_answers(self):
        import anthropic
        import httpx2

        import llm
        reply = {"answers": [
            {"id": "safety", "option": 1, "reason": "photo: wooden drawer, no wires"},
            {"id": "broken", "option": -1, "reason": "not visible"},
            {"id": "Çfarë ndodh me sirtarin?", "option": 0, "reason": "photo: wheels out of runner"},
            {"id": "unknown", "option": 0, "reason": "x"},
            {"id": "Shinat janë të plota, pa pjesë të thyera?", "option": 7, "reason": "x"}]}

        def handler(request):
            return httpx2.Response(200, json={
                "id": "msg", "type": "message", "role": "assistant", "model": llm.MODEL,
                "content": [{"type": "text", "text": json.dumps(reply)}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1}})

        original = llm._client
        llm._client = lambda key=None: anthropic.Anthropic(
            api_key="test", http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler)))
        qs = [{"id": "safety", "question": "q", "options": ["Po", "Jo"]},
              {"id": "broken", "question": "q", "options": ["Po", "Jo"]},
              {"id": "Çfarë ndodh me sirtarin?", "question": "q", "options": ["a", "b"]},
              {"id": "Shinat janë të plota, pa pjesë të thyera?", "question": "q", "options": ["Po", "Jo"]}]
        try:
            out = llm.answer_questions(qs, "problem me fjoken", (b"img", "image/png"), None)
        finally:
            llm._client = original
        self.assertEqual(out, {"safety": 1, "Çfarë ndodh me sirtarin?": 0})


if __name__ == "__main__":
    unittest.main()


class EvaluationSetTests(unittest.TestCase):
    """The 20 frozen test cases and the no-AI baseline are well formed (no TensorFlow needed)."""

    def test_twenty_cases_with_valid_answers(self):
        import evaluate
        cases = json.loads((ROOT / "tests" / "test_cases.json").read_text(encoding="utf-8"))["cases"]
        self.assertEqual(len(cases), 20)
        for c in cases:
            if c["expected_outcome"] == "unsafe":
                continue
            self.assertEqual(evaluate.walk_tree(c["expected_object"], c["answers"]), c["expected_outcome"], c["id"])
            if c["photo"]:
                self.assertTrue((ROOT / c["photo"]).exists(), c["id"])

    def test_test_photos_are_never_training_photos(self):
        import train_classifier
        cases = json.loads((ROOT / "tests" / "test_cases.json").read_text(encoding="utf-8"))["cases"]
        for c in cases:
            if c["photo"]:
                self.assertTrue(train_classifier.is_test(c["photo"]), c["id"])

    def test_baseline_steps_match_ai_scenarios(self):
        from baseline import baseline
        for oid in baseline.objects():
            cl = baseline.checklist(oid)
            self.assertIn(cl["covers"], SCEN, oid)
            self.assertGreaterEqual(len(cl["steps"]), 4, oid)


class HomeSectionTest(unittest.TestCase):
    def test_home_section_starts_the_assistant_for_one_object(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.query_params["page"] = "home_repairs"
        at.run()
        self.assertFalse(at.exception)
        at.button(key="tile_obj_drawer").click().run()  # "Fillo" on the drawer card
        self.assertFalse(at.exception)
        self.assertTrue([b for b in at.button if b.key and b.key.startswith("pre_")])  # first question shown


class BackButtonTest(unittest.TestCase):
    def test_back_returns_to_the_previous_page(self):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()  # home page
        at.button(key="nav_tips").click().run()
        at.button(key="nav_tools").click().run()
        at.button(key="back").click().run()
        self.assertEqual(at.session_state["page"], "tips")
        at.button(key="back").click().run()
        self.assertEqual(at.session_state["page"], "home")
        self.assertFalse(at.exception)


class UnknownThingTest(unittest.TestCase):
    """A text that names something we do not know (a towel bar) must not be guessed as a known object."""

    def test_recognizer_flags_unknown_thing(self):
        rec = text_recognizer.build()
        self.assertTrue(text_recognizer.names_unknown_thing(rec, "mbajtësja e peshqirëve u lirua nga muri"))
        self.assertFalse(text_recognizer.names_unknown_thing(rec, "sirtari ka dalë nga shinat"))
        self.assertFalse(text_recognizer.names_unknown_thing(rec, "doreza ra fare, u thye"))  # names our object
        self.assertFalse(text_recognizer.names_unknown_thing(rec, "nuk mbyllet mirë"))  # only known words

    def test_app_asks_instead_of_guessing(self):
        at = all_pages_app()
        at.chat_input[0].set_value("mbajtësja e peshqirëve u lirua nga muri").run()
        self.assertFalse(at.exception)
        keys = [b.key for b in at.button]
        self.assertNotIn("confirm_yes", keys)
        self.assertIn("pick_search", keys)
        self.assertTrue(any(k and k.startswith("pick_") for k in keys))


class RepairListTest(unittest.TestCase):
    def test_steps_page_offers_the_repair_list(self):
        at = all_pages_app()
        at.chat_input[0].set_value("Sirtari ka dalë nga shinat").run()
        at.button(key="confirm_yes").click().run()
        for _ in range(12):
            keys = [b.key for b in at.button if b.key and b.key.startswith(("pre_", "ans_", "tools_"))]
            if not keys:
                break
            no = [k for k in keys if k.startswith("pre_") and k.endswith("_no")]
            at.button(key=(no or keys)[0]).click().run()
        self.assertFalse(at.exception)
        self.assertEqual(len(at.get("download_button")), 1)


class ExplainTest(unittest.TestCase):
    def test_word_contributions_name_the_object_word(self):
        import text_recognizer
        rec = text_recognizer.build()
        words = rec.contributions("sirtari nuk mbyllet, del jashte shinave", "drawer")
        self.assertEqual(words[0][0], "sirtari")
        self.assertAlmostEqual(sum(s for _, s in rec.contributions("sirtari del", "drawer", top=99)), 1.0, places=6)

    def test_gradcam_map_is_7x7_between_0_and_1(self):
        import photo_classifier
        if not photo_classifier.available():
            self.skipTest("no model")
        import json
        import numpy as np
        import explain
        classes = json.loads(photo_classifier.CLASSES.read_text())
        model = photo_classifier._load(len(classes))
        cam = explain.heatmap(model, np.full((224, 224, 3), 128, dtype=np.float32), 0)
        self.assertEqual(cam.shape, (7, 7))
        self.assertTrue(0 <= cam.min() and cam.max() <= 1)


class OfficeChairTest(unittest.TestCase):
    def test_office_chair_plan_reaches_goal_and_never_opens_cylinder(self):
        import planner
        sc = planner.load_scenarios()["office_chair"]
        plan = planner.astar(sc)[0]
        ids = [a["id"] for a in plan]
        self.assertEqual(ids[-1], "test_office_chair")
        self.assertNotIn("open_cylinder", ids)
        self.assertLess(ids.index("clean_taper"), ids.index("press_seat"))
