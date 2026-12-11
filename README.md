# Genx Sportsbook

Genx Sportsbook is a sports prediction market publication in development. It publishes AI-generated analysis of the factors that shape sports odds. The homepage features the three newest articles, with the full collection available in the archive.

## Run locally

From the repository root, start a static server with Python 3.10 or newer.

```sh
python3 -m http.server 8000 --directory web
```

Open the [homepage](http://localhost:8000/) or [archive](http://localhost:8000/news.html). The site runs directly from `web/` with no build step, package installation, or API key.

## Make changes

| To change | Edit |
| --- | --- |
| Homepage layout and copy | [web/index.html](web/index.html) |
| Homepage and archive styling | [web/press.css](web/press.css) |
| Archive layout and story cards | [scripts/generate_news_index.py](scripts/generate_news_index.py) |
| Prompts and layout for future articles | [scripts/generate_article.py](scripts/generate_article.py) |
| Published articles | [web/articles/](web/articles/) |

After adding, editing, or removing an article, rebuild the listings.

```sh
python3 scripts/generate_news_index.py
```

The script rewrites `web/news.html` and replaces the content between the `GENX:NEWS_CARDS` markers in `web/index.html`. Keep both markers intact. For hand-written articles, follow an existing page’s title, category, date, and deck markup so the index can extract them.

## Generate an article

Set `GEMINI_API_KEY` in your shell environment. Keep it out of Git. The first command calls Gemini and writes a dated HTML file. The second updates the listings.

```sh
python3 scripts/generate_article.py
python3 scripts/generate_news_index.py
```

Review the article and generated changes before committing. Preview the homepage and archive at desktop and mobile widths, then open a story and check its **All Articles** link.

## Publishing

[Daily Content Refresh](.github/workflows/daily-content.yml) runs at 01:00 UTC or on manual dispatch. It uses the `GEMINI_API_KEY` repository secret to generate an article, refresh the listings, and commit the changes.

[Deploy Genx Website to Pages](.github/workflows/deploy-pages.yml) publishes `web/` after a successful refresh on `main` or a push to `main` that changes files under `web/`. You can also run it manually from GitHub Actions.

## Rebranding

Use the [Genx rebrand skill](.agents/skills/genx-rebrand/SKILL.md) for coordinated design and editorial changes. It includes a script to compare article content and paths before and after a redesign.
