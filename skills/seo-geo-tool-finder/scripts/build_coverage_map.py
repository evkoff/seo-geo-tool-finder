#!/usr/bin/env python3
"""Build coverage-map.md: what the user already has, so every seo-geo-tool-finder card names what it competes with.

Purpose: a card is useful only when it says which installed skill, plugin or MCP server
a found tool would replace, improve or complete, or which open need of needs.md it would
fill. This script finds all of that on disk, with no model tokens:
  - skills of <project>/.claude/skills and of ~/.claude/skills (code `project:<name>`, `user:<name>`);
  - installed plugins from ~/.claude/plugins/installed_plugins.json (code `plugin:<name>`);
  - MCP servers named in .mcp.json, .claude/settings.json, .claude/settings.local.json,
    ~/.claude/settings.json and ~/.claude.json (code `mcp:<name>`). Only the name and the
    transport are written, never commands, URLs, keys or arguments;
  - the open needs of needs.md (code `NEED-...`): searched first on every run;
  - the code NEW, for a tool that covers nothing the user has.
Nothing is written except the output file.

Usage:
  build_coverage_map.py [--project-root .] [--home ~] [--needs .claude/seo-geo-tool-finder/needs.md] \
      --out .claude/seo-geo-tool-finder/coverage-map.md
  build_coverage_map.py --self-test
Standard library only.
"""

import argparse
import datetime as dt
import json
import re
import sys
import tempfile
from pathlib import Path

NEED_RE = re.compile(r"^NEED-[A-Z0-9-]+$")


def short(text, limit=140):
    """First sentence of text, cut to limit characters; pipes escaped for a table."""
    first = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    if len(first) > limit:
        first = first[:limit].rsplit(" ", 1)[0] + " ..."
    return first.replace("|", "/")


def skill_dirs(root):
    """[(name, description)] for every folder of root with a SKILL.md, workspaces skipped."""
    out = []
    root = Path(root).expanduser()
    if not root.is_dir():
        return out
    for d in sorted(root.iterdir()):
        f = d / "SKILL.md"
        if not d.is_dir() or d.name.endswith("-workspace") or not f.exists():
            continue
        m = re.search(r"^description:\s*(.+)$", f.read_text(encoding="utf-8", errors="replace"), re.M)
        out.append((d.name, short(m.group(1).strip().strip("\"'") if m else "")))
    return out


def plugins(installed_file):
    """[(name, description)] of the installed plugins; the description comes from plugin.json."""
    try:
        data = json.loads(Path(installed_file).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = {}
    for key, entries in (data.get("plugins") or {}).items():
        name = key.split("@")[0]
        desc = ""
        for e in entries or []:
            base = Path(e.get("installPath", ""))
            try:
                meta = json.loads((base / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
                desc = short(meta.get("description", ""))
            except (OSError, ValueError):
                pass
            n = len(list((base / "skills").glob("*/SKILL.md"))) if base.is_dir() else 0
            if n:
                desc = (desc + f" ({n} skill{'s' if n != 1 else ''})").strip()
        out[name] = desc
    return sorted(out.items())


def mcp_servers(project_root, home):
    """[(name, transport, file)] of the MCP servers named in the known config files. No secrets are read out."""
    root, home = Path(project_root), Path(home).expanduser()
    files = [root / ".mcp.json", root / ".claude" / "settings.json", root / ".claude" / "settings.local.json",
             home / ".claude" / "settings.json", home / ".claude.json"]
    found = {}
    for f in files:
        try:
            servers = json.loads(f.read_text(encoding="utf-8")).get("mcpServers") or {}
        except (OSError, ValueError, AttributeError):
            continue
        for name, conf in servers.items():
            kind = (conf or {}).get("type") or ("http" if (conf or {}).get("url") else "stdio")
            found.setdefault(name, (kind, f.name))
    return [(n, k, f) for n, (k, f) in sorted(found.items())]


def read_needs(needs_path):
    """[(code, need, what the user does now)] from the table of needs.md."""
    p = Path(needs_path)
    rows = []
    if not p.exists():
        return rows
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        code = cells[0].strip("` ")
        if len(cells) >= 2 and NEED_RE.match(code):
            rows.append((code, cells[1], cells[2] if len(cells) > 2 else "-"))
    return rows


def build(project_root, home, needs_path, today=None):
    """Return the coverage map as markdown text."""
    home = Path(home).expanduser()
    pr = skill_dirs(Path(project_root) / ".claude" / "skills")
    us = skill_dirs(home / ".claude" / "skills")
    pl = plugins(home / ".claude" / "plugins" / "installed_plugins.json")
    mcp = mcp_servers(project_root, home)
    needs = read_needs(needs_path)
    today = today or dt.date.today().isoformat()
    out = ["# Coverage map", "",
           f"Built by `build_coverage_map.py` on {today}. Do not edit by hand: run the script again.",
           "A seo-geo-tool-finder card names one or more codes from the first column of a table below.", ""]
    if needs:
        out += ["## Open needs (searched first on every run)", "",
                "| code | what is missing | what the user does now |", "|---|---|---|"]
        out += [f"| `{c}` | {n.replace('|', '/')} | {w.replace('|', '/')} |" for c, n, w in needs]
        out.append("")
    for title, rows, fmt in (
            ("Project skills", pr, lambda n, d: f"| `project:{n}` | {d} |"),
            ("User-level skills", us, lambda n, d: f"| `user:{n}` | {d} |"),
            ("Installed plugins", pl, lambda n, d: f"| `plugin:{n}` | {d} |")):
        if rows:
            out += [f"## {title}", "", "| code | what it does |", "|---|---|"] + [fmt(n, d) for n, d in rows] + [""]
    if mcp:
        out += ["## MCP servers", "", "| code | what it is |", "|---|---|"]
        out += [f"| `mcp:{n}` | {k} server named in {f} |" for n, k, f in mcp] + [""]
    out += ["## Other", "", "| code | what it means |", "|---|---|",
            "| `NEW` | Covers nothing the user has: a new capability. The card says why it may be needed. |", ""]
    return "\n".join(out)


def codes(map_text):
    """Every code of a coverage map: the backticked first cell of its table rows."""
    return set(re.findall(r"^\|\s*`([^`]+)`\s*\|", map_text, re.M))


def self_test():
    """Build a map from a small fixture and check needs, skills, plugins, MCP servers and the no-secrets rule."""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for root, name, desc in (("proj/.claude/skills", "seo-audit", "Audits a page. More."),
                                 ("home/.claude/skills", "seo-cluster", "Topic clusters | hubs.")):
            (t / root / name).mkdir(parents=True)
            (t / root / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {desc}\n---\n", encoding="utf-8")
        (t / "proj/.claude/skills/x-workspace").mkdir()
        plug = t / "home/plugins-cache/acme-seo"
        (plug / ".claude-plugin").mkdir(parents=True)
        (plug / ".claude-plugin/plugin.json").write_text(json.dumps({"description": "SEO checks."}), encoding="utf-8")
        (plug / "skills/one").mkdir(parents=True)
        (plug / "skills/one/SKILL.md").write_text("---\nname: one\n---\n", encoding="utf-8")
        (t / "home/.claude/plugins").mkdir(parents=True)
        (t / "home/.claude/plugins/installed_plugins.json").write_text(json.dumps(
            {"plugins": {"acme-seo@market": [{"installPath": str(plug)}]}}), encoding="utf-8")
        (t / "proj/.mcp.json").write_text(json.dumps(
            {"mcpServers": {"gsc": {"command": "npx", "args": ["--token", "SECRET-VALUE"]}}}), encoding="utf-8")
        (t / "home/.claude.json").write_text(json.dumps(
            {"mcpServers": {"serp": {"type": "http", "url": "https://secret.example/mcp"}}}), encoding="utf-8")
        (t / "needs.md").write_text("| code | need | now |\n|---|---|---|\n| `NEED-RANKS` | Rank tracking | none |\n"
                                    "| `bad` | x | y |\n", encoding="utf-8")
        text = build(t / "proj", t / "home", t / "needs.md", "2026-12-06")
        c = codes(text)
        for code in ("NEED-RANKS", "project:seo-audit", "user:seo-cluster", "plugin:acme-seo", "mcp:gsc", "mcp:serp", "NEW"):
            assert code in c, code
        assert "project:x-workspace" not in c and "bad" not in c
        assert "SECRET-VALUE" not in text and "secret.example" not in text
        assert "Topic clusters / hubs." in text and "SEO checks. (1 skill)" in text
        empty = build(t / "none", t / "none", t / "missing.md", "2026-12-06")
        assert codes(empty) == {"NEW"} and "Open needs" not in empty
    print("self-test passed")
    return 0


def main():
    """Command-line entry: build the map or run the self-test."""
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project-root", default=".")
    ap.add_argument("--home", default="~")
    ap.add_argument("--needs", default=".claude/seo-geo-tool-finder/needs.md")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    text = build(a.project_root, a.home, a.needs)
    Path(a.out).write_text(text, encoding="utf-8")
    print(f"codes: {len(codes(text))}, open needs: {len(read_needs(a.needs))} -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
