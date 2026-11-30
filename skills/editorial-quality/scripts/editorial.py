import argparse
from collections import Counter
import json
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "references" / "registry.json"
WORD = re.compile(r"[^\W\d_]+(?:[’'][^\W\d_]+)*", re.UNICODE)
NUMBER = re.compile(r"(?<!\w)[+−-]?\d+(?:[,.]\d+)*(?:%|\b)")
INLINE_PROTECTED = re.compile(
    r"(`+)(?!`)[\s\S]*?(?<!`)\1(?!`)|“[^”]*”|«[^»]*»|\"[^\"\n]+\""
    r"|\]\([^\n)]*\)|https?://[^\s<>]+|\[@[^\]\n]+\]"
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
RULE_FIELDS = {
    "id", "name", "category", "method", "concern", "class", "severity", "uncertainty",
    "evidence", "genres", "exceptions", "remediation", "provenance", "fixtures",
}


def load_registry():
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or type(registry.get("version")) is not int or registry["version"] != 1:
        raise ValueError("Expected registry version 1")
    if not isinstance(registry.get("rules"), list):
        raise ValueError("Expected registry version 1 and a rules list")
    if not registry["rules"]:
        raise ValueError("Registry must contain rules")
    rules = {}
    for rule in registry["rules"]:
        if not isinstance(rule, dict) or not RULE_FIELDS <= rule.keys():
            raise ValueError("Rule is missing required fields")
        if not isinstance(rule["id"], str) or rule["id"] in rules:
            raise ValueError(f"Missing fields or duplicate rule: {rule.get('id')}")
        if not re.fullmatch(r"[a-z]+\.[a-z_]+", rule["id"]):
            raise ValueError(f"Invalid rule ID: {rule['id']}")
        for key in RULE_FIELDS - {"genres", "exceptions", "provenance", "fixtures"}:
            if not isinstance(rule[key], str) or not rule[key].strip():
                raise ValueError(f"Expected nonempty {key} for {rule['id']}")
        if rule["category"] != rule["id"].split(".")[0]:
            raise ValueError(f"Category does not match ID: {rule['id']}")
        if rule["method"] == "regex":
            if re.compile(rule["pattern"], re.IGNORECASE).search(""):
                raise ValueError(f"Rule matches empty input: {rule['id']}")
        elif rule["method"] != "review" or "pattern" in rule:
            raise ValueError(f"Invalid rule method: {rule['id']}")
        for key in ("genres", "exceptions", "provenance", "fixtures"):
            if not isinstance(rule[key], list) or not rule[key] or not all(
                isinstance(item, str) and item for item in rule[key]
            ):
                raise ValueError(f"Expected nonempty {key} for {rule['id']}")
        rules[rule["id"]] = rule
    for rule in rules.values():
        replacement = rule.get("replaced_by")
        if replacement is not None and (
            replacement not in rules or rules[replacement].get("replaced_by") is not None
        ):
            raise ValueError(f"Expected an active replacement for {rule['id']}")
    return registry["version"], rules


def read_prose(path):
    if path.suffix.lower() not in {".txt", ".md", ".markdown"}:
        raise ValueError(f"Expected a plain-text or Markdown file: {path.name}")
    return path.read_text(encoding="utf-8-sig")


def prose_lines(text):
    lines = text.splitlines()
    fence = ""
    front_end = -1
    if lines and lines[0].strip() == "---":
        front_end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() in {"---", "..."}), -1)
    scan = [""] * len(lines)
    quoted = False
    for index, line in enumerate(lines):
        if index <= front_end:
            continue
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
            continue
        if marker:
            fence = marker[1]
            quoted = False
            continue
        if re.match(r"^ {0,3}>", line):
            quoted = True
            continue
        if not line.strip():
            quoted = False
        if quoted or line.startswith(("    ", "\t")) or re.match(r"^ {0,3}\[[^\]]+\]:", line):
            continue
        scan[index] = line

    for index, block in enumerate_prose_blocks(scan):
        def mask(match):
            return "".join("\n" if char == "\n" else "\0" for char in match[0])

        for offset, masked in enumerate(INLINE_PROTECTED.sub(mask, "\n".join(block)).split("\n")):
            yield index + offset + 1, lines[index + offset], masked


def enumerate_prose_blocks(lines):
    start = 0
    for index, line in enumerate(lines):
        if line:
            continue
        if start < index:
            yield start, lines[start:index]
        start = index + 1
    if start < len(lines):
        yield start, lines[start:]


def audit(text, rules):
    detectors = [
        (rule, re.compile(rule["pattern"], re.IGNORECASE))
        for rule in rules.values()
        if rule["method"] == "regex" and not rule.get("replaced_by")
    ]
    findings = []
    for number, original, masked in prose_lines(text):
        for rule, detector in detectors:
            for match in detector.finditer(masked):
                if "\0" in match[0]:
                    continue
                findings.append({
                    "id": rule["id"],
                    "line": number,
                    "column": match.start() + 1,
                    "end_column": match.end() + 1,
                    "passage": original[match.start():match.end()],
                    **{key: rule[key] for key in ("class", "severity", "uncertainty", "concern", "remediation")},
                })
    return sorted(findings, key=lambda finding: (finding["line"], finding["column"], finding["id"]))


def profile(texts, rules):
    words = Counter()
    sentences = []
    paragraphs = []
    repeated = Counter()
    signals = Counter()
    for text in texts:
        lines = {number: masked.replace("\0", " ") for number, _, masked in prose_lines(text)}
        prose = "\n".join(lines.get(number, "") for number in range(1, len(text.splitlines()) + 1))
        words.update(word.casefold() for word in WORD.findall(prose))
        for paragraph in re.split(r"\n\s*\n", prose):
            length = len(WORD.findall(paragraph))
            if not length:
                continue
            paragraphs.append(length)
            for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
                tokens = [word.casefold() for word in WORD.findall(sentence)]
                if tokens:
                    sentences.append(len(tokens))
                    repeated.update(" ".join(tokens[i:i + 3]) for i in range(len(tokens) - 2))
        signals.update(finding["id"] for finding in audit(text, rules))
    return {
        "documents": len(texts),
        "words": words.total(),
        "median_words_per_sentence": statistics.median(sentences) if sentences else None,
        "median_words_per_paragraph": statistics.median(paragraphs) if paragraphs else None,
        "common_words": dict(words.most_common(15)),
        "repeated_trigrams": {key: count for key, count in repeated.most_common(10) if count > 1},
        "signals": dict(signals),
    }


def verify(original, revision, rules):
    def counter_delta(before, after):
        return {"removed": dict(before - after), "added": dict(after - before)}

    return {
        "signals": counter_delta(
            Counter(finding["id"] for finding in audit(original, rules)),
            Counter(finding["id"] for finding in audit(revision, rules)),
        ),
        "numeric_literals": counter_delta(Counter(NUMBER.findall(original)), Counter(NUMBER.findall(revision))),
        "requires_editorial_comparison": True,
    }


def main():
    parser = argparse.ArgumentParser(description="Check local prose for editorial signals.")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("validate")
    modes.add_parser("audit").add_argument("draft", type=Path)
    compare = modes.add_parser("verify")
    compare.add_argument("original", type=Path)
    compare.add_argument("revision", type=Path)
    corpus = modes.add_parser("profile")
    corpus.add_argument("--label", required=True)
    corpus.add_argument("files", nargs="+", type=Path)
    modes.add_parser("explain").add_argument("id")
    args = parser.parse_args()
    try:
        version, rules = load_registry()
        if args.mode == "audit":
            result = {"findings": audit(read_prose(args.draft), rules)}
        elif args.mode == "verify":
            result = verify(read_prose(args.original), read_prose(args.revision), rules)
        elif args.mode == "profile":
            result = {"label": args.label, **profile([read_prose(path) for path in args.files], rules)}
        elif args.mode == "explain":
            result = {"rule": rules[args.id]}
        else:
            result = {"valid": True, "rules": len(rules)}
    except (OSError, ValueError, KeyError, TypeError, re.error) as error:
        parser.error(str(error))
    print(json.dumps({"registry_version": version, **result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
