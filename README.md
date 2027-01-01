# CrossBorder Growth Copilot
**From social discovery to measurable sales.**

An AI-powered marketing attribution copilot for independent Hong Kong restaurants: plan Xiaohongshu campaigns, track offer redemptions, and use measurable outcomes to prioritize the next experiment.

Hong Kong AI Agents Challenge 2026 — Open Challenge / Student Stream

Tyler Chan (individual participant)

## Status
- **Offline reproducible MVP:** 13 tests passed; deterministic marketing analytics, scoped CSV schemas, 7-day planning templates, three sample drafts, safety checks, unique code matching and campaign prioritization. All shop and campaign data are synthetic. Offline planning is **rule/template-driven, not a live LLM**.
- **Live Agent SDK adapter:** implemented in `src/live_agent.py`; requires the official package, an authorized model service in a supported region, credentials and successful integration tests. Not run in the delivery environment because no SDK/API credentials were available. Do not claim the live path has passed testing.
- No publishing, scraping, external bookings, customer PII or platform integration.

## Run now (Python 3.10+; no third-party dependencies for offline mode)
```bash
python run_demo.py --mode offline
python -m unittest discover -s tests -v
```
Open `outputs/campaign_report.html` in a browser. `campaign_report.json` contains exact outputs and safe execution log. Run only with synthetic or authorized non-identifying data.

## Live mode (only in supported locations with authorized API access)
```bash
python -m venv .venv
# Activate the environment for your platform, then:
python -m pip install -r requirements-live.txt
# Set OPENAI_API_KEY and optionally OPENAI_MODEL in the shell; never commit credentials.
python run_demo.py --mode live
```
The live runner uses two bounded SDK Agent runs for planning/review and feedback analysis. If required tool calls or output checks fail, the run stops instead of disguising offline output as live. Confirm provider terms and Hong Kong availability before deployment. Direct OpenAI service is not offered in all regions; use only authorized supported access. A production provider migration must be separately validated.

## Data contract
Three sample campaigns (HKFOOD, HKSET, HKVISIT); campaign metrics are aggregate records. `claims.csv` assigns anonymous claim IDs; `redemptions.csv` pairs transaction and claim IDs with recorded campaign and net sales. No email, phone, user handle or customer profile. The system rejects unknown or mismatched claim IDs and duplicate accepted transactions/claims, prevents extra data columns, rejects malformed amounts, and requires manual approval for every draft. Attributed sales means **observably linked net sales**, NOT causal incremental sales. Cost per redemption = recorded marketing cost / accepted redemptions. Coupon discount is already reflected in net sales, and associated revenue / cost is not profit or incremental ROI. Platform exposures & saves are aggregate and not joinable to person-level behavior in this MVP.

## Demo results

| Observable metric | Synthetic one-week result |
| --- | ---: |
| Impressions | 12,000 |
| Saves | 680 |
| Issued claims | 100 |
| Verified matched redemptions | 32 |
| Claim-to-redemption rate | 32.0% |
| Campaign-linked net sales | HK$3,840 |
| Recorded marketing cost | HK$460 |
| Cost per redemption | HK$14.38 |

**Next experiment:** prioritize the local-food campaign (HK$10.00 per matched redemption), holding the offer and posting period fixed. All results are synthetic; campaign-linked sales are not causal incremental sales.

### Reproducible evidence

- [Example HTML campaign report](examples/offline/campaign_report.html) — download and open locally in a browser.
- [Machine-readable JSON report and execution trace](examples/offline/campaign_report.json)
- [Automated test results](examples/offline/test_results.txt) — 13 tests passed in the offline run.

The generated report includes the calendar, three Chinese content drafts, campaign codes, the seeded blocked safety example, redemption KPIs, and feedback prioritization. Reproduce it with the commands above; the committed example uses only this repository's fictional merchant and synthetic CSVs.

## Heritage and new contribution
Built on the author's [RichonAgent](https://github.com/tylerchan13/RichonAgent) design: CSV inspection, statistics, grouping/ranking, trends, charting and reporting. Instead of copying unrestricted file-access tools directly, this repo reimplements their specific analytics patterns with bounded typed CSV schemas and deterministic campaign aggregation. New: campaign identifiers and claim matching, deduplication, offer checks, human approval, structured marketing plan, cost-based feedback. The original RichonAgent repository remains untouched; this is a standalone competition prototype.

## Demo and next steps
See [the product requirements](docs/PRD.md) and [the demo walkthrough](docs/DEMO_SCRIPT.md). The 106-second competition demonstration and initial proposal are complete. Next: validate the live Agent SDK with authorized model access, interview five merchants, and run one opt-in restaurant pilot using authorized, non-identifying redemption data. The competition submission is separate from this public repository.
