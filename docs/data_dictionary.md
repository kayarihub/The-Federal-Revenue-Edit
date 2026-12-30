# Data dictionary

## awards.csv
- award_id: generated USAspending internal award identity (public) or fictional fixture ID.
- agency: awarding top-tier agency name.
- recipient: reported award recipient; not parent-normalized.
- amount: cumulative award amount returned from award search (USD); fixture amounts fictional.
- start_date, end_date: period-of-performance dates returned by API.
- naics: pooled filter label for public awards (individual NAICS not requested); fixture NAICS code.
- source: USAspending.gov or SIMULATED.

## agency_obligations.csv
- agency: awarding top-tier agency name.
- obligations: transaction-level net obligations (USD) for the request filter.
- source: USAspending.gov.

## opportunities.csv
- notice_id, title, agency, naics, notice_type, posted_date, due_date, url: public notice metadata when imported, fictional in demo.
- stage: discovery/capture pipeline phase; assumed or user-reviewed.
- estimated_value: hypothetical/user-entered booking amount, USD (not agency obligation).
- expected_award_date: scenario date assigned by analyst.
- capability, past_performance, customer_fit, competitive_position, delivery_readiness: 1–5 ratings; no rating means unassessed.
- eligibility, mandatory_requirements, capacity_confirmed: pass/fail/unknown user gates.
- source: source of notice/fictional row; assumption_source: provenance of capture inputs.

## scored export
- score: weighted rating (20–100 for complete input).
- decision: BID/REVIEW/NO BID under gates and thresholds.
- probability: stage assumption with scenario adjustment; null for excluded rows.
- forecast_included: boolean forecast eligibility.
- weighted_value: estimated_value × probability for included rows; 0 otherwise.
- award_quarter: expected award calendar quarter.
