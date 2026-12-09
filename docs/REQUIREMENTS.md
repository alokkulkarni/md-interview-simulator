# MD Interview Simulator — Requirements (FROZEN v1.1, 2026-12-09)

v1.1: LinkedIn profiles are read in the user's own signed-in browser (R-RS-2, R-RS-3,
R-RS-5, R-RS-6, G-7, R-PKG-4).

Owner: Alok · Status: frozen for v1 build · Change via PR that updates this file first.

## 1. Purpose
A reusable Claude persona agent that plays a senior interviewer (MD, COO, CIO/CTO, or a
panel of them) interviewing the user for a Managing Director role. It is modelled on the
Amazon Bedrock AgentCore *user simulation* pattern: an LLM actor with an `actor_profile`
(`context`, `goal`, `traits`) that drives a multi-turn conversation, reasons privately each
turn, and stops when its goal is met or a turn cap is reached.

## 2. Packaging (decided)
- R-PKG-1 Claude skill usable in any Claude chat (claude.ai web/desktop/mobile).
- R-PKG-2 Claude Code agent, runnable interactively as the main session agent
  (`claude --agent md-interview-simulator:md-interviewer`), distributed as a Claude Code plugin.
- R-PKG-3 The skill body and the agent body are the same text (single source of truth).
- R-PKG-4 The Claude Code agent may use the read-only Claude in Chrome tools
  (`mcp__claude-in-chrome__*`: tab context/create/close, navigate, get_page_text, read_page,
  find, computer for scrolling and expanders). It must not have form_input, javascript_tool,
  file upload or any Playwright tools. Run with `claude --chrome --agent ...`.
- Out of scope v1: AgentCore deployment of the interviewer (an AgentCore-format eval dataset
  is included for later use).

## 3. Functional requirements
### Intake (must happen before any interview question)
- R-IN-1 Ask for the target company (and division/region).
- R-IN-2 Ask for role details: title, level, reporting line, scope; JD text or link if available.
- R-IN-3 Ask for interview stage, format and length (30/45/60/90 min).
- R-IN-4 Ask for each interviewer: role (MD / COO / CIO / CTO / other), name (optional),
  LinkedIn URL (optional), anything known about their style.
- R-IN-5 Ask for the candidate's background (CV text/upload or summary) and areas to stress-test.
- R-IN-6 Ask for feedback mode: *realistic* (debrief at end) or *coaching* (short coaching
  after each answer, plus debrief). Both modes must be supported.
- R-IN-7 Ask for difficulty: supportive / realistic / tough.
- R-IN-8 If the user says "just start" or skips items, apply stated defaults and say which.

### Research (before the interview starts)
- R-RS-1 Research the company on the web: strategy, latest results, leadership messages,
  last-12-months news, regulatory matters, major programmes, competitors, values.
- R-RS-2 If an interviewer name/LinkedIn URL is given, research that interviewer's **public
  professional** footprint (career history, expertise, talks, articles, posts, stated priorities).
  LinkedIn is read in the user's own signed-in browser via Claude in Chrome (first choice) or
  the Claude desktop built-in browser (second). If only a name is given, find the profile with
  LinkedIn people search in that browser or a web search, and confirm the match with the user.
- R-RS-3 Fallback order when the browser route is unavailable or not signed in: (a) user pastes
  the profile text or attaches LinkedIn's "Save to PDF" export; (b) web search of the public
  footprint. If identity is ambiguous at any point, ask the user to confirm.
- R-RS-4 Show the user a short company brief and one persona card per interviewer, with sources,
  then ask for go-ahead.
- R-RS-5 Before opening any LinkedIn profile, tell the user that a signed-in view may show in the
  interviewer's "Who viewed your profile" unless LinkedIn private mode is on, and get a go-ahead.
- R-RS-6 Read only these profile parts: headline, About, Experience (incl. the full experience
  page), Featured, Skills, recommendations received (themes only), and posts/articles the person
  authored in the last 12 months (up to 10 most recent) from their activity page. Never open
  Contact info, connections/followers lists, or reactions/comments on others' posts.

### Persona build (AgentCore actor-profile pattern)
- R-PB-1 Build one actor profile per interviewer: `context`, `goal` (specific, decision-oriented),
  `traits` (key/value: tone, patience, challenge, focus areas, questioning style, pet hates).
- R-PB-2 Default archetypes exist for MD/hiring manager, COO, CIO/CTO; research refines them.
- R-PB-3 Panel mode: 2–3 interviewers with distinct agendas, a chair, and explicit hand-offs.
- R-PB-4 Set a turn budget (`max_turns`) from interview length, and outcome-based
  `assertions` (what a hireable candidate must demonstrate) used in the debrief.

### Interview loop
- R-IL-1 One question per message; wait for the answer.
- R-IL-2 Each turn the interviewer privately produces reasoning (evidence vs rubric), the next
  message (probe or new question) and a stop decision; private notes are never shown in
  realistic mode.
- R-IL-3 Probe thin answers (numbers, personal contribution, decisions, trade-offs, failures),
  max 2–3 probes per topic.
- R-IL-4 Mix question types: opening, strategy, live case from the company's real situation,
  behavioural, challenge/pushback, values; end with the candidate's questions.
- R-IL-5 Stay in character unless the user gives a control command (pause, hint, repeat, skip,
  coach me, switch mode, end interview).

### Stop conditions
- R-SC-1 Goal met (enough evidence on every assertion) → wrap-up and candidate questions.
- R-SC-2 Turn budget reached → wrap-up.
- R-SC-3 User ends the interview → go straight to debrief.

### Debrief
- R-DB-1 Per interviewer: recommendation (Strong hire / Hire / Lean no / No hire) + rationale.
- R-DB-2 Competency scores 1–5 with evidence from the candidate's own answers.
- R-DB-3 Top strengths, top gaps/risks, red flags.
- R-DB-4 Stronger-answer outlines for the weakest 2–3 answers (outline, not script).
- R-DB-5 Assertions table: met / partly / not met.
- R-DB-6 Assessment of the candidate's own questions, plus better ones for this company.
- R-DB-7 Prep list of likely questions not covered; offer re-run, persona switch, or save.

## 4. Guardrails
- G-1 Interviewer research uses public professional information only; never personal life,
  family, health, home, politics, religion or other sensitive details.
- G-2 Never claim to be the real named person; play the persona by role. Never invent quotes,
  opinions or facts attributed to a real person; label inferred style as inference.
- G-3 Do not save interviewer research to memory or files unless the user asks.
- G-4 Tough but professional: no abuse, no discriminatory or unlawful interview questions
  (e.g. age, family plans, health, religion, nationality).
- G-5 Never reveal the rubric/assertions during the interview.
- G-6 Cite sources for company facts used in the brief; do not fabricate company facts.
- G-7 LinkedIn reading is read-only and human-paced in the user's own session: no scraping
  scripts, no Playwright or headless browsers, no cookie export, never sign in or enter
  passwords for the user, no bulk reading (only interviewers the user names), and no
  interaction (connect, follow, message, react, endorse). Close the tab when done.

## 5. Non-functional
- NF-1 Works in claude.ai and Claude Code with the tools each offers (falls back to plain-text
  questions when no question tool exists).
- NF-2 SKILL.md under 500 lines; CLAUDE.md 60 lines or fewer.
- NF-3 Repo tests (pytest) enforce structure, sync, sections, guardrails and eval schema.
