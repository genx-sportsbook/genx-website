"""Compare Genx article paths and visible content across a redesign."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path


def digest(text):
    plain = html.unescape(re.sub(r"<[^>]+>", " ", text))
    normalized = " ".join(plain.split())
    if not normalized:
        raise ValueError("empty field")
    return hashlib.sha256(normalized.encode()).hexdigest()


def inventory():
    result = {}
    for path in sorted(Path("web/articles").glob("*.html")):
        source = path.read_text(encoding="utf-8")
        fields = {}
        for name in ("title", "category", "date", "deck", "body"):
            start = f'class="article-{name}">'
            end = 'class="article-author">' if name == "body" else "</"
            _, found, rest = source.partition(start)
            value, closed, _ = rest.partition(end)
            if not found or not closed:
                raise ValueError(f"{path}: missing {name} boundary")
            fields[name] = digest(value.rsplit("<", 1)[0] if name == "body" else value)
        result[path.name] = fields
    if not result:
        raise SystemExit("No articles found. Run from the Genx repository root.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["snapshot", "check"])
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    current = inventory()
    if args.mode == "snapshot":
        if args.baseline.exists() and args.baseline.stat().st_size:
            raise SystemExit("Use an empty baseline file.")
        args.baseline.write_text(json.dumps(current), encoding="utf-8")
        print(f"Saved {len(current)} articles.")
        return
    before = json.loads(args.baseline.read_text(encoding="utf-8"))
    for name in sorted(before.keys() | current.keys()):
        if name not in before:
            print("Added", name)
        elif name not in current:
            print("Missing", name)
        elif before[name] != current[name]:
            print(name, "changed:", *[k for k in before[name] if before[name][k] != current[name][k]])
    if before != current:
        raise SystemExit("Review archive differences.")
    print(f"Verified {len(current)} article paths and content fields.")


if __name__ == "__main__":
    main()
