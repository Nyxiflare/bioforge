#!/usr/bin/env python3
"""BioForge helper: exact character counts, bio linting and a copy-ready pack.

Standard library only (Python 3.8+). Makes no network requests.

  python scripts/bio_tool.py platforms
  python scripts/bio_tool.py count "text"
  python scripts/bio_tool.py check --platform x --facts "12 clients, 6 years" "text"
  python scripts/bio_tool.py pack bios.json [--html preview.html] [--json]

Exit codes for `check`: 0 ok, 1 warnings only, 2 errors (over the limit,
possible invented fact, or empty).
"""
import argparse
import html
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
PLATFORMS_FILE = os.path.join(HERE, "..", "references", "platforms.json")

ZWJ = 0x200D


def load_platforms(path=PLATFORMS_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["platforms"]


# ---------------------------------------------------------------- counting

def _joins_previous(cp):
    """True if this code point belongs to the previous user-perceived character."""
    if cp in (0xFE0E, 0xFE0F) or 0x1F3FB <= cp <= 0x1F3FF or 0xE0020 <= cp <= 0xE007F:
        return True
    if cp == 0x20E3:  # combining keycap
        return True
    cat = unicodedata.category(chr(cp))
    return cat in ("Mn", "Me", "Mc")


def graphemes(text):
    """Approximate extended grapheme clusters (what a person sees as one character).

    Handles combining marks (including Indic vowel signs), variation selectors,
    skin tones, ZWJ emoji sequences, keycaps, tag sequences and flag pairs.
    """
    clusters = []
    join_next = False
    ri_open = False
    for ch in text:
        cp = ord(ch)
        is_ri = 0x1F1E6 <= cp <= 0x1F1FF
        if clusters and (join_next or cp == ZWJ or _joins_previous(cp)):
            clusters[-1] += ch
            join_next = cp == ZWJ
            continue
        if clusters and is_ri and ri_open:
            clusters[-1] += ch
            ri_open = False
            continue
        if ch == "\n" and clusters and clusters[-1] == "\r":
            clusters[-1] += ch
            continue
        clusters.append(ch)
        ri_open = is_ri
        join_next = False
    return clusters


def counts(text):
    return {
        "graphemes": len(graphemes(text)),
        "code_points": len(text),
        "utf16": len(text.encode("utf-16-le")) // 2,
    }


def fit(text, limit):
    """'fits' by every counting method, 'borderline' if only the visible count fits."""
    c = counts(text)
    if c["utf16"] <= limit:
        return "fits"
    if c["graphemes"] <= limit:
        return "borderline"
    return "over"


# ---------------------------------------------------------------- linting

CLICHES = [
    "passionate about", "guru", "ninja", "rockstar", "thought leader", "visionary",
    "results-driven", "results driven", "seasoned professional", "proven track record",
    "on a mission to", "lover of", "wearer of many hats", "unlock", "leverage", "elevate",
    "empower", "journey", "synergy", "game-changer", "game changer", "coffee addict",
    "helping businesses grow", "helping people", "dreamer", "hustler", "go-getter",
    "self-starter", "detail-oriented", "out of the box", "storyteller at heart",
]

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0001F900-\U0001F9FF]"
)
NUMBER_RE = re.compile(r"\d[\d,.]*")
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+", re.UNICODE)
URL_RE = re.compile(r"(https?://|www\.)\S+|\b\S+\.(com|io|dev|in|co|net|org|me|app)\b", re.I)
LINK_FIELD_PLATFORMS = {"x", "instagram", "tiktok", "threads", "github", "bluesky"}


def _norm_num(s):
    return s.replace(",", "").rstrip(".")


def invented_numbers(text, facts):
    """Numbers in the bio that do not appear anywhere in the user's facts."""
    fact_nums = {_norm_num(n) for n in NUMBER_RE.findall(facts or "")}
    out = []
    for n in NUMBER_RE.findall(text):
        k = _norm_num(n)
        if k and k not in fact_nums and k not in out:
            out.append(k)
    return out


def emoji_count(text):
    return sum(1 for g in graphemes(text) if EMOJI_RE.search(g))


def lint(text, platform, platforms=None, facts=None):
    """Return a list of {severity, code, message}. Severity: error, warn, info."""
    platforms = platforms or load_platforms()
    if platform not in platforms:
        raise KeyError("unknown platform '%s'. Run: bio_tool.py platforms" % platform)
    p = platforms[platform]
    issues = []

    def add(sev, code, msg):
        issues.append({"severity": sev, "code": code, "message": msg})

    stripped = text.strip()
    if not stripped:
        add("error", "empty", "The bio is empty.")
        return issues

    c = counts(text)
    status = fit(text, p["limit"])
    if status == "over":
        add("error", "over_limit", "%d characters, limit is %d. Rewrite it shorter; never cut mid-word."
            % (c["graphemes"], p["limit"]))
    elif status == "borderline":
        add("warn", "borderline", "%d visible characters fits %d, but emoji or special characters "
            "take %d by the stricter count. Remove an emoji to be safe." % (c["graphemes"], p["limit"], c["utf16"]))

    if facts is not None:
        bad = invented_numbers(text, facts)
        if bad:
            add("error", "unverified_number", "Number(s) %s are not in the facts the user gave. "
                "Use only numbers they told you." % ", ".join(bad))

    if p.get("hashtags") in ("avoid", "never") and HASHTAG_RE.search(text):
        sev = "error" if p["hashtags"] == "never" else "warn"
        add(sev, "hashtag", "Hashtags don't belong in a %s." % p["label"])

    if not p.get("line_breaks") and ("\n" in stripped):
        add("error", "line_break", "%s doesn't allow line breaks." % p["label"])

    if platform in LINK_FIELD_PLATFORMS and URL_RE.search(text):
        add("warn", "url", "%s has a separate link field; a link in the bio wastes characters." % p["label"])

    low = text.lower()
    found = [w for w in CLICHES if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low)]
    if found:
        add("warn", "cliche", "Generic phrase(s): %s. Say the specific thing instead." % ", ".join(found))

    e = emoji_count(text)
    if e > 3:
        add("warn", "emoji", "%d emoji. Two or three at most reads cleaner." % e)

    caps = [w for w in re.findall(r"\b[A-Z]{4,}\b", text) if w not in ("NASA", "HTML", "JSON", "UGC", "SaaS")]
    if len(caps) >= 2:
        add("warn", "caps", "Several ALL-CAPS words (%s) read as shouting." % ", ".join(caps[:4]))

    if re.match(r"(?i)^\s*i help\b", text):
        add("info", "i_help", "Starts with 'I help'. Fine if the rest is specific; otherwise lead with the outcome.")

    if "  " in text or text != text.rstrip() or text != text.lstrip():
        add("info", "spacing", "Extra spaces at the ends or between words.")

    return issues


def worst(issues):
    sev = {i["severity"] for i in issues}
    return 2 if "error" in sev else 1 if "warn" in sev else 0


# ---------------------------------------------------------------- pack

def build_pack(data, platforms=None):
    """data: {name?, facts?, vibe?, bios: [{platform, variants: [str|{text, angle}]}]}"""
    platforms = platforms or load_platforms()
    facts = data.get("facts")
    out = {"name": data.get("name", ""), "vibe": data.get("vibe", ""), "sections": []}
    for block in data.get("bios", []):
        pid = block["platform"]
        p = platforms[pid]
        rows = []
        for i, v in enumerate(block.get("variants", []), 1):
            text = v["text"] if isinstance(v, dict) else v
            angle = v.get("angle", "") if isinstance(v, dict) else ""
            issues = lint(text, pid, platforms, facts)
            rows.append({
                "n": i, "text": text, "angle": angle, "counts": counts(text),
                "fit": fit(text, p["limit"]), "issues": issues, "level": worst(issues),
            })
        out["sections"].append({"platform": pid, "label": p["label"], "limit": p["limit"], "rows": rows})
    return out


FIT_MARK = {"fits": "OK", "borderline": "CHECK", "over": "OVER"}


def render_markdown(pack):
    lines = []
    title = "Bios"
    if pack["name"]:
        title += " for " + pack["name"]
    if pack["vibe"]:
        title += " (" + pack["vibe"] + ")"
    lines.append("# " + title)
    lines.append("")
    for s in pack["sections"]:
        lines.append("## %s (limit %d)" % (s["label"], s["limit"]))
        lines.append("")
        for r in s["rows"]:
            head = "**%d.**" % r["n"]
            if r["angle"]:
                head += " *%s*" % r["angle"]
            lines.append("%s %d/%d %s" % (head, r["counts"]["graphemes"], s["limit"], FIT_MARK[r["fit"]]))
            lines.append("")
            lines.append("```")
            lines.append(r["text"])
            lines.append("```")
            for i in r["issues"]:
                if i["severity"] != "info":
                    lines.append("- %s: %s" % (i["severity"], i["message"]))
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


HTML_TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bio Preview</title>
<style>
:root{--bg:#f6f6f4;--card:#fff;--ink:#1c1c1a;--muted:#6b6b66;--line:#e3e2dd;--ok:#1f7a4d;--warn:#9a6200;--err:#b3261e}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141413;--card:#1e1e1c;--ink:#ecebe6;--muted:#a3a29b;--line:#33332f;--ok:#5cc28f;--warn:#e0a63a;--err:#f08a80}}
:root[data-theme="dark"]{--bg:#141413;--card:#1e1e1c;--ink:#ecebe6;--muted:#a3a29b;--line:#33332f;--ok:#5cc28f;--warn:#e0a63a;--err:#f08a80}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:860px;margin:0 auto;padding:32px 16px 64px}h1{font-size:24px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 28px}
h2{font-size:16px;margin:32px 0 12px}.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:10px}
.who{display:flex;gap:10px;align-items:center}.av{width:40px;height:40px;border-radius:50%;background:var(--line);flex:none}
.nm{font-weight:600}.angle{color:var(--muted);font-size:13px}.bio{white-space:pre-wrap;overflow-wrap:anywhere;margin:0}
.meta{display:flex;justify-content:space-between;align-items:center;font-size:13px;color:var(--muted);margin-top:auto}
.fits{color:var(--ok)}.borderline{color:var(--warn)}.over{color:var(--err)}
ul{margin:0;padding-left:18px;font-size:13px;color:var(--muted)}
button{font:inherit;font-size:13px;border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:8px;padding:4px 10px;cursor:pointer;min-height:32px}
button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
</style></head><body><main>
<h1>%(title)s</h1><p class="sub">Counts are visible characters. Each card says whether it fits by every counting method.</p>
%(sections)s
</main>
<script>
document.querySelectorAll('button[data-i]').forEach(function(b){b.addEventListener('click',function(){
var t=document.getElementById(b.dataset.i).textContent;
(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='Copied'},function(){b.textContent='Select and copy'});
setTimeout(function(){b.textContent='Copy'},1500);});});
</script></body></html>
"""


def render_html(pack):
    e = html.escape
    name = pack["name"] or "Your name"
    secs = []
    k = 0
    for s in pack["sections"]:
        cards = []
        for r in s["rows"]:
            k += 1
            issues = "".join("<li>%s</li>" % e(i["message"]) for i in r["issues"] if i["severity"] != "info")
            cards.append(
                '<div class="card"><div class="who"><div class="av"></div><div><div class="nm">%s</div>'
                '<div class="angle">%s</div></div></div><p class="bio" id="b%d">%s</p>%s'
                '<div class="meta"><span class="%s">%d/%d · %s</span><button data-i="b%d">Copy</button></div></div>'
                % (e(name), e(r["angle"] or "Option %d" % r["n"]), k, e(r["text"]),
                   ("<ul>%s</ul>" % issues) if issues else "", r["fit"], r["counts"]["graphemes"],
                   s["limit"], {"fits": "fits", "borderline": "check", "over": "too long"}[r["fit"]], k))
        secs.append("<h2>%s</h2><div class=\"grid\">%s</div>" % (e(s["label"]), "".join(cards)))
    title = "Bios for " + e(pack["name"]) if pack["name"] else "Your bios"
    return HTML_TEMPLATE.replace("%(title)s", title).replace("%(sections)s", "".join(secs))


# ---------------------------------------------------------------- CLI

def _read_text(arg):
    if arg == "-":
        return sys.stdin.read().rstrip("\n")
    return arg


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("platforms", help="list platforms and limits")
    c = sub.add_parser("count", help="count characters three ways")
    c.add_argument("text")
    k = sub.add_parser("check", help="lint one bio for one platform")
    k.add_argument("--platform", required=True)
    k.add_argument("--facts", help="the facts the user gave; numbers not in here are flagged")
    k.add_argument("text")
    p = sub.add_parser("pack", help="check a set of bios and render them")
    p.add_argument("file")
    p.add_argument("--html", help="also write a self-contained HTML preview here")
    p.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    a = ap.parse_args(argv)

    plats = load_platforms()
    if a.cmd == "platforms":
        for pid, pl in plats.items():
            print("%-18s %5d  %-6s  %s" % (pid, pl["limit"], pl["confidence"], pl["label"]))
        return 0
    if a.cmd == "count":
        t = _read_text(a.text)
        print(json.dumps(counts(t)))
        return 0
    if a.cmd == "check":
        t = _read_text(a.text)
        try:
            issues = lint(t, a.platform, plats, a.facts)
        except KeyError as ex:
            print(str(ex).strip("'\""), file=sys.stderr)
            return 2
        lim = plats[a.platform]["limit"]
        print("%d/%d %s" % (counts(t)["graphemes"], lim, FIT_MARK[fit(t, lim)]))
        for i in issues:
            print("%s [%s] %s" % (i["severity"], i["code"], i["message"]))
        return worst(issues)
    if a.cmd == "pack":
        with open(a.file, encoding="utf-8") as f:
            data = json.load(f)
        try:
            pk = build_pack(data, plats)
        except KeyError as ex:
            print("unknown platform: %s" % ex, file=sys.stderr)
            return 2
        if a.html:
            with open(a.html, "w", encoding="utf-8") as f:
                f.write(render_html(pk))
        print(json.dumps(pk, ensure_ascii=False, indent=2) if a.json else render_markdown(pk))
        return max([r["level"] for s in pk["sections"] for r in s["rows"]] or [0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
