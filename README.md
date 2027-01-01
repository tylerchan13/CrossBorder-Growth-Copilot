<div align="center">

# CrossBorder Growth Copilot

**From social discovery to measurable sales.**

An attribution-first AI copilot for Hong Kong restaurants, connecting Xiaohongshu campaign planning with trackable in-store redemptions and evidence-based marketing decisions.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Agent SDK](https://img.shields.io/badge/OpenAI-Agents%20SDK-128C7E?style=flat-square)](src/live_agent.py)
[![Offline tests](https://img.shields.io/badge/Offline%20tests-13%2F13%20passed-168B65?style=flat-square)](examples/offline/test_results.txt)
[![MVP](https://img.shields.io/badge/Status-Reproducible%20MVP-184B63?style=flat-square)](#project-status)

**Hong Kong AI Agents Challenge 2026 · Open Challenge / Student Stream**

[Overview](#overview) · [Demo results](#demo-results) · [Quick start](#quick-start) · [Architecture](#architecture) · [Roadmap](#roadmap)

</div>

---

## Overview

A restaurant can see how many people viewed or saved a social post. It is much harder to know which campaigns actually brought customers through the door.

**CrossBorder Growth Copilot is built to close that gap.** Instead of stopping at content generation, it connects campaign planning to recorded offer redemptions, turning marketing data into an actionable next experiment.

The initial use case is independent Hong Kong restaurants reaching Mainland visitors through Xiaohongshu (RED).

| Workflow | What the copilot does |
| :--- | :--- |
| **Plan** | Builds a seven-day content calendar and three Chinese-language campaign drafts. |
| **Review** | Screens for misleading claims, unverified prices and missing offers; requires merchant approval. |
| **Track** | Associates campaign codes and anonymous claim IDs with recorded transactions. |
| **Measure** | Calculates redemption rates, campaign-linked sales and cost per redemption from validated CSVs. |
| **Learn** | Ranks eligible campaigns by cost per redemption and recommends the next test. |

## Demo results

> [!NOTE]
> **Reproducible offline demonstration using a fictional restaurant and synthetic one-week campaign data.** These figures are not actual merchant results.

| **12,000** | **100** | **32** | **HK$3,840** |
| :---: | :---: | :---: | :---: |
| Impressions | Issued claims | Matched redemptions | Campaign-linked net sales |

**Campaign performance**

| Campaign | Claims | Matched redemptions | Redemption rate | Cost / redemption |
| :--- | ---: | ---: | ---: | ---: |
| Local food · `HKFOOD` | 40 | 18 | 45.0% | **HK$10.00** |
| Value set meal · `HKSET` | 30 | 10 | 33.3% | HK$16.00 |
| Visit guide · `HKVISIT` | 30 | 4 | 13.3% | HK$30.00 |
| **Total** | **100** | **32** | **32.0%** | **HK$14.38** |

The system also records **680 saves** and **HK$460** in marketing spend. Based on the synthetic fixture, it recommends prioritizing the local-food campaign while keeping the offer and posting period fixed.

### Explore the evidence

| Artifact | What's inside |
| :--- | :--- |
| [HTML campaign report](examples/offline/campaign_report.html) | Calendar, drafts, safety checks, KPIs and recommendations. Download and open locally in a browser. |
| [Structured JSON output](examples/offline/campaign_report.json) | Exact metrics, matched-redemption summary and execution trace. |
| [Test results](examples/offline/test_results.txt) | 13 successful automated test cases. |
| [Demo walkthrough](docs/DEMO_SCRIPT.md) | The 106-second competition demonstration and reproduction steps. |

**Attribution ≠ incrementality.** Impressions and saves are aggregate platform counts; only claims and redemptions are matched at the identifier level. Campaign-linked net sales are not proof of incremental revenue, profit or causal ROI.

## Quick start

The offline MVP runs with **Python 3.10+** and no third-party dependencies. No API key is required.

```bash
git clone https://github.com/tylerchan13/CrossBorder-Growth-Copilot.git
cd CrossBorder-Growth-Copilot

python run_demo.py --mode offline
python -m unittest discover -s tests -v
```

Open `outputs/campaign_report.html` in a browser. The accompanying `outputs/campaign_report.json` contains the structured report and execution trace.

### Optional: live Agent SDK mode

The live adapter has been implemented but **has not been integration-tested with an authorized model service**. It requires valid credentials and supported service access.

```bash
python -m venv .venv
# Activate the virtual environment for your platform.
python -m pip install -r requirements-live.txt

# Set OPENAI_API_KEY in your shell; optionally set OPENAI_MODEL.
# Never commit credentials.
python run_demo.py --mode live
```

Use only an authorized provider in a supported location. Missing required tool calls, invalid output or blocked drafts stop the live run; the system does not silently substitute offline output for a live result.

## Architecture

The design separates **language-model reasoning** from **deterministic business calculations**. Both execution modes use the same validated analytics core.

```mermaid
flowchart TD
    A["Merchant profile"] --> B{"Execution mode"}
    C["Campaign metrics, claims and redemptions"] --> D["Python validation and attribution"]
    B -->|Offline MVP| E["Rule-based planning templates"]
    B -->|Live adapter| F["Growth Planner Agent"]
    E --> G["Campaign codes and content review"]
    F --> G
    G --> H["Merchant approval required"]
    D --> I["Deterministic KPI calculation and ranking"]
    I -->|Offline| J["Next campaign experiment"]
    I -->|Live| L["Attribution Analyst Agent"]
    L --> J
    H --> K["HTML and JSON report"]
    J --> K
    J -. "Feedback for the next cycle" .-> A
```

### Agent tool design

The optional OpenAI Agents SDK adapter uses two bounded agents, structured outputs and function tools.

| Agent | Tools | Responsibility |
| :--- | :--- | :--- |
| Growth Planner | `get_merchant_profile`, `generate_campaign_code`, `review_content` | Produces and reviews the campaign plan. |
| Attribution Analyst | `get_attribution_report`, `rank_opportunities` | Interprets validated analytics and recommends the next test. |

The ranking must agree with Python-calculated evidence. The model does not calculate sales or enforce transaction uniqueness. The live path remains pending integration testing.

### Safety and data integrity

- **Scoped inputs:** exact CSV schemas, row and file limits, validated monetary values and identifiers.
- **Auditable matching:** duplicate transactions, repeated claims, unknown claims and campaign mismatches cannot inflate accepted redemption counts.
- **Content guardrails:** risk signals and unsupported offers can block a draft; every draft requires human review. These checks are not a guarantee of legal or platform compliance.
- **Limited permissions:** no scraping, automated publishing, external bookings or direct POS integration. Use only synthetic or authorized non-identifying data.

## Repository structure

```text
CrossBorder-Growth-Copilot/
├── run_demo.py               # Offline / optional live entry point
├── src/
│   ├── core.py               # Validation, attribution, ranking, safety
│   ├── live_agent.py         # Optional OpenAI Agents SDK adapter
│   └── report.py             # HTML report generation
├── data/                     # Fictional merchant and synthetic campaign CSVs
├── tests/                    # Automated validation and workflow tests
├── examples/offline/         # Reproducible report, JSON and test evidence
├── docs/                     # Product requirements and demo walkthrough
└── requirements-live.txt
```

Built on the analytics design of [RichonAgent](https://github.com/tylerchan13/RichonAgent), my earlier CSV-to-KPI reporting agent. This standalone project adds scoped campaign data, claim-to-redemption matching, content safety controls and a feedback-driven marketing workflow.

## Project status

| Capability | Status |
| :--- | :--- |
| Deterministic offline workflow | Implemented and tested |
| Data validation, deduplication and safety checks | 13 automated tests passed |
| OpenAI Agents SDK integration | Adapter implemented; live testing pending |
| Real merchant pilot and platform integration | Not yet validated / implemented |

## Roadmap

- [x] Build a reproducible offline MVP with a complete campaign feedback loop.
- [x] Produce the competition proposal and functional demo.
- [ ] Validate live Agent SDK execution with authorized model access.
- [ ] Interview five independent Hong Kong restaurants.
- [ ] Run one opt-in merchant pilot with authorized redemption data before evaluating commercial scalability.

See the [product requirements document](docs/PRD.md) for the scope, market context and business validation plan.

---

**Tyler Chan** · MSc Business Management, The Hong Kong Polytechnic University

Data science · Consumer research · AI agents & business analytics

[GitHub profile](https://github.com/tylerchan13) · [RichonAgent](https://github.com/tylerchan13/RichonAgent)
