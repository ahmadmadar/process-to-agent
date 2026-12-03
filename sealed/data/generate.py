"""Deterministic generator for the sealed Northline Freight claims dataset.

Fictional client, fictional data. Standard library only.
Run from repo root: python3 sealed/data/generate.py
Writes sealed/data/claims_full.csv
"""
import csv
import datetime as dt
import math
import os
import random

SEED = 20260301
rng = random.Random(SEED)

START = dt.date(2026, 3, 1)
DAYS = 184  # 2026-03-01 .. 2026-08-31
EXTRACT = dt.date(2026, 9, 30)
N = 412

CUSTOMERS = [
    # id, name, tier, commodity, reefer_share
    ("C001", "Hollisbrook Home Goods", "key", "furniture", 0.0),
    ("C002", "Copperwick Foods", "key", "packaged food", 0.6),
    ("C003", "Larkspur Electronics", "key", "consumer electronics", 0.0),
    ("C004", "Ironvale Tools", "standard", "hand tools", 0.0),
    ("C005", "Meadowcrest Beverages", "standard", "beverages", 0.15),
    ("C006", "Quillon Apparel", "standard", "apparel", 0.0),
    ("C007", "Asterholm Medical Supply", "key", "medical supplies", 0.35),
    ("C008", "Fernhollow Pet Supply", "standard", "pet food", 0.0),
    ("C009", "Westmarch Building Products", "standard", "building materials", 0.0),
    ("C010", "Pinehallow Gourmet", "standard", "specialty food", 0.6),
    ("C011", "Tidewell Outdoor Gear", "standard", "sporting goods", 0.0),
    ("C012", "Kestrelmoor Office Products", "standard", "office supplies", 0.0),
]
CUST_WEIGHTS = [11, 10, 9, 8, 7, 8, 8, 7, 7, 6, 6, 6]

CARRIERS = {
    "LTL": [("CR01", "Granite Line Transport"), ("CR02", "Ridgeback Freight"), ("CR03", "Cobalt Run Express")],
    "FTL": [("CR04", "Bluewater Haulage"), ("CR05", "Prairiewind Carriers")],
    "Reefer": [("CR06", "Halcyon Cold Chain"), ("CR07", "Glacierpoint Reefer Lines")],
    "Intermodal": [("CR08", "Tamarack Rail-Truck")],
}
HANDLERS = ["M. Okafor", "J. Ortiz", "D. Brennan"]
LEAD = "P. Raman"
ORIGIN_DC = ["NL-ATL", "NL-DFW", "NL-COL", "NL-RNO"]
STATES = ["GA", "TX", "OH", "NV", "FL", "IL", "PA", "NC", "AZ", "TN", "CA", "MI", "NY", "MO", "WA"]


def iso(d):
    return d.isoformat() if d else ""


def next_thursday_after(d):
    # weekly AP payment run on Thursdays; strictly after the review date
    delta = (3 - d.weekday()) % 7
    if delta == 0:
        delta = 7
    return d + dt.timedelta(days=delta)


def pick(probs):
    r = rng.random()
    acc = 0.0
    for k, p in probs:
        acc += p
        if r < acc:
            return k
    return probs[-1][0]


rows = []
large_idx = set(rng.sample(range(N), 13))
forced_am_large = sorted(large_idx)[4]

for i in range(N):
    cid, cname, tier, commodity, reefer_share = rng.choices(CUSTOMERS, weights=CUST_WEIGHTS)[0]
    if i == forced_am_large:
        cid, cname, tier, commodity, reefer_share = CUSTOMERS[0]
    received = START + dt.timedelta(days=rng.randrange(DAYS))

    if rng.random() < reefer_share:
        mode = "Reefer"
    else:
        mode = pick([("LTL", 0.58), ("FTL", 0.28), ("Intermodal", 0.14)])
    if i == forced_am_large:
        mode = "FTL"
    carrier_code, carrier = rng.choice(CARRIERS[mode])

    # claim type
    if mode == "Reefer":
        claim_type = pick([("damage", 0.78), ("shortage", 0.16), ("loss", 0.06)])
    else:
        claim_type = pick([("damage", 0.55), ("shortage", 0.33), ("loss", 0.12)])
    if i == forced_am_large:
        claim_type = "damage"

    if claim_type == "damage":
        if mode == "Reefer" and rng.random() < 0.82:
            subtype = "temperature"
        else:
            subtype = pick([("physical", 0.82), ("water", 0.18)])
    else:
        subtype = ""

    # POD exception
    if claim_type == "loss":
        pod_exc = "N/A"
    elif claim_type == "damage":
        pod_exc = "Y" if rng.random() < (0.6 if subtype != "temperature" else 0.3) else "N"
    else:
        pod_exc = "Y" if rng.random() < 0.45 else "N"

    # report lag and dates
    if claim_type == "loss":
        delivery = None
        ship = received - dt.timedelta(days=rng.randint(10, 30))
    else:
        if subtype == "temperature":
            lag = rng.choice([0, 1, 1, 2, 2, 3, 4, 5, 6, 8])
        elif pod_exc == "Y":
            lag = rng.randint(0, 5)
        elif claim_type == "damage":
            lag = rng.randint(2, 20)
        else:
            lag = rng.randint(0, 10)
        delivery = received - dt.timedelta(days=lag)
        ship = delivery - dt.timedelta(days=rng.randint(1, 5))

    # value
    if i in large_idx:
        claimed = round(rng.uniform(26000, 78000), 2)
    else:
        claimed = round(min(24500.0, max(85.0, rng.lognormvariate(math.log(2100), 0.95))), 2)

    # docs
    photos = ("Y" if rng.random() < 0.88 else "N") if claim_type == "damage" else ("Y" if rng.random() < 0.35 else "N")
    invoice = "Y" if rng.random() < 0.95 else "N"
    bol = "Y" if rng.random() < 0.97 else "N"
    docs_ok = invoice == "Y" and bol == "Y" and (photos == "Y" or claim_type != "damage" or subtype == "temperature")

    temp_log = "N/A"
    if subtype == "temperature":
        lag_days = (received - delivery).days
        if lag_days <= 2:
            temp_log = "Y" if rng.random() < 0.85 else "N"
        else:
            temp_log = "Y" if rng.random() < 0.08 else "N"

    handler = rng.choice(HANDLERS)

    am = tier == "key" and rng.random() < 0.24 and claimed < 25000
    if i == forced_am_large:
        am = True

    decision_reason = ""
    goodwill = "N"
    if am:
        decision_date = received + dt.timedelta(days=rng.randint(1, 3))
        decision = "approved"
        paid = claimed
        approved_by = "account_manager"
        goodwill = "Y"
        decision_reason = "goodwill - account manager"
        if rng.random() < 0.55 and docs_ok:
            docs_complete = received + dt.timedelta(days=rng.randint(4, 20))
        else:
            docs_complete = None
    else:
        if docs_ok:
            docs_complete = received + dt.timedelta(days=max(1, int(rng.expovariate(1 / 5.5)) + 1))
            work = int(round(rng.triangular(1, 6, 2)))
            decision_date = docs_complete + dt.timedelta(days=work)
            if subtype == "temperature":
                decision = pick([("approved", 0.88), ("partially_approved", 0.08), ("denied", 0.04)])
            else:
                decision = pick([("approved", 0.70), ("partially_approved", 0.17), ("denied", 0.13)])
        else:
            docs_complete = None
            decision_date = received + dt.timedelta(days=rng.randint(30, 36))
            decision = "denied"
        if decision == "approved":
            paid = claimed
            decision_reason = {
                "damage": "carrier liability - exception noted" if pod_exc == "Y" else "concealed damage accepted",
                "shortage": "shortage verified",
                "loss": "loss confirmed - no delivery scan",
            }[claim_type]
            if subtype == "temperature":
                decision_reason = "temperature excursion - cold chain terms"
        elif decision == "partially_approved":
            paid = round(claimed * rng.uniform(0.45, 0.9), 2)
            decision_reason = "partial - salvage or depreciation applied"
        else:
            paid = 0.0
            if not docs_ok:
                decision_reason = "insufficient documentation"
            else:
                decision_reason = pick([("customer packaging", 0.45), ("not on shipment record", 0.25),
                                        ("outside customer filing window", 0.30)])
        approved_by = "claims_lead" if claimed > 10000 else "claims_specialist"

    if claimed > 10000:
        handler = LEAD if rng.random() < 0.8 else handler

    # finance pre-approval: every claim decision, every value
    queue = int(rng.gammavariate(3.0, 4.0)) + 3
    finance_date = decision_date + dt.timedelta(days=queue)
    finance_result = "approved_as_submitted"
    if paid > 10000 and not am and rng.random() < 0.3:
        finance_result = "adjusted"
        paid = round(paid * rng.uniform(0.75, 0.9), 2)

    # insurer (cargo legal liability policy; deductible 25,000)
    insurer_notified = "N/A"
    insurer_date = None
    insurer_status = ""
    if claimed > 25000:
        insurer_notified = "Y"
        if i == forced_am_large:
            insurer_date = received + dt.timedelta(days=41)
            insurer_status = "coverage_declined"
        elif len([r for r in rows if r.get("insurer_status") == "reservation_of_rights"]) < 2 and rng.random() < 0.35:
            insurer_date = received + dt.timedelta(days=rng.randint(34, 55))
            insurer_status = "reservation_of_rights"
        else:
            insurer_date = received + dt.timedelta(days=rng.randint(4, 21))
            insurer_status = "consent_to_settle"
        if insurer_status != "coverage_declined":
            # large claims wait for insurer consent before payment
            consent = insurer_date + dt.timedelta(days=rng.randint(10, 30))
            if consent > finance_date:
                finance_date = consent + dt.timedelta(days=rng.randint(1, 4))

    if paid > 0:
        payment_date = next_thursday_after(finance_date)
        close_date = payment_date
    else:
        payment_date = None
        close_date = finance_date + dt.timedelta(days=rng.randint(1, 2))

    # carrier claim filing
    if paid == 0:
        p_file = 0.0
    elif am:
        p_file = 0.35
    elif claim_type == "damage" and subtype == "temperature":
        p_file = 0.95 if temp_log == "Y" else 0.5
    elif claim_type == "damage":
        p_file = 0.92 if pod_exc == "Y" else 0.65
    elif claim_type == "shortage":
        if pod_exc == "Y":
            p_file = 0.88
        else:
            p_file = 0.78 if handler == "J. Ortiz" else 0.04
    else:
        p_file = 0.95
    if claimed > 10000 and paid > 0 and not am and not (claim_type == "shortage" and pod_exc == "N"):
        p_file = max(p_file, 0.92)
    if i == forced_am_large:
        p_file = 1.0
    filed = rng.random() < p_file
    filed_date = None
    carrier_resp = "not_filed"
    recovered = 0.0
    carrier_resp_date = None
    if filed:
        base = decision_date + dt.timedelta(days=rng.randint(5, 25) if am else rng.randint(2, 10))
        filed_date = base
        if am:
            probs = [("paid", 0.20), ("partial", 0.15), ("denied", 0.65)]
        elif subtype == "temperature":
            probs = [("paid", 0.65), ("partial", 0.20), ("denied", 0.15)] if temp_log == "Y" else \
                    [("paid", 0.03), ("partial", 0.07), ("denied", 0.90)]
        elif claim_type == "damage":
            probs = [("paid", 0.62), ("partial", 0.20), ("denied", 0.18)] if pod_exc == "Y" else \
                    [("paid", 0.30), ("partial", 0.20), ("denied", 0.50)]
        elif claim_type == "shortage":
            probs = [("paid", 0.60), ("partial", 0.20), ("denied", 0.20)] if pod_exc == "Y" else \
                    [("paid", 0.50), ("partial", 0.20), ("denied", 0.30)]
        else:
            probs = [("paid", 0.70), ("partial", 0.15), ("denied", 0.15)]
        if i == forced_am_large:
            probs = [("denied", 1.0)]
        resp_date = filed_date + dt.timedelta(days=rng.randint(20, 95))
        if resp_date > EXTRACT:
            carrier_resp = "pending"
        else:
            carrier_resp = pick(probs)
            carrier_resp_date = resp_date
            if carrier_resp == "paid":
                recovered = paid
            elif carrier_resp == "partial":
                recovered = round(paid * rng.uniform(0.4, 0.75), 2)

    # truncate at extract date
    status = "closed"
    if received > EXTRACT:
        continue
    if docs_complete and docs_complete > EXTRACT:
        docs_complete = None
    if decision_date > EXTRACT:
        status = "open - in review" if docs_complete else "open - awaiting docs"
        decision = ""; decision_date = None; paid_out = ""; approved_by = ""; decision_reason = ""; goodwill = ""
        finance_date = None; finance_result = ""; payment_date = None; close_date = None
        filed = False; filed_date = None; carrier_resp = ""; recovered = 0.0; carrier_resp_date = None
    elif finance_date > EXTRACT:
        status = "open - finance review"
        finance_result = ""; finance_date = None; payment_date = None; close_date = None
    elif close_date > EXTRACT:
        status = "open - payment pending"
        payment_date = None; close_date = None
    if insurer_date and insurer_date > EXTRACT:
        insurer_date = None; insurer_notified = "N"; insurer_status = "pending_notice"

    weight = int(rng.lognormvariate(math.log(1800 if mode == "LTL" else 22000), 0.5))
    pieces = rng.randint(1, 26) if mode == "LTL" else rng.randint(8, 30)

    rows.append({
        "claim_id": "",
        "claim_received_date": iso(received),
        "intake_channel": pick([("email", 0.62), ("portal", 0.28), ("phone", 0.10)]),
        "customer_id": cid,
        "customer_name": cname,
        "customer_tier": tier,
        "commodity": commodity,
        "origin_dc": rng.choice(ORIGIN_DC),
        "dest_state": rng.choice(STATES),
        "mode": mode,
        "carrier_code": carrier_code,
        "carrier_name": carrier,
        "ship_date": iso(ship),
        "delivery_date": iso(delivery),
        "pro_number": f"PRO{rng.randint(10_000_000, 99_999_999)}",
        "pieces": pieces,
        "weight_lbs": weight,
        "claim_type": claim_type,
        "damage_subtype": subtype,
        "pod_exception_noted": pod_exc,
        "photos_received": photos,
        "invoice_received": invoice,
        "bol_received": bol,
        "temp_log_obtained": temp_log,
        "docs_complete_date": iso(docs_complete),
        "handler": handler,
        "claimed_value": f"{claimed:.2f}",
        "decision_date": iso(decision_date),
        "decision": decision,
        "decision_reason": decision_reason,
        "approved_by_role": approved_by,
        "goodwill_flag": goodwill,
        "finance_review_date": iso(finance_date),
        "finance_review_result": finance_result,
        "paid_amount": "" if not decision else f"{paid:.2f}",
        "payment_date": iso(payment_date),
        "carrier_claim_filed": ("Y" if filed else "N") if decision else "",
        "carrier_claim_filed_date": iso(filed_date),
        "carrier_response": carrier_resp,
        "carrier_response_date": iso(carrier_resp_date),
        "carrier_recovered_amount": "" if not decision else f"{recovered:.2f}",
        "insurer_notified": insurer_notified,
        "insurer_notified_date": iso(insurer_date),
        "insurer_status": insurer_status,
        "priority_flag": "Y" if rng.random() < 0.14 else "N",
        "status": status,
        "close_date": iso(close_date),
    })

rows.sort(key=lambda r: (r["claim_received_date"], r["pro_number"]))
for n, r in enumerate(rows, 1):
    r["claim_id"] = f"NLC-26-{n:04d}"

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "claims_full.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows)} rows to {out}")
