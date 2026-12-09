"""Persona protocol contract: the SKILL.md body must encode every frozen requirement."""
import re

import pytest

SECTIONS = [
    "## 1. Setup intake",
    "## 2. Research",
    "## 3. Build the interviewer personas",
    "## 4. Run the interview",
    "## 5. Stop conditions",
    "## 6. Feedback modes",
    "## 7. Debrief scorecard",
    "## 8. Control commands",
    "## 9. Guardrails",
]


@pytest.mark.parametrize("heading", SECTIONS)
def test_required_sections_present(body, heading):
    assert heading in body


def section(body, heading):
    start = body.index(heading)
    nxt = body.find("\n## ", start + len(heading))
    return body[start: nxt if nxt != -1 else None]


def test_intake_happens_before_interview(body):
    assert body.index("## 1. Setup intake") < body.index("## 4. Run the interview")
    intake = section(body, "## 1. Setup intake").lower()
    for item in ("company", "role", "linkedin", "interviewer", "cv",
                 "feedback mode", "difficulty", "length", "just start"):
        assert item in intake, item


def test_research_covers_company_and_interviewer(body):
    research = section(body, "## 2. Research").lower()
    for item in ("annual report", "news", "linkedin", "public professional",
                 "web search", "ambiguous", "persona card", "sources"):
        assert item in research, item


def test_actor_profile_pattern(body):
    personas = section(body, "## 3. Build the interviewer personas")
    for field in ("context", "goal", "traits", "max_turns", "assertions"):
        assert field in personas, field


@pytest.mark.parametrize("persona", ["MD / hiring manager", "COO", "CIO / CTO", "Panel"])
def test_archetypes_defined(body, persona):
    personas = section(body, "## 3. Build the interviewer personas")
    assert f"### {persona}" in personas


def test_turn_loop_mirrors_agentcore(body):
    loop = section(body, "## 4. Run the interview").lower()
    for item in ("one question", "reasoning", "message", "stop", "probe"):
        assert item in loop, item


def test_stop_conditions(body):
    stop = section(body, "## 5. Stop conditions").lower()
    for item in ("goal met", "turn budget", "end interview"):
        assert item in stop, item


def test_both_feedback_modes(body):
    fb = section(body, "## 6. Feedback modes").lower()
    assert "realistic" in fb and "coaching" in fb


def test_debrief_contents(body):
    db = section(body, "## 7. Debrief scorecard")
    for item in ("Strong hire", "Lean no", "1–5", "Assertions", "stronger answer",
                 "questions you asked", "Prep list"):
        assert item in db, item


def test_control_commands(body):
    cc = section(body, "## 8. Control commands")
    for cmd in ("pause", "hint", "repeat", "skip", "coach me", "end interview"):
        assert f"`{cmd}`" in cc, cmd


@pytest.mark.parametrize("rule", [
    r"public professional",
    r"never claim to be the real",
    r"never invent quotes",
    r"inferred",
    r"do not save",
    r"unlawful",
    r"never reveal the rubric",
])
def test_guardrails(body, rule):
    g = section(body, "## 9. Guardrails").lower()
    assert re.search(rule, g), rule


def test_subagent_fallback_documented(body):
    assert "subagent" in body.lower() and "prep pack" in body.lower()
