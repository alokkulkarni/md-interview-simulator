# MD Interview Simulator — Requirements (FROZEN v1.2.1, 2026-12-11)

v1.1: LinkedIn profiles are read in the user's own signed-in browser (R-RS-2, R-RS-3,
R-RS-5, R-RS-6, G-7, R-PKG-4).
v1.2: company competency styles, leadership-principles loop, competency round and story-bank
prep mode (R-IN-9, R-CS-1..5, R-LP-1..4, R-PM-1..4, R-DB-8, G-8, G-9).
v1.2.1: editorial only. Company names removed from the spec; the built-in packs are listed in
SKILL.md §10. No behaviour change.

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
- R-IN-9 Ask for the mode: interview (default), dedicated competency round, loop
  (leadership-principles style), or prep (story bank, no interview).

### Company interview style (v1.2)
- R-CS-1 At run time, find the company's own published framework (values, leadership
  principles or behaviours) and its published interview guidance. Candidate reports (e.g.
  Glassdoor) may inform style but are labelled anecdotal.
- R-CS-2 Built-in style packs, listed in SKILL.md §10, are starting points that must be
  verified at run time. They cover a leadership-principles loop style (published principles,
  STAR, a loop with a Bar Raiser, a functional or technical round), several UK banks'
  published values frameworks with competency-based STAR, and senior-manager accountability
  (SM&CR) questions for UK financial services. Any other company: run-time research only.
- R-CS-3 Build a competency map of 5–8 competencies from the company framework, the job
  description and MD-level expectations, and assign them across the interviewers.
- R-CS-4 Competency questions are woven into every interview (each persona asks questions
  mapped to its assigned competencies) and are also available as a dedicated competency round.
- R-CS-5 Competency answers are probed for STAR quality: specific situation, the candidate's
  own actions ("I"), a quantified result and a reflection; at most 2–3 probes per question.

### Leadership-principles loop (v1.2)
- R-LP-1 Loop mode simulates 4–6 interviews of 45–60 minutes: hiring manager, peers or
  stakeholders, a functional or technical round, and a Bar Raiser from outside the hiring
  team. Each interviewer owns 2–3 Leadership Principles; the role's key principles are all
  covered.
- R-LP-2 The user runs the full loop in sequence or picks rounds; progress and evidence are
  tracked between rounds.
- R-LP-3 Each round ends with a short debrief; after the last round, a simulated debrief
  meeting where each interviewer presents evidence by principle and the Bar Raiser leads the
  hire decision.
- R-LP-4 The Bar Raiser may come from another industry: asks for deeper explanations, tests
  judgement and whether the candidate raises the bar long-term.

### Prep mode (v1.2)
- R-PM-1 Prep mode runs no interview. It builds the competency map, then a story bank matrix
  (stories × competencies) from the user's CV and answers.
- R-PM-2 Aim for 8–10 strong stories; for a leadership-principles loop, each key principle
  backed by at least two stories. Flag gaps and over-used stories.
- R-PM-3 Draft STAR outlines from the user's real facts only, asking short prompt questions to
  fill gaps; list likely questions per competency.
- R-PM-4 Offer to save the story bank as a document and to rehearse any story as an interview
  question.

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
- R-DB-8 Add a competency scorecard using the company's own framework names (values or
  Leadership Principles), with STAR quality notes per answer.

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
- G-8 Never invent the candidate's stories or metrics. Use their facts; anything illustrative
  is labelled *Sample* with a reminder to replace it before a real interview.
- G-9 Use only frameworks the company publishes; treat built-in pack details as to be
  verified; label style drawn from candidate reports as anecdotal; summarise company text in
  your own words.

## 5. Non-functional
- NF-1 Works in claude.ai and Claude Code with the tools each offers (falls back to plain-text
  questions when no question tool exists).
- NF-2 SKILL.md under 500 lines; CLAUDE.md 60 lines or fewer.
- NF-3 Repo tests (pytest) enforce structure, sync, sections, guardrails and eval schema.
