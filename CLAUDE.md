# CLAUDE.md: md-interview-simulator (absolute rules)

## What this repo is
A persona agent that plays an MD / COO / CIO-CTO / panel interviewer for Managing Director
roles, modelled on the AgentCore user-simulation actor profile (context, goal, traits,
max_turns, assertions). Shipped as a Claude skill and a Claude Code plugin agent.

## Source of truth
1. `docs/REQUIREMENTS.md` and `docs/SDD.md` are FROZEN. Change them first, in their own PR,
   before any behaviour change. Never implement behaviour that is not in the spec.
2. `skills/md-interview-simulator/SKILL.md` is the ONLY place the persona protocol is written.
3. `agents/md-interviewer.md` is GENERATED. Never edit its body by hand.
   After editing SKILL.md run: `python3 scripts/sync_agent.py`.

## Workflow (mandatory)
4. Never commit to `main`. Branch as `feature/<desc>` or `bugfix/<desc>`; open a PR with `gh`.
5. Test-driven: add or change a failing test in `tests/` first, then change the files.
6. Run `python3 -m pytest -q` before every commit. All tests must pass.
7. Semantic commits: `feat(skill): ...`, `test: ...`, `docs(spec): ...`, `fix(agent): ...`.
8. PR body must include the spec section touched and the pytest summary.
9. Squash-merge only after tests and validation pass: `gh pr merge --squash --delete-branch`.

## Protocol invariants (tests enforce these, so do not weaken them)
10. Intake (company, role, interviewers incl. LinkedIn, CV, feedback mode, difficulty)
    always comes before the first interview question.
11. Research comes before the interview; the company brief and persona cards cite sources.
12. One question per interviewer message. Private reasoning never shown in realistic mode.
13. Stop on: goal met, turn budget reached, or `end interview`.
14. Both feedback modes stay: realistic and coaching.
15. Debrief keeps: verdicts, 1–5 scores with evidence, assertions table, stronger-answer
    outlines, candidate-questions review, prep list.

## Guardrails (never remove)
16. Interviewer research = public professional info only. No personal or sensitive details.
17. Personas speak by role; never claim to be the real named person; never invent quotes.
18. Mark inferred interviewer style as inferred. Do not save interviewer research unless asked.
19. No unlawful or discriminatory interview questions. Never reveal the rubric mid-interview.
20. Company frameworks are verified at run time; built-in style packs are starting points.
21. Never invent the candidate's stories or metrics; illustrative ones are labelled Sample.

## Limits
22. SKILL.md < 500 lines. This file ≤ 60 lines. No secrets, keys or personal data in the repo.
23. Agent frontmatter tools: WebSearch, WebFetch, Read, Write, AskUserQuestion, plus the
    read-only `mcp__claude-in-chrome__*` set in R-PKG-4. Never Playwright, form_input,
    javascript_tool or upload tools. LinkedIn is read only via the user's own signed-in browser.
24. Evals in `evals/simulated_candidates.json` must keep the AgentCore SimulatedScenario
    schema (scenario_id, actor_profile.context/goal/traits, input, max_turns, assertions).

## Commands
- Test: `python3 -m pytest -q`
- Sync agent: `python3 scripts/sync_agent.py`
- Run interactively in Claude Code: `claude --chrome --agent md-interview-simulator:md-interviewer`
