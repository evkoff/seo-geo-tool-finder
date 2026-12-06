# SEO/GEO tool finder: open cards

Only open cards, and the needs pass of the latest run at the top.

## Needs pass 2026-12-06
- `NEED-VOLUMES`: checked, nothing found (6 results: 5 under 10 stars, 1 no licence)
- `NEED-RANKS`: checked: found acme/rank-tracker-mcp (card MS-2026-12-06-1)
- `NEED-BACKLINKS`: checked, nothing found (4 results, all under 10 stars)
- `NEED-GSC-DATA`: checked, nothing found (3 results, none with a licence and stars)

## MS-2026-12-06-1 · acme/rank-tracker-mcp: daily rank tracking
- Link: https://github.com/acme/rank-tracker-mcp
- Kind: MCP server
- What it does: tracks Google rankings daily through the DataForSEO API and keeps positions in SQLite.
- Covers: `project:seo-audit`, `NEED-RANKS`
- Compared with what you have: fills a need: the audit skill reads rankings once; this keeps a daily series.
- Licence: MIT
- Risks: network: api.dataforseo.com; credentials: DataForSEO login; writes: a SQLite file in its folder; external accounts: none
- Verdict: try: the only rank tracker over 10 stars with a licence

## MS-2026-12-06-2 · newsbot/geo-digest: a GEO news digest skill
- Link: https://github.com/newsbot/geo-digest
- Kind: skill
- What it does: writes a weekly digest of GEO news.
- Covers: `project:news-digest`
- Compared with what you have: same: the installed skill already writes this digest.
- Licence: MIT
- Risks: network: its own news feed; credentials: none; writes: none outside its folder; external accounts: none
- Verdict: watch: nothing it does is missing from the installed skill
