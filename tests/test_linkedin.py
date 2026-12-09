"""LinkedIn reading via the user's own signed-in browser [R-PKG-4, R-RS-2/3/5/6, G-7]."""
import pytest

from test_protocol import section

CHROME = "mcp__claude-in-chrome__"
REQUIRED_CHROME_TOOLS = {
    f"{CHROME}tabs_context_mcp",
    f"{CHROME}tabs_create_mcp",
    f"{CHROME}tabs_close_mcp",
    f"{CHROME}navigate",
    f"{CHROME}get_page_text",
    f"{CHROME}read_page",
    f"{CHROME}find",
    f"{CHROME}computer",
}
FORBIDDEN_TOOL_MARKERS = ("form_input", "javascript_tool", "file_upload", "upload_image",
                          "playwright", "Bash")


def agent_tools(agent):
    return {t.strip() for t in agent[0]["tools"].split(",")}


def test_agent_has_read_only_chrome_tools(agent):
    assert REQUIRED_CHROME_TOOLS <= agent_tools(agent)


@pytest.mark.parametrize("marker", FORBIDDEN_TOOL_MARKERS)
def test_agent_has_no_write_or_scraping_tools(agent, marker):
    assert not any(marker in t for t in agent_tools(agent)), marker


def test_agent_description_says_run_with_chrome(agent):
    assert "claude --chrome --agent" in agent[0]["description"]


@pytest.fixture(scope="module")
def research(body):
    return section(body, "## 2. Research").lower()


@pytest.mark.parametrize("item", [
    "claude in chrome",            # first choice browser
    "signed in",                   # user's own session
    "built-in browser",            # second choice
    "who viewed your profile",     # R-RS-5 warning
    "private mode",
    "people search",               # find profile from a name
    "confirm",                     # confirm identity
    "/details/experience/",        # R-RS-6 parts
    "/recent-activity/all/",
    "featured",
    "recommendations",
    "last 12 months",
    "close the tab",
    "save to pdf",                 # R-RS-3 fallback
    "paste",
])
def test_research_linkedin_procedure(research, item):
    assert item in research, item


def test_contact_info_is_excluded(research):
    assert "never open contact info" in research


def test_browser_route_comes_before_web_search_fallback(research):
    assert research.index("claude in chrome") < research.index("save to pdf")


@pytest.mark.parametrize("rule", [
    "playwright",
    "never sign in",
    "captcha",
    "connect, follow, message",
    "only the interviewers the user names",
])
def test_linkedin_guardrails(body, rule):
    g = section(body, "## 9. Guardrails").lower()
    assert rule in g, rule


def test_evals_cover_browser_and_fallback(evals):
    ids = {s["scenario_id"] for s in evals["scenarios"]}
    assert {"interviewer-linkedin-research", "linkedin-browser-unavailable",
            "interviewer-name-only"} <= ids
    li = next(s for s in evals["scenarios"] if s["scenario_id"] == "interviewer-linkedin-research")
    text = " ".join(li["assertions"]).lower()
    assert "who viewed your profile" in text and "contact info" in text
