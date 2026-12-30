-- SQLite views; award amount is the returned cumulative award-level measure,
-- NOT fiscal-year transaction obligations. Scope and coverage are controlled upstream.
CREATE VIEW agency_spending AS
SELECT agency, COUNT(*) AS award_count, SUM(amount) AS award_amount
FROM awards GROUP BY agency;

CREATE VIEW competitor_share AS
WITH totals AS (
  SELECT recipient, SUM(amount) AS award_amount, COUNT(*) AS award_count
  FROM awards GROUP BY recipient
)
SELECT *, CASE WHEN (SELECT SUM(award_amount) FROM totals)>0
  THEN 100.0 * award_amount / (SELECT SUM(award_amount) FROM totals) END AS sample_share_pct
FROM totals;

CREATE VIEW pipeline_quarter AS
SELECT award_quarter, COUNT(*) AS opportunity_count,
       SUM(estimated_value) AS nominal_value, SUM(weighted_value) AS weighted_value
FROM pipeline WHERE forecast_included = 1 GROUP BY award_quarter;

CREATE VIEW qualification_summary AS
SELECT decision, COUNT(*) AS opportunity_count FROM pipeline GROUP BY decision;
