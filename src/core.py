"""Deterministic analytics and scoped data tools for CrossBorder Growth Copilot.

Reworked from the author's RichonAgent CSV -> describe/rank/chart/report pattern.
All financial and attribution calculations run in Python, never in the LLM.
"""
from __future__ import annotations
import csv, json, re
from pathlib import Path
from decimal import Decimal, InvalidOperation
from collections import Counter, defaultdict
from datetime import date

CAMPAIGNS = {
    "HKFOOD": {"theme": "港式美食", "offer": "满 HK$120 减 HK$15"},
    "HKSET": {"theme": "实惠套餐", "offer": "满 HK$120 减 HK$15"},
    "HKVISIT": {"theme": "探店攻略", "offer": "满 HK$120 减 HK$15"},
}
RISK_PATTERNS = {
    "UNSUPPORTED_SUPERLATIVE": r"全港第一|全港最好|全港最便宜|100%保证|绝对最好",
    "MISLEADING_PRICING": r"免费任吃|全场免费|永久优惠|无条件免费",
    "FAKE_ENDORSEMENT": r"明星都来|官方认证推荐|万人亲测",
    "CONTACT_OR_PII": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|\b\d{8,}\b",
}
MAX_ROWS = 50000
MAX_FILE_BYTES = 8 * 1024 * 1024

def read_csv(path: Path, required: set[str]) -> list[dict]:
    """Scoped CSV parser; rejects extra identifying fields rather than sending them to a model."""
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("CSV exceeds size limit")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if set(reader.fieldnames or []) != required or len(reader.fieldnames or []) != len(required):
            raise ValueError(f"{path.name}: expected only columns {sorted(required)}")
        rows = []
        for idx, row in enumerate(reader, 1):
            if idx > MAX_ROWS:
                raise ValueError("CSV exceeds row limit")
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"{path.name}: malformed row {idx}")
            rows.append({k: v.strip() for k, v in row.items()})
    return rows

def amount(value: str) -> Decimal:
    try:
        x = Decimal(value)
    except InvalidOperation as e:
        raise ValueError("Invalid monetary value") from e
    if not x.is_finite() or x < 0 or x > Decimal("100000000"):
        raise ValueError("Invalid monetary value")
    if x != x.quantize(Decimal(".01")):
        raise ValueError("Money must have at most two decimal places")
    return x

def count(value: str) -> int:
    if not re.fullmatch(r"\d{1,9}", value):
        raise ValueError("Counts must be nonnegative integers")
    return int(value)

def token(value: str) -> str:
    if not re.fullmatch(r"[A-Z0-9_-]{1,40}", value):
        raise ValueError("Expected synthetic transaction/coupon ID, not personal information")
    return value

def rate(n, d):
    return round(n / d * 100, 2) if d else None

def load_merchant(path: Path) -> dict:
    if path.stat().st_size > 20000:
        raise ValueError("Merchant JSON exceeds size limit")
    m = json.loads(path.read_text(encoding="utf-8"))
    fields = {"name", "district", "menu", "verified_offer", "goal", "channel", "data_notice"}
    if set(m) != fields or not all(isinstance(v, str) and len(v) <= 400 for v in m.values()):
        raise ValueError("Merchant profile schema invalid")
    if m["channel"] != "小红书":
        raise ValueError("MVP supports only Xiaohongshu")
    return m

def check_compliance(content: str, code: str, merchant: dict) -> dict:
    """Heuristic guardrail, not a guarantee of actual platform/legal compliance."""
    if code not in CAMPAIGNS:
        raise ValueError("Unknown campaign code")
    findings = [k for k, p in RISK_PATTERNS.items() if re.search(p, content, re.I)]
    if merchant["verified_offer"] not in content:
        findings.append("OFFER_MISSING_OR_UNVERIFIED")
    if code not in content:
        findings.append("CAMPAIGN_CODE_MISSING")
    # Any currency amounts other than the two verified offer amounts require review.
    expected = set(re.findall(r"HK\$\s*(\d+(?:\.\d+)?)", merchant["verified_offer"]))
    actual = set(re.findall(r"HK\$\s*(\d+(?:\.\d+)?)", content))
    if actual - expected:
        findings.append("UNVERIFIED_PRICE")
    return {"status": "BLOCK" if findings else "REVIEW_REQUIRED",
            "findings": findings, "human_approval_required": True}

def calculate_attribution(directory: Path) -> dict:
    """Match claim IDs and campaign codes; one redemption per claim and transaction.
    Exposure/favorites are aggregate platform metrics, not person-level joins.
    """
    metrics = read_csv(directory/"metrics.csv", {"campaign_code","impressions","saves","cost_hkd"})
    claims = read_csv(directory/"claims.csv", {"claim_id","campaign_code"})
    reds = read_csv(directory/"redemptions.csv", {"transaction_id","claim_id","campaign_code","net_sales_hkd"})
    out = {code: {"campaign_code": code, "theme": c["theme"], "impressions": 0, "saves": 0,
                  "claims": 0, "redemptions": 0, "net_sales_hkd": Decimal(0), "cost_hkd": Decimal(0)}
           for code,c in CAMPAIGNS.items()}
    seen_metrics=set()
    for m in metrics:
        code = m["campaign_code"]
        if code not in out or code in seen_metrics:
            raise ValueError("Unknown or duplicate campaign in metrics.csv")
        seen_metrics.add(code)
        impressions, saves = count(m["impressions"]), count(m["saves"])
        if saves > impressions:
            raise ValueError("Saves cannot exceed aggregate impressions")
        out[code].update(impressions=impressions,saves=saves,cost_hkd=amount(m["cost_hkd"]))
    if seen_metrics != set(out):
        raise ValueError("One metrics row is required for every known campaign")
    claim_map={}
    for row in claims:
        cid, code = token(row["claim_id"]), row["campaign_code"]
        if code not in out or cid in claim_map:
            raise ValueError("Unknown campaign or duplicate claim ID")
        claim_map[cid]=code
        out[code]["claims"]+=1
    accepted_ids=set(); used_claims=set(); rejected=Counter()
    for row in reds:
        tid, cid, code = token(row["transaction_id"]), token(row["claim_id"]), row["campaign_code"]
        sales=amount(row["net_sales_hkd"])
        if tid in accepted_ids:
            rejected["duplicate_transaction"]+=1
        elif cid in used_claims:
            rejected["duplicate_claim_redemption"]+=1
        elif cid not in claim_map:
            rejected["unknown_claim"]+=1
        elif code not in out or claim_map[cid]!=code:
            rejected["campaign_mismatch"]+=1
        else:
            accepted_ids.add(tid); used_claims.add(cid)
            out[code]["redemptions"]+=1
            out[code]["net_sales_hkd"]+=sales
    def enrich(x):
        x = x.copy()
        x["redemption_rate_pct"] = rate(x["redemptions"],x["claims"])
        x["save_rate_pct"] = rate(x["saves"],x["impressions"])
        x["cost_per_redemption_hkd"] = round(float(x["cost_hkd"]/x["redemptions"]),2) if x["redemptions"] else None
        x["associated_revenue_per_cost"] = round(float(x["net_sales_hkd"]/x["cost_hkd"]),2) if x["cost_hkd"] else None
        for field in ("net_sales_hkd","cost_hkd"): x[field]=float(x[field])
        return x
    totals={k:sum(x[k] for x in out.values()) for k in ("impressions","saves","claims","redemptions","cost_hkd","net_sales_hkd")}
    return {"by_campaign": [enrich(v) for v in out.values()], "totals": enrich(totals),
            "rejected_rows": dict(rejected),
            "data_notice":"模拟活动数据；优惠码关联销售额非因果增量收入；曝光和收藏为汇总计数。"}

def rank_content_opportunities(report: dict) -> list[str]:
    """Prioritize lower cost per accepted redemption, minimum 10 issued claims.
    Rates/CPA are descriptive and are not a causal ranking.
    """
    eligible=[r for r in report["by_campaign"] if r["claims"]>=10 and r["redemptions"]>0]
    return [r["campaign_code"] for r in sorted(eligible,key=lambda x:(x["cost_per_redemption_hkd"],-x["redemption_rate_pct"],x["campaign_code"]))]

def offline_plan(merchant: dict) -> dict:
    """Deterministic template fallback — never represented as a live LLM."""
    captions = {
      "HKFOOD": "来尖沙咀找一份港式日常？试试菜单里的菠萝包、奶茶与港式简餐。先核对营业时间及实际供应。",
      "HKSET": "行程紧凑也可以先规划一顿港式简餐。套餐以门店实际菜单为准。",
      "HKVISIT": "尖沙咀一日游，可以把港式茶餐厅安排在途中。建议先确认门店营业时间。",
    }
    drafts=[{"code": code,"title":CAMPAIGNS[code]["theme"],"body":f"{text} {merchant['verified_offer']}，到店出示活动码 {code}；优惠条款由店主确认。"}
            for code,text in captions.items()]
    draft_by_code={d['code']:d for d in drafts}
    calendar=[{"day":i,"code":code,"objective":("发布草稿（需人工审批）" if i in (1,3,5) else "检查反馈与内容准备")}
              for i,code in enumerate(["HKFOOD","HKFOOD","HKSET","HKSET","HKVISIT","HKVISIT","HKFOOD"],1)]
    return {"calendar":calendar,"drafts":drafts}

def validate_plan(plan: dict, merchant: dict) -> dict:
    if len(plan.get("calendar", [])) != 7 or {x.get("day") for x in plan["calendar"]} != set(range(1,8)):
        raise ValueError("Expected seven distinct calendar days")
    if any(x.get("code") not in CAMPAIGNS for x in plan["calendar"]):
        raise ValueError("Unknown calendar campaign")
    if len(plan.get("drafts", []))!=3 or {d.get("code") for d in plan["drafts"]}!=set(CAMPAIGNS):
        raise ValueError("Expected three campaign drafts")
    for d in plan["drafts"]:
        d["review"] = check_compliance(d["title"]+" "+d["body"],d["code"],merchant)
    return plan
