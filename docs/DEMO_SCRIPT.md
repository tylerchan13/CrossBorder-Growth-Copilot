# 150-second demo script / 现场录屏
**Important:** Record the actual run. Use the offline mode label unless live mode successfully completes; no fake LLM traces or fabricated customer outcomes.
- 00:00–00:20: “我们帮助香港餐厅回答一个问题：小红书活动有没有对应的到店消费？”
- 00:20–00:40: show data/merchant.json and the three fictional samples; show the exact CSV schemas.
- 00:40–01:05: run `python run_demo.py --mode offline`; explain it's a reproducible functional baseline. If legitimate live SDK test passed, use `--mode live` instead and show real tool-call records.
- 01:05–01:25: open outputs/campaign_report.html; show 7-day calendar / 3 drafts / unique campaign codes, then the BLOCK safety sample and REVIEW_REQUIRED revised sample.
- 01:25–02:05: show 100 claim IDs, 32 unique accepted redemptions, HK$3,840 associated net sales, 32% redemption rate. Explain aggregated impressions vs matched codes and deduplication; associated revenue is not incremental revenue.
- 02:05–02:20: demonstrate the opportunity ranking and `test_feedback_changes_strategy` as a repeatable example of changed inputs producing a changed ordering.
- 02:20–02:30: show pilot roadmap, the repository, and authorized real data plan.
