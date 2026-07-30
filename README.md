# Agent Skills

[![tests](https://github.com/Th3Circle-app/agent-skills/actions/workflows/test.yml/badge.svg)](https://github.com/Th3Circle-app/agent-skills/actions/workflows/test.yml)
![No dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![License](https://img.shields.io/badge/license-MIT-black)

Agent Skills built to the [Anthropic authoring
spec](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices):
progressive disclosure, reference files one level deep, and executable validators instead
of prose where a script does the job better.

Every skill here is one I actually use. None of them are prompt wrappers.

---

## Why these are different

Most published skills are a single markdown file of instructions. That works until the
model has to make a judgment call it has no way to check.

These follow the pattern the spec recommends: **SKILL.md holds the decisions, reference
files hold the detail, and a script closes the loop.** The model drafts, the validator
scores, the model fixes what was flagged. That feedback loop is where the quality comes
from.

```bash
$ python3 critic.py --platform tiktok --text "In this video... Link in bio! #fyp #viral"

tiktok  —  15/100

Fix before posting:
  x  Opens with filler: "in this video". Lead with the claim.
  x  Contains "link in bio", which is demoted as promotional.
  x  Outbound link in the post body reduces reach on tiktok.
  ...
```

Non-zero exit code, so it gates a publishing pipeline rather than just advising.

---

## Skills

### `content-ops`

Platform-native social copy, hooks, hashtags, carousels, email sequences, and posting
calendars, with a validator that scores drafts against real platform rules before they
ship.

| | |
|---|---|
| Reference | platform limits and reach penalties, hook formulas, hashtag strategy, SEO, email sequences, calendar planning |
| Script | `critic.py` — length, suppressed phrases, hashtag counts, hook strength, CTA style |
| Tests | 16, stdlib `unittest` |

Covers TikTok, Instagram, YouTube, X, LinkedIn, Pinterest, and Facebook. The rules encode
things that cost real reach: links in the post body on LinkedIn, hashtags on X, `#fyp` on
TikTok, hard CTAs anywhere.

*More skills are being brought up to this standard and will be added here rather than
published thin.*

---

## Install

Clone into your skills directory:

```bash
git clone https://github.com/Th3Circle-app/agent-skills.git
cp -r agent-skills/skills/content-ops ~/.claude/skills/
```

Claude discovers it automatically from the `description` field. No configuration.

## Run the tests

```bash
cd skills/content-ops/scripts && python3 -m unittest discover -v
```

Python 3.9+. No dependencies, nothing to install.

---

## Authoring notes

Things the spec is right about that are easy to get wrong:

**The description is the whole discovery mechanism.** It has to say what the skill does
*and* when to use it, in third person. Claude matches the request against this string and
nothing else.

**Reference files stay one level deep.** SKILL.md links to `references/platforms.md`, and
that file links to nothing. Nested references get partially read.

**Under 500 lines in SKILL.md.** Detail belongs in reference files, which cost zero context
until something actually reads them.

**Prefer a script to an instruction** whenever the check is deterministic. "Count the
hashtags" is a script's job. Asking the model to do it burns context and is less reliable.

MIT. Built by [Harrison C. Songolo](https://xkaii.studio).
