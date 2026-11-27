import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import bio_tool as bt  # noqa: E402

P = bt.load_platforms()


def codes(text, platform, facts=None):
    return {i["code"] for i in bt.lint(text, platform, P, facts)}


class Counting(unittest.TestCase):
    def test_ascii(self):
        self.assertEqual(bt.counts("hello"), {"graphemes": 5, "code_points": 5, "utf16": 5})

    def test_emoji_is_one_visible_char(self):
        c = bt.counts("hi 👋")
        self.assertEqual(c["graphemes"], 4)
        self.assertEqual(c["utf16"], 5)

    def test_zwj_family_and_skin_tone(self):
        self.assertEqual(len(bt.graphemes("👩‍💻")), 1)
        self.assertEqual(len(bt.graphemes("👍🏽")), 1)
        self.assertEqual(len(bt.graphemes("👨‍👩‍👧‍👦")), 1)

    def test_flags_pair(self):
        self.assertEqual(len(bt.graphemes("🇮🇳🇬🇧")), 2)

    def test_keycap(self):
        self.assertEqual(len(bt.graphemes("1️⃣")), 1)

    def test_indic_combining_marks(self):
        # कि = क + ि (vowel sign, Mc) -> one visible character
        self.assertEqual(len(bt.graphemes("कि")), 1)
        self.assertEqual(len(bt.graphemes("ಕನ್ನಡ")) < len("ಕನ್ನಡ"), True)

    def test_fit_states(self):
        self.assertEqual(bt.fit("a" * 160, 160), "fits")
        self.assertEqual(bt.fit("a" * 161, 160), "over")
        self.assertEqual(bt.fit("a" * 159 + "😀", 160), "borderline")


class Linting(unittest.TestCase):
    def test_clean_bio_has_no_errors(self):
        issues = bt.lint("Backend dev. I write about Postgres so you don't have to read the docs.", "x", P, "backend dev")
        self.assertEqual(bt.worst(issues), 0)

    def test_over_limit_is_error(self):
        self.assertIn("over_limit", codes("word " * 40, "x"))

    def test_tiktok_limit_is_80(self):
        self.assertIn("over_limit", codes("x" * 81, "tiktok"))
        self.assertNotIn("over_limit", codes("x" * 80, "tiktok"))

    def test_invented_number_flagged(self):
        self.assertIn("unverified_number", codes("Helped 500 founders ship.", "x", "I help founders ship apps"))

    def test_given_number_ok_with_comma(self):
        self.assertNotIn("unverified_number", codes("3,000 readers every week.", "x", "newsletter with 3000 readers"))

    def test_no_facts_means_no_number_check(self):
        self.assertNotIn("unverified_number", codes("12 years in design.", "x"))

    def test_hashtag(self):
        self.assertIn("hashtag", codes("Designer #ux", "x"))
        self.assertNotIn("hashtag", codes("Designer #ux", "mastodon"))

    def test_hashtag_never_is_error(self):
        issues = bt.lint("Sam #design", "x_name", P)
        self.assertEqual([i["severity"] for i in issues if i["code"] == "hashtag"], ["error"])

    def test_line_break_not_allowed_on_linkedin_headline(self):
        self.assertIn("line_break", codes("Designer\nWriter", "linkedin_headline"))
        self.assertNotIn("line_break", codes("Designer\nWriter", "instagram"))

    def test_cliches(self):
        self.assertIn("cliche", codes("Passionate about design. Coffee addict.", "x"))
        self.assertNotIn("cliche", codes("I tour a lot", "x"))  # 'journey' not matched inside words

    def test_cliche_word_boundary(self):
        self.assertNotIn("cliche", codes("Elevated railway photographer", "x"))

    def test_url_in_bio_with_link_field(self):
        self.assertIn("url", codes("Read more at example.com", "x"))
        self.assertNotIn("url", codes("Read more at example.com", "youtube"))

    def test_emoji_overload(self):
        self.assertIn("emoji", codes("Dev 🚀🔥💯✨", "x"))

    def test_caps(self):
        self.assertIn("caps", codes("BEST DESIGNER EVER", "x"))

    def test_empty(self):
        self.assertEqual(bt.worst(bt.lint("   ", "x", P)), 2)

    def test_unknown_platform(self):
        with self.assertRaises(KeyError):
            bt.lint("hi", "myspace", P)

    def test_every_platform_has_fields(self):
        for pid, p in P.items():
            for k in ("label", "limit", "confidence", "hashtags", "line_breaks", "style"):
                self.assertIn(k, p, pid)


class Pack(unittest.TestCase):
    DATA = {
        "name": "Priya <Nair>",
        "vibe": "Casual",
        "facts": "UX designer, 6 years, fintech",
        "bios": [
            {"platform": "x", "variants": [
                {"angle": "Outcome", "text": "Fintech apps people actually understand. UX designer, 6 years."},
                {"angle": "Identity", "text": "UX designer for 10 years."},
            ]},
            {"platform": "tiktok", "variants": ["Fintech UX, explained simply."]},
        ],
    }

    def test_build_and_levels(self):
        pk = bt.build_pack(self.DATA, P)
        rows = pk["sections"][0]["rows"]
        self.assertEqual(rows[0]["level"], 0)
        self.assertEqual(rows[1]["level"], 2)  # 10 not in facts
        self.assertEqual(pk["sections"][1]["rows"][0]["angle"], "")

    def test_markdown(self):
        md = bt.render_markdown(bt.build_pack(self.DATA, P))
        self.assertIn("## X (Twitter) bio (limit 160)", md)
        self.assertIn("OK", md)
        self.assertIn("not in the facts", md)

    def test_html_escapes_and_has_dark_mode(self):
        h = bt.render_html(bt.build_pack(self.DATA, P))
        self.assertIn("Priya &lt;Nair&gt;", h)
        self.assertNotIn("<Nair>", h)
        self.assertIn("prefers-color-scheme:dark", h)
        self.assertIn("<title>Bio Preview</title>", h)

    def test_cli_pack_exit_code_and_html(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "b.json")
            out = os.path.join(d, "p.html")
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(self.DATA, fh)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = bt.main(["pack", f, "--html", out])
            self.assertEqual(code, 2)
            self.assertTrue(os.path.exists(out))

    def test_cli_check_ok(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = bt.main(["check", "--platform", "github", "Building small CLI tools in Rust."])
        self.assertEqual(code, 0)
        self.assertIn("OK", buf.getvalue())

    def test_cli_unknown_platform(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(bt.main(["check", "--platform", "myspace", "hi"]), 2)


class GuideExamples(unittest.TestCase):
    """The examples in the writing guide must pass the skill's own checks."""

    def test_examples_clean(self):
        examples = [
            ("x", "I write about databases so you don't have to read the docs. Go + Postgres."),
            ("x", "Backend dev. I speak fluent Go and broken SQL."),
            ("x", "My idea of a fun Friday is reading a slow query plan. Writing about databases, mostly Postgres."),
            ("instagram", "Kannada for kids, made fun 🌼\n200 students learning online\nFree trial class ↓"),
            ("instagram", "Mom of twins, so I know short attention spans\nKannada classes kids actually enjoy\nBook a free class ↓"),
        ]
        facts = "teach Kannada to kids online, 4 years, about 200 students, mom of twins; backend dev, Go and Postgres"
        for pid, text in examples:
            self.assertEqual(bt.worst(bt.lint(text, pid, P, facts)), 0, text)


if __name__ == "__main__":
    unittest.main()
