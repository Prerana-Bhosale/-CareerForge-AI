# Demo and judging checklist

## Before recording
- [ ] Install requirements and launch `uvicorn app.main:app --reload`.
- [ ] Confirm `/api/health` returns `status: ok`.
- [ ] Save a profile with a realistic, truthful skill list.
- [ ] Generate a roadmap and mark one task complete.
- [ ] Test a PDF or DOCX resume with non-sensitive sample content.
- [ ] Test GitHub using a public account; verify internet access.
- [ ] Complete an interview answer and run a scenario simulation.
- [ ] Capture screenshots at readable browser zoom.
- [ ] Keep a local backup demo profile and avoid relying on internet for every feature.

## Suggested spoken pitch
“Students are asked to choose careers before they have a clear picture of their own skills. Existing guidance is fragmented across resumes, courses, interviews and project portfolios. CareerForge AI connects those signals into one explainable career-development loop. It shows skill coverage for target roles, identifies gaps, creates a practical roadmap, supports interview practice and lets students test skill-building scenarios. We deliberately distinguish evidence from assumptions: a match score is skill coverage, not a placement probability. Our goal is to make career guidance more actionable, transparent and measurable.”

## Likely jury questions
**What is the AI?** Explain the actual implemented deterministic matching, extraction and feedback components; do not call them a trained ML model.

**How accurate is the score?** It is not an accuracy metric. It is weighted coverage against a curated role-skill list. Show the formula and explain that the taxonomy needs external validation.

**Why GitHub?** It supplies live, public repository and language metadata as one evidence source; it cannot prove skill level or code quality.

**How do you protect student data?** The prototype stores profile and progress locally in SQLite; uploaded resume content is parsed in memory and not persisted. It has no multi-user authentication, so it is not yet production-ready for public student data.

**What is the innovation?** The connected loop: profile evidence → explainable skill gaps → roadmap → practice → reassessment, plus a transparent what-if simulator.
