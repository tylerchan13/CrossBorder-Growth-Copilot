# PRD — CrossBorder Growth Copilot
Version 0.1 | Open Track, Student Group | 2026-12-30

## Problem and audience
Independent Hong Kong restaurants want mainland visitors via Xiaohongshu. Hypothesis: owners often lack measurable links from campaigns to dining transactions. Validate this in five merchant interviews; do not claim survey results yet.
**Job to be done:** Create a campaign plan and know which campaign codes are redeemed, then decide what to test next.
Differentiator: evidence-linked marketing → unique campaign code → claim/redemption match → deterministic report → feedback prioritization. Unlike a text-only generator, the product tracks observable campaign outcomes.

## Scope P0
1. Verified merchant profile and campaign codes.
2. 7-day plan and 3 draft posts with review; every output stays in draft.
3. Import exact CSV schemas and validate IDs.
4. Match unique claims to transactions, reject mismatches/duplicates.
5. Report rates, marketing cost, associated net sales and cost per redemption.
6. Recommend ranked test priorities after new data.
7. Redacted, stage-level execution logging; no arbitrary path or publishing tools.

## Acceptance
- Exactly 7 unique days and 3 distinct campaign drafts; content review after generation.
- Known simulated fixture: 100 claims, 32 redemptions, HK$3,840 associated net sales, HK$460 marketing cost.
- Reject duplicates, unknown claim IDs, mismatched campaigns, invalid values, extra identifying fields.
- Unsafe ad sample is blocked; revised sample remains human-review required.
- Changed fixture reverses cost-based ranking in test.
- Live SDK evidence required prior to claiming real Agent execution. Default offline mode clearly marked.
- Never use employer/client confidential material without explicit permission.

## Market evidence
- HKTB, 2025 full-year provisional press release (19 Jan 2026): 49.9 million arrivals, 37.8 million Mainland arrivals (76%). https://www.discoverhongkong.com/content/dam/dhk/intl/corporate/newsroom/press-release/hktb/2026/01-2025-Full-Year-Visitor-Arrivals-E.pdf
- HKTB 2024/25 annual report: campaign partnership with Xiaohongshu generated >10,000 related posts and >300 million cumulative impressions; campaign-specific, not platformwide search volume. https://www.discoverhongkong.com/tc/about-hktb/annual-report/annual-report-20242025/stepping-up-global-promotions.html
- No verified merchant attribution prevalence. Treat as research hypothesis.

## Roadmap and business
First 5 merchant interviews → one opt-in restaurant pilot → real authorized aggregated/coded redemption data by 22 February 2027. Pricing hypothesis HK$299/month. Merchant acquisition: direct outreach near shopping/dining districts, owner referrals, PolyU and Cyberport ecosystem. Expand to retail only after validation; any higher-risk healthcare/beauty categories require dedicated compliance evaluation.
