#!/usr/bin/env python3
"""Find who does not follow you back on Instagram, using your own data export.

No scraping, no login, no third-party service: this reads the followers /
following files from Instagram's official "Download your information" export
(or plain text / CSV username lists) and compares them locally.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

USERNAME_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")


def _clean(name):
    name = (name or "").strip().lstrip("@").strip().lower()
    return name if USERNAME_RE.match(name) else None


def _from_instagram_json(data):
    """Extract usernames from Instagram export JSON structures."""
    names = []

    def walk(node):
        if isinstance(node, dict):
            # {"string_list_data": [{"value": "username", "href": "..."}]}
            for item in node.get("string_list_data", []) or []:
                if isinstance(item, dict):
                    names.append(item.get("value") or _from_href(item.get("href")))
            # {"title": "username"} in following.json
            if "string_list_data" in node and node.get("title"):
                names.append(node["title"])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    def _from_href(href):
        if not href:
            return None
        return href.rstrip("/").rsplit("/", 1)[-1]

    walk(data)
    return names


def load_usernames(path):
    """Load a set of usernames from a JSON, CSV, or text file."""
    path = Path(path)
    text = path.read_text(encoding="utf-8", errors="ignore")
    raw = []
    if path.suffix.lower() == ".json":
        raw = _from_instagram_json(json.loads(text))
    elif path.suffix.lower() == ".csv":
        for row in csv.reader(text.splitlines()):
            if row:
                raw.append(row[0])
    else:
        raw = re.split(r"[\s,;]+", text)
    return {name for name in (_clean(item) for item in raw) if name}


def compare(followers, following):
    return {
        "mutual": sorted(followers & following),
        "not_following_back": sorted(following - followers),
        "fans": sorted(followers - following),
    }


def write_csv(result, path):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["username", "profile_link", "category"])
        for category, usernames in result.items():
            for username in usernames:
                writer.writerow([username, f"https://www.instagram.com/{username}/", category])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("followers", help="Followers file (Instagram export JSON, CSV, or text)")
    parser.add_argument("following", help="Following file (Instagram export JSON, CSV, or text)")
    parser.add_argument("-o", "--output", help="Write results to this CSV file")
    args = parser.parse_args(argv)

    followers = load_usernames(args.followers)
    following = load_usernames(args.following)
    if not followers or not following:
        print("Could not find usernames in one of the files. Check the format.", file=sys.stderr)
        return 1

    result = compare(followers, following)
    print(f"Followers: {len(followers)}  Following: {len(following)}")
    print(f"Mutual: {len(result['mutual'])}")
    print(f"Not following you back: {len(result['not_following_back'])}")
    for username in result["not_following_back"]:
        print(f"  @{username}  https://www.instagram.com/{username}/")
    print(f"Fans (you do not follow back): {len(result['fans'])}")

    if args.output:
        write_csv(result, args.output)
        print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
