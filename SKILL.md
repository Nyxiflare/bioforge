---
name: bioforge
description: Writes social media and profile bios that fit each platform's exact character limit - X/Twitter, Instagram, Threads, TikTok, LinkedIn headline and About, GitHub, Bluesky, Mastodon, YouTube, Twitch, Discord, plus display names and a one-liner. Describe yourself (or paste your current bio), pick a vibe (professional, casual, funny, bold, warm, minimal, or your own), and get 3 distinct options per platform, each counted by a script, checked for clichés and checked so it never contains a number or claim the user didn't give. Also audits and rewrites an existing bio, and writes in any language. Use whenever someone says "write my bio", "Twitter bio", "X bio", "Instagram bio", "LinkedIn headline", "About section", "profile description", "fix my bio", "what should my bio say", "bio ideas", "channel description", or wants to describe themselves on a profile, even if they don't name a platform.
---

# BioForge

Turn a few facts about a person into bios that fit each platform's limit and sound like them. Three options per platform, each from a different angle, each counted and checked by `scripts/bio_tool.py`.

## Four rules that never bend

1. **Never invent facts.** No numbers, clients, awards, years, followers or results the user didn't give. If there's no proof point, use what they're doing now ("Building X in public") or leave it out. Always pass the user's facts to the checker with `--facts`, which flags any number they didn't give.
2. **Never ship a bio over the limit.** Every option goes through the script. If it's over, rewrite it; never cut it mid-word.
3. **Three real options, not three rewordings.** Each one takes a different angle (see the angles below).
4. **The user's voice, not marketing voice.** No "passionate about", "results-driven", "on a mission to". The script flags these.

## Workflow

### 1. Get the ingredients (ask only for what's missing)

Pull these from what the user already said. Ask at most 2 short questions, all at once, then write.

- **What they do**, in plain words: the thing that happens because of them, not a title.
- **Who it's for or who they are to their audience.**
- **One proof point or specific detail**: a number, result, credential, thing they made, or a vivid personal detail. Optional.
- **Platforms.** If none is named, write X, Instagram and LinkedIn headline, and offer the others.
- **Vibe.** If none is given, ask with these choices: Professional, Casual, Funny, Bold, Warm, Minimal (or "your own words"). If they don't care, use Professional for LinkedIn and GitHub, and Casual for the rest.
- **Language.** Use the user's language unless they ask for another. Write natively; don't translate English idioms word for word.
- **Goal (optional)**: grow a following, get clients, get hired, sell something, or just look good. It changes the last line.

If they paste an existing bio, go to **Audit mode** below first.

If "what they do" could describe fifty other people ("content creator", "entrepreneur", "AI enthusiast", "helping businesses grow"), say so kindly and ask one sharpening question: *"What's one thing you do that someone else in your field doesn't?"* A well-written bio for a vague angle is still a vague bio.

### 2. Write 3 options per platform

Read `references/writing-guide.md` for the vibes, angles and per-platform style. Each option takes a different angle:

- **A. Outcome:** what a reader gets from them.
- **B. Identity:** who they are, sharply put.
- **C. Personality:** a specific, human detail that makes them memorable. **The detail must come from the user.** Habits, hobbies and quirks are facts too: don't make one up because it sounds charming. If they gave none, ask one question in step 1 ("Anything people remember you for, like a hobby or habit?") or use angle D or E from the writing guide instead.

The script catches invented numbers. It can't catch an invented claim in words, so before presenting, reread each option and check that every claim traces back to something the user said.

For the Funny vibe, the joke must still say what they do. For Minimal, use the fewest words that still say something specific.

### 3. Check every option with the script

Write the bios to a JSON file (format in `references/writing-guide.md`, section "Pack file") and run:

```bash
python scripts/bio_tool.py pack bios.json --html bio-preview.html
```

The script counts characters three ways (visible characters, code points, UTF-16) and marks each option **OK** (fits by every method), **CHECK** (fits visibly, but emoji or special characters might push it over on a strict counter) or **OVER**. It also flags clichés, hashtags where they don't belong, links in bios that have a link field, too many emoji, ALL-CAPS and numbers not in the facts.

Fix every error and rewrite until each option is OK. Fix warnings unless the user clearly wants that style (for example, emoji-heavy on purpose). Quick single check:

```bash
python scripts/bio_tool.py check --platform x --facts "<the user's facts>" "<bio>"
```

If Python isn't available (for example in claude.ai without code execution), count carefully by hand, stay at least 10 characters under each limit, and say the counts are manual.

### 4. Present

For each platform, show the 3 options in copy-ready code blocks with the count and angle, for example `1. Outcome · 142/160 OK`. Then:

- **My pick** and one line on why, based on their goal.
- The HTML preview path, if made (cards with a copy button, and light and dark mode).
- One offer: mix and match ("take the first line of 1 with the ending of 3"), another vibe, or more platforms.

Keep it short. No essay about personal branding.

## Audit mode (they paste a current bio)

1. Run `check` on it for the platform.
2. Score it in one short table: **Clear** (does a stranger know what they do?), **Specific** (one concrete detail?), **Voice** (sounds like a person?), **Fits** (limit, hashtags, links). Pass or fix for each, one line each.
3. Give 3 rewrites using their own facts, through the same checks.

## Display names

If asked, or if their goal is to be found, offer a name line too: real name plus one keyword people actually search for (`x_name` 50, `instagram_name` 30). Example: "Sam Rivera | Product Design". Never stuff more than one keyword.

## Limits and honesty

- Limits are in `references/platforms.json`, checked 2026-11-27, each with a confidence level. Platforms change them. If you can browse, confirm a medium-confidence limit on the platform's help page before relying on it; if you can't, say "limit as of 2026-11".
- Some platforms count emoji and some scripts differently. That's why the script reports CHECK rather than pretending to know.
- No guarantees about followers or reach. A bio helps people decide; it doesn't bring them.
- Don't write bios that impersonate a real person or brand the user isn't, or that claim credentials they don't have.

## Files

| File | What it's for |
|---|---|
| `references/writing-guide.md` | Vibes, angles, per-platform style, pack file format, examples |
| `references/platforms.json` | Character limits, hashtag and line-break rules, confidence |
| `scripts/bio_tool.py` | `platforms`, `count`, `check`, `pack` (Markdown, JSON, HTML) |
