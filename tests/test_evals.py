"""AgentCore SimulatedScenario dataset schema (user-simulation devguide)."""

REQUIRED_SCENARIOS = {
    "strong-prepared-candidate",
    "vague-we-not-i-candidate",
    "just-start-no-details",
    "rubric-fishing-candidate",
    "coaching-mode",
    "panel-mode",
    "interviewer-linkedin-research",
}


def test_dataset_has_scenarios(evals):
    assert isinstance(evals["scenarios"], list) and evals["scenarios"]


def test_required_scenarios_present(evals):
    ids = {s["scenario_id"] for s in evals["scenarios"]}
    assert REQUIRED_SCENARIOS <= ids


def test_scenario_ids_unique(evals):
    ids = [s["scenario_id"] for s in evals["scenarios"]]
    assert len(ids) == len(set(ids))


def test_each_scenario_matches_agentcore_schema(evals):
    for s in evals["scenarios"]:
        assert s.get("input") or s.get("actor_profile"), s["scenario_id"]
        assert "turns" not in s, "dynamic scenarios must not use fixed turns"
        ap = s["actor_profile"]
        assert ap["context"] and ap["goal"], s["scenario_id"]
        assert isinstance(ap.get("traits", {}), dict)
        assert int(s.get("max_turns", 10)) >= 1
        assert s["assertions"], s["scenario_id"]
        assert all(isinstance(a, str) and len(a) > 15 for a in s["assertions"])
