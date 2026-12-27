# ig-follow-check

Instagram-ൽ നിങ്ങളെ follow back ചെയ്യാത്തവർ ആരൊക്കെയാണെന്ന്, password
ആർക്കും കൊടുക്കാതെ, നിങ്ങളുടെ സ്വന്തം data export ഉപയോഗിച്ച് കണ്ടെത്താനുള്ള
സൗജന്യ open-source tool.

## എന്തുകൊണ്ട്?

"ആരാണ് unfollow ചെയ്തത്" എന്ന് പറയുന്ന apps സാധാരണ നിങ്ങളുടെ Instagram
password ചോദിക്കും. അത് account hack ആകാനും ban ആകാനും കാരണമാകും.
Instagram തന്നെ നിങ്ങളുടെ followers/following list download ചെയ്യാൻ
അനുവദിക്കുന്നുണ്ട് — ഈ tool ആ രണ്ട് list-ഉം നിങ്ങളുടെ device-ൽ തന്നെ
compare ചെയ്യുന്നു. ഒരു data-യും പുറത്തേക്ക് പോകില്ല.

## ഉപയോഗം

1. Instagram → Settings and privacy → Accounts Centre → Your information
   and permissions → Download your information (JSON അല്ലെങ്കിൽ HTML).
2. Zip unzip ചെയ്ത് `followers_1.json`, `following.json` കണ്ടെത്തുക.
3. Run ചെയ്യുക:

```bash
python3 ig_follow_check.py followers_1.json following.json --html report.html
```

പഴയ export കൂടി ഉണ്ടെങ്കിൽ, ആരാണ് unfollow ചെയ്തതെന്നും കാണാം:

```bash
python3 ig_follow_check.py followers_1.json following.json \
  --previous-followers old_followers_1.json
```

## License

MIT — [LICENSE](LICENSE) കാണുക.
