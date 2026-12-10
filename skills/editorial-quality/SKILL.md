---
name: editorial-quality
description: Use to audit prose, edit a draft for substance or voice, verify a revision against its sources, profile a writing corpus, explain an editorial flag, or maintain the editorial rules.
---

# Editorial quality

Ask what the text needs to do for its reader. Honor the requested edit level, genre,
author choices, protected wording, and output format. Keep clear prose, precision,
humor, regional language, and intentional repetition. Treat a phrase or count as
an editorial signal. Draw no conclusions about authorship or intent.

For private writing, use the CLI locally outside any model-connected session.
Get the owner's explicit authorization before sending private input, verbatim
findings, or corpus-derived profile output to a provider, including through a
model-connected file read or shell result. When authorization is absent, give
the local command and let the owner decide what can be shared.

- **Audit** — Read [the registry](references/registry.json). Run
  `python3 scripts/editorial.py audit DRAFT` relative to this skill directory for
  deterministic signals. Read the surrounding text before promoting a signal to a
  finding. For semantic review, use the registry's contextual rules. Return exact
  passages, line and column when available, rule IDs, class, severity, uncertainty,
  rationale, and a targeted suggestion. Audit leaves the document untouched. Report
  zero deterministic signals as "no registry signals," not "no issues," unless you
  also completed the contextual review.
- **Edit** — Audit the affected text, make the smallest changes within the request,
  then verify. Keep exact quotes, facts, qualifications, and intentional voice.
  Ask or mark a gap where the author or a source must supply missing information.
  When the request names a target score, don't split sentences or fill rubric fields
  only to clear a threshold. A field such as `counterpoint` must state the opposing
  view; if the text has none, leave the check failing and ask. Before reporting, run
  `verify ORIGINAL REVISION` and say whether sentence rhythm changed.
- **Verify** — Run `python3 scripts/editorial.py verify ORIGINAL REVISION` for signal
  deltas. Compare both drafts and available sources yourself before deciding
  whether the revision preserves their meaning. Report improvements, regressions,
  and unverified claims separately.
- **Profile** — Run `python3 scripts/editorial.py profile --label LABEL FILE ...`.
  Interpret the metrics with verified corpus provenance and genre notes. Keep
  personal rules and private corpora outside the portable skill.
- **Explain** — Describe the rule's signal, an appropriate use, and why the current
  passage does or doesn't warrant a change.
- **Grade** — Report only grades a named rubric or tool produced, and name it. Give
  your own reading as classed findings, not as a letter grade.
- **Maintain** — Edit the registry, run `python3 scripts/editorial.py validate`,
  and run `python3 -B -m unittest discover -s tests`. Add a trigger and a control
  together. Preserve stable IDs and document replacements.

Read [the review procedure](references/review.md) for editorial judgment, fidelity,
profiling, and install checks. Use existing fact-checking and specialty writing
guidance for their domain. Give the edit to one reviewer at a time. Stop after the
verification pass unless it reveals a concrete regression or the author asks for more.
