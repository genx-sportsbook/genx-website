#!/usr/bin/env python3
"""
Generates a daily sports prediction market article using Google Gemini API
and saves it as a styled HTML file in the articles/ directory.

Requires:
  GEMINI_API_KEY environment variable
"""

import os
import sys
import json
import random
import re
import time
import urllib.request
import urllib.error
from datetime import date, datetime

if __package__:
    from .cover import cover_art
else:
    from cover import cover_art

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
if not GEMINI_API_KEY:
    print("ERROR: GEMINI_API_KEY environment variable not set", file=sys.stderr)
    sys.exit(1)

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-3.5-flash-lite:generateContent?key=" + GEMINI_API_KEY
)

TODAY = date.today()
DATE_STR = TODAY.strftime("%-d %B %Y")  # e.g. "24 May 2026"

# Rotate topic pool - Gemini will pick the most timely angle on the given theme
TOPICS = [
    "NBA playoff prediction markets and how the odds have shifted",
    "Premier League final standings prediction markets and accuracy",
    "F1 2026 constructor championship odds and regulation impact",
    "Wimbledon tennis prediction markets and value opportunities",
    "NFL 2026 season opening odds and early market moves",
    "UFC/MMA prediction markets and the rise of fight outcome trading",
    "Cricket World Cup prediction markets and data-driven forecasting",
    "The growing institutional interest in sports prediction markets",
    "How AI and machine learning are reshaping sports outcome pricing",
    "Crypto vs fiat prediction markets: a structural comparison for sports traders",
    "Esports prediction markets: the fastest growing vertical in outcome trading",
    "Decentralised vs centralised prediction markets: who wins long term",
    "How blockchain smart contracts are changing sports betting payouts",
    "The regulatory patchwork facing US sports prediction platforms in 2026",
    "Boxing odds and prediction market liquidity ahead of a major bout",
    "Tour de France and niche sports markets: the hidden edge for sharp traders",
    "Golf major prediction markets and variance in outcome trading",
]

topic = TOPICS[TODAY.toordinal() % len(TOPICS)]

SYSTEM_PROMPT = f"""Write for Genx Sportsbook, a sports prediction market publication.
Use a measured editorial voice and plain English. Explain how a particular event
could affect prices and what would weaken that explanation. Distinguish observed
facts from assumptions. Avoid hype, trading advice and claims of insider knowledge.
Do not imply access to live data, proprietary models or interviews.

Today's date: {DATE_STR}
"""

USER_PROMPT = f"""Write a sports prediction market article on this topic:

"{topic}"

Requirements:
- 600–900 words of body copy (not counting HTML)
- Open with the specific market question and explain why it matters
- Never invent figures, sources or quotes. Use clearly labelled hypothetical examples
  when data is unavailable. Return an empty stats array unless figures are supported.
- 2–3 subheadings that break the piece into clear sections
- A natural concluding paragraph that ties the analysis together and leaves the reader
  with a clear takeaway
- Do NOT include: generic disclaimers, excessive hedging, or boilerplate intros like "In the world of..."

Return ONLY the following JSON object — no markdown fences, no extra text:
{{
  "title": "Article title (specific and descriptive, 8-14 words)",
  "category": "One of: Market Analysis | Sports Intelligence | Platform Update | Market Intelligence | Industry Insight",
  "deck": "One or two sentences under 200 characters summarising the analysis (used as the article intro paragraph displayed prominently)",
  "excerpt": "1-2 sentence excerpt for the homepage card (max 180 chars)",
  "slug": "url-friendly-slug-no-spaces",
  "sections": [
    {{
      "heading": "Section heading (or null for the opening body paragraphs before first subheading)",
      "paragraphs": ["paragraph 1 text", "paragraph 2 text"]
    }}
  ],
  "stats": [
    {{"num": "display value e.g. $83B", "label": "short label e.g. Sports Volume"}}
  ]
}}
"""


def call_gemini(system: str, user: str) -> dict:
    payload = json.dumps({
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
        },
    }).encode("utf-8")

    for attempt in range(4):
        req = urllib.request.Request(
            GEMINI_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                break
        except urllib.error.HTTPError as e:
            retryable = e.code in (429, 500, 502, 503, 504)
            if retryable and attempt < 3:
                wait = 30 * (2 ** attempt)  # 30s, 60s, 120s
                print(f"Gemini HTTP {e.code} (attempt {attempt + 1}), retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
            else:
                print(f"Gemini HTTP error {e.code}: {e.read().decode()}", file=sys.stderr)
                sys.exit(1)
        except urllib.error.URLError as e:
            if attempt < 3:
                wait = 30 * (2 ** attempt)  # 30s, 60s, 120s
                print(f"Gemini request error (attempt {attempt + 1}): {e.reason}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
            else:
                print(f"Gemini request failed after 4 attempts: {e.reason}", file=sys.stderr)
                sys.exit(1)

    text = body["candidates"][0]["content"]["parts"][0]["text"]
    # Strip markdown fences if present
    text = re.sub(r"^```[a-z]*\n?", "", text.strip())
    text = re.sub(r"\n?```$", "", text.strip())
    return json.loads(text)


def article_author(published: date) -> tuple[str, str]:
    # Rotate by publication day so rebuilding a page keeps its byline.
    return (("Marty Gingale", "MG"), ("Viggy Smalls", "VS"))[published.toordinal() % 2]


def build_html(data: dict) -> str:
    author, initials = article_author(TODAY)
    title = data["title"]
    category = data["category"]
    deck = data["deck"]
    sections = data["sections"]
    stats = data.get("stats", [])

    def render_section(s):
        heading_html = ""
        if s.get("heading"):
            heading_html = f'<h2>{s["heading"]}</h2>\n'
        paras = "\n".join(f"<p>{p}</p>" for p in s.get("paragraphs", []))
        return heading_html + paras

    body_html = "\n\n".join(render_section(s) for s in sections)

    stats_html = ""
    if stats:
        items = "\n".join(
            f'<div class="stat-callout-item">'
            f'<span class="stat-callout-num">{s["num"]}</span>'
            f'<span class="stat-callout-label">{s["label"]}</span>'
            f"</div>"
            for s in stats
        )
        stats_html = f'<div class="stat-callout">{items}</div>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | Genx-Sportsbook</title>
<link rel="icon" href="../press.svg">
<link rel="stylesheet" href="../press.css">
</head>
<body>
<header>
  <div class="wrap">
    <a class="brand" href="../index.html"><img src="../press.svg" width="45" height="36" alt="">Genx Sportsbook</a>
    <nav>
      <a href="../index.html#latest">Latest</a>
      <a href="../news.html">Archive</a>
      <a class="live-odds" href="https://odds.genx-sportsbook.com/">Live Odds ↗</a>
    </nav>
  </div>
</header>
<main class="story wrap">
<article>
<div class="article-hero">
  <img class="story-art" src="../{cover_art(title)}" alt="">
  <a href="../news.html" class="back-link">← All Articles</a>
  <div class="article-meta">
    <span class="article-category">{category}</span>
    <span class="byline">By {author}</span>
    <span class="article-date">{DATE_STR}</span>
  </div>
  <h1 class="article-title">{title}</h1>
  <p class="article-deck">{deck}</p>
</div>

<div class="article-body">

{stats_html}

{body_html}

<div class="article-author">
  <div class="author-avatar">{initials}</div>
  <div>
    <div class="author-name">{author}</div>
    <div class="author-role">{DATE_STR}</div>
  </div>
</div>

</div>
</article>
<a class="back-link" href="../news.html">Browse the archive →</a>
</main>
<footer class="wrap">© 2026 Genx-Sportsbook Inc. <a href="#top">Back to top ↑</a></footer>
</body>
</html>
"""


def main():
    print(f"Generating article on topic: {topic}")
    data = call_gemini(SYSTEM_PROMPT, USER_PROMPT)

    slug = data.get("slug", f"article-{TODAY.isoformat()}")
    slug = re.sub(r"[^a-z0-9-]", "", slug.lower().replace(" ", "-"))
    filename = f"{TODAY.isoformat()}-{slug}.html"
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "web",
        "articles",
        filename,
    )

    html = build_html(data)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Article written to: {output_path}")

    # Emit outputs for GitHub Actions to consume
    excerpt = data.get("excerpt", "")
    title = data.get("title", "")
    category = data.get("category", "Industry Insight")

    gh_output = os.environ.get("GITHUB_OUTPUT", "")
    if gh_output:
        with open(gh_output, "a") as f:
            f.write(f"filename={filename}\n")
            f.write(f"title={title}\n")
            f.write(f"excerpt={excerpt}\n")
            f.write(f"category={category}\n")
            f.write(f"slug={slug}\n")


if __name__ == "__main__":
    main()
