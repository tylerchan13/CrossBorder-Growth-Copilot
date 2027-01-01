# Competition demo walkthrough

The completed English demonstration is 106 seconds. The public repository contains its runnable offline baseline and generated evidence, not the private submission package.

| Time | Demonstration |
| --- | --- |
| 0:00–0:16 | Introduce social discovery versus measurable restaurant visits, and the plan → review → track → learn loop. |
| 0:16–0:34 | Fictional Tsim Sha Tsui restaurant; HK$15 off HK$120; 7-day content calendar and 3 campaign drafts. |
| 0:34–0:50 | Seeded exaggerated free-offer test is blocked; show actual offline execution trace and human review gate. |
| 0:50–1:09 | Match anonymous claim IDs with unique transactions; 100 synthetic claims, 32 matched redemptions, HK$3,840 associated net sales. |
| 1:09–1:28 | Show 32% redemption rate, HK$14.38 cost per redemption and food-theme recommendation. Explain linked sales are not causal lift. |
| 1:28–1:46 | RichonAgent-inspired architecture, 13 offline tests passed, live SDK adapter not yet tested, merchant validation roadmap. |

## Reproduce

```bash
python run_demo.py --mode offline
python -m unittest discover -s tests -v
```

Open the generated `outputs/campaign_report.html` locally, or inspect the [committed example](../examples/offline/). The console trace and report values are produced by actual Python execution using synthetic data. Do not label the offline baseline as a live model run or claim that real customers redeemed these offers.
