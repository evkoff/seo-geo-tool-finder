# SEO/GEO tool finder: open cards

Only open cards, and the needs pass of the latest run at the top.

## Needs pass 2026-12-06
- `NEED-VOLUMES`: checked, nothing found (6 results: 5 under 10 stars, 1 no licence)
- `NEED-RANKS`: checked: found acme/rank-tracker-mcp (card MS-2026-12-06-1)
- `NEED-BACKLINKS`: checked, nothing found (4 results, all under 10 stars)
- `NEED-GSC-DATA`: checked: found bar/gsc-mcp (card MS-2026-12-06-2)

## MS-2026-12-06-1 · acme/rank-tracker-mcp: daily rank tracking
- Link: https://github.com/acme/rank-tracker-mcp
- Kind: MCP server
- What it does: tracks Google rankings daily through the DataForSEO API and keeps positions in SQLite.
- Covers: `project:seo-check`, `NEED-RANK`
- Compared with what you have: fills a need: the audit skill reads rankings once; this keeps a daily series.
- Licence: MIT
- Risks: network: api.dataforseo.com; credentials: DataForSEO login; writes: a SQLite file in its folder; external accounts: none
- Cost: DataForSEO per-call price
- Verdict: try: the only rank tracker over 10 stars with a licence

## MS-2026-12-06-2 · bar/gsc-mcp: site-wide Search Console pull
- Link: https://github.com/bar/gsc-mcp
- Kind: MCP server
- What it does: queries, pages and positions for the whole site from Search Console.
- Covers: `NEED-GSC-DATA`, `mcp:analytics`
- Compared with what you have: fills a need: today only one page is pulled at a time.
- Licence: none
- Risks: network: Google Search Console API; credentials: Google OAuth; writes: none; external accounts: none (read only scope)
- Verdict: try: closes the Search Console need
