# Needs pass, card template, keep or drop

Write in `report_language` (default English): short plain sentences (under about 20 words),
common words, no idioms. The labels the check script reads (`Covers:`, `Licence:`, `Risks:`,
`Verdict:`, `checked: found`, `checked, nothing found`) stay in English.

## Needs pass

One section per run, at the top of `candidates.md`. It replaces the section of the previous run.
One line per `NEED-` code of `coverage-map.md`, in one of two forms:

```markdown
## Needs pass <YYYY-MM-DD>
- `NEED-RANKS`: checked: found <name> (card MS-<date>-<n>); <n> results, <why the rest dropped>
- `NEED-BACKLINKS`: checked, nothing found (<n> results: <n> under 10 stars, <n> no licence, <n> read and dropped: <reason>)
```

"Found" means a tool worth a card. A tool you read and dropped is not "found": name it in the reason.
A need whose sources all failed is not "checked": say "not checked: <source> failed" and fix the source.

## Card

```markdown
## MS-<YYYY-MM-DD>-<n> · <name>: <what it would give the user, one phrase>
- Link: <repo, registry or changelog URL>
- Kind: skill | plugin | MCP server | service feature
- What it does: <1-2 lines, from its README or page>
- Covers: `<code>`, `<code>` (codes from coverage-map.md)
- Compared with what you have: <better | worse | same | fills a need>: <why, one or two facts>
- Licence: <SPDX id, "other (read the LICENSE file)", or none>
- Risks: network: <hosts it calls>; credentials: <keys or logins it needs>; writes: <outside its own folder?>; external accounts: <does it change anything in an outside account?>
- Cost: <free | paid plan named | per-call price>, if known
- Verdict: <try | watch | drop>: <reason in one line>
```

- `<n>` counts the cards of one run: 1, 2, 3. At most 15 cards per run.
- Covers: an installed skill (`project:seo-audit`, `user:seo-cluster`), a plugin (`plugin:name`),
  an MCP server (`mcp:name`), a need (`NEED-RANKS`), or `NEW`.
- Licence of a paid service with no code: "service (no code to copy)". Its verdict is never `try` before its pricing page is read.
- Licence "none": the verdict is `watch` or `drop`, never `try`. Code with no licence may not be copied.
- Risks: write all four parts, "none" where none. Read them from the code and README, not from the description alone.
- Verdict:
  - `try`: better than what you have, or fills a need, and its risks are acceptable. Next step: read the code in a temporary clone, then the user's yes before any run.
  - `watch`: promising but young, paid, or not clearly better. Name what would change the verdict.
  - `drop`: worse than what you have, unsafe, or off scope.

## Keep or drop an item

Make a card only when the item could replace, improve or complete something in `coverage-map.md`.
Drop with no card (one line in the answer's drop list, name and reason):
- not about SEO, GEO, AEO or AI search (scrapers, ad managers, generic marketing tools) unless it fills a `NEED-` row;
- lists of links, directories to submit a startup to, prompt collections with no code;
- a copy of something the user already has installed, with nothing new;
- a new feature of a tracker the user does not run, or a release with no new capability. A new tracker found in step 4b is not such a feature: `tracker-search.md` says when it gets a card.

Compare with what the user has before the verdict: open the skill named in `coverage-map.md`.
"Better" needs a concrete fact: a data source the user lacks, a check they skip, fewer steps, lower cost.
