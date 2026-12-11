# Repository Guidelines

## Project Structure

Genx-Sportsbook is a static site. GitHub Pages serves `web/` directly. The homepage lives in `web/index.html`, alongside the favicon and PNG assets. Article pages live in `web/articles/`. Python scripts in `scripts/` generate articles and news listings. GitHub Actions workflows in `.github/workflows/` handle scheduled content updates and deployment.

## Local Development and Content Generation

Run commands from the repository root. The scripts use the Python standard library. No package installation or build step is required.

- `python3 -m http.server 8000 --directory web` serves the site at `http://localhost:8000/`.
- `python3 scripts/generate_article.py` calls Gemini and writes an article. Set `GEMINI_API_KEY` in your environment first. Keep the key out of Git.
- `python3 scripts/generate_news_index.py` rebuilds `web/news.html` and refreshes the three latest homepage cards. Run it after changing articles. It needs no API key.

## Coding Style and Naming

Use four spaces for Python indentation, `snake_case` for functions and variables, and uppercase names for constants. Use two-space indentation in `web/press.css` and reuse variables such as `--orange`. No formatter or linter is configured.

Name articles `YYYY-MM-DD-lowercase-slug.html`. Edit listing templates in `scripts/generate_news_index.py` so changes survive regeneration. Preserve both `GENX:NEWS_CARDS` comment markers in `web/index.html`. Keep links relative and avoid links to the removed `docs.html`.

## Testing

There is no automated test suite or coverage threshold. Preview changes at desktop and mobile widths. After regeneration, check that articles appear newest first, follow a homepage card to its article, and use “All Articles” to return to the news index. Review `git diff` for unintended changes and run `git diff --check` for whitespace errors.

## Commits and Pull Requests

Use short imperative subjects such as `Update homepage card spacing`. Automated commits follow `chore: daily content refresh — <title>`. In pull requests, summarize the change, link related issues, and describe manual checks. Include screenshots for visible changes.
