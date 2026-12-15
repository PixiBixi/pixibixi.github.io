---
name: wiki-seo
description: >-
  Use when asked how the PixiBixi wiki (pixibixi.github.io, wiki.jdelgado.fr) does in search, or handed a Google Search Console export of it, "comment améliorer mon SEO ?", "je t'ai export Analytics en csv", "tu as la 28j là", "quelles pages retitrer", "est-ce que les nouveaux titres ont marché". Covers reading the export, picking the pages worth a new title or a merge, and re-measuring against the previous export. Not for writing or rewording an article (pixibixi-wiki-article) or checking its facts (wiki-fact-check).
---

# Reading Search Console for the wiki

The export says where the wiki is seen and not clicked. The script does the counting, this file holds the judgment: which of those pages a title can fix, and which it cannot.

## 1. Get an export that can carry a verdict

Search Console, Performance, search type Web, date range 28 days or more, Export, zip. A 24 hour export holds about 10 clicks: every per-page CTR in it is noise, and the script refuses it. When the user hands one over, say so and ask for the 28 day one before concluding anything.

## 2. Run the report

From the wiki repository (`PixiBixi/pixibixi.github.io`), with the zip where the user saved it:

```bash
uv run scripts/gsc_report.py "$HOME/Downloads/export.zip" --keep
```

- Do not unzip the export: the French file names carry accents that `unzip` fails to write (`write error (disk full?)`), the script reads the zip in memory.
- `--keep` copies the export to `~/.local/share/wiki-seo/`. The next run compares against the most recent kept export that ends before the new one starts.
- `--page /linux/cli/ss/` (repeatable) forces a page into the comparison, for the pages changed last time.
- Exit 2 means no verdict (hourly export, under 28 days, not an export): report that, never a partial reading.

## 3. Decide, section by section

| The report shows | Do | Why |
|---|---|---|
| A page 1 page nobody clicks, and its queries ask what the article answers | Retitle: H1 and `description` start with the words of the query | The page is already ranked, only the snippet loses the click |
| The same, but the query is the bare name of a tool ("cocogitto", "php sury") | Nothing | The searcher wants the official site |
| The same, but the intent is a consumer one ("monter une image iso" wants a Windows program) | Nothing | No title turns that reader into a visitor |
| Two pages on the same queries, one far behind | Merge the weaker into the stronger, with a redirect | They split the impressions and neither reaches the top |
| The article matches the intent, sits at position 5 to 10, title already keyed on the query | Internal links from related articles, then backlinks | On-page work is done, only position is left |
| High CTR on exact queries (a parameter, an error message) | Note it as the kind of article to write next | That is where a small wiki wins |

Before blaming a title, check when the page last changed (`git log -1 --format=%cs -- docs/path.md`): a page rewritten inside the export window is measured mostly on its old version.

The export has no query per page table. Which query lands on which page is inferred from the two lists, and the queries CSV only covers the top 1000 queries, about a third of the impressions on this site. Say so when a page's impressions are not explained by the visible queries.

"Pages sharing a slug" is a hint, not a verdict: `cisco/dns` and `web/dns` share a slug and nothing else. Open both before proposing a merge.

## 4. Report, then wait

Answer in French, short: one line of diagnostic with the period and the totals, what is worth doing, what is not and why. Nothing is edited at this point.

For each page to retitle, offer 3 H1 variants and 3 descriptions and let the author pick: the rules are in `pixibixi-wiki-article` (`references/style.md`, "Le H1"). Load it before writing a title.

## 5. Apply

A retitle is the H1, the `description`, and the hardcoded label in `docs/index.md`.

A merge, in order:

1. Carry over what the weaker page says and the stronger does not, tags included.
2. Delete the weaker page and its `factcheck/` entry.
3. In `properdocs.yml`, redirect the old path to the stronger page (`'old.md': 'new.md#anchor'`), and repoint every existing redirect that targeted the deleted page: a redirect to a missing file fails the strict build.
4. Remove its links from `docs/index.md` and the section `index.md`.
5. Build with `--strict`, then read the redirect in the built `index.html` and check the anchor exists in the target page.

One commit per scope, one PR for the sweep. After the deploy job, GitHub Pages can serve the old page for a minute: retry before calling it a failure.

## 6. Re-measure

Offer a reminder (`tickler`) 4 weeks after the merge, so the next 28 day window sits entirely after the change. Its notes carry the pages to pass as `--page`.
