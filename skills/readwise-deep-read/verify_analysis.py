import argparse, json, os, re, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deepread_check import missing_sections, tag_violations, link_claim_violations
structure_problems = missing_sections

from unmarked_copy import unmarked_runs
UNMARKED_MIN = 20  # words; calibrated 2026-10-26 on the 40 newest analyses: 11 of 26 trip 20, 6 trip 25
# 2026-12-06: the hard-coded H2_EXPECTED list that lived here promoted the template's H3
# subsections (Methodology..DARVO) to H2, so writers who followed article_template.txt
# failed this check. Structure now comes from the template via structure_problems().
TIMESTAMP = r"\d{2}:\d{2}:\d{2}"
QUOTE = re.compile(r"^> \[!quote\]([^\n]*)\n((?:>.*\n?)+)", re.M)
CUE = re.compile(r"^> \[!quote\] \[cue:(" + TIMESTAMP + r") (\d+)-(\d+)\][ \t]*$(?!\n>[^\n]*[^\s>])", re.M)
HEADING = re.compile(r"^(#{1,6}) (.+)$", re.M)


def transcript_cues(transcript):
    cues = {}
    for timestamp, text in re.findall(r"^\[(" + TIMESTAMP + r")\][ \t]+(.+)$", transcript, re.M):
        cues.setdefault(timestamp, []).append(text)
    return cues


def resolve_cues(notes, cues):
    def render(match):
        timestamp, first, last = match.groups()
        entries = cues.get(timestamp, [])
        if len(entries) != 1:
            raise ValueError(f"cue {timestamp} has {len(entries)} transcript paragraphs")
        words = list(re.finditer(r"\S+", entries[0]))
        start, end = int(first), int(last)
        if not 1 <= start <= end <= len(words) or end - start >= 25:
            raise ValueError(f"cue {timestamp} has an invalid word range {first}-{last}")
        quote = entries[0][words[start - 1].start():words[end - 1].end()]
        return f"> [!quote] [{timestamp}]\n> {quote}"

    resolved = CUE.sub(render, notes)
    if re.search(r"^> \[!quote\].*\[cue:", resolved, re.M):
        raise ValueError("unresolved cue selector")
    return resolved


def section_range(notes, heading):
    headings = list(HEADING.finditer(notes))
    matches = [match for match in headings if match.group() == heading]
    if len(matches) != 1:
        raise ValueError(f"expected one exact section heading: {heading}")
    start = matches[0]
    end = next((match.start() for match in headings
                if match.start() > start.start() and len(match[1]) <= len(start[1])), len(notes))
    return start.start(), end


def replace_section(notes, heading, replacement):
    start, end = section_range(notes, heading)
    if replacement.splitlines()[:1] != [heading]:
        raise ValueError("replacement must start with the exact section heading")
    _, replacement_end = section_range(replacement, heading)
    if replacement_end != len(replacement):
        raise ValueError("replacement includes another section at the same or higher level")
    separator = "\n\n" if end < len(notes) else "\n"
    return notes[:start] + replacement.rstrip() + separator + notes[end:]


parser = argparse.ArgumentParser()
parser.add_argument("notes", nargs="+")
parser.add_argument("--transcript", type=Path)
actions = parser.add_mutually_exclusive_group()
actions.add_argument("--resolve-cues", action="store_true")
actions.add_argument("--section", help="print a section by its full Markdown heading")
actions.add_argument("--replace-section", nargs=2, metavar=("HEADING", "FILE"))
args = parser.parse_args()
if args.section or args.replace_section or args.transcript:
    if len(args.notes) != 1:
        parser.error("section operations and explicit transcripts require one notes file")

for p in args.notes:
    name = p.split('/')[-1][:-3]; parts = name.split('_'); T = os.path.expanduser("~/.youtube_analyses/transcripts")
    vid = next((('_'.join(parts[:i])) for i in range(len(parts), 0, -1) if os.path.exists(f"{T}/{'_'.join(parts[:i])}.txt")), parts[0]); t = open(p).read()
    if args.section:
        try:
            start, end = section_range(t, args.section)
        except ValueError as exc:
            parser.error(str(exc))
        print(t[start:end], end="")
        continue
    tr = (args.transcript or Path(T, f"{vid}.txt")).read_text(encoding="utf-8")
    cues = transcript_cues(tr)
    updated = t
    try:
        if args.resolve_cues:
            updated = resolve_cues(t, cues)
        elif args.replace_section:
            heading, replacement = args.replace_section
            updated = replace_section(t, heading, resolve_cues(Path(replacement).read_text(encoding="utf-8"), cues))
    except ValueError as exc:
        parser.error(str(exc))
    if updated != t:
        Path(p).write_text(updated, encoding="utf-8")
        t = updated
    norm = lambda s: re.sub(r'\s+', ' ', s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')).strip().lower()
    qs = list(QUOTE.finditer(t))
    bad = []
    for quote in qs:
        text = norm(" ".join(line[1:].strip() for line in quote[2].splitlines()))
        timestamp = re.search(r"\[(" + TIMESTAMP + r")\]", quote[1])
        sources = cues.get(timestamp[1], []) if timestamp and cues else [tr]
        if not text or not any(text in norm(source) for source in sources):
            line = t.count("\n", 0, quote.start()) + 1
            bad.append(f"line {line}{quote[1]}: {text[:100]}")
    for pending in re.finditer(r"^> \[!quote\].*\[cue:", t, re.M):
        bad.append(f"line {t.count(chr(10), 0, pending.start()) + 1}: unresolved cue selector")
    h2 = re.findall(r'^## (.*)', t, re.M)
    um = unmarked_runs(t, tr, UNMARKED_MIN)
    print(f'== {vid} bytes={len(t.encode())} h2={len(h2)} missing={missing_sections(t)} info={"[!info]" in t[:1500]} '
          f'placeholders={re.findall(r"\{\{.*?\}\}|\[MISSING\]", t)} WPCC={len(re.findall(r"WPCC\b", t))} tmpl={t.count("Template Library")} '
          f'quotes={len(qs)} nonverbatim={len(bad)} appendix_atoms={len(re.findall(r"^#### \[H\d+\]", t, re.M))} ends_things={"#things" in t[-600:]} unmarked={len(um)}')
    for b in bad[:4]: print('   BAD:', b.strip()[:110])
    for n, r in um[:3]: print(f'   UNMARKED line {n} ({len(r.split())} words, copied from source without quotation marks):', r[:100])
    m_meta = lambda pat: (re.findall(pat, t, re.M) or ['(missing)'])[0]
    print('  ', m_meta(r'^tags:.*'), '|', m_meta(r'^date created:.*'), '|', m_meta(r'^author:.*'))
    m_tags = re.search(r'^tags:[ \t]*\[(.*?)\]', t, re.M | re.S)
    raw_tags = [x.strip().strip('"\'').lstrip('#')
                for x in (m_tags.group(1).split(',') if m_tags else []) if x.strip()]
    tv = tag_violations(raw_tags)
    lv = []
    art_json = f'{T}/{vid}.json'
    if os.path.exists(art_json):
        doc = (json.load(open(art_json)).get('results') or [{}])[0]
        lv = link_claim_violations({**doc, 'notes': t})
    sp = structure_problems(t)
    print(f'   structure={len(sp)} tag_viol={tv} link_viol={lv}'
          + ('' if not sp else ' -> ' + '; '.join(sp[:8])))
