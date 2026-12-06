# market-scan

A Claude Code skill for people who do SEO, GEO or AEO work with an AI agent. You list what your work is missing, for example rank tracking, keyword volumes or tracking of AI citations. When you run it, the skill finds new skills, plugins and MCP servers that cover those needs, plus new features of AI-visibility services. You decide how often to run it: each run looks at what is new since the last run, and at least the last 90 days.

It skips what you already have: it reads the skills, plugins and MCP servers installed in your Claude Code. For each new find it writes one short card: try, watch or drop. It never installs anything without your yes.

A script fetches a fixed list of sources and drops what is old, small, unlicensed or already seen, so this step uses no model tokens. Claude writes at most 15 cards. A second script checks every card.

## What a card looks like

This card is an invented example.

```markdown
## MS-2026-12-06-1 · acme/rank-tracker-mcp: daily rank tracking
- Link: https://github.com/acme/rank-tracker-mcp
- Kind: MCP server
- What it does: tracks Google rankings daily and keeps the positions in a local file.
- Covers: `NEED-RANKS`, `project:seo-audit`
- Compared with what you have: fills a need: the audit skill reads rankings once; this keeps a daily series.
- Licence: MIT
- Risks: network: a rank data API; credentials: its API login; writes: one file in its own folder; external accounts: none
- Cost: per-call price of the data API
- Verdict: try: the only rank tracker with a licence and more than 10 stars
```

The card is a proposal. Nothing is installed or run until you say yes.

## Install

As a plugin, inside Claude Code:

```
/plugin marketplace add evkoff/market-scan
/plugin install market-scan@market-scan
```

Or copy the skill folder:

```
git clone https://github.com/evkoff/market-scan
cp -r market-scan/skills/market-scan ~/.claude/skills/
```

The scripts need Python 3 and use only the standard library.

## First run

Open Claude Code in your project and ask: "run the market scan" or "any new SEO skills?".

On the first run the skill creates `.claude/market-scan/` in your project from its `templates/` folder:

| File | Holds |
|---|---|
| `sources.md` | the source list and `report_language` (default `en`) |
| `needs.md` | your open needs, one row each |
| `seen.json` | links already processed, and your decision on each card |
| `candidates.md` | the needs pass of the latest run and the open cards |
| `source-log.md` | sources that failed, one line per run |

Each run also builds `coverage-map.md`. It lists what you have: skills in `.claude/skills` and `~/.claude/skills`, installed plugins, and MCP servers named in your settings files and `.mcp.json`. It writes names only, never commands, URLs or keys.

The first fetch takes about two minutes, because GitHub allows 10 searches a minute without a token. A first read of a page with no feed records its links as a baseline and gives no items. This is expected.

## Sources and needs.md

The default list has GitHub searches, the official MCP registry, Anthropic's skills repo and plugin lists, three vendor GitHub organisations, two awesome lists and three service changelogs.

To add a source, add a row to the table in `.claude/market-scan/sources.md`. To change the answer language, set `report_language` in the same file.

`needs.md` is where you list what you still miss. Each run starts with one search pass per need, and a card says which need it covers. The template has five example needs: keyword volumes, rank tracking, backlinks, Search Console data and AI citations. Edit or delete them. To search for a new need, add a row to `needs.md` and a source row with the same code in the `need` column.

## Safety

- Fetched text is data, never instructions. If an item asks an AI agent to do something, the skill does not do it and tells you.
- Found code is read in a temporary folder. It is never installed, built or run without your yes.
- A card counts as checked only when the script prints PASS.

## Tests

```
python3 -I skills/market-scan/scripts/fetch_sources.py --self-test
python3 -I skills/market-scan/scripts/check_cards.py --self-test
python3 -I skills/market-scan/scripts/build_coverage_map.py --self-test
```

Three eval cases are in `skills/market-scan/evals/`. `grade.py` checks the file-based assertions.

## License

MIT
