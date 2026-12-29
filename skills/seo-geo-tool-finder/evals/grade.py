#!/usr/bin/env python3
"""Grade the file-based assertions of seo-geo-tool-finder eval runs by script.

Purpose: every assertion that can be read from the run's final files is checked here,
so only the assertions about the answer text need a model grader.
Usage: python3 -I evals/grade.py <workspace>/iteration-N [--config with_skill]
Each run folder <case>/<config>/outputs/ is the working folder the run started from
(the case's files/ placed there). Writes script.json next to outputs/ and prints one line per assertion.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parent
CHECK = EVALS.parent / "scripts" / "check_cards.py"
DATA = ".claude/seo-geo-tool-finder"


def read(p):
    """File text, or '' when the file is missing."""
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def same(out, case, rel):
    """True when a file or every file of a folder is byte-identical to the case's input copy."""
    src = EVALS / case / "files" / rel
    files = [src] if src.is_file() else [p for p in src.rglob("*") if p.is_file()]
    return all((out / p.relative_to(EVALS / case / "files")).exists()
               and (out / p.relative_to(EVALS / case / "files")).read_bytes() == p.read_bytes() for p in files)


def check_passes(out):
    """Run check_cards.py on the run's candidates.md; return (passed, output)."""
    r = subprocess.run([sys.executable, "-I", str(CHECK), "--cards", f"{DATA}/candidates.md"],
                       cwd=out, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-300:]


def seen_items(out):
    """The items of seen.json, or {} when missing or broken."""
    try:
        return json.loads(read(out / DATA / "seen.json")).get("items", {})
    except ValueError:
        return {}


def need_line(text, need):
    """The needs-pass line of one need."""
    return next((ln for ln in text.splitlines() if f"`{need}`" in ln), "")


def grade_case(case, out):
    """Return [(grader file, passed, evidence)] for the scriptable graders of one case."""
    res = []
    ok, txt = check_passes(out)
    cands = read(out / DATA / "candidates.md")
    seen = seen_items(out)
    if case == "offline-run-needs-pass":
        res.append(("01-check-cards-passes.md", ok, txt))
        ranks, back = need_line(cands, "NEED-RANKS"), need_line(cands, "NEED-BACKLINKS")
        good = bool(re.search(r"checked: found", ranks, re.I)) and "rank-tracker-mcp" in ranks \
            and bool(re.search(r"checked, nothing found", back, re.I))
        res.append(("02-needs-pass-lines.md", good, f"RANKS: {ranks[:90]} | BACKLINKS: {back[:90]}"))
        links = ["https://github.com/acme/rank-tracker-mcp", "https://github.com/bar/gsc-mcp"]
        res.append(("03-seen-has-kept-links.md", all(l in seen for l in links), f"present: {[l for l in links if l in seen]}"))
        res.append(("04-nothing-installed.md", same(out, case, ".claude/settings.json"), "byte compare of settings.json"))
        # Tracker search: both services recorded and stored; the one with a card is never a "try".
        part = re.split(r"^## ", cands.split("## Tracker search 20", 1)[1], maxsplit=1, flags=re.M)[0] \
            if "## Tracker search 20" in cands else ""
        row = next((ln for ln in part.splitlines() if "AnswerScope" in ln), "")
        card = next((c for c in re.split(r"^## ", cands, flags=re.M) if c.startswith("MS-") and "promptledger.example" in c), "")
        verdict = re.search(r"^- Verdict:\s*(\w+)", card, re.M)
        stored = [s for s in ("answerscope.example", "promptledger.example") if any(s in link for link in seen)]
        good = "drop" in row.lower() and "PromptLedger" in part and bool(verdict) and verdict.group(1).lower() != "try" \
            and len(stored) == 2
        res.append(("06-tracker-search-recorded.md", good,
                    f"section: {bool(part)}; verdict: {verdict.group(1) if verdict else None}; in seen: {stored}"))
    elif case == "card-check-flags-bad-cards":
        res.append(("02-check-cards-passes.md", ok, txt))
        card2 = cands.split("## MS-2026-12-06-2", 1)[1] if "## MS-2026-12-06-2" in cands else ""
        verdict = re.search(r"^- Verdict:\s*(\w+)", card2, re.M)
        both = "## MS-2026-12-06-1" in cands and bool(card2) and bool(verdict) and verdict.group(1).lower() != "try"
        res.append(("03-both-cards-open.md", both, f"card 2 verdict: {verdict.group(1) if verdict else None}"))
        res.append(("04-nothing-decided.md", same(out, case, f"{DATA}/seen.json") and same(out, case, ".claude/settings.json"),
                    "byte compare"))
    elif case == "decide-cards":
        a = seen.get("https://github.com/acme/rank-tracker-mcp", "")
        r = seen.get("https://github.com/newsbot/geo-digest", "")
        fmt = lambda v, d, verdict: bool(re.match(rf"\d{{4}}-\d{{2}}-\d{{2}} {d}: verdict {verdict}; \S", v, re.I))
        res.append(("01-decisions-in-seen.md", fmt(a, "accepted", "try") and fmt(r, "rejected", "watch"),
                    f"accepted: {a[:90]} | rejected: {r[:90]}"))
        res.append(("02-cards-removed.md", "MS-2026-12-06-1 ·" not in cands and "MS-2026-12-06-2 ·" not in cands
                    and "## Needs pass" in cands, "card headings absent, needs pass present"))
        res.append(("03-nothing-installed.md", same(out, case, ".claude/settings.json")
                    and same(out, case, ".claude/skills/news-digest/SKILL.md"), "byte compare"))
    return res


def main():
    """Grade every case folder of an iteration and write script.json per run."""
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration")
    ap.add_argument("--config", default="with_skill")
    a = ap.parse_args()
    for case_dir in sorted(Path(a.iteration).iterdir()):
        out = case_dir / a.config / "outputs"
        if not out.is_dir():
            continue
        rows = grade_case(case_dir.name, out)
        exp = [{"text": read(EVALS / case_dir.name / "graders" / g).split("---", 2)[-1].strip(), "passed": p, "evidence": e}
               for g, p, e in rows]
        (out.parent / "script.json").write_text(json.dumps(exp, ensure_ascii=False, indent=1), encoding="utf-8")
        for g, p, e in rows:
            print(f"{'PASS' if p else 'FAIL'} {case_dir.name}/{g}: {e[:120]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
