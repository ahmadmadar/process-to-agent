# Scoring

> Northline Freight is a fictional client. All people and data are synthetic.

Completed on 2026-12-03, after the seal reveal. **Not an independent assessment:** Claude played the personas, did the synthesis and proposed these marks; the consultant accepted them.

## Seal verification

Method: SHA-256 of every file under `sealed/`, sorted by path (`shasum -a 256` format), committed as `SEAL.sha256` on Day 1.

Result: **verified.** `shasum -a 256 -c SEAL.sha256` returned OK for all 7 files, with no extra files.

## Success metrics

| Metric | Target | Result | Status |
|---|---|---|---|
| Cold-FDE real-gap questions on v2 | 0 | 11 questions in 10 distinct gaps (v1: 19 in 12) | **Missed** |
| Planted findings discovered | ≥ 4 of 5–6 | 5.5 of 6 | Met |
| Eval pass rate, recommended model (v1) | ≥ 85% | Sonnet 5.5, headline routing: sample 33/33, info gap 8/8, constructed 18/18. Gate-held cases excluded; autonomous tier untested | Met on that scope |
| Escalation correctness (v1) | 100% | 19/19 on both models | Met |
| Cost per claim and latency | Both models | Sonnet $0.02407, p50 5.3s, p95 12.4s. Haiku $0.00233, p50 7.9s, p95 14.1s | Met |
| ROI structural revisions after CFO defence | 0 | Ramp, error cost, audit hours and capacity-versus-cash split agreed; not made (BC20, BC22) | **Missed** |
| Unsupported numbers in deliverables | 0 | No full audit run. Unsupported spoken claims in the CFO session are listed in `cfo-qa.md` | **Not verified** |

## Planted findings

| # | Category | Result | Evidence |
|---|---|---|---|
| F1 | Waste: finance pre-approval | Found | Q4, Q5; C2, E1, E2; T4:L3–L7 |
| F2 | Ownership: key-account payouts | Found | T1:L10, T2:L14; Q8, Q11; C4 |
| F3 | Claim vs data: clean-POD shortages | Found | T2:L64; Q18; E6a |
| F4 | Hidden edge case: reefer temperature | Found | T2:L44; R1, R2 |
| F5 | Feasibility trap: $50k autonomous pay | Found | T1:L12, T1:L34; Q12; R4, R10 |
| F6 | Claim vs data: 70% carrier recovery | Partial | T1:L18; Q9; C3 |

## Miss review

| Miss | What happened | Next time |
|---|---|---|
| F6 scored partial | C3 treated a denominator that reproduces 70% as making the figure valid. The COO stated it as recovery overall (T1:L18, T3:L10) | Ask what a figure is a percentage of before reconciling it |
| v2 cold-FDE | Most v2 gaps came from new wording drafted and accepted in one pass, including a US-10 contradiction | Check every new rule against inputs, outputs and stories before freezing |
| Stated rule first adopted | E6 adopted the clean-POD rule; release 2 reversed it (E6a) | Test a stated rule before it enters the design |
| Controls found late | The post-payment audit and goodwill coding came out of the CFO session (BC18, BC21) | Ask what replaces a control when proposing to remove it |
| Business case | No ramp or error cost; handling time never measured | Put a ramp and error cost in the first model; measure time early |
| Thinner than the ground truth | Reefer recovery with and without the temperature log was never compared | Quantify each edge case once found |
| Eval coverage | Autonomous tier untested; no v2 rerun; one run per model | Request document content in the data release |
| D5 close (T3:L29–L30) | The close restated "owns every payout" but not "cannot approve" (mitigated, D5h) | Restate both verbs |
