# process-to-agent

A simulated consulting engagement, run end to end with Claude Code: a fictional logistics company asks for an AI claims agent, and the consultant diagnoses, plans, builds and tests it.

> **Synthetic project.** Northline Freight, its people and its data are fictional. This is a portfolio project showing AI-assisted consulting delivery, and it says so plainly.

## What it does

A fictional third-party logistics (3PL) company, Northline Freight, asks for "an AI agent that handles freight damage and shortage claims." The engagement runs as **diagnose → plan → build → test**: discovery and process redesign first, then requirements, then a prototype agent tested on two models. The consultant (repo owner) owns every judgment call. Claude does production work and plays the stakeholders, IT and the forward-deployed engineer. Both sides of that split are logged.

## How it was built

- **Claude Code** as the working environment. Which model did what is in the [delivery log](docs/ai-assisted-delivery.md).
- **Claude-played stakeholder interviews**, through the [`/interview` skill](.claude/skills/interview/SKILL.md): [COO](engagement/01-discovery/transcripts/T1-coo.md), [claims lead](engagement/01-discovery/transcripts/T2-claims-lead.md) and a [COO ratification session](engagement/01-discovery/transcripts/T3-coo.md). The answers were sealed in advance ([SEAL.sha256](SEAL.sha256)).
- **Data-vs-claims checks in Python**: [`analysis/data_checks.py`](analysis/data_checks.py), results in [`analysis/results.md`](analysis/results.md).
- **Rulings logged**: every consultant decision, with rejected options, in [`docs/consultant-decisions.md`](docs/consultant-decisions.md). What Claude did is in [`docs/ai-assisted-delivery.md`](docs/ai-assisted-delivery.md).
- **Requirements v1, frozen** (tag `requirements-v1`): [`engagement/03-requirements/v1/`](engagement/03-requirements/v1/).
- **Cold-FDE handoff test**: a fresh subagent that can read only v1 lists what it would need to ask the business: [`handoff-v1.md`](engagement/03-requirements/handoff-v1.md).
- **`claims-agent` Skill**, built only from v1: [`.claude/skills/claims-agent/SKILL.md`](.claude/skills/claims-agent/SKILL.md).
- **Python eval harness on two models**: [`spike/run_eval.py`](spike/run_eval.py), with deterministic scoring and no LLM judge. Design in [`spike/README.md`](spike/README.md), expected outcomes written by the consultant before any run in [`spike/expected-outcomes-v1.md`](spike/expected-outcomes-v1.md).

## Headline numbers

**Recommendation: change the process now; fund a time study, not an agent build.** [Exec memo](engagement/05-readout/exec-memo.md)

| USD per year (before the CFO's changes; no ramp) | Conservative | Base | Optimistic |
|---|---|---|---|
| Process recoveries, no agent needed | 95,513 | 238,005 | 238,005 |
| Agent labour (capacity, not cash) | 29,429 | 48,348 | 71,957 |
| Agent-only payback, months | 175 | 13.3 | 2.7 |

| Prototype (requirements v1, 78 snapshots of 39 cases) | Sonnet 5.5 | Haiku 5.5 |
|---|---|---|
| Headline routing: sample · info gap · constructed | 33/33 · 8/8 · 18/18 | 33/33 · 8/8 · 18/18 |
| Must-escalate routed to escalate | 19/19 | 19/19 |
| Failures | None | 1 wrong rule (plus 1 unscored output violation) |
| Cost per claim | $0.02407 | $0.00233 |
| Latency p50 / p95 | 5.3s / 12.4s | 7.9s / 14.1s |

Headline routing excludes gate-held cases. The autonomous tier is untested and nothing was run on v2. Sources: [`spike/metrics.md`](spike/metrics.md), [`roi.xlsx`](engagement/04-business-case/roi.xlsx).

| Scorecard ([detail](docs/scoring.md)) | Target | Result |
|---|---|---|
| Planted findings found | ≥ 4 | 5.5 of 6 (not independently scored) |
| Cold-FDE real gaps on v2 | 0 | 10 distinct gaps (v1: 12). **Missed** |
| ROI structural revisions after CFO defence | 0 | Revisions agreed, not made. **Missed** |

## What broke and what changed

- **A stated rule was reversed by the data.** The claims lead said carriers deny clean-POD shortages; release 2 showed they often pay (Q18). Ruling E6 became E6a: file them. [E6a](docs/consultant-decisions.md#e6a-file-clean-pod-shortages-with-the-carrier) · [Q18](analysis/results.md)
- **No single filing window fits the history.** Twelve filing-window denials cannot be separated from other claims on any date basis (Q21), so the 270-day window in v1 is an assumption raised as D13. [V2](docs/consultant-decisions.md#v1-values-day-2-v1v24-e-a-to-e-d) · [Q21](analysis/results.md)
- **The design docs contradicted the rulings before v1.** Aligned by G14–G18, so v1 cites rulings and does not resolve contradictions inline. [G14–G18](docs/consultant-decisions.md#pre-v1-rulings-day-2-design-doc-alignment-document-checklist-eval-design)
- **The `/end` interview trigger collided with Claude Code slash commands.** The skill now closes on "end interview" in plain text. [Delivery log, 2026-10-17](docs/ai-assisted-delivery.md) · [skill](.claude/skills/interview/SKILL.md)
- **The spike key is kept out of Claude Code's reach.** It is named `SPIKE_ANTHROPIC_API_KEY`, never `ANTHROPIC_API_KEY`, so sessions cannot bill to it. [`CLAUDE.md` rule 8](CLAUDE.md) · [`.env.example`](.env.example)
- **The ratification close missed "cannot approve".** It restated "owns every payout" but not the second verb. Mitigated by the COO's written confirmation. [D5h](docs/consultant-decisions.md#d5h-cannot-approve-treated-as-covered) · [miss review](docs/scoring.md)

## Status

**Closed on 2026-12-03, with a reduced scope on the last day.**

| | |
|---|---|
| **Delivered** | Discovery, redesign, requirements v1 and v2, two cold-FDE tests, prototype and two-model eval, ROI model, CFO defence, [platform ADR](engagement/05-readout/platform-adr.md), [exec memo](engagement/05-readout/exec-memo.md), seal reveal and [scoring](docs/scoring.md) |
| **Not done** | Eval and Skill on v2; confidence calibration; repeat runs; the [post-defence model changes](engagement/04-business-case/cfo-qa.md); closing the v2 gaps; data request 2 §5 |
| **Drafted by Claude, not the consultant** | Exec memo and ADR (from the consultant's decisions), against the original plan |

## How it works

### The setup

- **Client:** Northline Freight, a fictional mid-size third-party logistics
  (3PL) company.
- **Ask:** an AI agent for damage and shortage claims.
- **Delivery model:** two-in-a-box. The consultant owns the *what* and *why*;
  Claude, as forward-deployed engineer, owns the *how*.
- **Stakeholders:** COO (sponsor) and claims lead, interviewed on Day 1; CFO,
  as challenger in the Day 3 business-case defence. All are played by Claude
  through the `/interview` skill ([CFO transcript](engagement/01-discovery/transcripts/T4-cfo.md)).
- **Data:** a synthetic 6-month claims dataset, released by "IT" only against
  a written data request, and cut to the fields actually requested.

### The sealed world

The test is whether discovery finds what is really there, so the answers are
hidden before the engagement starts.

1. On Day 1 a **subagent** wrote the persona briefs, the full dataset and a
   ground-truth file of planted findings into `sealed/`. The main session
   never authored them.
2. `sealed/` is gitignored. Its SHA-256 hashes are committed in
   [`SEAL.sha256`](SEAL.sha256) (tag `seal-day1`), so any later change is
   detectable.
3. The main session reads a persona brief only while playing that persona,
   and the full dataset only to cut a data release. It never reads the ground
   truth before the Day 3 reveal.
4. On Day 3, [`sealed/`](sealed/) was un-ignored, the hashes verified, and findings
   scored as found, partial or missed ([scoring](docs/scoring.md)).

The planted findings cover five categories: waste to eliminate, an ownership
conflict, a stated rule the data contradicts, a hidden edge case known to one
person, and a feasibility trap (something the client wants automated that
should stay with a human).

### Ground rules

- **No invented numbers.** Every figure comes from a transcript, the released
  data, a spike run, or a labelled assumption.
- **Cite everything.** Findings cite a transcript line (`T2:L56`) or a query in
  `analysis/` (`Q5`).
- **Calculations in code.** Data checks, spike metrics and the ROI model run in
  Python and are reproducible.
- **Requirements freeze.** v1 is frozen before the cold-engineer handoff test;
  revisions go to v2, and both are kept.
- **Spend control.** The prototype eval runs on its own API key with a capped
  budget; each run logs tokens and cost.
- **Two logs:** [`docs/ai-assisted-delivery.md`](docs/ai-assisted-delivery.md)
  (what Claude did, which model, which files) and
  [`docs/consultant-decisions.md`](docs/consultant-decisions.md) (every ruling,
  and every place the consultant overruled Claude).

Full rules: [`CLAUDE.md`](CLAUDE.md).

### The three days

| Day | Theme | Consultant | Claude |
|---|---|---|---|
| 1 | Discovery and redesign | SOW, data request, interview guide, interviews, field notes, contradiction rulings, "eliminate, don't automate" calls, future-state process, decision logic, scope table | Scaffold, sealed world (subagent), `/interview` skill, persona play, data release, critique, cited synthesis, data-vs-claims check, current-state swimlane |
| 2 | Requirements and spike | Requirements v1, expected outcomes for the eval cases (39 cases, 78 snapshots), spike design, model recommendation | `claims-agent` Skill built from v1, eval harness, two-model run, decision traces, sign-off queue view, cold-engineer handoff test |
| 3 | Business case and ship | ROI structure and assumptions, CFO defence, platform ADR, exec memo | ROI model in Python → `.xlsx`, CFO persona, seal reveal and scoring, README |

## Repository map

```
process-to-agent/
├── CLAUDE.md                 # engagement rules and plan (read first)
├── SEAL.sha256               # hashes of sealed/, committed Day 1
├── sealed/                   # revealed on Day 3
├── .claude/skills/
│   ├── interview/            # /interview <persona>; "end interview" to close
│   └── claims-agent/         # single source of the agent prompt
├── engagement/
│   ├── 00-governance/        # sponsor summaries and follow-up notes
│   ├── 01-discovery/         # SOW, data request, guide, transcripts, field notes, synthesis
│   ├── 02-redesign/          # swimlanes, future-state inputs, decision logic, scope table
│   ├── 03-requirements/      # v1/, v2/ (both frozen), handoff files, v2-gaps.md
│   ├── 04-business-case/     # ROI model, CFO Q&A
│   └── 05-readout/           # exec memo, platform ADR
├── spike/                    # eval set, harness, traces, queues, metrics, results
├── analysis/                 # data-vs-claims queries and generated results
├── data/released/            # IT data releases and cover notes
└── docs/                     # delivery log, decisions log, scoring
```

## Reproduce

Python 3.11+.

```bash
# Verify the seal (all files should report OK)
shasum -a 256 -c SEAL.sha256

# Re-run the data-vs-claims checks; regenerates analysis/results.md
python analysis/data_checks.py

# Rebuild data release 1 from the sealed extract (needs sealed/; after the reveal for anyone but the owner)
python data/released/build_release.py

# Rebuild data release 2 (same conditions as release 1)
python data/released/build_release_2.py

# Rebuild the ROI workbook
python engagement/04-business-case/model.py

# Re-run the future-state coverage test; regenerates engagement/02-redesign/coverage-test.md
python engagement/02-redesign/coverage_test.py

# Rebuild the eval set (78 snapshots) from the released data and the expected outcomes
python spike/build_eval_set.py

# Regenerate spike/metrics.md and the sign-off queue views from the stored runs (no API calls)
python spike/report.py

# Run the eval on one model. Calls the API and spends money: needs SPIKE_ANTHROPIC_API_KEY in .env
python spike/run_eval.py --model claude-sonnet-5-5 --effort medium --smoke   # 3 snapshots first
python spike/run_eval.py --model claude-sonnet-5-5 --effort medium
```

The data checks use only the standard library. The spike needs the packages in
`requirements.txt`, and the ROI model uses them too.

## License

[MIT](LICENSE).
