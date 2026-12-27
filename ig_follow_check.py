#!/usr/bin/env python3
"""Find who does not follow you back on Instagram, using your own data export.

No scraping, no login, no third-party service: this reads the followers /
following files from Instagram's official "Download your information" export
(or plain text / CSV username lists) and compares them locally.
"""
import argparse
import csv
import html as html_lib
import json
import re
import sys
from pathlib import Path

USERNAME_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
__version__ = "2.0.0"
# Usernames that appear in Instagram export HTML but are not people.
RESERVED = {"instagram", "accounts", "explore", "reels", "stories", "p", "direct", "about", "developer", "legal", "privacy", "terms"}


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
    if path.suffix.lower() in (".html", ".htm"):
        raw = re.findall(r"instagram\.com/([A-Za-z0-9._]{1,30})", text)
        raw = [name for name in raw if name.lower() not in RESERVED]
    elif path.suffix.lower() == ".json":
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


def compare_snapshots(old_followers, new_followers):
    """Who followed / unfollowed you since a previous export."""
    return {
        "new_followers": sorted(new_followers - old_followers),
        "unfollowed_you": sorted(old_followers - new_followers),
    }


def write_html_report(result, followers_count, following_count, path, snapshot=None):
    """Write a self-contained offline HTML report (no external requests)."""
    def section(title, usernames):
        items = "".join(
            f'<li><a href="https://www.instagram.com/{html_lib.escape(u)}/">@{html_lib.escape(u)}</a></li>'
            for u in usernames
        ) or "<li>None</li>"
        return f"<h2>{html_lib.escape(title)} ({len(usernames)})</h2><ul>{items}</ul>"

    parts = [
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
        "<title>ig-follow-check report</title>",
        "<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;line-height:1.5}"
        "a{color:#0969da;text-decoration:none}li{margin:.25rem 0}</style></head><body>",
        "<h1>ig-follow-check report</h1>",
        f"<p>Followers: {followers_count} &middot; Following: {following_count}</p>",
        section("Not following you back", result["not_following_back"]),
        section("Mutual", result["mutual"]),
        section("Fans (you do not follow back)", result["fans"]),
    ]
    if snapshot:
        parts.append(section("New followers since last export", snapshot["new_followers"]))
        parts.append(section("Unfollowed you since last export", snapshot["unfollowed_you"]))
    parts.append("<p><small>Generated locally by ig-follow-check. No data left your device.</small></p></body></html>")
    Path(path).write_text("\n".join(parts), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("followers", help="Followers file (Instagram export JSON, CSV, or text)")
    parser.add_argument("following", help="Following file (Instagram export JSON, CSV, or text)")
    parser.add_argument("-o", "--output", help="Write results to this CSV file")
    parser.add_argument("--html", help="Write a self-contained HTML report to this file")
    parser.add_argument("--previous-followers", help="Older followers file, to find who unfollowed you since")
    parser.add_argument("--version", action="version", version=f"ig-follow-check {__version__}")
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

    snapshot = None
    if args.previous_followers:
        snapshot = compare_snapshots(load_usernames(args.previous_followers), followers)
        print(f"New followers since last export: {len(snapshot['new_followers'])}")
        print(f"Unfollowed you since last export: {len(snapshot['unfollowed_you'])}")
        for username in snapshot["unfollowed_you"]:
            print(f"  @{username}  https://www.instagram.com/{username}/")
    if args.output:
        write_csv(result, args.output)
        print(f"Wrote {args.output}")
    if args.html:
        write_html_report(result, len(followers), len(following), args.html, snapshot)
        print(f"Wrote {args.html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
