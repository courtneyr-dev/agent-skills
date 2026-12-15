#!/usr/bin/env python3
"""Phase 2: anchor each Literature atom quote from an analysis file to a paragraph in the
Reader doc and create an inline highlight via the readwise CLI.

  source ~/.youtube_api_keys
  phase2_highlights.py <doc_id> <analysis.md> [--dry-run]
"""
import html, json, os, re, subprocess, sys, time, urllib.request

doc_id, path = sys.argv[1], sys.argv[2]
DRY = "--dry-run" in sys.argv
ONLY = set(sys.argv[sys.argv.index("--only")+1].upper().split(",")) if "--only" in sys.argv else None  # e.g. --only H2,H4
tok = os.environ.get("READWISE_TOKEN") or sys.exit("READWISE_TOKEN not set")

# --- 1. atoms from the appendix -------------------------------------------------
md = open(path, encoding="utf-8").read()
if re.search(r"^> \[!quote\].*\[cue:", md, re.M):
    sys.exit("Unresolved quote selectors: run verify_analysis.py --resolve-cues first")
app = md[md.find("Refactor Appendix"):]
atoms = []
for m in re.finditer(r"^#### \[H(\d+)\]\s*(.+?)\s*\n> \[!quote\]([^\n]*)\n((?:>.*\n?)+)", app, re.M):
    n, claim, q = int(m.group(1)), m.group(2).strip(), m.group(4)
    quote = " ".join(l.lstrip("> ").strip() for l in q.splitlines()).strip()
    timestamp = re.search(r"\[(\d{2}:\d{2}:\d{2})\]", m.group(3))
    atoms.append((n, claim, quote, timestamp[0] if timestamp else None))
if not atoms:
    sys.exit("no [Hn] atoms with quotes found in appendix")

# --- 2. paragraphs from Reader -------------------------------------------------------
def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Token {tok}"})
    for attempt in range(6):
        try:
            return json.loads(urllib.request.urlopen(req).read())
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5: raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 5 * 2 ** attempt)
d = get(f"https://readwise.io/api/v3/list/?id={doc_id}&withHtmlContent=true")["results"][0]
# p, li and blockquote hold quotable text (checklist articles carry their claims in list items);
# `(?:\s[^>]*)?>` keeps <path>/<link> out. A li or blockquote that wraps <p> children yields
# those <p> elements, as <p>-only extraction did.
P_RE = r"<p(?:\s[^>]*)?>.*?</p>"
paras, tags = [], []
for m in re.finditer(r"<(p|li|blockquote)(?:\s[^>]*)?>.*?</\1>", d.get("html_content") or "", re.S):
    inner_ps = re.findall(P_RE, m.group(0), re.S) if m.group(1) != "p" else []
    for raw, tag in [(x, "p") for x in inner_ps] or [(m.group(0), m.group(1))]:
        paras.append(raw); tags.append(tag)
if not paras:
    sys.exit("doc has no <p>/<li>/<blockquote> elements (empty html_content?)")

def norm(s):
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"\[\d\d:\d\d:\d\d\]", " ", s)
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()

npara = [norm(p) for p in paras]

def find(quote, skip=()):
    q = norm(quote)
    if not q: return None, 0
    best, bestk = None, 0
    # longest run of quote words present as a contiguous window in a paragraph
    for i, pw in enumerate(npara):
        if i in skip: continue
        joined = " " + " ".join(pw) + " "
        k = len(q)
        while k >= 5:
            hit = any((" " + " ".join(q[s:s+k]) + " ") in joined for s in range(0, len(q) - k + 1))
            if hit:
                if k > bestk: best, bestk = i, k
                break
            k -= 1
    # Reader's own YouTube transcripts drop the space at caption-line joins ("wherethey",
    # "werebuilding"), so word windows miss. Fall back to a whitespace-free comparison and,
    # on a hit, treat it as a full-length match; the stored paragraph is what gets sent, so
    # Reader anchors it against its own text (added 2026-09-26).
    if bestk < len(q):
        qs = "".join(q)
        for i, pw in enumerate(npara):
            if i in skip: continue
            if qs and qs in "".join(pw):
                return i, len(q)
    # Word windows also miss when Reader's caption track differs from the quote's (Reader drops
    # disfluencies like "I I" and also joins words, "areally"). Fall back to the longest shared run
    # of letters; 35+ characters (about 6 words) counts as a 6-word anchor (2026-11-11, Lenny's
    # Podcast k-H4nsOTuxU H1/H2).
    if bestk < 6:
        i, n = char_run(quote, skip=skip)
        if n >= 35: return i, 6
    return best, bestk


def char_run(quote, only=None, skip=()):
    """Longest run of quote alphanumerics found contiguous in a paragraph: (para index, length)."""
    import difflib
    qs = "".join(c.lower() for c in quote if c.isalnum())
    best = (None, 0)
    for i, p in enumerate(paras):
        if (only is not None and i != only) or i in skip: continue
        ps = "".join(c.lower() for c in html.unescape(re.sub(r"<[^>]+>", "", p)) if c.isalnum())
        m = difflib.SequenceMatcher(None, qs, ps, autojunk=False).find_longest_match(0, len(qs), 0, len(ps))
        if m.size > best[1]: best = (i, m.size)
    return best


def char_run_subquote(quote, i):
    """The quote words lying wholly inside the longest letter run shared with paragraph i."""
    import difflib
    qs = "".join(c.lower() for c in quote if c.isalnum())
    ps = "".join(c.lower() for c in html.unescape(re.sub(r"<[^>]+>", "", paras[i])) if c.isalnum())
    m = difflib.SequenceMatcher(None, qs, ps, autojunk=False).find_longest_match(0, len(qs), 0, len(ps))
    out, pos = [], 0
    for tok in re.findall(r"\S+", quote):
        n = sum(c.isalnum() for c in tok)
        if n and pos >= m.a and pos + n <= m.a + m.size: out.append(tok)
        pos += n
    return " ".join(out) if len(out) >= 5 else None


def respace_from_reader(quote, para_html):
    """Reader-native transcripts: the stored paragraph has Reader's real punctuation and glyphs but
    drops the space at caption-line joins. Reader matches against its real, spaced text. Walk the
    yt-dlp quote and the stored paragraph together on alphanumerics; return the stored substring
    with a space inserted wherever the quote has a word boundary and the stored text has none."""
    R = html.unescape(re.sub(r"<[^>]+>", "", para_html))
    key = lambda c: c.lower() if c.isalnum() else ""
    r_alnum = [(i, key(c)) for i, c in enumerate(R) if c.isalnum()]
    q_alnum = "".join(key(c) for c in quote if c.isalnum())
    r_stream = "".join(k for _, k in r_alnum)
    pos = r_stream.find(q_alnum)
    if pos < 0 or not q_alnum: return None
    start, end = r_alnum[pos][0], r_alnum[pos + len(q_alnum) - 1][0] + 1
    seg = R[start:end]
    # word boundaries in the quote, as counts of alphanumerics seen so far
    bounds, n = set(), 0
    for c in quote:
        if c.isalnum(): n += 1
        elif c.isspace() and n: bounds.add(n)
    # A join can also follow punctuation ("prompts,right", "no.This"): restore the space there
    # too, except after an opening quote or bracket. Missing this left 3 of 20 atoms unanchored
    # on 2026-11-09 (Lenny's Podcast qGf2Yvan4Wg H2/H3, Equalize Digital gF1Q2XlD8mE H3).
    out, n = [], 0
    for idx, c in enumerate(seg):
        if c.isalnum():
            if n in bounds and out and not out[-1].isspace() and out[-1] not in "\"'“‘([{": out.append(" ")
            n += 1
        out.append(c)
    return "".join(out)

# --- 3. create highlights -----------------------------------------------------------
tier = lambda n: "h1" if n == 1 else "h2" if n == 2 else "h3"
reader_cues = [
    re.findall(r"\[\d{2}:\d{2}:\d{2}\]", html.unescape(re.sub(r"<[^>]+>", "", para)))
    for para in paras
]
has_reader_cues = any(reader_cues)
made = 0
used = set()
for n, claim, quote, timestamp in atoms:
    if ONLY and f"H{n}" not in ONLY: continue
    words = norm(quote)
    matching = [
        index for index, paragraph in enumerate(npara)
        if words and f" {' '.join(words)} " in f" {' '.join(paragraph)} "
    ] if timestamp else []
    cue_bound = timestamp and has_reader_cues
    if cue_bound:
        at_cue = [index for index in matching if timestamp in reader_cues[index]]
        if len(at_cue) != 1:
            print(f"[H{n}] NO ANCHOR: expected one Reader paragraph matching cue {timestamp}")
            continue
        i, k = at_cue[0], len(words)
    elif len(matching) > 1:
        print(f"[H{n}] NO ANCHOR: repeated quote and no Reader cue timestamps")
        continue
    elif matching:
        i, k = matching[0], len(words)
    else:
        i, k = find(quote, skip=used)
    need_k = min(6, len(norm(quote)))
    if not cue_bound and (i is None or k < need_k) and used:
        i2, k2 = find(quote)
        if i2 in used and k2 >= need_k:
            i, k = i2, k2
    if i is None or k < need_k:
        print(f"[H{n}] NO ANCHOR (best {k} words): {quote[:80]}"); continue
    if i in used:
        print(f"[H{n}] SKIP: paragraph {i} already highlighted this run"); continue
    inner = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", paras[i]))).strip()  # collapse newlines/runs around inline anchors; the CLI tolerates whitespace differences
    frag = f"<{tags[i]}>{inner}</{tags[i]}>"
    print(f"[H{n}] para {i} ({k}/{len(norm(quote))} words) -> {inner[:90]}...")
    if DRY: continue
    cmd = ["readwise", "reader-create-highlight", "--document-id", doc_id, "--html-content", frag,
           "--tags", f"atom/literature/{tier(n)}", "--note", f"[H{n}] {claim}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "error" in out.lower()[:200]:
        # retry with the raw stored paragraph
        r = subprocess.run(cmd[:5] + [paras[i]] + cmd[6:], capture_output=True, text=True, timeout=120)
        out = (r.stdout or "") + (r.stderr or "")
    if r.returncode == 0 and "error" not in out.lower()[:200]:
        used.add(i)  # whole paragraph highlighted; a second atom here would duplicate it
    if cue_bound and (r.returncode != 0 or "error" in out.lower()[:200]):
        print(f"      -> rc=1 location=None Reader rejected the paragraph at {timestamp}")
        continue
    if r.returncode != 0 or "error" in out.lower()[:200]:
        # third try: the verbatim quote sentence alone. Paragraphs holding inline <a> anchors with
        # surrounding newlines fail whole-paragraph matching in Reader (Wired Word 2026-09-24);
        # the CLI accepts any exact sub-span, and the atom quote is exact by construction.
        r = subprocess.run(cmd[:5] + [quote] + cmd[6:], capture_output=True, text=True, timeout=120)
        out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "error" in out.lower()[:200]:
        # fourth try: Reader-native video transcripts. The list API returns them with the space
        # dropped at caption-line joins and with curly apostrophes, while Reader matches against
        # its properly spaced text. So the whole stored paragraph never matches, and the atom
        # quote (copied from a yt-dlp transcript) fails only on the apostrophe glyph. Send the
        # quote with straight apostrophes converted to U+2019 (found 2026-09-26, O'Reilly clip).
        q2 = quote.replace("'", "\u2019")
        r = subprocess.run(cmd[:5] + [q2] + cmd[6:], capture_output=True, text=True, timeout=120)
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode == 0: print("      (anchored on the quote sentence with curly apostrophes)")
    if r.returncode != 0 or "error" in out.lower()[:200]:
        # fifth try: Reader's own characters (punctuation, glyphs) with the dropped spaces restored
        q3 = respace_from_reader(quote, paras[i])
        if q3:
            r = subprocess.run(cmd[:5] + [q3] + cmd[6:], capture_output=True, text=True, timeout=120)
            out = (r.stdout or "") + (r.stderr or "")
            if r.returncode == 0: print("      (anchored on Reader's own text, re-spaced)")
    if r.returncode != 0 or "error" in out.lower()[:200]:
        # sixth try: Reader captured a different caption track, so wording differs. Highlight the
        # longest contiguous word run (>= 6 words) the quote shares with the located paragraph,
        # rebuilt from Reader's own characters (Community + Code ep. 34, 2026-09-26: 1/7 -> retry).
        qw = norm(quote); pw = npara[i]; pj = " " + " ".join(pw) + " "
        best_run = None
        for L in range(len(qw), 5, -1):
            for st in range(0, len(qw) - L + 1):
                if (" " + " ".join(qw[st:st+L]) + " ") in pj:
                    best_run = (st, L); break
            if best_run: break
        if best_run:
            st, L = best_run
            # map the normalized word window back onto the original quote text
            toks = re.findall(r"\S+", quote); idx = []
            for ti, t in enumerate(toks):
                if norm(t): idx.extend([ti] * len(norm(t)))
            sub = " ".join(toks[idx[st]: idx[st + L - 1] + 1]) if idx else None
            q4 = respace_from_reader(sub, paras[i]) if sub else None
            if q4:
                r = subprocess.run(cmd[:5] + [q4] + cmd[6:], capture_output=True, text=True, timeout=120)
                out = (r.stdout or "") + (r.stderr or "")
                if r.returncode == 0: print(f"      (anchored on the shared {L}-word run from Reader's text)")
        if r.returncode != 0 or "error" in out.lower()[:200]:
            # seventh try: shared letter run, for Reader tracks that drop disfluencies and join words
            sub = char_run_subquote(quote, i)
            q5 = respace_from_reader(sub, paras[i]) if sub else None
            if q5:
                r = subprocess.run(cmd[:5] + [q5] + cmd[6:], capture_output=True, text=True, timeout=120)
                out = (r.stdout or "") + (r.stderr or "")
                if r.returncode == 0: print("      (anchored on the shared letter run from Reader's text)")
        if r.returncode != 0 or "error" in out.lower()[:200]:
            # eighth try: older Reader transcripts pad each caption span with spaces and a CSS margin
            # (`<span data-rw-start style="margin-right">`, no transcript-version attr). Reader matches
            # against the spans trimmed and joined with nothing between them ("learnersand"). Found
            # 2026-11-11 on Nicole van der Hoeven 9ELqSWucVYo: 0/5 until this.
            spans = [html.unescape(re.sub(r"<[^>]+>", "", s)).strip() for s in re.findall(r"<span[^>]*>(.*?)</span>", paras[i], re.S)]
            if spans:
                T = "".join(spans); idx = [(k, c.lower()) for k, c in enumerate(T) if c.isalnum()]
                ts = "".join(c for _, c in idx); qs6 = "".join(c.lower() for c in quote if c.isalnum())
                p = ts.find(qs6)
                if p < 0:
                    sub6 = char_run_subquote(quote, i)
                    qs6 = "".join(c.lower() for c in (sub6 or "") if c.isalnum()); p = ts.find(qs6) if qs6 else -1
                if p >= 0:
                    q6 = T[idx[p][0]: idx[p + len(qs6) - 1][0] + 1]
                    r = subprocess.run(cmd[:5] + [q6] + cmd[6:], capture_output=True, text=True, timeout=120)
                    out = (r.stdout or "") + (r.stderr or "")
                    if r.returncode == 0: print("      (anchored on trimmed-and-joined caption spans)")
        if r.returncode == 0: print("      (anchored on the quote sentence; whole paragraph did not match)")
    m = re.search(r'"location":\s*"([^"]*)"', out)
    print(f"      -> rc={r.returncode} location={m.group(1) if m else None} {out.strip()[:160].replace(chr(10),' ')}")
    made += (r.returncode == 0)
    time.sleep(1.5)
print(f"created {made}/{len(atoms)} highlights on {doc_id}")
