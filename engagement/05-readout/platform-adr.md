# ADR: What is platform, what is claims-specific

> Fictional engagement for portfolio purposes. The client, stakeholders and data are synthetic.

**Status:** accepted by the consultant, 2026-12-03.

## Context

One prototype agent exists. No build is funded; the CFO will not credit reuse until there is a second agent (T4:L20–L21).

## Decisions

**1. Reusable pieces.** Eval harness with deterministic scoring; decision trace (JSON Lines); sign-off queue view; structured output checks; tiered routing (autonomous, sign-off, escalate, plus hold); two confidence gates; spend and cost logging.

**2. Claims-specific pieces.** Rules and scope table; rubric items; document checklist; expedite SLA; insurer and carrier-filing logic; eval set and expected outcomes.

**3. No platform yet.** Extract shared pieces when a second agent exists.

**4. Rules in code, judgement in the model.** In a production build, thresholds, duplicates, filing window and completeness run in code. The prototype puts the rules in the prompt.

**5. Data residency and sovereignty.** Before real data, confirm processing region, retention and access with a compliance owner. If residency or sovereignty requires it, deploy through a regional cloud service. Keep the model behind one interface so it can change. No provider's regions or retention terms were checked for this ADR.

**6. Data minimisation.** Send only what is on the claim; refer to staff by role, not name (NF-17).

## Consequences

- Reusable pieces still sit in `spike/` and are written around claim fields. Reuse needs refactoring that is not costed.
- Moving rules into code is part of the build and needs its own tests.
- The confidence gates are reusable as a pattern only: they are uncalibrated and the autonomous tier is untested.

## Rejected options

- Build the platform first.
- Keep all rules in the prompt for production.
- Defer residency until after the pilot.
