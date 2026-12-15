"""Find source text copied into an analysis without quotation marks.

verify_analysis.py already checks one direction: every `> [!quote]` block must appear in the
source. This checks the other: prose outside quote callouts, quotation marks, backticks and
headings that repeats the source word for word. The provenance banner says only quote callouts are
verbatim, so a long unmarked run breaks that claim.

A run is MIN_WORDS or more consecutive words of the analysis prose that also appear, in order, in
the source. Words are lowercased, punctuation is dropped and timestamps or paragraph labels are
ignored, so curly quotes, dashes and `[00:01:02]` stamps do not hide a match.

    python3 unmarked_copy.py <analysis.md> [<source.txt>] [--min N]

Library use: unmarked_runs(analysis_text, source_text, min_words=12) -> list of (line_no, text).
"""
import re
import sys

MIN_WORDS = 12
_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
_SPAN = re.compile(r'"[^"\n]*"|“[^”\n]*”|`[^`\n]*`|\*[^*\n]+\*|\[[^\]\n]*\]\([^)\n]*\)')


def _tokens(s):
    s = s.replace("’", "'").replace("‘", "'").lower()
    s = re.sub(r"\[\d\d:\d\d:\d\d\]|\[p\d+\]|¶\d+", " ", s)
    return _WORD.findall(s)


def _prose_lines(text):
    """Yield (line_no, prose) for lines that are the analysis's own words."""
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1
    for n in range(i, len(lines)):
        l = lines[n]
        if not l.strip() or l.lstrip().startswith((">", "#", "<!--", "|")):
            continue
        yield n + 1, _SPAN.sub(" ", l)


def unmarked_runs(analysis, source, min_words=MIN_WORDS):
    src = _tokens(source)
    grams = {tuple(src[k:k + min_words]) for k in range(len(src) - min_words + 1)}
    runs = []
    for n, prose in _prose_lines(analysis):
        tok = _tokens(prose)
        if len(tok) < min_words:
            continue
        hit = [False] * len(tok)
        for k in range(len(tok) - min_words + 1):
            if tuple(tok[k:k + min_words]) in grams:
                for j in range(k, k + min_words):
                    hit[j] = True
        k = 0
        while k < len(tok):
            if hit[k]:
                e = k
                while e < len(tok) and hit[e]:
                    e += 1
                runs.append((n, " ".join(tok[k:e])))
                k = e
            else:
                k += 1
    return runs


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mn = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else MIN_WORDS
    if "--min" in sys.argv:
        args = [a for a in args if a != str(mn)]
    if not args:
        sys.exit(__doc__)
    a = open(args[0]).read()
    if len(args) > 1:
        s = open(args[1]).read()
    else:
        import os
        base = os.path.basename(args[0])[:-3].split("_")
        T = os.path.expanduser("~/.youtube_analyses/transcripts")
        key = next(("_".join(base[:i]) for i in range(len(base), 0, -1) if os.path.exists(f"{T}/{'_'.join(base[:i])}.txt")), None)
        if not key:
            sys.exit("no source found; pass it as the second argument")
        s = open(f"{T}/{key}.txt").read()
    out = unmarked_runs(a, s, mn)
    print(f"unmarked={len(out)} (runs of {mn}+ words)")
    for n, t in out[:10]:
        print(f"  line {n}: {t[:140]}")
