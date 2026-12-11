# MD Interview Simulator — Software Design Document (FROZEN v1.2.1, 2026-12-11)

Implements `docs/REQUIREMENTS.md` v1.2.1. Requirement IDs in brackets.

## 1. Design basis: AgentCore user simulation, inverted
AgentCore user simulation runs an LLM *actor* defined by an `actor_profile` against an agent:
the actor gets each agent response, privately produces `reasoning`, a `message` and a `stop`
flag, and the run ends on `stop: true`, `max_turns`, or no message. Sessions are then scored
against outcome-based `assertions`.

Here the **interviewer is the actor** and **the user (candidate) is the system under test**:

| AgentCore concept | Interview simulator |
|---|---|
| `actor_profile.context` | Interviewer's role, mandate, company situation from research |
| `actor_profile.goal` | Decide hire/no-hire for *this* role on named competencies |
| `actor_profile.traits` | Tone, patience, challenge level, focus areas, style, pet hates |
| per-turn `reasoning` | Private evidence notes against the rubric |
| per-turn `message` | Next question or probe (one per message) |
| `stop` | Goal met → wrap-up |
| `max_turns` | Turn budget derived from interview length |
| `assertions` | Hireability criteria, scored in the debrief |
| evaluators | Debrief scorecard |

## 2. Components
```
md-interview-simulator/            (Claude Code plugin + marketplace)
├── .claude-plugin/plugin.json      plugin manifest  [R-PKG-2]
├── .claude-plugin/marketplace.json single-plugin marketplace for /plugin install
├── skills/md-interview-simulator/SKILL.md   SINGLE SOURCE of the persona protocol [R-PKG-1,3]
├── agents/md-interviewer.md        frontmatter + body synced from SKILL.md [R-PKG-2,3]
├── scripts/sync_agent.py           copies SKILL.md body into the agent file
├── evals/simulated_candidates.json AgentCore SimulatedScenario dataset (candidate actors)
├── tests/                          pytest contract tests [NF-3]
└── docs/REQUIREMENTS.md, docs/SDD.md
```
The claude.ai skill is the same SKILL.md, saved as a personal skill.

## 3. Runtime flow (both surfaces)
1. **Intake** [R-IN-1..8] — one compact form: company, role, stage/length, interviewers
   (role, name, LinkedIn), CV, feedback mode, difficulty. Multiple-choice tool where available,
   plain text otherwise. Defaults: 60 min, realistic mode, realistic difficulty, MD + COO + CIO
   panel when no interviewers are given.
2. **Research** [R-RS-1..6] — company: 4–8 searches + fetch of key pages. Interviewers: see
   §3a. Output: company brief (≤8 bullets, sourced) + persona card per interviewer.
3. **Persona build** [R-PB-1..4] — merge archetype defaults with research into an actor profile
   per interviewer; set `max_turns` (30→12, 45→16, 60→20, 90→28 interviewer turns, probes
   included) and 5–7 assertions. Kept private.
4. **Interview loop** [R-IL-1..5] — opening → strategy → live case → behavioural → challenge →
   values → candidate questions. Each turn: private reasoning → one message → stop check.
   Coaching mode appends a 2–4 line out-of-character note after each answer.
5. **Stop** [R-SC-1..3] — goal met, budget hit, or "end interview".
6. **Debrief** [R-DB-1..7] — structured scorecard in the order of the requirements.

## 3a. LinkedIn reading [R-RS-2, R-RS-3, R-RS-5, R-RS-6, G-7]
**Decision: Claude in Chrome on the user's own signed-in session.** LinkedIn requires sign-in
for full profiles. A Playwright or headless browser starts signed out, so it would need the
user's password or exported session cookies. LinkedIn's terms prohibit automated scraping
and can restrict the account, so that route is rejected. Claude in Chrome acts in the user's
real Chrome, already signed in, one profile at a time, read-only, at human pace: the same
view the user would get by opening the profile themselves.

Procedure per named interviewer:
1. Warn about "Who viewed your profile" visibility (private mode advice); wait for go-ahead.
2. Get tab context; open a new tab (never reuse the user's tabs).
3. If no URL: LinkedIn people search `name company` (or web search `site:linkedin.com/in`);
   show the top 1–3 matches (name, headline) and ask the user to confirm the right one.
4. Navigate to the profile; `get_page_text` for headline, About, Featured, Skills.
5. Navigate to `<profile>/details/experience/` for the full career history.
6. Navigate to `<profile>/recent-activity/all/`; read up to 10 authored posts/articles from the
   last 12 months (scroll with `computer`; click only "see more" expanders).
7. Optionally `<profile>/details/recommendations/` received tab: themes only.
8. Close the tab. Keep notes in the conversation only (no files, no memory).

Fallbacks, in order: Claude desktop built-in browser (if signed in to LinkedIn) → user pastes
profile text or attaches LinkedIn "Save to PDF" → web search of the public footprint. On any
login wall, checkpoint or CAPTCHA: stop, never sign in or solve it, go to the next fallback.

## 3b. Company interview styles, loop and prep mode [R-IN-9, R-CS, R-LP, R-PM, R-DB-8, G-8, G-9]
**Mode** is chosen at intake: interview (default) · competency round · loop · prep.

**Competency map (all modes).** During Research, find the company's own framework page and
interview guidance (careers site first). Built-in packs in SKILL.md §10 give the expected
framework and format for a leadership-principles loop style and several UK banks; each is
checked against the live page and corrected if it has changed. Any other
company: run-time research only. Output: 5–8 competencies (company framework ∩ job
description ∩ MD-level expectations), shown on the persona cards, assigned across
interviewers. Candidate-report style notes are marked anecdotal.

**Woven questions.** Each persona's question arc gains 1–2 competency questions for its
assigned competencies, probed for STAR quality (situation, own actions, quantified result,
reflection).

**Competency round.** One interviewer, 45–60 minutes, 5–7 competency questions covering the
map, same probing rules, scored per competency.

**Loop (leadership-principles style).** A loop plan is shown before round 1: 4–6 rounds (hiring manager,
2–3 peers or stakeholders, a functional or technical round, a Bar Raiser), each owning 2–3
Leadership Principles, with every key principle covered. Rounds run in sequence or as
picked; an evidence log (principle → evidence → rating) carries across rounds. Each round
ends with a short debrief; after the last, a simulated debrief meeting: each interviewer
presents evidence by principle, the Bar Raiser leads the decision.

**Prep mode.** No interview. Steps: competency map → story inventory from the CV and short
prompts → story bank matrix (stories × competencies, 8–10 stories; leadership-principles loops: two per key
principle) → gaps and over-used stories → STAR outlines from the user's facts only →
likely questions per competency → offer to save as a document and to rehearse.

**Debrief** adds a competency scorecard in the company's own framework names [R-DB-8].

## 4. Control commands
`pause` · `hint` · `repeat` · `skip` · `coach me` (switch to coaching) · `realistic`
(switch back) · `switch to <persona>` · `end interview`.

## 5. Tooling per surface
- claude.ai skill: web search/fetch, file reading (CV), question tool if present.
- claude.ai skill: Claude in Chrome tools when the extension is connected to the chat.
- Claude Code agent: `tools: WebSearch, WebFetch, Read, Write, AskUserQuestion` plus the
  read-only Claude in Chrome tools of R-PKG-4; `model: opus` (AgentCore guidance: nuanced
  personas need a capable actor model). Must run as the main session agent
  (`claude --chrome --agent ...`) because subagents cannot hold a dialogue with the user
  or call AskUserQuestion. If dispatched as a subagent anyway, it returns the intake
  questions plus a prep pack instead of interviewing.

## 6. Guardrail design [G-1..6]
Encoded as a "Guardrails" section in SKILL.md and enforced by tests that check for the
presence of each rule. Interviewer persona speaks as "the COO/CIO/MD", never as the named
person; persona cards mark inferred style as "inferred".

## 7. Test strategy (TDD)
Contract tests written before implementation: manifest validity, frontmatter, agent/skill body
sync, presence of every protocol section and requirement anchor, guardrail rules, AgentCore
dataset schema (scenario_id, actor_profile.context/goal, max_turns ≥ 1, input or actor_profile,
outcome assertions), CLAUDE.md ≤ 60 lines, SKILL.md < 500 lines, no secrets.
Behavioural evaluation: `evals/simulated_candidates.json` can be run later with AgentCore
on-demand dataset evaluation against a hosted version of the interviewer.
