# Interview preparation

## 45-second pitch
I built a federal revenue operations prototype to connect market research with capture strategy. I used the USAspending API to identify where selected IT contract awards were concentrated, then built a SQL analytics layer to compare recipients and agency demand. To show how a RevOps team can turn intelligence into a forecast, I created a clearly labeled fictional pipeline and modeled opportunity qualification with weighted criteria, mandatory gates and stage-based win probabilities. The result is a dashboard for evaluating pursuit priorities and expected bookings under different scenarios. The public awards and simulated estimates are kept separate so no fictional results are presented as government data.

## Demonstration order
1. Open Market Intelligence; explain why transaction obligations and cumulative award amounts differ.
2. Filter an agency and explore recipient share; note that the snapshot is top-ranked and not a market census.
3. Switch to Capture Workbench. Change a high-scoring opportunity's eligibility gate to fail; it becomes NO BID.
4. Change a stage or probability scenario and show the forecast bridge.
5. Show the JSON source metadata, SQL views and tests.
6. Explain that imported SAM notices do not automatically receive opportunity estimates, eligibility status, or probabilities.

## Interview questions
- **Why not calculate total market share?** The award snapshot is a sorted first page; its denominator is the returned sample. A full transaction dataset and entity resolution would be necessary.
- **How would you validate the scoring model?** Review criteria with capture leadership; collect historical win/loss labels; backtest calibration by stage and agency; monitor drift and documented exceptions.
- **How does this connect to your experience?** Procurement provides a buyer-side understanding of supplier evaluation; financial analysis adds forecasting controls; the marketing degree and RevOps training support market positioning and funnel analytics; federal contracting studies add acquisition literacy.
- **What would you integrate next?** A governed CRM (Salesforce or HubSpot), user authentication, role-based approvals, actual pursuit outcomes, audit history, and a normalized award-recipient entity dimension. These are future improvements, not features already delivered.
