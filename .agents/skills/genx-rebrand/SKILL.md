---
name: genx-rebrand
description: Rebrand the Genx Sportsbook static site, refresh its editorial voice, or migrate existing articles and future publishing templates to a shared visual identity. Use for coordinated design or content changes across Genx pages. Skip for routine article publication, unrelated sites and deployment-only tasks.
---

# Genx rebrand

## Set the direction

Read the current brief, repository instructions, working tree and live templates. Respect narrower requests such as copy-only or archive-only work. Use the current working files as the baseline, including unpublished edits.

For a refresh in the established style, pair bold sports editorial art with restrained language. Default to a dark theme across the homepage, archive, existing articles and generators, regardless of OS preference. Use charcoal backgrounds, raised dark panels, warm off-white type, orange accents, condensed display type and a readable serif article column. Keep light backgrounds opt-in by explicit request. Use shared CSS tokens. Check text contrast (4.5:1 for normal text and 3:1 for large text), keyboard focus, hover states, category tags and statistics. Check artwork on dark backgrounds for pale rectangles, lost detail or seams. Prefer the dark hero asset when available. Let the artwork carry the drama. Keep any humour understated. Follow a new creative brief when supplied.

Describe the product’s actual stage. “What moves the odds?” and a short explanation of how team news or rule changes affect prices are useful starting points. Avoid joke tickers, manufactured urgency, promises of returns, invented sources or implied access to live data. Preserve AI disclosures. Keep retired Live Odds and docs links out of navigation unless explicitly restored.

## Protect the archive

From the repository root, point SKILL at this skill directory. Save a temporary baseline before edits.

```sh
SKILL=".agents/skills/genx-rebrand"
baseline=$(mktemp)
python3 "$SKILL/scripts/archive_check.py" snapshot "$baseline"
```

Inspect the oldest, newest and unusually structured articles. Preserve URLs, dates, statistics, warnings and attribution. For design work preserve prose too. When editing published copy, limit changes to the requested scope and review every reported difference. Never regenerate historical stories through Gemini.

## Update the sources

- Edit the homepage in `web/index.html`. Preserve the paired GENX:NEWS_CARDS comments. Put shared design rules in `web/press.css`. Check fonts, favicon, hero image, alt text and relative URLs from both directory depths.
- Edit archive navigation, card markup and archive copy in `scripts/generate_news_index.py`. The script overwrites `web/news.html` and the homepage cards. Preserve the title suffix, category, date and deck markup used by its parser or update the parser and verify extracted values.
- Update `build_html` in `scripts/generate_article.py` and migrate existing `web/articles/*.html` with a scoped transformation if markup changes. Prefer shared CSS for visual changes. Check exceptions before replacing repeated wrappers.
- For editorial changes, align both Gemini prompts, titles, decks and excerpts. Allow missing statistics. Keep hypothetical examples labelled. Prompt changes cannot verify facts.

## Verify and deliver

Run `python3 scripts/generate_news_index.py` twice and compare outputs for stability. Run the archive check below and inspect the diff. A missing field may mean the parser needs updating.

```sh
python3 "$SKILL/scripts/archive_check.py" check "$baseline"
git diff --check
python3 -m http.server 8000 --directory web
```

Preview the homepage, archive and representative articles at narrow mobile and desktop widths. Check wrapping, contrast, navigation, card order, random article links if present, and pages with long titles or multiple stats. Smoke-test the article renderer with offline sample data including an empty stats array. Avoid a live generation call for a layout test.

Report what changed, any intentional editorial differences, verification limits and publication status. Commit or push only when requested. A push to main touching web files can publish the site.
