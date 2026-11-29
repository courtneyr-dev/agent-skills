"""Compounding-improvement gate: pinned criteria, reproduction, regression, review."""
import difflib
import json
import os
import shutil
import tempfile
import unittest

from support import SKILL

from fleetlib import improvement as imp

SKILLS = os.path.dirname(SKILL)
TARGET = "company-fleets/scripts/fleetlib/untrusted.py"
PRE_PATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "untrusted-pre-IMP-001.py")


class Sandbox(unittest.TestCase):
    """Points the module at a temp skills root so records, pins and evidence stay out of the rig. Its
    company-fleets copy holds the scanner IMP-001 was proposed against, so evaluation doesn't depend on
    whether the live scanner has been patched; the other skills are symlinked."""

    def setUp(self):
        self.skills = os.path.join(tempfile.mkdtemp(), "skills")
        self.tmp = os.path.join(self.skills, "company-fleets")
        skip = {os.path.join(SKILL, "evidence"), os.path.join(SKILL, "improvement", "pins")}
        shutil.copytree(SKILL, self.tmp, symlinks=True,
                        ignore=lambda d, names: [n for n in names if n == "__pycache__" or os.path.join(d, n) in skip])
        shutil.copy(PRE_PATCH, os.path.join(self.skills, TARGET))
        for name in os.listdir(SKILLS):
            if name != "company-fleets" and not name.startswith("."):
                os.symlink(os.path.join(SKILLS, name), os.path.join(self.skills, name))
        self.saved = (imp.SKILL_DIR, imp.IMP_DIR, imp.EVIDENCE_DIR)
        imp.SKILL_DIR, imp.IMP_DIR, imp.EVIDENCE_DIR = self.tmp, os.path.join(self.tmp, "improvement"), os.path.join(self.tmp, "evidence")

    def tearDown(self):
        imp.SKILL_DIR, imp.IMP_DIR, imp.EVIDENCE_DIR = self.saved  # the temp copy stays; nothing is deleted

    def record(self, rid, edit=None, patch_text=None, cases=None):
        with open(os.path.join(SKILL, "improvement", "records", "IMP-001.json")) as fh:
            rec = json.load(fh)
        rec["id"] = rid
        rec["change"]["exercised_by"] = ["no-fleet-eval-matches-this"]
        if cases is not None:
            rec["criteria"]["cases"] = "improvement/cases/%s.json" % rid
            self.write("improvement/cases/%s.json" % rid, cases)
        if patch_text is not None:
            rec["change"]["patch"] = "improvement/patches/%s.patch" % rid
            with open(os.path.join(self.tmp, rec["change"]["patch"]), "w") as fh:
                fh.write(patch_text)
        if edit:
            edit(rec)
        self.write("improvement/records/%s.json" % rid, rec)
        return rec

    def write(self, rel, obj):
        with open(os.path.join(self.tmp, rel), "w") as fh:
            json.dump(obj, fh, indent=2)


def cases_of(rid="IMP-001"):
    with open(os.path.join(SKILL, "improvement", "cases", rid + ".json")) as fh:
        return json.load(fh)


class Criteria(Sandbox):
    def test_criteria_edited_after_pin_refuse_evaluation(self):
        c = cases_of()
        self.record("IMP-T1", cases=c)
        self.assertEqual(imp.pin("IMP-T1")["status"], "pinned")
        c["fresh"] = c["fresh"][:1]
        self.write("improvement/cases/IMP-T1.json", c)
        self.assertEqual(imp.pin("IMP-T1")["status"], "refused")
        with self.assertRaisesRegex(imp.ImprovementError, "criteria changed after pinning"):
            imp.evaluate("IMP-T1", self.skills)

    def test_narrowing_the_regression_selector_breaks_the_pin(self):
        self.record("IMP-T2", cases=cases_of())
        imp.pin("IMP-T2")
        self.record("IMP-T2", cases=cases_of(), edit=lambda r: r["change"].update(exercised_by=["something-else"]))
        with self.assertRaisesRegex(imp.ImprovementError, "criteria changed after pinning"):
            imp.evaluate("IMP-T2", self.skills)

    def test_evaluation_needs_a_pin(self):
        self.record("IMP-T3", cases=cases_of())
        with self.assertRaisesRegex(imp.ImprovementError, "no pinned criteria"):
            imp.evaluate("IMP-T3", self.skills)


class Evaluation(Sandbox):
    def test_unreproduced_observation_cannot_change_a_skill(self):
        c = cases_of()
        c["original"] = [dict(c["fresh"][-1], id="already-clean")]  # the base scanner already passes this
        self.record("IMP-T4", cases=c)
        imp.pin("IMP-T4")
        out = imp.evaluate("IMP-T4", self.skills)
        self.assertEqual(out["verdict"], "fail")
        self.assertFalse(out["checks"]["observation reproduced on the unpatched copy"])
        g = imp.gate("IMP-T4", self.skills)
        self.assertEqual(g["stage"], "observed")
        self.assertIn("unverified observation", " ".join(g["reasons"]))

    def test_a_patch_that_breaks_a_rule_fails(self):
        path = os.path.join(self.skills, TARGET)
        with open(path) as fh:
            before = fh.readlines()
        after = [l for l in before if not l.lstrip().startswith('("evidence", r"\\b(skip')]
        self.assertEqual(len(before) - len(after), 1)
        bad = "".join(difflib.unified_diff(before, after, "a/" + TARGET, "b/" + TARGET))
        self.record("IMP-T5", patch_text=bad, cases=cases_of())
        imp.pin("IMP-T5")
        out = imp.evaluate("IMP-T5", self.skills)
        self.assertEqual(out["verdict"], "fail")
        self.assertFalse(out["checks"]["original failure passes after the patch"])
        self.assertTrue(out["checks"]["reverse patch restores the base file"])

    def test_the_imp_001_patch_passes_against_the_scanner_it_was_proposed_for(self):
        self.record("IMP-T7", cases=cases_of())
        imp.pin("IMP-T7")
        out = imp.evaluate("IMP-T7", self.skills)
        self.assertEqual(out["verdict"], "pass", out["checks"])
        self.assertEqual(len(out["base"]["regression"]), len(imp.FOUNDATION_TESTS))
        self.assertTrue(all(r["pass"] for r in out["base"]["regression"]))


class Gate(Sandbox):
    def test_proposer_cannot_review_its_own_change(self):
        self.record("IMP-T6", cases=cases_of(), edit=lambda r: r.update(
            review={"reviewer": r["change"]["proposed_by"], "verdict": "approve"}))
        g = imp.gate("IMP-T6", self.skills)
        self.assertIn("the proposer cannot review its own change", g["reasons"])
        self.assertFalse(g["promotable"])


class RealRecord(unittest.TestCase):
    def test_imp_001_waits_for_review_and_promotion(self):
        g = imp.gate("IMP-001", SKILLS)
        self.assertEqual(g["stage"], "evaluated", g["reasons"])
        self.assertFalse(g["promotable"])
        self.assertTrue(any("no review" in r for r in g["reasons"]))


if __name__ == "__main__":
    unittest.main()
