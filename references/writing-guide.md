# Writing guide

## The three ingredients

| Ingredient | Weak | Strong |
|---|---|---|
| What you do | "Digital solutions consultant" | "I build booking websites for local salons" |
| Who it's for | "businesses" | "salon owners who hate admin" |
| One specific | "experienced", "passionate" | "40 salons so far", "ex-hairdresser", "writes code at 5am with chai" |

A specific can be a number, a result, a credential, something they made, or a vivid personal detail. Only use ones the user gave.

## Angles (one per option)

- **A. Outcome:** lead with what a reader or follower gets. *"Booking sites for salons that fill your chairs, not your inbox."*
- **B. Identity:** who they are, sharply put. *"Ex-hairdresser. Now I build the websites salons actually need."*
- **C. Personality:** one human detail that makes them stick. *"I cut hair for 8 years, then learned to code. Salon websites, built by someone who's held the scissors."*

If an angle doesn't work for this person, swap it for **D. Proof-first** (lead with the strongest real result) or **E. Invitation** (end on what to do next: "DMs open for…").

## Vibes

| Vibe | Sounds like | Watch out for |
|---|---|---|
| Professional | Clear, confident, specific. Full sentences or pipe-separated parts | Turning into corporate voice |
| Casual | Lowercase is fine, short fragments, like texting a friend | Being so loose it says nothing |
| Funny | One joke or twist, self-aware. The joke still says what they do | Jokes that need the reader to already know them |
| Bold | Short, strong claims, a point of view | Claims they can't back up |
| Warm | Kind, welcoming, "you" language | Sugary filler |
| Minimal | Fewest words, no fluff, often 3 fragments separated by periods or slashes | Being cryptic |

A custom vibe ("like a pirate", "dry British", "Gen Z") is fine. Keep the facts true.

## Per-platform style

- **X (160):** one or two lines. The sharpest version. A specific detail earns more follows than a credential. No link, no hashtags.
- **Instagram (150) and Threads (150):** scanned, not read. Up to 3 short lines: what you do · proof · next step. One emoji as a line marker is fine.
- **TikTok (80):** a few words on what people get from following. "Daily 60-sec Python tips. Zero jargon."
- **LinkedIn headline (220):** outcome and audience first, title second. Pipes are fine. Front-load it, because it's shown cut short in comments and search.
- **LinkedIn About (2,600):** first person, 4–6 short paragraphs. The first two lines show before "see more", so open with the reader's problem or your point. Then: what you do, one story or proof, who it's for and who it isn't for, what to do next.
- **GitHub (160):** what you build and with what. "Building small CLI tools in Rust. Maintainer of <project>."
- **Bluesky (256), Mastodon (500):** relaxed, room for one more detail. On Mastodon, 2–3 hashtags help people find you.
- **YouTube description (1,000):** what the channel is about, who it's for, upload schedule, and a contact line. The first sentence shows in search.
- **Twitch (300), Discord (190):** what you stream or what you're into, and the vibe.
- **One-liner (under 15 words):** something you could say out loud at a party.

## Banned and discouraged

The script flags these. Rewrite them into the specific thing:

passionate about · guru · ninja · rockstar · thought leader · visionary · results-driven · seasoned professional · proven track record · on a mission to · lover of · wearer of many hats · unlock · leverage · elevate · empower · journey · synergy · game-changer · coffee addict · helping businesses grow · hustler · go-getter · self-starter · detail-oriented · out of the box

Also avoid: hashtags in X, Instagram, TikTok and LinkedIn bios; links where there's a link field; more than 3 emoji; ALL-CAPS words.

## Pack file

```json
{
  "name": "Priya Nair",
  "vibe": "Casual",
  "facts": "UX designer, 6 years, fintech apps, Bengaluru, runs a design newsletter with 3,000 readers",
  "bios": [
    {
      "platform": "x",
      "variants": [
        {"angle": "Outcome", "text": "..."},
        {"angle": "Identity", "text": "..."},
        {"angle": "Personality", "text": "..."}
      ]
    },
    {"platform": "linkedin_headline", "variants": ["...", "...", "..."]}
  ]
}
```

Platform ids: run `python scripts/bio_tool.py platforms`. `facts` is the user's own words; every number in a bio must appear there.

## Examples

**Facts:** "I teach Kannada to kids online, 4 years, about 200 students, I'm also a mom of twins"
**Platform:** Instagram · **Vibe:** Warm

1. *Outcome:* `Kannada for kids, made fun 🌼` / `200 students learning online` / `Free trial class ↓` (three lines)
2. *Identity:* `Kannada teacher for little ones` / `4 years, 200 students, endless patience` / `Classes online, worldwide`
3. *Personality:* `Mom of twins, so I know short attention spans` / `Kannada classes kids actually enjoy` / `Book a free class ↓`

**Facts:** "backend dev, Go and Postgres, I write about databases"
**Platform:** X · **Vibe:** Funny

1. *Outcome:* `I write about databases so you don't have to read the docs. Go + Postgres.`
2. *Identity:* `Backend dev. I speak fluent Go and broken SQL.`
3. *Personality:* `My idea of a fun Friday is reading a slow query plan. Writing about databases, mostly Postgres.`
