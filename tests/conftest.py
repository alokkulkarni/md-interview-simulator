import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "md-interview-simulator" / "SKILL.md"
AGENT = ROOT / "agents" / "md-interviewer.md"
PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKET = ROOT / ".claude-plugin" / "marketplace.json"
EVALS = ROOT / "evals" / "simulated_candidates.json"
CLAUDE_MD = ROOT / "CLAUDE.md"

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)


def split_frontmatter(path: Path):
    text = path.read_text(encoding="utf-8")
    m = FRONTMATTER.match(text)
    assert m, f"{path.name} must start with YAML frontmatter"
    return yaml.safe_load(m.group(1)), m.group(2)


@pytest.fixture(scope="session")
def skill():
    return split_frontmatter(SKILL)


@pytest.fixture(scope="session")
def agent():
    return split_frontmatter(AGENT)


@pytest.fixture(scope="session")
def body(skill):
    return skill[1]


@pytest.fixture(scope="session")
def evals():
    return json.loads(EVALS.read_text(encoding="utf-8"))
