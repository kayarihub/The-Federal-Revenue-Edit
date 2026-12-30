"""Pure-Python, explainable capture scoring; no predictive model implied."""
from dataclasses import dataclass
from datetime import date
import math

WEIGHTS = {"capability": 30, "past_performance": 20, "customer_fit": 15,
           "competitive_position": 20, "delivery_readiness": 15}
STAGES = {"Discovered": .10, "Qualified": .25, "Capture": .45,
          "Proposal": .60, "Submitted": .70}

def assess(row, as_of: date, adjustment: float = 0.0):
    """1–5 inputs; unknown inputs block a scored decision. Gate failures override scores."""
    def number(k):
        try:
            n = float(row.get(k, ""))
            return n if math.isfinite(n) else None
        except (ValueError, TypeError):
            return None
    ratings = {k: number(k) for k in WEIGHTS}
    valid = all(n is not None and 1 <= n <= 5 for n in ratings.values())
    score = round(sum(WEIGHTS[k] * n / 5 for k, n in ratings.items()), 1) if valid else None
    gates = [str(row.get(k, "")).lower() for k in ("eligibility","mandatory_requirements","capacity_confirmed")]
    try:
        due = date.fromisoformat(str(row.get("due_date",""))[:10])
    except ValueError:
        due = None
    stage = row.get("stage")
    amount = number("estimated_value")
    try:
        close = date.fromisoformat(str(row.get("expected_award_date",""))[:10])
    except ValueError:
        close = None
    if "fail" in gates or (due is not None and due < as_of and stage != "Submitted"):
        decision = "NO BID"
    elif not valid or any(g != "pass" for g in gates) or due is None:
        decision = "REVIEW"
    elif score >= 75:
        decision = "BID"
    elif score < 55:
        decision = "NO BID"
    else:
        decision = "REVIEW"
    # Only qualified BID decisions with a positive amount and future award date enter forecast.
    base = STAGES.get(stage)
    included = decision == "BID" and base is not None and amount is not None and amount > 0 and close is not None and close >= as_of
    probability = max(0, min(1, base + adjustment)) if included else None
    return {"score":score, "decision":decision, "probability":probability,
            "forecast_included": included, "weighted_value": round(amount*probability,2) if included else 0.0}

def quarter(value):
    try:
        d=date.fromisoformat(str(value)[:10])
        return f"{d.year} Q{(d.month-1)//3+1}"
    except ValueError:
        return "Unscheduled"
