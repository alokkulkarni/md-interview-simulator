"""Company competency styles, competency round, Amazon loop and prep mode
[R-IN-9, R-CS-1..5, R-LP-1..4, R-PM-1..4, R-DB-8, G-8, G-9]."""
import pytest

from test_protocol import section

AMAZON_LPS = [
    "Customer Obsession", "Ownership", "Invent and Simplify", "Are Right, A Lot",
    "Learn and Be Curious", "Hire and Develop the Best", "Insist on the Highest Standards",
    "Think Big", "Bias for Action", "Frugality", "Earn Trust", "Dive Deep",
    "Have Backbone; Disagree and Commit", "Deliver Results",
    "Strive to be Earth's Best Employer", "Success and Scale Bring Broad Responsibility",
]
NEW_SECTIONS = [
    "## 10. Company interview styles",
    "## 11. Competency round",
    "## 12. Amazon / AWS loop",
    "## 13. Prep mode: story bank",
]


@pytest.mark.parametrize("heading", NEW_SECTIONS)
def test_new_sections_present(body, heading):
    assert heading in body


def test_intake_asks_for_mode(body):
    intake = section(body, "## 1. Setup intake").lower()
    for item in ("mode", "competency round", "loop", "prep"):
        assert item in intake, item


def test_research_builds_competency_map(body):
    assert "competency map" in section(body, "## 2. Research").lower()


@pytest.fixture(scope="module")
def styles(body):
    return section(body, "## 10. Company interview styles")


@pytest.mark.parametrize("pack", ["### Amazon / AWS", "### NatWest", "### Other UK banks",
                                  "### Any other company"])
def test_style_packs_present(styles, pack):
    assert pack in styles


def test_frameworks_verified_at_run_time(styles):
    low = styles.lower()
    assert "verify" in low and "anecdotal" in low and "careers" in low


@pytest.mark.parametrize("lp", AMAZON_LPS)
def test_amazon_pack_lists_all_16_leadership_principles(styles, lp):
    assert lp in styles, lp


def test_amazon_pack_format(styles):
    for item in ("STAR", "Bar Raiser", "loop", "functional"):
        assert item in styles, item


@pytest.mark.parametrize("value", ["Inclusive", "Curious", "Robust", "Sustainable", "Ambitious"])
def test_natwest_values(styles, value):
    assert value in styles


@pytest.mark.parametrize("item", ["Barclays", "Lloyds", "HSBC", "Nationwide", "SM&CR"])
def test_uk_banks_pack(styles, item):
    assert item in styles


def test_woven_questions_and_star_probing(styles):
    low = styles.lower()
    for item in ("woven", "5–8 competencies", "situation", "result", "reflection", "\"i\""):
        assert item in low, item


def test_competency_round(body):
    cr = section(body, "## 11. Competency round").lower()
    for item in ("5–7", "45–60", "scored per competency"):
        assert item in cr, item


def test_amazon_loop(body):
    loop = section(body, "## 12. Amazon / AWS loop")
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
    assert {"amazon-loop", "natwest-competency-round", "prep-mode-story-bank",
            "unknown-company-runtime-research"} <= ids
