"""ROI model for the claims agent. Writes roi.xlsx.

Northline Freight is a fictional client. All claim data is synthetic.

Run from the repo root: .venv/bin/python engagement/04-business-case/model.py
Rulings: BC1 to BC16 in docs/consultant-decisions.md.
"""

import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

sys.path.insert(0, "analysis")
import data_checks as dc  # noqa: E402

OUT = Path("engagement/04-business-case/roi.xlsx")
SCENARIOS = ("conservative", "base", "optimistic")

# ---------------------------------------------------------------- parameters
LOADING_DIVISOR = 0.70
CLERK_WAGE = (18.66, 22.55, 27.61)  # p25, median, p75
DEVELOPER_WAGE = 63.59
HOURS_PER_DAY = 8
DAYS_PER_WEEK = 5
MARKUP_IN_HOUSE, MARKUP_CONSULTANCY, MARKUP_PREMIUM = 1.0, 1.5, 2.5
HANDLING_MINUTES = 180
HANDLING_SENSITIVITY = (120, 240)
EVALS_PER_CLAIM = 2
SPIKE_EVALS_PER_CLAIM = 2
HORIZON_YEARS = 3
DISCOUNT_RATE = 0.10
TEAM_FTE = 1.5  # 1 forward-deployed engineer + 0.5 AI lead consultant
# conservative, base, optimistic (BC16)
CLIENT_HANDOVER_HOURS = (80, 48, 24)
HANDOVER_BREAKDOWN = [  # base build-up (BC16)
    ("Claims lead", 16, "4 h training + about 12 h acceptance testing; edge cases (T2:L44)"),
    ("Senior specialist", 12, "Acceptance testing on routine claims; escalation backup"),
    ("Other two specialists", 8, "4 h training each (team size T2:L24)"),
    ("AP analyst (finance)", 4, "Pre-approval removal and insurer consent gate (E1, E2, G9b)"),
    ("Account managers", 4, "Expedite request briefing (E4, D5e); headcount unknown, lump sum"),
]
HANDOVER_SUBTOTAL = sum(h for _, h, _ in HANDOVER_BREAKDOWN)
HANDOVER_ROUNDING = CLIENT_HANDOVER_HOURS[1] - HANDOVER_SUBTOTAL
CLEAN_POD_HAIRCUT = 0.5


# ------------------------------------------------------------ data from analysis
def data():
    claims = dc.load()
    dc.load_r2(claims)
    months = len({c["received_at"].strftime("%Y-%m") for c in claims})
    annual = 12 / months
    ratio = lambda g: sum(c["amount_recovered"] for c in g) / sum(c["amount_paid"] for c in g)
    paid_sum = lambda g: sum(c["amount_paid"] for c in g)

    pod = [c for c in claims if c["claim_type"] == "shortage" and c["pod_exception"] == "N"
           and c["amount_paid"] > 0]
    am = [c for c in claims if c["decided_by_role"] == "account_manager" and c["amount_paid"] > 0]
    team = [c for c in claims
            if c["decided_by_role"] in ("claims_specialist", "claims_lead") and c["amount_paid"] > 0]
    am_ex = [c for c in am if c["claim_id"] != "NLC-26-0169"]
    declined = next(c for c in claims if c["claim_id"] == "NLC-26-0169")

    eligible = [c for c in claims if c["reefer_flag"] == "N"
                and c["amount_claimed"] <= dc.APPROVAL_LINE
                and c["docs_completed_at"]
                and dc.days(c["received_at"], c["docs_completed_at"]) <= dc.FALLBACK_DEADLINE_DAYS
                and c["prior_payment_same_shipment"] == "N"]
    escalate = [c for c in claims
                if c["reefer_flag"] == "Y" or c["amount_claimed"] > dc.DEDUCTIBLE_ASSUMED]

    row = next(l for l in Path("spike/metrics.md").read_text().splitlines()
               if l.startswith("| claude-sonnet-5-5 | $"))
    token_cost = float(re.findall(r"\$([\d.]+)", row)[2])  # cost per claim, 2 snapshots

    return {
        "ds_claims": len(claims) * annual,
        "all_claims": (len(claims) + dc.LOSS_EXCLUDED) * annual,
        "pod_unfiled_paid": paid_sum([c for c in pod if c["recovery_filed"] != "Y"]) * annual,
        "pod_rate": ratio([c for c in pod if c["recovery_filed"] == "Y"]),
        # NLC-26-0169 is excluded from both the amount and the rate in every scenario (BC15)
        "am_benefit": paid_sum(am_ex) * (ratio(team) - ratio(am_ex)) * annual,
        "insurer_once": declined["amount_paid"] - dc.DEDUCTIBLE_ASSUMED,
        "share_eligible": len(eligible) / len(claims),
        "share_escalate": len(escalate) / len(claims),
        "token_cost": token_cost,
    }


D = data()
LOADED = tuple(w / LOADING_DIVISOR for w in CLERK_WAGE)
IN_HOUSE_DAY = DEVELOPER_WAGE / LOADING_DIVISOR * HOURS_PER_DAY
DAY_RATES = tuple(IN_HOUSE_DAY * m for m in (MARKUP_IN_HOUSE, MARKUP_CONSULTANCY, MARKUP_PREMIUM))

# ------------------------------------------------- scenario pairing (BC13)
# name: (conservative, base, optimistic, unit, label, citation)
INPUTS = {
    "handover_hours": (*CLIENT_HANDOVER_HOURS, "hours", "ASSUMPTION", "BC16; team size SOURCED T2:L24"),
    "loaded_rate": (*LOADED, "USD/hour", "ASSUMPTION", "BC9; BLS OEWS 43-9041 May 2023; BLS ECEC June 2026"),
    "handling_min": (HANDLING_MINUTES,) * 3 + ("minutes", "SOURCED", "BC2; T2:L66 (untimed estimate, excludes finance)"),
    "review_min": (15, 10, 5, "minutes", "ASSUMPTION", "BC3; G8b"),
    "signoff_min": (60, 45, 30, "minutes", "ASSUMPTION", "BC4; G7a, G8a, E5"),
    "escalate_min": (240, 180, 120, "minutes", "ASSUMPTION", "BC5; G7b"),
    "share_auto": (0.0, D["share_eligible"] / 2, D["share_eligible"], "share", "ASSUMPTION", "BC6; Q22; spike/metrics.md"),
    "share_escalate": (D["share_escalate"],) * 3 + ("share", "ASSUMPTION", "BC6; Q26 (a floor)"),
    "person_weeks": (12, 8, 4, "person-weeks", "ASSUMPTION", "BC7, BC11"),
    "day_rate": (DAY_RATES[2], DAY_RATES[1], DAY_RATES[0], "USD/day", "ASSUMPTION",
                 "BC10; wage SOURCED (BLS OEWS 15-1252 May 2023), markup assumed"),
    "run_pct": (0.20, 0.175, 0.15, "of build/year", "ASSUMPTION", "BC8"),
    "pod_factor": (CLEAN_POD_HAIRCUT, 1.0, 1.0, "x observed rate", "ASSUMPTION", "BC12; E6a, Q18"),
    "include_am": (0, 1, 1, "0/1", "SOURCED", "BC1, BC15; Q24"),
    "include_insurer": (0, 0, 1, "0/1", "SOURCED", "BC14; Q25; once, year 1"),
}


def scenario(name):
    i = SCENARIOS.index(name)
    return {k: v[i] for k, v in INPUTS.items()}


# ------------------------------------------------------------------ model
def run(p):
    auto, esc = p["share_auto"], p["share_escalate"]
    signoff = 1 - auto - esc
    new_min = auto * p["review_min"] + signoff * p["signoff_min"] + esc * p["escalate_min"]
    agent = D["ds_claims"] * (p["handling_min"] - new_min) / 60 * p["loaded_rate"]

    pod = D["pod_unfiled_paid"] * D["pod_rate"] * p["pod_factor"]
    am = D["am_benefit"] * p["include_am"]
    process = pod + am
    once = D["insurer_once"] * p["include_insurer"]

    build = p["person_weeks"] * DAYS_PER_WEEK * p["day_rate"]
    handover = p["handover_hours"] * p["loaded_rate"]
    upfront = build + handover
    tokens = D["all_claims"] * D["token_cost"] * EVALS_PER_CLAIM / SPIKE_EVALS_PER_CLAIM
    run_cost = build * p["run_pct"] + tokens

    def npv(benefit, one_off):
        flows = sum((benefit - run_cost + (one_off if y == 1 else 0)) / (1 + DISCOUNT_RATE) ** y
                    for y in range(1, HORIZON_YEARS + 1))
        return flows - upfront

    def payback(benefit):
        net = benefit - run_cost
        return upfront / (net / 12) if net > 0 else None

    return {
        "agent_labour": agent, "process_clean_pod": pod, "process_am": am,
        "process_total": process, "insurer_once": once,
        "build": build, "handover": handover, "tokens": tokens, "run_cost": run_cost,
        "payback_combined": payback(agent + process), "npv_combined": npv(agent + process, once),
        "payback_agent": payback(agent), "npv_agent": npv(agent, 0),
        "pilot_start_weeks": p["person_weeks"] / TEAM_FTE,
    }


ROWS = [
    ("Process: clean-POD filing, per year", "process_clean_pod"),
    ("Process: account-manager path, per year", "process_am"),
    ("Process savings (agent-independent), per year", "process_total"),
    ("Agent labour savings, per year", "agent_labour"),
    ("Insurer case, once in year 1 (process)", "insurer_once"),
    ("Build cost", "build"),
    ("Client handover cost", "handover"),
    ("Model tokens, per year", "tokens"),
    ("Run cost incl. tokens, per year", "run_cost"),
    ("Payback months, agent only", "payback_agent"),
    ("NPV 3 years, agent only", "npv_agent"),
    ("Payback months, process + agent", "payback_combined"),
    ("NPV 3 years, process + agent", "npv_combined"),
    ("Elapsed weeks to pilot start", "pilot_start_weeks"),
]

SENSITIVITY = [
    ("loaded_rate", LOADED[0], LOADED[2]),
    ("handling_min", *HANDLING_SENSITIVITY),
    ("share_auto", 0.0, D["share_eligible"]),
]


def sensitivity():
    out = []
    for key, lo, hi in SENSITIVITY:
        for value in (lo, scenario("base")[key], hi):
            r = run({**scenario("base"), key: value})
            out.append((key, value, r["agent_labour"], r["payback_agent"], r["npv_agent"],
                        r["payback_combined"], r["npv_combined"]))
    return out


NOTES = [
    "PRE-DEFENCE FIGURES: no ramp. CFO changes M1 to M7 are agreed and not made (cfo-qa.md, BC22).",
    "Client, claims and data are fictional.",
    "Handover hours exclude G8b autonomous reviews, which are in review minutes.",
    "Process savings do not depend on the agent. Judge the agent on the agent-only rows.",
    "Not quantified: finance pre-approval removal and structured intake (E5). No time or cost inputs.",
    "Duplicate write-off excluded: the written-off amount is not sourced (T2:L68).",
    "No ramp-up: full annual benefit from month 1. Payback uses recurring flows only.",
    "Escalation share is a floor and the autonomous share a ceiling. Both flatter agent savings.",
    "Workbook holds computed values, not formulas. Change parameters in model.py and rerun.",
]


def write_xlsx(results):
    wb = Workbook()

    def sheet(title, header, rows, widths):
        ws = wb.create_sheet(title)
        ws.append(header)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for r in rows:
            ws.append(list(r))
        for letter, w in zip("ABCDEFGH", widths):
            ws.column_dimensions[letter].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=True)
                if isinstance(c.value, float):
                    c.number_format = "0.000" if abs(c.value) < 1 else "#,##0.00"
        return ws

    wb.remove(wb.active)
    sheet("Scenarios", ["Measure", *SCENARIOS],
          [(label, *("never" if results[s][k] is None else results[s][k] for s in SCENARIOS))
           for label, k in ROWS], (48, 18, 18, 18))
    sheet("Inputs", ["Input", *SCENARIOS, "Unit", "Label", "Citation"],
          [(k, *v) for k, v in INPUTS.items()], (18, 14, 14, 14, 16, 14, 60))
    fixed = [
        ("LOADING_DIVISOR", LOADING_DIVISOR, "SOURCED", "BC9; BLS ECEC June 2026"),
        ("HOURS_PER_DAY", HOURS_PER_DAY, "ASSUMPTION", "BC10"),
        ("DAYS_PER_WEEK", DAYS_PER_WEEK, "ASSUMPTION", "BC10"),
        ("DEVELOPER_WAGE", DEVELOPER_WAGE, "SOURCED", "BC10; BLS OEWS 15-1252 May 2023"),
        ("HORIZON_YEARS", HORIZON_YEARS, "ASSUMPTION", "BC1"),
        ("DISCOUNT_RATE", DISCOUNT_RATE, "ASSUMPTION", "BC1"),
        ("EVALS_PER_CLAIM", EVALS_PER_CLAIM, "ASSUMPTION", "BC8"),
        ("TEAM_FTE", TEAM_FTE, "ASSUMPTION", "BC11"),
        ("Damage + shortage claims per year", D["ds_claims"], "SOURCED", "Q1"),
        ("All claims per year", D["all_claims"], "SOURCED", "Q1, Q2"),
        ("Clean-POD unfiled paid per year", D["pod_unfiled_paid"], "SOURCED", "Q23"),
        ("Observed clean-POD recovery rate", D["pod_rate"], "SOURCED", "Q18, Q23"),
        ("Account-manager benefit per year, excl. NLC-26-0169", D["am_benefit"], "SOURCED", "Q24; BC15"),
        ("Insurer case above deductible", D["insurer_once"], "ASSUMPTION", "Q25; deductible assumed (T2:L16)"),
        ("Sonnet token cost per claim", D["token_cost"], "SOURCED", "spike/metrics.md"),
    ]
    sheet("Parameters", ["Parameter", "Value", "Label", "Citation"], fixed, (38, 16, 14, 50))
    sheet("Handover", ["Role (base)", "Hours", "Basis", "Label"],
          [(r, h, b, "ASSUMPTION") for r, h, b in HANDOVER_BREAKDOWN]
          + [("Subtotal", HANDOVER_SUBTOTAL, "", ""),
             ("Rounding up", HANDOVER_ROUNDING, "", "ASSUMPTION"),
             ("Base total", CLIENT_HANDOVER_HOURS[1], "BC16", "ASSUMPTION")], (28, 10, 75, 16))
    sheet("Sensitivity", ["Input (one-way, base)", "Value", "Agent labour/year", "Payback agent",
                          "NPV agent", "Payback combined", "NPV combined"],
          sensitivity(), (22, 12, 18, 16, 16, 18, 16))
    sheet("Notes", ["Note"], [(n,) for n in NOTES], (100,))
    wb.save(OUT)


def show(v):
    if v is None:
        return "never"
    return f"{v:,.3f}" if abs(v) < 1 and v else f"{v:,.1f}" if abs(v) < 100 else f"{v:,.0f}"


if __name__ == "__main__":
    results = {s: run(scenario(s)) for s in SCENARIOS}
    write_xlsx(results)
    print("Loaded rates:", [f"{x:.2f}" for x in LOADED])
    print("Day rates (in-house, consultancy, premium):", [f"{x:.2f}" for x in DAY_RATES])
    print("\nHANDOVER BREAKDOWN", [(r, h) for r, h, _ in HANDOVER_BREAKDOWN],
          "subtotal", HANDOVER_SUBTOTAL, "rounding", HANDOVER_ROUNDING)
    print("\nINPUTS (conservative, base, optimistic)")
    for k, v in INPUTS.items():
        print(f"  {k}: " + " | ".join(show(x) for x in v[:3]))
    print("\nDATA", {k: show(v) for k, v in D.items()})
    print("\nRESULTS")
    for label, k in ROWS:
        print(f"  {label}: " + " | ".join(show(results[s][k]) for s in SCENARIOS))
    print("\nSENSITIVITY (input, value, agent labour, payback agent, NPV agent, payback comb, NPV comb)")
    for r in sensitivity():
        print("  ", r[0], *(show(x) for x in r[1:]))
    print(f"\nwrote {OUT}")
