<div align="center">

# THE FEDERAL REVENUE EDIT
### Federal Revenue Operations & Capture Intelligence

*Where market intelligence meets disciplined revenue strategy.*

![Python](https://img.shields.io/badge/Python-3.12-6B455F?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20Dashboard-B66B91?style=flat-square&logo=streamlit&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-795E82?style=flat-square)
![Public Data](https://img.shields.io/badge/USAspending-Public%20Data-976681?style=flat-square)
![Pipeline](https://img.shields.io/badge/Capture%20Pipeline-Simulated-E7C9D8?style=flat-square)

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Launch%20Streamlit-9B426A?style=for-the-badge&logo=streamlit&logoColor=white)](https://the-federal-revenue-edit-f93njkh9be8mgrttbdsufo.streamlit.app/)

**Commercial Strategy · Business-to-Government Marketing · Revenue Operations**

</div>

---

## Executive brief

The Federal Revenue Edit is a portfolio prototype for a fictional federal IT services contractor. The objective is to help a commercial leadership team decide **which federal markets to investigate, which opportunities to pursue, and how much qualified pipeline could convert into bookings**. It combines public federal contracting data, a relational analytics layer, and a transparent capture workflow.

The focus market is custom computer programming, systems design and other computer-related services (NAICS 541511, 541512 and 541519). The project connects analytical financial forecasting, procurement insight and revenue operations with B2G market research.

### What the prototype demonstrates

| Business question | Analytical workflow |
| --- | --- |
| Where is agency demand concentrated? | Compare period net obligations by awarding agency and cumulative values in a top-award sample. |
| Who is winning contracts in our focus area? | Rank named award recipients by sample award amount and calculate their share of the returned sample. |
| Which pursuits deserve resources? | Evaluate five weighted capture criteria and three mandatory qualification gates. |
| What could convert to bookings? | Model stage-based win probabilities and aggregate qualified opportunity values by expected award quarter. |
| Can assumptions be challenged? | Modify qualification inputs and probability scenarios, then export scored opportunities and forecasts. |

## Portfolio evidence

| Public award snapshot | Capture scenario (simulated) |
| --- | --- |
| 100 unique prime contract award records | 48 fictional opportunity records |
| 40 named recipients across 15 awarding agencies | 13 BID, 26 REVIEW, 9 NO BID |
| $66.01B cumulative award amount in the top-ranked sample | $95.2M qualified nominal pipeline |
| Public API retrieved 2026-12-30 UTC | $37.52M probability-weighted bookings |

> **Read the distinction:** the award snapshot is real public data, but it is not the total market or fiscal-year obligations. The capture scenario figures are calculated from fictional opportunities and assumed probabilities, not actual contracts, revenue or employer results.

## Product walkthrough

1. **Market intelligence** — choose the public snapshot or the synthetic fixture; filter agencies, compare awards and recipients, view period obligations when the companion dataset matches, and export results.
2. **Capture workbench** — review opportunity attributes, enter ratings, gate status, expected award date and estimated value; generate a transparent BID / REVIEW / NO BID queue.
3. **Pipeline forecast** — aggregate eligible pipeline by calendar quarter; use a probability adjustment to stress-test assumptions.
4. **Method & provenance** — inspect model weights, stage probabilities and the exact source request metadata.

The interface uses a restrained rose, plum and ivory color palette, with a practical executive reporting layout.

## Data & provenance

| Dataset | Source | Coverage |
| --- | --- | --- |
| `data/snapshot/awards.csv` | [USAspending award search API](https://api.usaspending.gov/docs/endpoints) | Top 100 prime awards by cumulative award amount; FY2026 activity filter; selected NAICS; first page. |
| `data/snapshot/agency_obligations.csv` | [USAspending awarding agency category API](https://github.com/fedspendingtransparency/usaspending-api/blob/master/usaspending_api/api_contracts/contracts/v2/search/spending_by_category/awarding_agency.md) | Transaction-level net obligations for the selected date range/NAICS, returned agency rows. |
| `data/demo/awards.csv` | Deterministic generator | 360 invented awards, fictional recipients, real agency names solely for illustration. |
| `data/demo/opportunities.csv` | Deterministic generator | 48 invented opportunities; values, stages, probabilities and criteria are illustrative. |
| `data/live/opportunities.csv` | Optional [SAM.gov public Opportunities API](https://open.gsa.gov/api/get-opportunities-public-api/) | First page of public solicitation notices when a user supplies an API key; capture inputs deliberately blank. |

Both real snapshot datasets ship with JSON sidecars recording the exact API request, UTC retrieval time and returned row count. API figures may change as records are corrected.

**No API key is included.** SAM.gov requires a user-generated key. No SAM.gov notices were fetched for this packaged version. The application does not scrape nonpublic sources or infer actual competitor bid intentions.

## Capture methodology

| Qualification criterion | Weight |
| --- | ---: |
| Capability alignment | 30% |
| Relevant past performance | 20% |
| Customer fit | 15% |
| Competitive position | 20% |
| Delivery readiness | 15% |

Ratings range from 1 (weak) to 5 (strong). Score = Σ(weight × rating / 5). BID at 75+, REVIEW from 55 to below 75, NO BID below 55. Mandatory eligibility, requirements and capacity gates override scores: failed gates or expired response dates (unless already submitted) lead to NO BID; unknown gates or incomplete ratings/date lead to REVIEW.

| Stage | Assumed probability |
| --- | ---: |
| Discovered | 10% |
| Qualified | 25% |
| Capture | 45% |
| Proposal | 60% |
| Submitted | 70% |

Forecast includes only BID rows with a known stage, positive estimated value and valid non-past expected award date.

**Weighted bookings = estimated contract value × adjusted stage probability.**

The scenario slider adds/subtracts percentage points to baseline probability, clipped to 0–100%. The probabilities are illustrative, not based on trained historical win/loss data. Neither the score nor probability certifies eligibility or predicts award outcomes. This is potential contract bookings, not recognized revenue, profit, obligations or outlays.

## Architecture

```mermaid
flowchart LR
  A[USAspending public API] --> B[CSV + JSON provenance]
  S[SAM.gov API - optional key] --> C[Notice CSV]
  D[Deterministic simulated fixtures] --> C
  B --> E[Python / pandas]
  C --> E
  E --> F[Qualification + forecasting]
  E --> G[SQLite analytical views]
  F --> G
  G --> H[Streamlit + Plotly UI]
  H --> I[CSV exports]
```

### Repository structure

```text
app.py                     interactive dashboard
src/
  fetch.py                 USAspending and optional SAM.gov API ingestion
  model.py                 qualification, gates, forecast math
  db.py                    SQLite analytics execution
  demo.py                  reproducible synthetic fixtures
data/
  snapshot/                sourced public data and request metadata
  demo/                    offline synthetic fixtures
sql/analytics.sql          agency, competitor and pipeline views
docs/                      methodology, resume bullets, interview guide
tests/                     model, data, SQL and Streamlit smoke tests
.streamlit/config.toml      visual theme
.github/workflows/ci.yml    automated validation
```

## Launch locally

Python 3.12 recommended. Run from the unzipped repository root.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal. The dashboard works with bundled snapshots even without API credentials. The default demo as-of date is December 30, 2026 to make scenario results reproducible; change it in the sidebar.

### Refresh public data

```bash
python -m src.fetch usa --start 2025-10-01 --end 2026-09-30
python -m src.fetch usa-agency --start 2025-10-01 --end 2026-09-30
```

The commands write to `data/live/` (ignored by Git). Restart or rerun the app and select refreshed public awards. Both filters must match for the dashboard to show the agency obligations table.

For SAM.gov, request a public API key through your SAM.gov account, set the environment variable locally, then run:

```bash
# macOS/Linux; set your private key in your shell, never commit it
read -s SAM_API_KEY; export SAM_API_KEY
python -m src.fetch sam --start 2026-12-01 --end 2026-12-30
```

In PowerShell, set `$env:SAM_API_KEY` in your private terminal. Use a recent posted-date range when looking for active solicitations. Notice data may be archived/amended; independently verify eligibility, deadlines, set-asides and instructions through official notice documents. The importer caps requests at 100 items and intentionally does not claim exhaustive coverage.

### Deploy on Streamlit Community Cloud

1. Open [this GitHub repository](https://github.com/kayarihub/The-Federal-Revenue-Edit). The application files and deployment configuration are at the repository root.
2. Visit [share.streamlit.io](https://share.streamlit.io/), connect `kayarihub/The-Federal-Revenue-Edit`, select branch `main`, and choose `app.py` as the main file path.
3. Deploy using the bundled `requirements.txt`. No secrets are required for the public snapshot and simulated pipeline.
4. The [live dashboard](https://the-federal-revenue-edit-f93njkh9be8mgrttbdsufo.streamlit.app/) is deployed. Use only public or demo data in a public deployment.

The original nested deployment path `Federal-Revenue-Edit/app.py` remains supported by a compatibility entry point; new deployments should use `app.py`.

### Tests

```bash
python -m unittest discover -s tests -v
python -m compileall -q app.py src
```

The GitHub Actions workflow runs the tests against Python 3.12 after installation. The Streamlit AppTest smoke test checks startup and a scenario adjustment. In the packaging environment, 12 data/model/SQL tests passed; Streamlit and Plotly could not be installed from the available package index, so the browser/UI smoke test was not executed locally. CI runs it when dependencies are available.

## Limitations & responsible use

- Award records are sorted by cumulative amount, deliberately biased toward larger contracts. Recipient-name aggregation does not resolve subsidiaries or corporate parents. Sample share is not market share.
- Period obligations are net transaction obligations; cumulative award amount may span multiple years. Do not combine them.
- Public and simulated datasets are independent and are never joined to imply actual future awards.
- Opportunity values and dates in imported SAM records are left blank until reviewed; editing is session-local. Exports preserve assessments but the MVP does not implement a writeback CRM.
- Capture scoring is a decision-support framework, not legal advice, a procurement integrity clearance or an automated bid decision.
- Relevant acquisition research: [FAR Part 10](https://www.acquisition.gov/far/part-10), [SAM.gov](https://sam.gov/) and [USAspending.gov](https://www.usaspending.gov/).

## Professional positioning

This project is designed to showcase a Revenue Operations–certified analyst's ability to translate marketing strategy, data analysis, procurement insight and federal acquisition studies into a practical business development workflow. See [resume bullets](docs/resume.md) and [interview guide](docs/interview.md).

---

<div align="center">

*Designed for the intersection of data, commercial strategy and public-sector growth.*

</div>
