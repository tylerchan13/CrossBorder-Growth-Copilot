"""Run the reproducible competition prototype. Default is honest OFFLINE mode."""
from pathlib import Path
import argparse, asyncio, json, os, time
from src.core import (CAMPAIGNS, load_merchant, calculate_attribution, check_compliance,
                      offline_plan, validate_plan, rank_content_opportunities)
from src.report import make_report

ROOT=Path(__file__).resolve().parent

def run(mode="offline", data=ROOT/"data", output=ROOT/"outputs"):
    started=time.perf_counter()
    trace=[]
    def log(stage,status):
        trace.append({"stage":stage,"status":status})
        print(f"[{mode.upper()}] {stage}: {status}")
    merchant=load_merchant(data/"merchant.json");log("load_merchant","ok")
    report=calculate_attribution(data);log("calculate_attribution","ok")
    rank=rank_content_opportunities(report)
    if mode=="live":
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("Set a supported, authorized OPENAI_API_KEY in the environment first.")
        from src.live_agent import run_live
        plan, rec=asyncio.run(run_live(merchant, report,log,os.environ.get("OPENAI_MODEL","gpt-4o-mini")))
        actual={x["stage"] for x in trace}
        required={"get_merchant_profile","generate_campaign_code","review_content","get_attribution_report","rank_opportunities"}
        if not required.issubset(actual):
            raise RuntimeError(f"Live run incomplete: missing SDK tool calls {sorted(required-actual)}")
        if sum(x["stage"]=="review_content" for x in trace)<3:
            raise RuntimeError("Live run incomplete: expected at least 3 draft review calls")
        mode_notice="实时 Agent SDK 运行 | 活动数据为模拟"
    else:
        plan=validate_plan(offline_plan(merchant), merchant)
        log("offline_plan_templates","ok")
        log("generate_campaign_code","ok")
        for d in plan["drafts"]:log("review_content:"+d["code"],d["review"]["status"])
        rec={"priority_codes":rank,
            "reasoning":"按每次核销成本从低到高排序，样本至少10个领码记录；不是因果增量估计。优先测试首位主题。",
            "next_test":"固定优惠与投放时段，跟踪活动码核销及成本，保留对照主题；重复一周后再判断。"}
        log("rank_content_opportunities","ok")
        mode_notice="离线可复现模式 | 非实时大模型 | 活动数据为模拟"
    # Explicitly demonstrate blocking and correction on a seeded risk case.
    bad=f"全港第一！全场免费！活动码 HKFOOD。"
    fixed=f"港式简餐，{merchant['verified_offer']}，活动码 HKFOOD；优惠条款由店主确认。"
    example={"original":bad,"blocked":check_compliance(bad,"HKFOOD",merchant),
             "revised":fixed,"recheck":check_compliance(fixed,"HKFOOD",merchant)}
    log("seeded_safety_case",example["blocked"]["status"])
    log("human_approval","REQUIRED_NO_PUBLICATION")
    result={"mode":mode,"mode_notice":mode_notice,"merchant":merchant,"plan":plan,
            "attribution":report,"recommendation":rec,"safety_example":example,"trace":trace}
    output.mkdir(parents=True,exist_ok=True)
    log("render_html_report","ok")
    result["elapsed_seconds"]=round(time.perf_counter()-started,4)
    (output/"campaign_report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    make_report(result,output/"campaign_report.html")
    print("Outputs:",output/"campaign_report.html")
    print("KPI:",json.dumps(report["totals"],ensure_ascii=False))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["offline","live"],default="offline")
    p.add_argument("--data",type=Path,default=ROOT/"data")
    p.add_argument("--output",type=Path,default=ROOT/"outputs")
    a=p.parse_args()
    run(a.mode,a.data.resolve(),a.output.resolve())
