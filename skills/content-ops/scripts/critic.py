#!/usr/bin/env python3
"""Score a social draft against platform rules before it ships.

Exits non-zero when the draft would be penalized, so it can gate a publishing
pipeline. Stdlib only, no install step.

    python3 critic.py --platform tiktok --file draft.txt
    python3 critic.py --platform linkedin --text "your caption"
    cat draft.txt | python3 critic.py --platform x
"""
import argparse
import re
import sys

# Caption length targets per platform. "visible" is the point at which the
# platform truncates with a "more" affordance, which is what actually decides
# whether the payoff is read. "hard" is the API limit.
PLATFORMS = {
    "tiktok":    {"visible": 150,  "hard": 2200, "tags": (3, 5), "links_ok": False},
    "instagram": {"visible": 125,  "hard": 2200, "tags": (5, 8), "links_ok": False},
    "reels":     {"visible": 125,  "hard": 2200, "tags": (5, 8), "links_ok": False},
    "youtube":   {"visible": 60,   "hard": 100,  "tags": (0, 3), "links_ok": True},
    "shorts":    {"visible": 60,   "hard": 100,  "tags": (0, 3), "links_ok": True},
    "x":         {"visible": 280,  "hard": 280,  "tags": (0, 0), "links_ok": False},
    "twitter":   {"visible": 280,  "hard": 280,  "tags": (0, 0), "links_ok": False},
    "linkedin":  {"visible": 210,  "hard": 3000, "tags": (3, 5), "links_ok": False},
    "pinterest": {"visible": 300,  "hard": 500,  "tags": (0, 0), "links_ok": True},
    "facebook":  {"visible": 250,  "hard": 5000, "tags": (0, 2), "links_ok": False},
}

# Demoted as promotional by TikTok, Instagram and LinkedIn ranking.
SUPPRESSORS = [
    "link in bio", "buy now", "sign up", "download now", "free trial",
    "discount code", "swipe up", "dm me", "click here", "order now",
]

# Target no one and dilute classification.
DEAD_TAGS = {"fyp", "foryou", "foryoupage", "viral", "explore", "explorepage", "shorts"}

WEAK_OPENERS = [
    "in this video", "hey guys", "hi everyone", "today i want to",
    "i wanted to share", "just a quick", "so basically", "let me tell you",
]


def analyse(text: str, platform: str):
    """Return (issues, notes, tag_list). Issues are blocking; notes are advisory."""
    spec = PLATFORMS[platform]
    issues, notes = [], []

    body = text.strip()
    if not body:
        return ["Draft is empty."], [], []

    tags = re.findall(r"#(\w+)", body)
    without_tags = re.sub(r"#\w+", "", body).strip()
    first_line = next((l.strip() for l in body.splitlines() if l.strip()), "")

    # --- length -----------------------------------------------------------
    n = len(without_tags)
    if n > spec["hard"]:
        issues.append(f"{n} chars exceeds the {spec['hard']} limit for {platform}.")
    elif n > spec["visible"]:
        notes.append(
            f"{n} chars; only ~{spec['visible']} show before truncation. "
            "Move the payoff earlier."
        )

    # --- hook -------------------------------------------------------------
    lowered = first_line.lower()
    for weak in WEAK_OPENERS:
        if lowered.startswith(weak):
            issues.append(f'Opens with filler: "{weak}". Lead with the claim.')
            break
    if len(first_line) > spec["visible"] and platform not in ("linkedin",):
        notes.append("First line is longer than the visible window; it will cut mid-thought.")

    # --- suppressors ------------------------------------------------------
    for phrase in SUPPRESSORS:
        if phrase in body.lower():
            issues.append(f'Contains "{phrase}", which is demoted as promotional.')

    # --- links ------------------------------------------------------------
    if re.search(r"https?://", body) and not spec["links_ok"]:
        issues.append(
            f"Outbound link in the post body reduces reach on {platform}. "
            "Put it in a comment or reply."
        )

    # --- hashtags ---------------------------------------------------------
    lo, hi = spec["tags"]
    if hi == 0 and tags:
        issues.append(f"{platform} does not reward hashtags; found {len(tags)}. Remove them.")
    elif tags and len(tags) < lo:
        notes.append(f"{len(tags)} hashtags; {lo}-{hi} works better on {platform}.")
    elif len(tags) > hi:
        issues.append(f"{len(tags)} hashtags exceeds the {hi} that {platform} rewards.")

    dead = [t for t in tags if t.lower() in DEAD_TAGS]
    if dead:
        notes.append("Tags that target no one: " + ", ".join("#" + d for d in dead))

    # --- close ------------------------------------------------------------
    if "?" not in body:
        notes.append("No question. Questions drive replies, and replies drive reach.")

    return issues, notes, tags


def main():
    p = argparse.ArgumentParser(description="Score a social draft before publishing.")
    p.add_argument("--platform", required=True, choices=sorted(PLATFORMS))
    src = p.add_mutually_exclusive_group()
    src.add_argument("--file", help="path to a draft file")
    src.add_argument("--text", help="draft passed inline")
    args = p.parse_args()

    if args.file:
        try:
            text = open(args.file, encoding="utf-8").read()
        except FileNotFoundError:
            print(f"No such file: {args.file}", file=sys.stderr)
            return 2
        except OSError as e:
            print(f"Could not read {args.file}: {e}", file=sys.stderr)
            return 2
    elif args.text:
        text = args.text
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        p.error("provide --file, --text, or pipe the draft on stdin")
        return 2

    issues, notes, tags = analyse(text, args.platform)

    # 15 points per blocking issue, 5 per advisory note, floored at zero.
    score = max(0, 100 - 15 * len(issues) - 5 * len(notes))

    print(f"\n{args.platform}  —  {score}/100\n")
    if issues:
        print("Fix before posting:")
        for i in issues:
            print(f"  x  {i}")
        print()
    if notes:
        print("Worth improving:")
        for n in notes:
            print(f"  -  {n}")
        print()
    if not issues and not notes:
        print("  Clean. Nothing flagged.\n")

    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
