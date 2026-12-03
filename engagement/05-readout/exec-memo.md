# Memo: Claims process and agent

> Fictional engagement for portfolio purposes. The client, stakeholders and data are synthetic.

**To:** COO and CFO  |  **From:** AI lead consultant  |  **Date:** 2026-12-03

## Recommendation

**Change the process now. Fund a time study, not an agent build.** The CFO agreed this on 2026-12-03 (T4:L24–L29).

## Approved

- File every clean-POD shortage with the carrier.
- Remove finance pre-approval on denials.
- End account-manager claim payments. No goodwill gesture against an open claim or in place of a claim payment.
- Fund the time study only.

**In principle:** remove pre-approval at or below $10,000, once a post-payment audit proposal in AP hours is accepted.

## Why

| USD per year (pre-defence, no ramp) | Conservative | Base | Optimistic |
|---|---|---|---|
| Process recoveries, no agent needed | 95,513 | 238,005 | 238,005 |
| Agent labour (capacity, not cash) | 29,429 | 48,348 | 71,957 |
| Agent-only payback, months | 175 | 13.3 | 2.7 |

- The cash is in the process. Nobody is leaving, so agent savings are freed hours (T4:L18).
- Handling time is an untimed estimate. At 120 minutes the base agent case turns negative (T2:L66; `roi.xlsx`).
- The optimistic case adds a one-off insurer item of 35,296.

## What the prototype showed (requirements v1, synthetic data)

- Both models sent every headline case to the right tier, including all must-escalate cases. The cheaper model cited the wrong rule once, which counts as a fail. Gate-held cases are excluded (`spike/metrics.md`).
- Pilot model, if built: Sonnet 5.5, at about 2.4 cents a claim.
- **Not shown:** the autonomous tier, confidence calibration, or anything on v2.

## Before any build

1. Measured handling time, with the 18-month payback threshold fixed in writing first.
2. Ramped model with the CFO's salaries and audit hours.
3. Breakeven error rate.
4. Eval rerun on v2.
5. Itemised build and run cost, with owners.
6. Closing the open requirement gaps: 10 in v2 by a proposed, unconfirmed classification (target was 0).

## Stop conditions

- The ramped model does not pay back within 18 months at the measured time.
- Any must-escalate case is misrouted before the pilot.
- Any autonomous payment outside the rules, or an error rate above breakeven.
- If clean-POD recovery is below 25%, restate the business case.

## Main risk

Clean-POD recovery is most of the base cash case and rests on 17 filed claims (Q18). Filing tests it. The number of carrier answers to wait for must be fixed before the first filing.
