#!/usr/bin/env python3
"""slop-check: flag stock AI phrasing and banned punctuation in prose.

English phrase rules: the Slop Sans lists by Context.dev
(https://github.com/context-dot-dev/slopsans, source/*.txt), downloaded once
at a pinned commit, verified by SHA-256 and cached in ~/.cache/slop-check.
They are text data, compiled with re.escape, never executed.
German rules and the punctuation and contrast-frame rules are our own
(Peter's output rules in the global AGENTS.md).

Usage: slop-check [FILE ...]   (no FILE or "-" reads stdin)
       slop-check --offline    (skip the English lists if not cached)
Exit: 0 clean, 1 hits found, 2 error.
A hit is a hint to rewrite the sentence with a concrete fact, never proof
of machine authorship and never a reason to swap in a synonym.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPO = "context-dot-dev/slopsans"
COMMIT = "98b3702caf4d80216257aaf0f08d6a9a60247c81"  # 2026-12-22
LISTS: dict[str, str] = {
    "phrases": "6a3c74e2fbeccdab3608751635a41a49ddcdbf73b31341fdd6dde7a40ae73aa9",
    "cues": "9017666a4ceb419ebef9bd71f725023313002a068590ca5af7f50a28a9943006",
    "mined": "a44ec7bb14c0058d3fb1098e6fa5453f8ea4169aff17ce701a7be10e3fa8e15d",
}
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "slop-check" / COMMIT[:12]

# Own rules, same brace syntax as Slop Sans: {a|b} alternation, spaces match any whitespace.
GERMAN = [
    "es ist {wichtig|entscheidend|wesentlich|erwähnenswert} {zu beachten|zu betonen|zu erwähnen|zu verstehen|hervorzuheben}",
    "es sei darauf hingewiesen",
    "in der heutigen {schnelllebigen|digitalen|modernen|vernetzten} {welt|zeit|gesellschaft|arbeitswelt}",
    "in {einer welt|einer zeit|einem zeitalter}, in {der|dem}",
    "im {digitalen zeitalter|zeitalter der digitalisierung|zeitalter der ki}",
    "{tauchen wir|lass uns|lasst uns|wir tauchen} {ein|tiefer ein|eintauchen}",
    "{eintauchen in|tauchen ein in|tauchen tief ein in} die {welt|tiefen|faszinierende welt}",
    "{eine|diese} {spannende|aufregende|faszinierende|transformative} reise",
    "{begeben wir uns|begeben sie sich|begib dich} auf",
    "{ein echter|ein wahrer|ein absoluter|der ultimative} {gamechanger|game-changer|game changer}",
    "{gamechanger|game-changer}",
    "{nahtlos|nahtlose|nahtlosen|nahtloser} {integriert|integration|integrieren|übergang|zusammenspiel}",
    "{ganzheitlichen|ganzheitlicher|ganzheitliche} ansatz",
    "{zusammenfassend|abschließend} lässt sich {sagen|festhalten}",
    "alles in allem",
    "ich hoffe, {diese|meine} {e-mail|mail|nachricht|zeilen} {erreicht|erreichen|findet|finden} {sie|dich|euch} {wohlauf|gut|bei bester gesundheit}",
    "{zögern sie nicht|zögere nicht|zögert nicht}",
    "stehe ich {ihnen|dir|euch} jederzeit gerne zur verfügung",
    "spielt eine {entscheidende|zentrale|wichtige|maßgebliche|wesentliche|tragende|bedeutende} rolle",
    "{das volle|ihr volles|sein volles|dein volles|ungeahntes} potenzial",
    "von {entscheidender|zentraler|elementarer} bedeutung",
    "{kann|können} nicht hoch genug {eingeschätzt|bewertet|betont} werden",
    "{ein zeugnis|ein beweis} für die {kraft|macht}",
    "{vielschichtige|vielschichtigen|facettenreiche|facettenreichen} {welt|landschaft|thema|themen}",
    "{im herzen|mitten im herzen} {von|der|des}",
    "{eine fülle|eine vielzahl|eine vielfalt|eine breite palette} {von|an}",
    "auf das nächste level",
    "{revolutioniert|revolutionieren|revolutionierte} die art",
    "{bahnbrechende|bahnbrechender|bahnbrechenden|wegweisende|wegweisender|wegweisenden} {lösung|lösungen|innovation|technologie}",
    "{das ergebnis?|die lösung?|der clou?|der haken?|und das beste?}",
    "{warum ist das wichtig|warum das wichtig ist|hier ist der clou|hier kommt der clou|hand aufs herz|spoiler:|fun fact:}",
    "{ich freue mich, ankündigen zu dürfen|ich freue mich riesig|stolz und dankbar|dankbar und stolz}",
    "{werfen wir|lass uns|lassen sie uns} einen {genaueren|näheren|tieferen} blick",
]

# (regex, label) pairs applied to the original-case text.
PATTERNS: list[tuple[str, str]] = [
    (r"\u2014", "em dash: use a colon, parentheses, a semicolon or a period"),
    (r"(?<=\S )[\u2013-](?= )", "spaced dash used as a dash: use a colon, parentheses, a semicolon or a period"),
    (r"(?i)(?:\bnot|n't) (?:just|only|merely|simply) [^.;:!?\n]{1,80}?,? but(?: also)?\b", "contrast frame 'not just X but Y'"),
    (r"(?i)\b(?:it's|it is|this is|that's|that is|they're|they are) not (?:about )?[^.;:!?\n]{1,60}?[,;:] (?:it's|it is|this is|that's|they're|they are)\b", "corrective frame 'it's not X, it's Y'"),
    (r"(?i)\bnicht nur [^.;:!?\n]{1,80}?,? sondern(?: auch)?\b", "Kontrastrahmen 'nicht nur X, sondern Y'"),
    (r"(?i)\bes geht nicht (?:um|darum) [^.;:!?\n]{1,80}?,? sondern\b", "Korrekturrahmen 'es geht nicht um X, sondern Y'"),
]

WORD = r"[0-9a-zäöüß]"


@dataclass(frozen=True)
class Hit:
    start: int
    end: int
    source: str


def fetch_lists(offline: bool) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, digest in LISTS.items():
        path = CACHE / f"{name}.txt"
        if not path.exists():
            if offline:
                continue
            url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/source/{name}.txt"
            with urllib.request.urlopen(url, timeout=20) as resp:  # noqa: S310 (fixed https URL)
                data = resp.read(2_000_000)
            if hashlib.sha256(data).hexdigest() != digest:
                raise RuntimeError(f"checksum mismatch for {name}.txt, refusing to use it")
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(data)
            tmp.replace(path)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise RuntimeError(f"cached {path} changed, delete it to re-download")
        out[name] = [ln.strip().lower() for ln in data.decode("utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    return out


def compile_rule(rule: str) -> str:
    parts: list[str] = []
    for token in re.split(r"(\{[^{}]*\})", rule):
        if token.startswith("{") and token.endswith("}"):
            alts = sorted(token[1:-1].split("|"), key=len, reverse=True)
            parts.append("(?:" + "|".join(re.escape(a) for a in alts) + ")")
        elif token:
            parts.append(re.escape(token))
    body = re.sub(r"(?:\\ )+", r"\\s+", "".join(parts))
    head = f"(?<!{WORD})" if re.match(WORD, rule[0]) or rule[0] == "{" else ""
    tail = f"(?!{WORD})" if re.match(WORD, rule[-1]) or rule[-1] == "}" else ""
    return head + body + tail


def build(lists: dict[str, list[str]]) -> list[tuple[re.Pattern[str], str]]:
    rules: list[tuple[re.Pattern[str], str]] = []
    for name, lines in [*lists.items(), ("german", GERMAN)]:
        if not lines:
            continue
        joined = "|".join(compile_rule(r) for r in sorted(lines, key=len, reverse=True))
        rules.append((re.compile(joined), "slopsans-" + name if name != "german" else "german"))
    return rules


def mask(text: str) -> str:
    """Blank out code and URLs, keeping offsets, and fold curly quotes."""
    def blank(m: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"```.*?(?:```|\Z)", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", blank, text)
    text = re.sub(r"https?://\S+", blank, text)
    return text.translate(str.maketrans("\u2019\u2018\u201c\u201d", "''\"\""))


def check(text: str, rules: list[tuple[re.Pattern[str], str]]) -> list[Hit]:
    masked = mask(text)
    low = masked.lower()
    hits: list[Hit] = [Hit(m.start(), m.end(), src) for rx, src in rules for m in rx.finditer(low)]
    hits += [Hit(m.start(), m.end(), label) for rx, label in PATTERNS for m in re.finditer(rx, masked)]
    hits.sort(key=lambda h: (h.start, -(h.end - h.start)))
    kept: list[Hit] = []
    for h in hits:
        if kept and h.start < kept[-1].end and not h.source.startswith(("em dash", "spaced")):
            continue
        kept.append(h)
    return kept


def main() -> int:
    ap = argparse.ArgumentParser(description="Flag stock AI phrasing in prose (EN via Slop Sans lists, DE own list).")
    ap.add_argument("files", nargs="*", default=["-"])
    ap.add_argument("--offline", action="store_true", help="never download; skip English lists that are not cached")
    ap.add_argument("-q", "--quiet", action="store_true", help="print only the hit count per file")
    args = ap.parse_args()
    try:
        rules = build(fetch_lists(args.offline))
    except (OSError, RuntimeError) as exc:
        print(f"slop-check: {exc}", file=sys.stderr)
        return 2
    total = 0
    for name in args.files:
        try:
            text = sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"slop-check: {exc}", file=sys.stderr)
            return 2
        hits = check(text, rules)
        total += len(hits)
        label = "<stdin>" if name == "-" else name
        if args.quiet:
            print(f"{label}: {len(hits)}")
            continue
        for h in hits:
            line = text.count("\n", 0, h.start) + 1
            col = h.start - (text.rfind("\n", 0, h.start) + 1) + 1
            snippet = " ".join(text[h.start:h.end].split())
            print(f"{label}:{line}:{col}: [{h.source}] {snippet}")
    if total and not args.quiet:
        print(f"{total} hit(s): rewrite each sentence with a concrete fact; a hit is a hint, never a verdict.", file=sys.stderr)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
