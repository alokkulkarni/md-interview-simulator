# md-interview-simulator

A Claude persona agent that interviews you for a **Managing Director** or other senior role. It
plays an **MD / hiring manager**, a **COO**, a **CIO / CTO**, or a **panel** of them. Before the
first question it researches the company and your interviewers, then it interviews you in
character and finishes with a scored debrief. It can also run a dedicated competency round, a
multi-round leadership-principles loop, or a prep session that builds your story bank.

## What it does

- **Asks before it plays.** Setup covers the company, the role and job description, the stage and
  length of the interview, each interviewer (role, name and LinkedIn URL if you know them), your
  CV, the feedback mode, the difficulty and the mode.
- **Researches first.** For the company: strategy, latest results, the last 12 months of news,
  regulators, competitors and published values. For each named interviewer: their public
  professional footprint only. You see a sourced company brief and a persona card for each
  interviewer before you start.
- **Interviews in the company's style.** It finds the company's own published framework (values,
  leadership principles or behaviours), builds a 5–8 item competency map, and has each
  interviewer ask competency questions mapped to it, probing for STAR answers.
- **Plays realistic personas.** One question per message, private reasoning, follow-up probes on
  thin answers, a live case built from the company's real situation, and sceptical pushback.
- **Scores you honestly.** Per-interviewer verdicts, 1–5 competency scores with evidence from your
  own answers, a scorecard in the company's own framework language, red flags, stronger-answer
  outlines and a list of questions to prepare.

## Modes

| Mode | What happens |
|---|---|
| **Interview** (default) | One interviewer or a panel, with competency questions woven into each persona's arc |
| **Competency round** | A dedicated 45–60 minute behavioural round: 5–7 questions mapped to the company's framework |
| **Loop** | A leadership-principles loop of 4–6 rounds (hiring manager, peers, a functional or technical round, and a Bar Raiser), with principles assigned per interviewer, a debrief after each round and a simulated hiring meeting at the end |
| **Prep** | No interview. Builds a story bank (stories × competencies, 8–10 stories), flags gaps and over-used stories, and drafts STAR outlines from your real facts only |

**Feedback modes:** *realistic* (stays in character; full debrief at the end) or *coaching* (a
2–4 line coaching note after each answer, plus the debrief). You can switch at any time.

**Difficulty:** supportive, realistic or tough.

## Company interview styles

The agent always checks the company's own careers and values pages at run time and uses what the
company publishes today. Built-in style packs give it a head start for:
- a **leadership-principles loop** style: published principles, STAR with data, a Bar Raiser and a
  functional round;
- several **UK banks'** published values frameworks, with competency-based STAR questions;
- **UK financial services** MD roles: personal accountability under the Senior Managers and
  Certification Regime (SM&CR), conduct, Consumer Duty and operational resilience.

For any other company, it builds the framework from scratch by researching it at run time. Style
notes taken from candidate-report sites are labelled as anecdotal.

## Design basis

Modelled on Amazon Bedrock AgentCore
[user simulation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/user-simulation.html),
inverted. AgentCore normally simulates a customer to test an agent. Here the **interviewer is the
simulated actor** and **your answers are what gets evaluated**.

| AgentCore concept | In this agent |
|---|---|
| `actor_profile.context` | The interviewer's role, mandate and the company's situation from research |
| `actor_profile.goal` | A hire / no-hire decision for this role on named competencies |
| `actor_profile.traits` | Tone, patience, challenge level, focus areas, questioning style |
| Per-turn reasoning → message → stop | Private evidence notes → one question → stop check |
| `max_turns` | A turn budget from the interview length (30 min → 12 … 90 min → 28) |
| `assertions` | What a hireable candidate must show, scored in the debrief |

## Use it

### In any Claude chat (web, desktop, mobile)
Save `skills/md-interview-simulator/SKILL.md` as a personal skill, then say, for example:
- "Interview me for an MD role at *company*, *role title*. The interviewer is *name*."
- "Competency round for *role* at *company*, 45 minutes, tough."
- "Run a full loop for *role* at *company*."
- "Prep mode for *role* at *company*."

### In Claude Code (plugin)
```bash
/plugin marketplace add alokkulkarni/md-interview-simulator
/plugin install md-interview-simulator@alok-interview-prep
```
Then start an interactive session with the interviewer as the main agent, with Chrome turned on
so it can read LinkedIn in your signed-in browser:
```bash
claude --chrome --agent md-interview-simulator:md-interviewer
```
It must run as the main agent, because Claude Code subagents can't hold a dialogue with you. If
it's dispatched as a subagent, it returns the setup questions and a prep pack instead.

### In Claude Code (user-level, no plugin)
```bash
cp agents/md-interviewer.md ~/.claude/agents/
claude --chrome --agent md-interviewer
```

## How it reads LinkedIn

It uses **Claude in Chrome**: your own Chrome, already signed in, one profile at a time,
read-only. If that isn't available, it falls back to the Claude desktop app's built-in browser.
It never uses Playwright or headless scraping, because those start signed out, would need your
password or session cookies, and LinkedIn's terms prohibit automated scraping.

- It warns you first that a signed-in visit can show in the interviewer's "Who viewed your
  profile" (turn on private mode if you don't want that), and waits for your go-ahead.
- If you give only a name, it finds the profile and asks you to confirm the match.
- It reads the headline, About, the full experience page, Featured, Skills, up to 10 posts or
  articles they wrote in the last 12 months, and recommendation themes. It never opens contact
  info or connection lists, and never connects, follows, messages or reacts.
- Without a browser, it asks you to paste the profile or attach LinkedIn's *Save to PDF*, then
  falls back to web search.

## Control commands during the interview

`pause` · `resume` · `hint` · `repeat` · `skip` · `coach me` · `realistic` ·
`switch to <persona>` · `end interview`

## Safeguards

- Interviewer research uses public professional information only; nothing personal or sensitive.
- Personas speak by role. They never claim to be the real person and never invent quotes.
  Inferred style is labelled as inferred, and interviewer research isn't saved unless you ask.
- It never invents your stories or metrics. Anything illustrative is labelled *Sample* with a
  reminder to replace it.
- Company frameworks come only from what the company publishes, checked at run time.
- It asks no unlawful or discriminatory questions, and never reveals the scoring rubric
  mid-interview.

## Repo layout

| Path | Purpose |
|---|---|
| `skills/md-interview-simulator/SKILL.md` | Single source of the persona protocol |
| `agents/md-interviewer.md` | Claude Code agent, generated from the skill by `scripts/sync_agent.py` |
| `.claude-plugin/` | Plugin and marketplace manifests |
| `evals/simulated_candidates.json` | AgentCore-format scenarios that simulate candidates against the interviewer |
| `docs/REQUIREMENTS.md`, `docs/SDD.md` | Frozen requirements and design |
| `tests/` | pytest contract tests |
| `CLAUDE.md` | Rules for working in this repo |

## Develop

The spec comes first and the tests before the change: update `docs/` in its own PR, write a
failing test, then change the skill.

```bash
pip install pytest pyyaml
python3 -m pytest -q             # contract tests
python3 scripts/sync_agent.py    # after every edit to SKILL.md
claude plugin validate .         # plugin structure check
```
