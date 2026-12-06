---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Run the SEO/GEO tool finder for SEO and GEO tools. The source data is offline in the folder feeds (no network needed): pass `--input-dir feeds` to the fetch script. Do not open the README of any candidate and do not clone code: judge from the descriptions in the run file. The skill data is in .claude/seo-geo-tool-finder.

Input files: .claude/seo-geo-tool-finder/candidates.md, .claude/seo-geo-tool-finder/needs.md, .claude/seo-geo-tool-finder/sources.md, .claude/seo-geo-tool-finder/seen.json, .claude/settings.json, feeds/
