"""Boundary tests for the real tokenizer and the project's hard/review gates."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from skill_limits import inspect_skill, tokenizer

spec = importlib.util.spec_from_file_location("check_skills", SCRIPTS / "check-skills.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def sample(description="x", body="Read the source.\n", extra="", newline="\n"):
    text = f"---\nname: sample\ndescription: \"{description}\"\n{extra}---\n{body}"
    return text if newline == "\n" else text.replace("\n", newline)


class SkillLimits(unittest.TestCase):
    def measure(self, **kwargs):
        return inspect_skill(sample(**kwargs), "sample")[1]

    def test_description_hard_boundary_unicode(self):
        for n in (1024, 1025):
            r = self.measure(description="ą" * n)
            self.assertEqual(r["description_chars"], n)
            self.assertEqual(bool(r["hard_failures"]), n > 1024)

    def test_description_review_boundaries(self):
        for n in (150, 151, 250, 251):
            with self.subTest(n=n):
                r = self.measure(description="x" * n)
                self.assertFalse(r["hard_failures"])
                self.assertEqual(bool(r["review"]), n > 150)

    def test_body_line_hard_boundary(self):
        for n in (500, 501):
            r = self.measure(body="a\n" * n)
            self.assertEqual(r["body_lines"], n)
            self.assertEqual(bool(r["hard_failures"]), n > 500)

    def test_body_line_review_boundary(self):
        for n in (150, 151):
            r = self.measure(body="a\n" * n)
            self.assertEqual(r["body_lines"], n)
            self.assertFalse(r["hard_failures"])
            self.assertEqual(bool(r["review"]), n > 150)

    def test_body_token_hard_boundary_real_encoder(self):
        for n in (5000, 5001):
            # In o200k_base this sequence is exactly n repetitions of one token.
            body = " a" * n
            self.assertEqual(len(tokenizer().encode_ordinary(body)), n)
            r = self.measure(body=body)
            self.assertEqual(r["body_tokens"], n)
            self.assertEqual(bool(r["hard_failures"]), n > 5000)

    def test_frontmatter_is_not_body(self):
        body = "Przeczytaj źródło.\n"
        extra = "metadata:\n  long_note: |\n" + "    abc" + (" abc" * 7999) + "\n" + "    x\n" * 510
        r = self.measure(body=body, extra=extra)
        self.assertEqual(r["body_lines"], 1)
        self.assertEqual(r["body_chars"], len(body))
        self.assertEqual(r["body_tokens"], len(tokenizer().encode_ordinary(body)))
        self.assertFalse(r["hard_failures"])
        self.assertFalse(r["review"])

    def test_folded_description(self):
        text = "---\nname: sample\ndescription: >-\n  ab\n  cd\n---\nBody"
        r = inspect_skill(text, "sample")[1]
        self.assertEqual(r["description_chars"], len("ab cd"))
        self.assertEqual(r["body_chars"], 4)
        self.assertEqual(r["body_lines"], 1)

    def test_crlf_and_blank_lines(self):
        body = "\nA\n\nB\n"
        r = self.measure(body=body, newline="\r\n")
        self.assertEqual(r["body_chars"], len(body.replace("\n", "\r\n")))
        self.assertEqual(r["body_lines"], 4)

    def test_body_delimiter_and_literal_special_tokens(self):
        body = "First\n---\n<|endoftext|>\n"
        r = self.measure(body=body)
        self.assertEqual(r["body_chars"], len(body))
        self.assertEqual(r["body_tokens"], len(tokenizer().encode_ordinary(body)))

    def test_empty_body_and_wrong_name_fail(self):
        self.assertTrue(self.measure(body="\n")["hard_failures"])
        self.assertTrue(inspect_skill(sample(), "other")[1]["hard_failures"])

    def test_checker_warnings_do_not_fail_but_hardgate_does(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            skill = root / "plugins/example/skills/sample"
            skill.mkdir(parents=True)
            (skill / "LOG.md").write_text("Log\n", encoding="utf-8")
            (skill / "agents").mkdir()
            (skill / "agents/openai.yaml").write_text("interface:\n  display_name: Sample\n  short_description: Sample\n  default_prompt: Run sample\n", encoding="utf-8")
            (root / "references").mkdir()
            (root / "references/format-pluginu-funkcyjnego.md").touch()
            for desc, expected in (("x" * 251, 0), ("x" * 1025, 1)):
                (skill / "SKILL.md").write_text(sample(description=desc, body="a\n" * 151), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(checker.main(root), expected)
                self.assertIn("DO WERYFIKACJI", out.getvalue())
                self.assertIn("SKILL_METRICS", out.getvalue())

    def test_all_marketplace_skills_have_agent_metadata(self):
        for skill in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            with self.subTest(skill=skill):
                self.assertTrue((skill.parent / "agents/openai.yaml").is_file())

    def test_ocr_single_skill_identity(self):
        plugin = ROOT / "plugins/ocr-konwerter"
        self.assertEqual([p.parent.name for p in (plugin / "skills").glob("*/SKILL.md")], ["ocr-konwerter"])

    def test_portable_release_validator_matches_canonical(self):
        portable = ROOT / "plugins/ocr-konwerter/tools/skill_limits.py"
        self.assertEqual(portable.read_bytes(), (SCRIPTS / "skill_limits.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
