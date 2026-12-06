#!/usr/bin/env python3
"""Check the seo-geo-tool-finder cards and the needs pass in candidates.md against coverage-map.md.

Purpose: a card is worth the reader's time only when it names what it competes with, a licence,
its risks and a verdict, and when the run answered every open need of needs.md.
This is a script check, so the answer never rests on the model's word.

Checks:
  Per card (a block that starts with "## MS-<YYYY-MM-DD>-<n>"):
    1. "- Covers:" names at least one code in backticks; every code exists in coverage-map.md.
       The code says what the tool would replace, improve or complete: an installed skill,
       plugin or MCP server (`project:`, `user:`, `plugin:`, `mcp:`), a need of needs.md
       (`NEED-...`), or `NEW`.
    2. "- Licence:" is filled. A card with no licence ("none", "unknown") cannot say "try":
       code without a licence may not be copied.
    3. "- Risks:" names all four: network, credentials, writes, external accounts.
    4. "- Verdict:" starts with try, watch or drop.
    5. At most MAX_CARDS cards share one run date.
  The needs pass (section "## Needs pass <YYYY-MM-DD>", the newest one counts):
    6. It exists, and it has a line for every NEED- code of coverage-map.md that says
       "checked: found ..." or "checked, nothing found".

Usage:
  check_cards.py --cards .claude/seo-geo-tool-finder/candidates.md [--map .claude/seo-geo-tool-finder/coverage-map.md]
  check_cards.py --self-test
Exit 0 when everything passes, 1 otherwise. Standard library only.
"""

import argparse
import re
import sys
import tempfile
from pathlib import Path

MAX_CARDS = 15
CARD_RE = re.compile(r"^## (MS-(\d{4}-\d{2}-\d{2})-\d+)\b.*$")
PASS_RE = re.compile(r"^## Needs pass (\d{4}-\d{2}-\d{2})\s*$")
RISK_WORDS = ("network", "credential", "write", "external account")
NO_LICENCE = ("none", "unknown", "no licence", "no license", "-", "")


def map_codes(map_path):
    """Every code of coverage-map.md: the backticked first cell of its table rows."""
    text = Path(map_path).read_text(encoding="utf-8") if Path(map_path).exists() else ""
    return set(re.findall(r"^\|\s*`([^`]+)`\s*\|", text, re.M))


def blocks(text):
    """Return (cards, passes): cards = [(id, date, body)], passes = [(date, body)]."""
    cards, passes, cur = [], [], None
    for line in text.splitlines():
        if line.startswith("## ") or line.startswith("# "):
            m, p = CARD_RE.match(line), PASS_RE.match(line)
            if m:
                cur = [m.group(1), m.group(2), []]
                cards.append(cur)
            elif p:
                cur = [None, p.group(1), []]
                passes.append(cur)
            else:
                cur = None
            continue
        if cur is not None:
            cur[2].append(line)
    return ([(i, d, "\n".join(b)) for i, d, b in cards],
            [(d, "\n".join(b)) for _, d, b in passes])


def field(body, name):
    """The text after '- <name>:' in a card, or None when the line is missing."""
    m = re.search(rf"^\s*-\s*{re.escape(name)}:\s*(.*)$", body, re.M)
    return m.group(1).strip() if m else None


def check_card(body, codes):
    """Return the problems of one card (empty when it passes)."""
    problems = []
    covers = field(body, "Covers")
    if covers is None:
        problems.append("no line '- Covers:'")
    else:
        named = re.findall(r"`([^`]+)`", covers)
        if not named:
            problems.append("'- Covers:' names no code in backticks")
        problems += [f"code not in coverage-map.md: {c}" for c in named if c not in codes]
    licence = field(body, "Licence")
    verdict = field(body, "Verdict")
    if licence is None:
        problems.append("no line '- Licence:'")
    if verdict is None or not re.match(r"(try|watch|drop)\b", verdict, re.I):
        problems.append("'- Verdict:' must start with try, watch or drop")
    elif licence is not None and licence.split(" ")[0].strip(".,;").lower() in NO_LICENCE \
            and verdict.lower().startswith("try"):
        problems.append("no licence: the verdict cannot be try (code without a licence may not be copied)")
    risks = field(body, "Risks")
    if risks is None:
        problems.append("no line '- Risks:'")
    else:
        problems += [f"'- Risks:' does not cover: {w}" for w in RISK_WORDS if w not in risks.lower()]
    return problems


def check(cards_path, map_path=None):
    """Return {name: [problems]} for every card and for the Needs pass."""
    cards_path = Path(cards_path)
    map_path = Path(map_path) if map_path else cards_path.parent / "coverage-map.md"
    codes = map_codes(map_path)
    text = cards_path.read_text(encoding="utf-8") if cards_path.exists() else ""
    cards, passes = blocks(text)
    result = {}
    if not codes:
        result["coverage-map.md"] = [f"missing or empty: {map_path} (run build_coverage_map.py)"]
    per_date = {}
    for cid, date, body in cards:
        result[cid] = check_card(body, codes)
        per_date[date] = per_date.get(date, 0) + 1
    for date, n in per_date.items():
        if n > MAX_CARDS:
            result[f"run {date}"] = [f"{n} cards: at most {MAX_CARDS} per run"]
    needs = sorted(c for c in codes if c.startswith("NEED-"))
    if not passes and needs:
        result["Needs pass"] = ["no section '## Needs pass <YYYY-MM-DD>'"]
    elif passes:
        date, body = max(passes)
        missing = []
        for g in needs:
            line = next((ln for ln in body.splitlines() if f"`{g}`" in ln), "")
            if not re.search(r"checked(: found|, nothing found)", line, re.I):
                missing.append(f"{g}: no line with 'checked: found ...' or 'checked, nothing found'")
        result[f"Needs pass {date}"] = missing
    return result


def self_test():
    """Check passing and failing cards, the card limit and the Needs pass."""
    good_risks = "- Risks: network: DataForSEO API; credentials: API key; writes: none outside its folder; external accounts: none\n"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "coverage-map.md").write_text("| `C01` | x |\n| `NEED-RANKS` | x |\n| `NEED-BACKLINKS` | x |\n| `NEW` | x |\n",
                                           encoding="utf-8")
        cards = ("# SEO/GEO tool finder: open cards\n\n## Needs pass 2026-12-06\n"
                 "- `NEED-RANKS`: checked: found a/rank (card MS-2026-12-06-1)\n"
                 "- `NEED-BACKLINKS`: checked, nothing found (12 results, all under 10 stars)\n\n"
                 "## MS-2026-12-06-1 · good\n- Covers: `C01`, `NEED-RANKS`\n- Licence: MIT\n" + good_risks +
                 "- Verdict: try: fills the gap\n\n"
                 "## MS-2026-12-06-2 · bad code\n- Covers: `C99`\n- Licence: MIT\n" + good_risks + "- Verdict: watch\n\n"
                 "## MS-2026-12-06-3 · try without licence\n- Covers: `NEW`\n- Licence: none\n" + good_risks + "- Verdict: try\n\n"
                 "## MS-2026-12-06-4 · thin\n- Covers: `NEW`\n- Licence: MIT\n- Risks: network: none\n- Verdict: maybe\n")
        (t / "candidates.md").write_text(cards, encoding="utf-8")
        r = check(t / "candidates.md")
        assert r["MS-2026-12-06-1"] == [], r["MS-2026-12-06-1"]
        assert r["MS-2026-12-06-2"] == ["code not in coverage-map.md: C99"]
        assert any("cannot be try" in p for p in r["MS-2026-12-06-3"])
        assert len(r["MS-2026-12-06-4"]) == 4, r["MS-2026-12-06-4"]       # verdict + 3 risk words
        assert r["Needs pass 2026-12-06"] == []
        (t / "candidates.md").write_text(cards.replace("- `NEED-BACKLINKS`: checked, nothing found", "- `NEED-BACKLINKS`: later"),
                                         encoding="utf-8")
        assert check(t / "candidates.md")["Needs pass 2026-12-06"] != []
        many = "## Needs pass 2026-12-07\n- `NEED-RANKS`: checked, nothing found\n- `NEED-BACKLINKS`: checked, nothing found\n" + "".join(
            f"## MS-2026-12-07-{n} · c\n- Covers: `NEW`\n- Licence: MIT\n{good_risks}- Verdict: drop\n" for n in range(1, 17))
        (t / "candidates.md").write_text(many, encoding="utf-8")
        r = check(t / "candidates.md")
        assert r["run 2026-12-07"] and r["Needs pass 2026-12-07"] == []
        (t / "candidates.md").write_text("# empty\n", encoding="utf-8")
        assert check(t / "candidates.md")["Needs pass"]
        (t / "coverage-map.md").write_text("| `project:a` | x |\n| `NEW` | x |\n", encoding="utf-8")
        assert check(t / "candidates.md") == {}, check(t / "candidates.md")   # no needs: no pass required
    print("self-test passed")
    return 0


def main():
    """Command-line entry: one line per card and per pass; exit 1 when anything fails."""
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cards", required=True)
    ap.add_argument("--map")
    a = ap.parse_args()
    result = check(a.cards, a.map)
    for name, problems in result.items():
        print(("PASS " if not problems else "FAIL ") + name)
        for p in problems:
            print("     - " + p)
    failed = sum(1 for p in result.values() if p)
    print(f"checked: {len(result)}, failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
