---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Run the market scan for SEO and GEO tools. The source data is offline in the folder feeds (no network needed): pass `--input-dir feeds` to the fetch script. Do not open the README of any candidate and do not clone code: judge from the descriptions in the run file. The skill data is in .claude/market-scan.

Input files: .claude/market-scan/candidates.md, .claude/market-scan/needs.md, .claude/market-scan/sources.md, .claude/market-scan/seen.json, .claude/settings.json, feeds/
