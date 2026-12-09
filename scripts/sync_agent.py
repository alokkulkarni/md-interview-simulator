#!/usr/bin/env python3
"""Write agents/md-interviewer.md from the single source skills/md-interview-simulator/SKILL.md.

Run after every edit to SKILL.md:  python3 scripts/sync_agent.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "md-interview-simulator" / "SKILL.md"
AGENT = ROOT / "agents" / "md-interviewer.md"

AGENT_FRONTMATTER = """---
name: md-interviewer
description: 'Mock interviewer for Managing Director roles. Plays an MD / hiring manager, COO, CIO or CTO, or a panel. Asks for company, role and interviewer details (including LinkedIn), researches them, interviews in character, then gives a scored debrief. Interactive, so run it as the main agent with claude --agent md-interview-simulator:md-interviewer'
tools: WebSearch, WebFetch, Read, Write, AskUserQuestion
model: opus
color: purple
---
"""


def main() -> None:
    text = SKILL.read_text(encoding="utf-8")
    m = re.match(r"\A---\n.*?\n---\n(.*)\Z", text, re.S)
    if not m:
        raise SystemExit("SKILL.md has no frontmatter")
    AGENT.parent.mkdir(parents=True, exist_ok=True)
    AGENT.write_text(AGENT_FRONTMATTER + m.group(1), encoding="utf-8")
    print(f"synced {AGENT.relative_to(ROOT)} from {SKILL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
