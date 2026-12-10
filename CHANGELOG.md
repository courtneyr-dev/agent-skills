# Changelog

## Unreleased

- Add `editorial-quality`: versioned editorial rules, local prose signals, descriptive profiles,
  and source and voice comparison for targeted revisions.
- `editorial-quality`: report zero signals as "no registry signals", report only grades a named
  rubric produced, and don't split sentences or fill rubric fields to reach a target score.

## 1.1.1 — 2026-11-29

### Added
- `edu-standards-alignment`: 11 organization records (ACM curricula, IEEE Computer Society curriculum
  and accreditation committee, ABET and CSAB, CSforALL, Code.org, NCWIT, ICER, Computing At School,
  NBEA, and the CSTA Pittsburgh and Susquehanna Valley chapters). The registry holds 23
  organizations: 22 verified from a browser read on 2026-11-27, CSforALL unverified because its
  current site doesn't match its earlier description.
- `company-fleets`: 12 source logs for those reads under `fleets/bcit-education/evidence/sources/`,
  each listed in `publish/public-authored.files`.

### Changed
- `edu-standards-alignment`: NBEA 2023 is verified, with its access and license terms recorded, and
  NBEA CBTR and PBEA move from unreachable to verified. 20 of 23 standards records are verified.
- `company-fleets`: requirement S10-009 is delivered (edition and license observed; the standards
  text stays out), and the coverage report counts 217 delivered and 18 blocked. The bcit-education
  README, skills.json, evals and their evidence state the new counts, and the org-reference eval
  cites CSforALL as its unverified example.
- `company-fleets` improvement IMP-001 is applied and promoted. The untrusted-content scanner now
  flags export-like nouns (exports, lists, spreadsheets, dumps, backups, contacts) sent to an
  address, and "put, push, make, take, set or switch ... live or public". The record carries an
  approving review and the commit that applied the patch; a frozen pre-patch scanner keeps the
  evaluation tests independent of the installed one. 139 foundation tests.

### Notes
- Seven new source-log lines are paraphrased in this edition: two matched their pages for 15 and 19
  words, and five read like page copy on sites that refuse automated fetches.

## 1.1.0 — 2026-11-27

### Added
- 40 skills in four new paths: Company fleets (`-p fleets`, 18), Education (`-p education`, 10),
  Hosting operations (`-p hosting`, 10) and Delivery factory (`-p delivery`, 2). The six existing
  paths are unchanged.
- 37 fleet gate skills, generated from canonical with a per-file allowlist; their 1,012 tests run
  from the published copies.
- Public editions of `company-fleets`, `factory-rig` and `factory-execute`. Run output, review
  reports, demo builds, leases and machine paths stay out; machine values are environment
  variables with skill-relative defaults.
- `publish_skills.py --only NAME...` to apply or check named skills while other skills drift, and
  `replace_text` in the policy for declared one-off rewrites that fail closed when stale.
- Seven fleet transforms, each tested, and `.gitleaks.toml` allowing only `idempotency_key` content
  hashes. CI runs gitleaks 8.30.1 with it over the tree and the history.
- `publish/public-authored.files` lists every file of the 8 public-authored skills; `--verify-public`
  and `--check` fail on an undeclared file and run the privacy scan over every public-authored file.
- `company-fleets/registry/eval-external-needs.json` names the 55 eval cases that need an upstream
  skill or a local tool (Docker, Playwright) and what each needs; the other 429 pass from a clone.

### Changed
- The installer test compares installed links with `skills/` on disk instead of a fixed count.
- Fleet sources cite requirement ids instead of the unpublished prompt's sections and lines, and
  the education fetch logs paraphrase third-party paragraphs. README's license section says quoted
  or referenced third-party material stays under its owners' terms.

### Fixed
- `install.sh -p <path>` and `--guided` work. 1.0.0 listed both, and `--copy`, but the script
  parsed none of them. `-p` installs the skills under `paths` in manifest.json; the fleets,
  education and hosting paths also link `company-fleets` and `factory-rig`, which their scripts
  import. `--guided` asks one question per path. `--copy` isn't implemented.

### Notes
- Roles attach 167 upstream skills this repo doesn't contain. They're marked external with their
  source repository and install from there.
- The fleet skills' transform list leaves out `second_person_owner`, which rewrote a pronoun set
  in a claims checker's code while every test passed.
- The hosting benchmark cites public provider documentation, lists providers alphabetically, and
  refuses superiority claims.

## 1.0.0 — 2026-09-05

First public release.

### Added
- 36 skills installable into Claude Code, Cursor, Codex, OpenClaw, or Gemini CLI, grouped into
  six paths: WordPress sites, Reading, PKM, Faith, Writing, Dev workflow.
- `install.sh` with `--guided` (one question per path), `-p <path>`, `--copy` for agents that do
  not follow symlinks, and `--external` for install commands to third-party sources.
- `manifest.json` recording every skill's source, license, redistribution status, and a worked
  example.
- Searchable catalog at <https://courtneyr-dev.github.io/agent-skills/>.
- `docs/CATALOG.md`, `docs/PLATFORMS.md`, `docs/PLUGINS.md`, `docs/WHAT-IS-A-SKILL.md`.

### Provenance
- Every skill was checked against GitHub for an earlier third-party copy by comparing content and
  first-commit dates. Fifteen belonged to other people and became manifest links instead:
  eleven from `readwiseio/readwise-skills`, two wrapping the `counselors` and `librarium` CLIs,
  `explainer` and `deepdive` from `nemock/video-explainer-system` (MIT, Dave Saunders), and four
  WordPress skills withheld because authorship could not be established.
- 44 skills are credited to **pstack by poteto (Lauren Tan)**, MIT. `cursor/plugins` has no root
  LICENSE and licenses each plugin directory, so a repo-root check reports "unlicensed" wrongly.
- Ten skills moved to the companion repos where their tooling lives —
  `wp-release-audit-method` (GPL-2.0) and `wp-dev-prompts` (CC0-1.0) — rather than being
  duplicated here under a third license.

### Notes
- Skills are presented by path, not ranked. How often the author happens to run something says more
  about the last few weeks than about whether it is any good.
- Twelve external skills have no upstream license at all. They are linked, never copied.
