# SEO/GEO tool finder: sources

The skill `seo-geo-tool-finder` fetches only the hosts in the table below (GET, read only).
Its script refuses any other host (`fetch_sources.py allowed`). To add a source, add a row here,
then check that it answers.

report_language: en

`report_language` is the language of your answers and of the card text (a code such as en, de, es).
Card labels such as "Covers:" and "Verdict:" stay in English, because the check script reads them.

How to read the table:
- `source`: the access path. `ghsearch:` GitHub repository search (no token: 10 searches a minute;
  the script adds `pushed:>=<window start> fork:false`); `ghorg:` a vendor's GitHub repos;
  `ghdir:` the folders of a repo path; `marketplace:` a Claude Code plugin marketplace file;
  `registry:` the official MCP registry search (registry.modelcontextprotocol.io/v0/servers);
  `awesome:` the raw README of an awesome list; `top:` a changelog page (newest entries);
  `list:` an index page with no feed (links under its path); a plain URL is an RSS or Atom feed.
- `kind`: `official` and `vendor` rows skip the stars floor and the licence drop; `community`
  rows keep only repos with a licence and at least 10 stars (`STARS_FLOOR` in the script).
- `match`: a keyword regex on the name and description; `\|` stands for "or".
- `need`: the code of a need in `needs.md` this search serves. Leave it empty for a general search.
  The five example needs of the template have searches here: change both files together.

## Sources

| id | name | kind | source | match | need |
|---|---|---|---|---|---|
| need-volumes | GitHub: keyword research and volume tools | community | ghsearch:keyword research mcp | | NEED-VOLUMES |
| need-volumes-skill | GitHub: keyword volume skills | community | ghsearch:keyword volume seo claude | | NEED-VOLUMES |
| need-ranks | GitHub: rank tracking | community | ghsearch:rank tracker seo | | NEED-RANKS |
| need-backlinks | GitHub: backlink tools | community | ghsearch:backlinks seo | | NEED-BACKLINKS |
| need-gsc | GitHub: Search Console servers and skills | community | ghsearch:"search console" mcp | | NEED-GSC-DATA |
| reg-keyword | MCP registry: keyword | community | registry:keyword | | NEED-VOLUMES |
| reg-serp | MCP registry: SERP and ranks | community | registry:serp | | NEED-RANKS |
| reg-backlink | MCP registry: backlink | community | registry:backlink | | NEED-BACKLINKS |
| reg-gsc | MCP registry: Search Console | community | registry:search-console | | NEED-GSC-DATA |
| need-ai-citations | GitHub: AI visibility and citation tracking | community | ghsearch:ai visibility mcp | | NEED-AI-CITATIONS |
| reg-ai-visibility | MCP registry: AI visibility | community | registry:visibility | | NEED-AI-CITATIONS |
| gh-seo-claude | GitHub: SEO for Claude | community | ghsearch:seo claude | | |
| gh-seo-skill | GitHub: SEO agent skills | community | ghsearch:seo agent skill | | |
| gh-seo-mcp | GitHub: SEO MCP servers | community | ghsearch:seo mcp | | |
| gh-geo | GitHub: generative engine optimization | community | ghsearch:"generative engine optimization" | | |
| gh-aeo | GitHub: answer engine optimization and AI visibility | community | ghsearch:"answer engine optimization" OR "ai visibility" | | |
| reg-seo | MCP registry: SEO | community | registry:seo | | |
| anthropic-skills | Anthropic skills repo | official | ghdir:anthropics/skills/skills | | |
| plugins-official | Claude Code official plugin marketplace | official | marketplace:https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json | \bseo\b\|\bgeo\b\|\baeo\b\|search engine\|ai search\|ai visibility\|llms\.txt\|schema markup\|structured data\|keyword\|backlink\|serp\|rank track\|search console\|webmaster | |
| plugins-knowledge | Anthropic knowledge-work plugins | official | marketplace:https://raw.githubusercontent.com/anthropics/knowledge-work-plugins/main/.claude-plugin/marketplace.json | \bseo\b\|\bgeo\b\|\baeo\b\|search engine\|ai search\|ai visibility\|keyword\|backlink\|serp\|search console\|marketing | |
| vendor-dataforseo | DataForSEO repos | vendor | ghorg:dataforseo | \bmcp\b\|skills?\b\|claude\|codex\|\bagents?\b | |
| vendor-semrush | Semrush repos | vendor | ghorg:semrush | \bmcp\b\|skills?\b\|claude\|codex\|\bagents?\b | |
| vendor-ahrefs | Ahrefs repos | vendor | ghorg:ahrefs | \bmcp\b\|skills?\b\|claude\|codex\|\bagents?\b | |
| awesome-list-a | awesome-claude-skills, list A | community | awesome:https://raw.githubusercontent.com/travisvn/awesome-claude-skills/main/README.md | \bseo\b\|\bgeo\b\|\baeo\b\|search engine\|ai search\|ai visibility\|llms\.txt\|schema\|keyword\|backlink\|serp\|search console | |
| awesome-list-b | awesome-claude-skills, list B | community | awesome:https://raw.githubusercontent.com/ComposioHQ/awesome-claude-skills/master/README.md | \bseo\b\|\bgeo\b\|\baeo\b\|search engine\|ai search\|ai visibility\|llms\.txt\|schema\|keyword\|backlink\|serp\|search console | |
| otterly-blog | Otterly.AI blog (no changelog page) | service | list:https://otterly.ai/blog | mcp\|api\|integration\|agent\|launch\|new feature\|export\|looker | |
| profound-changelog | Profound changelog | service | top:https://www.tryprofound.com/changelog | | |
| peec-changelog | Peec AI changelog | service | top:https://peec.ai/changelog | | |
