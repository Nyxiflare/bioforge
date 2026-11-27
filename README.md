# BioForge: bios that fit, for every platform

Describe yourself, pick a vibe, and get **3 bios per platform**. Each one fits that platform's exact character limit, has no clichés, and contains no number you didn't give. It's a free, open-source Claude skill.

```bash
npx skills add Nyxiflare/bioforge
```

Then just ask: *"Write my X and Instagram bio. I'm a UX designer in fintech, 6 years, casual vibe."*, or paste your current bio and say *"fix this"*.

Inspired by [twitterbio](https://github.com/Nutlope/twitterbio) by Hassan El Mghari (MIT): describe yourself, choose a vibe, get bios. BioForge keeps that idea and adds what a prompt alone can't promise:

| | twitterbio | BioForge |
|---|---|---|
| Platforms | X | X, Instagram, Threads, TikTok, LinkedIn headline and About, GitHub, Bluesky, Mastodon, YouTube, Twitch, Discord, display names, one-liner |
| Length | Asks the model for under 300 characters (X allows 160) | A script counts every option and rejects anything over the limit |
| Counting | Not checked | Visible characters, code points and UTF-16, so emoji and Indian or other scripts are counted correctly. Options that only fit on a lenient counter are marked **CHECK** |
| Vibes | Professional, Casual, Funny | Those three plus Bold, Warm, Minimal, or your own words |
| Options | 3 | 3 per platform, each from a different angle (outcome, identity, personality) |
| Made-up facts | Possible | Any number not in your facts is flagged as an error |
| Clichés | Not checked | "passionate about", "results-driven", "guru" and others are flagged |
| Existing bio | Not supported | Audit mode: scores it, then gives 3 rewrites |
| Output | Text | Copy-ready blocks, plus an optional HTML preview with copy buttons, light and dark |
| Languages | English | Any language, written natively |
| Setup | API key and web app | No key, no server. Runs inside Claude |

## What you get

```
X (Twitter) bio (limit 160)

1. Outcome · 62/160 OK
   Fintech apps people actually understand. UX designer, 6 years.
2. Identity · 95/160 OK
   UX designer in Bengaluru. I make money apps feel less scary. Newsletter for 3,000 design nerds.
3. Personality · 112/160 OK
   I read banking app reviews for fun, then fix what people complain about. Fintech UX, 6 years. Open to freelance.

My pick: 3, because your goal is freelance clients and it ends with "Open to freelance".
```

Full worked examples, with the HTML preview, are in [`examples/`](examples). The people in them are made up.

## Script

```bash
python scripts/bio_tool.py platforms                                   # limits
python scripts/bio_tool.py count "Builder of tiny tools 🛠️"             # three counts
python scripts/bio_tool.py check --platform x --facts "6 years, fintech" "UX designer, 10 years."
python scripts/bio_tool.py pack bios.json --html bio-preview.html      # check a whole set
```

`check` exits 0 when clean, 1 for warnings only, and 2 for errors (over the limit, a number not in your facts, empty). Python 3.8+, standard library only, no network requests.

Tests: `python -m unittest discover -s tests` (31 offline tests). On Windows, if the terminal can't print emoji, run Python with `-X utf8`.

## Known limitations

- **Limits change.** They're in `references/platforms.json`, checked 2026-11-27, each with a confidence level. A few (Instagram name, Threads, Mastodon, Twitch, Discord) are marked medium, and Mastodon can differ by server.
- **Platforms count differently.** Some count an emoji as one character and some as two. BioForge can't know each platform's exact method, so it marks those options CHECK instead of guessing.
- **The number check is strict, not clever.** It compares digits, so "twelve" in your facts and "12" in a bio gets flagged. Edit the facts or the bio.
- **The writing is Claude's.** The script checks length and rules, not whether a bio is good. That's still your call.
- No promise of followers or reach.

## Files

```
SKILL.md                    the skill
references/writing-guide.md vibes, angles, per-platform style, pack format, examples
references/platforms.json   limits and rules per platform
scripts/bio_tool.py         count, check, pack, HTML preview
examples/                   worked examples
tests/                      offline tests
```

MIT licence. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
