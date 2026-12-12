"""Shared cover artwork for article pages and listings."""

import re


def cover_art(title: str) -> str:
    for pattern, asset in (
        (r"tennis|wimbledon|grass[- ]court", "tennis.svg"),
        (r"nba|basketball", "hoops.svg"),
        (r"f1|formula (one|1)", "race.svg"),
    ):
        if re.search(rf"\b({pattern})\b", title, re.IGNORECASE):
            return asset
    return "roar-dark.webp"
