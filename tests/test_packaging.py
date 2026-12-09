"""Packaging contract: plugin, marketplace, skill and agent frontmatter [R-PKG-1..3, NF-2]."""
import json

from conftest import AGENT, CLAUDE_MD, MARKET, PLUGIN, SKILL


def test_plugin_manifest_is_valid():
    data = json.loads(PLUGIN.read_text())
    assert data["name"] == "md-interview-simulator"
    assert data["version"]
    assert data["description"]


def test_marketplace_lists_the_plugin_from_repo_root():
    data = json.loads(MARKET.read_text())
    assert data["name"]
    assert data["owner"]["name"]
    plugins = {p["name"]: p for p in data["plugins"]}
    assert plugins["md-interview-simulator"]["source"] == "./"


def test_skill_frontmatter(skill):
    meta, _ = skill
    assert meta["name"] == "md-interview-simulator"
    desc = meta["description"]
    assert 20 < len(desc) <= 1024
    assert "<" not in desc and ">" not in desc
    for word in ("MD", "COO", "CIO", "interview"):
        assert word in desc


def test_agent_frontmatter(agent):
    meta, _ = agent
    assert meta["name"] == "md-interviewer"
    assert ":" not in meta["name"]
    assert "--agent md-interview-simulator:md-interviewer" in meta["description"]
    tools = {t.strip() for t in meta["tools"].split(",")}
    assert {"WebSearch", "WebFetch", "Read", "AskUserQuestion"} <= tools
    assert meta["model"] in {"opus", "inherit", "fable", "sonnet"}


def test_agent_body_is_synced_from_skill(skill, agent):
    """R-PKG-3: single source of truth; run scripts/sync_agent.py after editing SKILL.md."""
    assert agent[1].strip() == skill[1].strip()


def test_skill_is_under_500_lines():
    assert len(SKILL.read_text().splitlines()) < 500


def test_claude_md_is_at_most_60_lines():
    assert CLAUDE_MD.exists()
    assert len(CLAUDE_MD.read_text().splitlines()) <= 60


def test_no_secrets_committed():
    import re
    pattern = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{20,}|xox[bp]-)")
    for path in (SKILL, AGENT, PLUGIN, MARKET, CLAUDE_MD):
        assert not pattern.search(path.read_text()), path
