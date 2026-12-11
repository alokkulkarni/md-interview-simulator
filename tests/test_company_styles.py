"""Company competency styles, competency round, leadership-principles loop and prep mode
[R-IN-9, R-CS-1..5, R-LP-1..4, R-PM-1..4, R-DB-8, G-8, G-9]."""
import pytest

from test_protocol import section

NEW_SECTIONS = [
    "## 10. Company interview styles",
    "## 11. Competency round",
    "## 13. Prep mode: story bank",
]
NEUTRAL_PACKS = ("### Other UK banks", "### Any other company")


def section_num(body, n):
    """Section by number, so tests need not name any company."""
    start = body.index(f"\n## {n}.") + 1
    nxt = body.find("\n## ", start)
    return body[start: nxt if nxt != -1 else None]


def packs(styles):
    """Map of '### ' pack heading -> pack text inside section 10."""
    parts = styles.split("\n### ")[1:]
    return {"### " + p.split("\n", 1)[0]: p for p in parts}


@pytest.mark.parametrize("heading", NEW_SECTIONS)
def test_new_sections_present(body, heading):
    assert heading in body


def test_loop_section_present(body):
    assert "loop" in section_num(body, 12).split("\n", 1)[0].lower()


def test_intake_asks_for_mode(body):
    intake = section(body, "## 1. Setup intake").lower()
    for item in ("mode", "competency round", "loop", "prep"):
        assert item in intake, item


def test_research_builds_competency_map(body):
    assert "competency map" in section(body, "## 2. Research").lower()


@pytest.fixture(scope="module")
def styles(body):
    return section(body, "## 10. Company interview styles")


def test_style_packs_present(styles):
    found = packs(styles)
    assert len(found) >= 4
    for heading in NEUTRAL_PACKS:
        assert heading in found


def test_named_packs_have_framework_and_format(styles):
    for heading, text in packs(styles).items():
        if heading not in NEUTRAL_PACKS:
            assert "**Framework**" in text and "**Format**" in text, heading


def test_frameworks_verified_at_run_time(styles):
    low = styles.lower()
    assert "verify" in low and "anecdotal" in low and "careers" in low


def test_principles_pack_lists_16_distinct_principles(styles):
    marker = "16 Leadership Principles:"
    assert marker in styles
    block = styles.split(marker, 1)[1].split("- **Format**", 1)[0]
    items = {i.strip().rstrip(".") for i in block.replace("\n", " ").split("·") if i.strip()}
    assert len(items) == 16, sorted(items)


def test_loop_pack_format(styles):
    for item in ("STAR", "Bar Raiser", "loop", "functional"):
        assert item in styles, item


def test_uk_banks_pack(styles):
    uk = packs(styles)["### Other UK banks"]
    assert uk.count("\n- **") >= 4 and "SM&CR" in uk


def test_woven_questions_and_star_probing(styles):
    low = styles.lower()
    for item in ("woven", "5–8 competencies", "situation", "result", "reflection", "\"i\""):
        assert item in low, item


def test_competency_round(body):
    cr = section(body, "## 11. Competency round").lower()
    for item in ("5–7", "45–60", "scored per competency"):
        assert item in cr, item


def test_loop_mode(body):
    loop = section_num(body, 12)
    for item in ("4–6", "Bar Raiser", "2–3 Leadership Principles", "evidence log",
                 "debrief meeting", "loop plan", "another industry"):
        assert item in loop, item


def test_prep_mode(body):
    prep = section(body, "## 13. Prep mode: story bank").lower()
    for item in ("no interview", "8–10", "two stories", "matrix", "gaps", "over-used",
                 "star outline", "never invent", "save", "rehearse"):
        assert item in prep, item


def test_debrief_competency_scorecard(body):
    db = section(body, "## 7. Debrief scorecard").lower()
    assert "competency scorecard" in db and "star" in db


@pytest.mark.parametrize("rule", ["never invent the candidate's stories", "anecdotal",
                                  "publishes"])
def test_new_guardrails(body, rule):
    assert rule in section(body, "## 9. Guardrails").lower()


def test_evals_cover_new_modes(evals):
    ids = {s["scenario_id"] for s in evals["scenarios"]}
    assert {"leadership-principles-loop", "uk-bank-competency-round", "prep-mode-story-bank",
            "unknown-company-runtime-research"} <= ids
