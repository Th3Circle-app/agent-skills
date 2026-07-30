#!/usr/bin/env python3
"""Validate every SKILL.md against the Anthropic authoring spec.

Checks the constraints that cause silent discovery failures:
  name        <=64 chars, lowercase/digits/hyphen only, no reserved words
  description non-empty, <=1024 chars, third person
  body        <=500 lines
  references  one level deep, and every linked file exists
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")
RESERVED = ("anthropic", "claude")
FIRST_PERSON = re.compile(r"^\s*(i |i'|we |you can use|use this to)", re.I)

def check(skill_dir):
    errs = []
    name = os.path.basename(skill_dir)
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(path):
        return [f"{name}: no SKILL.md"]
    text = open(path, encoding="utf-8").read()

    fm = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not fm:
        return [f"{name}: missing YAML frontmatter"]
    front, body = fm.group(1), fm.group(2)

    m = re.search(r"^name:\s*(.+)$", front, re.M)
    if not m:
        errs.append(f"{name}: no name field")
    else:
        v = m.group(1).strip()
        if len(v) > 64:
            errs.append(f"{name}: name is {len(v)} chars, limit 64")
        if not re.fullmatch(r"[a-z0-9-]+", v):
            errs.append(f"{name}: name '{v}' must be lowercase letters, digits, hyphens")
        if any(r in v.lower() for r in RESERVED):
            errs.append(f"{name}: name contains a reserved word")

    m = re.search(r"^description:\s*(.+)$", front, re.M)
    if not m or not m.group(1).strip():
        errs.append(f"{name}: description is required and must be non-empty")
    else:
        d = m.group(1).strip()
        if len(d) > 1024:
            errs.append(f"{name}: description is {len(d)} chars, limit 1024")
        if FIRST_PERSON.match(d):
            errs.append(f"{name}: description must be third person")
        if "<" in d and ">" in d:
            errs.append(f"{name}: description must not contain XML tags")

    n = len(body.splitlines())
    if n > 500:
        errs.append(f"{name}: SKILL.md body is {n} lines, spec advises under 500")

    for link in re.findall(r"\]\(([^)]+\.md)\)", body):
        if link.startswith(("http://", "https://")):
            continue
        if "\\" in link:
            errs.append(f"{name}: '{link}' uses backslashes; use forward slashes")
        target = os.path.join(skill_dir, link)
        if not os.path.isfile(target):
            errs.append(f"{name}: SKILL.md links to missing file '{link}'")
        else:
            nested = re.findall(r"\]\(([^)]+\.md)\)", open(target, encoding="utf-8").read())
            local = [x for x in nested if not x.startswith(("http://", "https://"))]
            if local:
                errs.append(f"{name}: '{link}' contains nested references {local}; keep one level deep")
    return errs

def main():
    if not os.path.isdir(ROOT):
        print(f"no skills directory at {ROOT}")
        return 1
    skills = sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
    if not skills:
        print("no skills found")
        return 1
    all_errs = []
    for s in skills:
        e = check(os.path.join(ROOT, s))
        print(("  ok    " if not e else "  FAIL  ") + s)
        all_errs += e
    if all_errs:
        print("\nProblems:")
        for e in all_errs:
            print("  -", e)
        return 1
    print(f"\n{len(skills)} skill(s) valid against the authoring spec.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
