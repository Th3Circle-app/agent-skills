---
name: content-ops
description: Writes platform-native social copy, hooks, hashtags, carousels, email sequences, and posting calendars, then scores drafts against platform rules before publishing. Use when writing captions, posts, threads, video titles, thumbnails, email sequences, or planning a content calendar for TikTok, Instagram, YouTube, X, LinkedIn, Pinterest, or Facebook.
license: MIT
---

# Content Ops

Turn one idea into platform-native content, then check it before it ships.

## First: establish voice

Do not write until these are known. Ask the user only for what is missing, in one message.

| Need | Why it matters |
|---|---|
| Who is posting | Determines authority and pronouns |
| What they sell or promote | Determines the soft CTA |
| Audience | Determines vocabulary and pain points |
| Tone | Determines sentence length and formality |
| Platforms | Determines format and constraints |

If the repo has a `BRAND.md`, `VOICE.md`, or similar, read it first and only ask for gaps.

## Workflow

```
- [ ] 1. Establish voice (above)
- [ ] 2. Pick the platforms actually needed
- [ ] 3. Read references/platforms.md for those platforms only
- [ ] 4. Draft three variations of the highest-leverage asset
- [ ] 5. Score with scripts/critic.py
- [ ] 6. Fix what it flags, re-score, then deliver
```

Step 5 is not optional. Drafts that skip it ship with avoidable reach penalties.

## Scoring drafts

```bash
python3 scripts/critic.py --platform tiktok --file draft.txt
python3 scripts/critic.py --platform linkedin --text "your caption here"
```

It checks length limits, reach-suppressing phrases, hashtag counts, hook strength,
and CTA style, then prints a score with specific fixes. Exit code is non-zero when
the draft would be penalized, so it can gate a publishing pipeline.

## Reference material

Read only what the task needs.

| File | Contents |
|---|---|
| [references/platforms.md](references/platforms.md) | Per-platform format, length limits, hashtag rules, what suppresses reach |
| [references/hooks.md](references/hooks.md) | Hook formulas with worked examples, and why each works |
| [references/hashtags.md](references/hashtags.md) | Tag-mix strategy, rotation, tags that hurt |
| [references/seo.md](references/seo.md) | YouTube titles, app store listings, page SEO |
| [references/email.md](references/email.md) | Sequence structures: onboarding, launch, re-engagement |
| [references/calendar.md](references/calendar.md) | Cadence planning and repurposing one asset across platforms |

## Rules that apply everywhere

**Write three variations, not one.** The user picks or A/B tests. A single draft is a
guess presented as an answer.

**Reference the actual content.** Generic copy that would fit any video is worthless.
Pull specific claims, moments, or numbers from the source material.

**Front-load the hook.** Every platform truncates. The first line is the only line
guaranteed to be read.

**Close with a question, not a command.** Questions drive replies, which drive reach.
Hard CTAs ("link in bio", "buy now") are penalized on most platforms. See
[references/platforms.md](references/platforms.md) for the per-platform list.

**One platform's best post is another's worst.** Never reuse copy verbatim across
platforms. Adapt format, length, and register every time.

## Output

Deliver as markdown with one section per platform, three variations each, and the
critic's score for the chosen variation. Write to a file only if the user asks, and
ask where rather than assuming a path.
