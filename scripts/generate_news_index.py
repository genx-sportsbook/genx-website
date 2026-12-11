#!/usr/bin/env python3
"""
Scans web/articles/ for HTML files, extracts metadata from each article,
and writes a complete web/news.html news index page.

No Gemini required — pure file scanning and HTML generation.
"""

import os
import re
from datetime import date, datetime

TODAY = date.today()
DATE_STR = TODAY.strftime("%-d %B %Y")


def parse_date(date_str: str) -> datetime:
    """Parse article date string, trying both %-d and %d formats."""
    date_str = date_str.strip()
    try:
        return datetime.strptime(date_str, "%-d %B %Y")
    except ValueError:
        pass
    try:
        return datetime.strptime(date_str, "%d %B %Y")
    except ValueError:
        pass
    # Last-resort fallback
    return datetime.min


def strip_tags(html: str) -> str:
    """Remove HTML tags from a string."""
    return re.sub(r"<[^>]+>", "", html).strip()


def extract_article_meta(filepath: str, filename: str) -> dict | None:
    """Extract metadata from an article HTML file. Returns None on failure."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError:
        return None

    # Title
    m = re.search(r"<title>(.*?) \| Genx-Sportsbook</title>", content)
    title = m.group(1).strip() if m else filename

    # Category
    m = re.search(r'<span class="article-category">(.*?)</span>', content)
    category = m.group(1).strip() if m else "Industry Insight"

    # Date
    m = re.search(r'<span class="article-date">(.*?)</span>', content)
    date_str = m.group(1).strip() if m else ""
    parsed_date = parse_date(date_str) if date_str else datetime.min

    m = re.search(r'<div class="author-name">([^<]+)</div>', content)
    author = m.group(1).strip() if m else ""

    # Excerpt / deck
    m = re.search(r'<p class="article-deck">(.*?)</p>', content, re.DOTALL)
    excerpt = strip_tags(m.group(1)) if m else ""
    # Trim to a reasonable preview length
    if len(excerpt) > 220:
        excerpt = excerpt[:217].rstrip() + "..."

    return {
        "filename": filename,
        "author": author,
        "title": title,
        "category": category,
        "date_str": date_str,
        "date": parsed_date,
        "excerpt": excerpt,
    }


def build_article_card(article: dict) -> str:
    byline = f'      <div class="byline">By {article["author"]}</div>\n' if article["author"] else ""
    return (
        '    <article class="blog-card">\n'
        f'      <div class="blog-category">{article["category"]}</div>\n'
        f'      <div class="blog-date">{article["date_str"]}</div>\n'
        f'      <h3 class="blog-title">{article["title"]}</h3>\n'
        f'{byline}'
        f'      <p class="blog-excerpt">{article["excerpt"]}</p>\n'
        f'      <a href="articles/{article["filename"]}" class="blog-read-more">Read more</a>\n'
        f'    </article>'
    )


def build_news_html(articles: list) -> str:
    count = len(articles)
    count_label = f"{count} article{'s' if count != 1 else ''}"

    if articles:
        cards_html = "\n\n".join(build_article_card(a) for a in articles)
        grid_html = (
            f'  <div class="blog-grid">\n\n'
            f'{cards_html}\n\n'
            f'  </div>'
        )
    else:
        grid_html = (
            '  <div class="no-articles">\n'
            "    <p>No articles published yet. Check back soon.</p>"
            '  </div>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Latest Articles | Genx-Sportsbook</title>
<link rel="icon" href="press.svg">
<link rel="stylesheet" href="press.css">
</head>
<body>
<header>
  <div class="wrap">
    <a class="brand" href="index.html"><img src="press.svg" width="45" height="36" alt="">Genx Sportsbook</a>
    <nav>
      <a href="index.html#latest">Latest</a>
      <a href="news.html">Archive</a>
      <span class="status">In development</span>
    </nav>
  </div>
</header>
<main>
<section class="wrap archive">
  <div class="label">{count_label}</div>
  <h1>The archive<em>.</em></h1>
  <p>Browse our analysis of sports prediction markets, listed by publication date.</p>
  <a class="random" href="news.html?random">Open a random article ↗</a>
  {grid_html}
</section>
<script>
  if (new URLSearchParams(location.search).has('random')) {{
    const stories = document.querySelectorAll('.blog-read-more');
    if (stories.length) location.replace(stories[Math.floor(Math.random() * stories.length)].href);
  }}
</script>
</main>
<footer class="wrap">© 2026 Genx-Sportsbook Inc. <a href="#top">Back to top ↑</a></footer>
</body>
</html>
"""


def replace_section(content: str, tag: str, new_html: str) -> str:
    pattern = rf"<!-- GENX:{tag}:START -->.*?<!-- GENX:{tag}:END -->"
    replacement = f"<!-- GENX:{tag}:START -->\n{new_html}\n    <!-- GENX:{tag}:END -->"
    return re.sub(pattern, replacement, content, flags=re.DOTALL)


def build_homepage_cards_html(articles: list) -> str:
    """Build cards for the latest 3 articles for index.html."""
    return "\n\n".join(build_article_card(a) for a in articles[:3])


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    articles_dir = os.path.join(base_dir, "web", "articles")
    news_path = os.path.join(base_dir, "web", "news.html")
    index_path = os.path.join(base_dir, "web", "index.html")

    articles = []
    if os.path.isdir(articles_dir):
        for filename in os.listdir(articles_dir):
            if not filename.endswith(".html"):
                continue
            filepath = os.path.join(articles_dir, filename)
            meta = extract_article_meta(filepath, filename)
            if meta:
                articles.append(meta)

    # Sort by date descending (newest first)
    articles.sort(key=lambda a: a["date"], reverse=True)

    print(f"Found {len(articles)} article(s) in {articles_dir}")

    html = build_news_html(articles)
    with open(news_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"News index written to: {news_path}")

    # Also update the homepage news cards (latest 3, newest first)
    with open(index_path, "r", encoding="utf-8") as f:
        index_content = f.read()
    index_content = replace_section(index_content, "NEWS_CARDS", build_homepage_cards_html(articles))
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index_content)
    print(f"Homepage news cards updated ({min(len(articles), 3)} articles)")


if __name__ == "__main__":
    main()
