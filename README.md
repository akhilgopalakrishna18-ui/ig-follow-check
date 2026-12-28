# ig-follow-check

Find out who does not follow you back on Instagram — privately, on your own
computer, using Instagram's official data export. No scraping, no login,
no third-party websites asking for your password.

> Instagram-ൽ നിങ്ങളെ follow back ചെയ്യാത്തവർ ആരൊക്കെയാണെന്ന്, നിങ്ങളുടെ
> സ്വന്തം data export ഉപയോഗിച്ച്, സ്വകാര്യമായി കണ്ടെത്താനുള്ള ചെറിയ tool.

## Why

"Who unfollowed me" apps usually ask for your Instagram password and can get
accounts flagged or hacked. Instagram already lets you download your own
followers/following lists; this tool simply compares those two lists locally.

## Get your data from Instagram

1. Instagram app → **Settings and privacy → Accounts Centre →
   Your information and permissions → Download your information**.
2. Request a download in **JSON** format and wait for the email/link.
3. Unzip it and find `followers_1.json` and `following.json`
   (usually under `connections/followers_and_following/`).

## Easiest: web interface (no Python needed)

Open `index.html` in any browser, choose your followers and following
export files, and see the results instantly. Everything runs locally in
your browser — no data is uploaded anywhere. Malayalam explanations are
included on the page.

## Usage (command line)

Requires Python 3.9+. No dependencies.

```bash
python3 ig_follow_check.py followers_1.json following.json
```

Save a spreadsheet of mutuals, non-followbacks and fans:

```bash
python3 ig_follow_check.py followers_1.json following.json -o result.csv
```

HTML exports (`followers.html` / `following.html`) work too, as do plain
text or CSV username lists (one username per line):

```bash
python3 ig_follow_check.py followers.html following.html
```

Generate a self-contained HTML report you can open in any browser:

```bash
python3 ig_follow_check.py followers_1.json following.json --html report.html
```

Kept an older export? See exactly who unfollowed you since:

```bash
python3 ig_follow_check.py followers_1.json following.json \
  --previous-followers old_followers_1.json
```

Malayalam documentation: [README.ml.md](README.ml.md)

```bash
python3 ig_follow_check.py examples/followers.txt examples/following.txt
```

## Output

- **Mutual** — you follow each other
- **Not following you back** — you follow them, they do not follow you
- **Fans** — they follow you, you do not follow them

Each username is printed with a direct profile link so you can check before
deciding anything. Nothing is uploaded anywhere.

## Tests

```bash
python3 -m pytest tests/
```

## Contributing

Issues and pull requests are welcome. Ideas: HTML export support, a small
web UI that runs fully offline, translations of this README.

## License

MIT — see [LICENSE](LICENSE).
