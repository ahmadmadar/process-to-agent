# CFO Defence: Challenges, Answers and Agreed Changes

> Fictional engagement for portfolio purposes. The client, stakeholders and data are synthetic.

**Outcome:** process changes approved (the $10,000 pre-approval line in principle), agent funding cut to a time study. No build spend until five items are delivered. Transcript: [T4](../01-discovery/transcripts/T4-cfo.md).

## Challenges and answers

| # | Challenge | Answer given | Result | Cite |
|---|---|---|---|---|
| 1 | Evidence for removing pre-approval | 2 of 359 reviews changed, both above $10,000; denials pay nothing | Denials conceded | T4:L3–L5 |
| 2 | What checks payments at or below $10,000 | Conceded the gap. Post-payment finance audit (random and targeted) and invoice match to BOL and shipment record | Accepted in principle; sample rate open | T4:L5–L7 |
| 3 | Source of handling time | Claims lead's estimate, never measured. Time study first | Accepted | T4:L7–L9 |
| 4 | Model cost and its scaling | About 2.4 cents a claim; longer documents unmeasured | Accepted | T4:L9–L11 |
| 5 | Why the dearer model | Cheaper model had failures; rerun on v2 | Rerun required | T4:L11–L13 |
| 6 | Cost of wrong autonomous payments | No error rate. Deduct expected cost; show breakeven rate | Wants it in writing | T4:L13–L15 |
| 7 | Adoption ramp | Model has none; will rebuild in phases | Ramped figure required | T4:L15–L17 |
| 8 | Hard or soft savings | Agent savings are capacity, not cash. Ask reduced to time study | Inclined to agree | T4:L17–L19 |
| 9 | Hidden costs | To be itemised with owners | Will not credit reuse yet | T4:L19–L21 |
| 10 | Assumption that kills the case | Clean-POD recovery rate (cash); handling time (agent) | Accepted | T4:L21–L23 |
| 11 | Exit criteria | Four criteria | Approved | T4:L23–L25 |
| 12 | Account-manager payments; goodwill | Still in the ask; no goodwill against an open claim or in place of payment | Agreed; finance enforces | T4:L25–L29 |

## Agreed changes to the model (not yet made)

| # | Change | Needs from the consultant | Cite |
|---|---|---|---|
| M1 | Add a ramp: process cash lag; no agent saving during study and build; review time during pilot; autonomous share rising from zero | Phase lengths, share path, recovery lag | T4:L16 |
| M2 | Deduct expected error cost from agent savings; compute breakeven error rate | Cost per wrong payment | T4:L14 |
| M3 | Deduct audit AP hours | Sample rate and minutes per audit | T4:L6–L7 |
| M4 | Replace proxy loaded rate with CFO salaries | Working hours per year; blended or per role | T4:L3 |
| M5 | Report agent labour as capacity, separate from the cash case | Nothing | T4:L18 |
| M6 | Compute the minimum handling minutes that pay back within 18 months, using M1 and M4 | Depends on M1 and M4 | T4:L17, L24 |
| M7 | Itemise run cost: integration, monitoring, prompt ownership, retest sign-off, security and data review | Hours or cost and owner per line | T4:L20 |

## Deliverables owed to the CFO

Audit proposal in AP hours; ramped model; breakeven error rate; v2 eval rerun; itemised cost; written version of the agreement; handling-minute threshold before the time study; number of carrier answers to wait for before the first filing.

## Exit criteria (T4:L24)

1. Time study: stop if the ramped model does not pay back within 18 months at the measured time.
2. Before the pilot: every must-escalate case routed correctly on v2.
3. Pilot: stop on any autonomous payment outside the rules, or an error rate above breakeven.
4. Cash case: restate if clean-POD recovery is below 25%.

## Statements to correct before the written version

| Said | What the record shows | Cite |
|---|---|---|
| "Your data contradicts" whole days; the four weeks is waiting, not work | The event log cannot separate waiting from work. The support is the claims lead's estimate | Q4; T2:L66; T4:L8 |
| 78 test cases | 78 snapshots of 39 cases | spike/metrics.md; T4:L12 |
| Cheaper model made two mistakes | One scored failure (NLC-26-0053) and one unscored output-rule violation (NLC-26-0052) | spike/metrics.md; T4:L12 |
| Gap "since fixed"; will rerun | Fixed in v2 text only. The Skill is on v1 and the rerun was cut from scope | consultant-decisions, scope cut; T4:L12 |
| Stacked cost shocks reach the hundreds | Volume doubled and price up 50% stays in the tens; the longer-prompt effect is unmeasured | model.py; T4:L10 |
