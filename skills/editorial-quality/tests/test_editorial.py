import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import editorial


class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.version, self.rules = editorial.load_registry()

    def test_fixture_integrity_and_deterministic_controls(self):
        fixtures = json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))
        self.assertEqual(set(fixtures), set(self.rules))
        for rule in self.rules.values():
            with self.subTest(rule=rule["id"]):
                self.assertTrue(set(rule["fixtures"]) <= set(fixtures))
                fixture = fixtures[rule["id"]]
                self.assertTrue(fixture["trigger"])
                self.assertTrue(fixture["control"])
                if rule["method"] == "regex":
                    self.assertIn(rule["id"], {item["id"] for item in editorial.audit(fixture["trigger"], self.rules)})
                self.assertNotIn(rule["id"], {item["id"] for item in editorial.audit(fixture["control"], self.rules)})

    def test_protected_markdown_and_position(self):
        original = '\n'.join([
            '---', 'description: Experts agree', '---', '> Experts agree',
            '```text', 'Experts agree', '```', '[ref]: Experts agree',
            '`Experts agree` and “Experts agree” and "Experts agree"',
            'See https://example.org/studies%20show and [link](studies show)',
            '    Experts agree', '🧪 Élan. Experts agree.', '',
        ])
        result, = editorial.audit(original, self.rules)
        self.assertEqual((result["line"], result["column"], result["end_column"]), (12, 9, 22))
        self.assertEqual(result["passage"], "Experts agree")

    def test_multiline_protected_spans(self):
        text = 'She said, “I checked the report.\nExperts agree.”\n\nSee `preformatted\nExperts agree`.'
        self.assertEqual(editorial.audit(text, self.rules), [])
        quote = "> The host said\nExperts agree.\n\nExperts agree."
        finding, = editorial.audit(quote, self.rules)
        self.assertEqual(finding["line"], 4)

    def test_context_signals_are_not_authorship_or_semantic_verdicts(self):
        text = "It’s not a token, it’s a key. The API accepts the public key."
        result, = editorial.audit(text, self.rules)
        self.assertEqual(result["class"], "potential pattern")
        for control in ("We gon’ see what happens.", "I am agree with this result."):
            self.assertEqual(editorial.audit(control, self.rules), [])

    def test_fidelity_checks_deltas_and_requires_human_or_semantic_review(self):
        original = "Experts agree. The pilot enrolled 12 people."
        preserving = editorial.verify(original, "The pilot enrolled 12 people.", self.rules)
        changed = editorial.verify(original, "The pilot enrolled 20 people.", self.rules)
        self.assertEqual(preserving["numeric_literals"], {"removed": {}, "added": {}})
        self.assertEqual(changed["numeric_literals"], {"removed": {"12": 1}, "added": {"20": 1}})
        self.assertTrue(preserving["requires_editorial_comparison"])
        signed = editorial.verify("The mean was −5.", "The mean was +5.", self.rules)
        self.assertEqual(signed["numeric_literals"], {"removed": {"−5": 1}, "added": {"+5": 1}})

    def test_cli_audit_verify_profile_explain_and_validate(self):
        with tempfile.TemporaryDirectory() as temp:
            draft = Path(temp) / "draft.md"
            draft.write_text("Experts agree. Local evidence matters. Local evidence matters.", encoding="utf-8")
            script = ROOT / "scripts" / "editorial.py"

            def run(*args):
                return json.loads(subprocess.check_output([sys.executable, script, *args], text=True))

            self.assertTrue(run("validate")["valid"])
            self.assertEqual(len(run("audit", draft)["findings"]), 1)
            self.assertTrue(run("verify", draft, draft)["requires_editorial_comparison"])
            self.assertEqual(run("profile", "--label", "documentation", draft)["repeated_trigrams"],
                             {"local evidence matters": 2})
            self.assertEqual(run("explain", "semantic.empty_commentary")["rule"]["method"], "review")
            self.assertNotEqual(subprocess.run([sys.executable, script, "audit", "settings.json"],
                                               capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
