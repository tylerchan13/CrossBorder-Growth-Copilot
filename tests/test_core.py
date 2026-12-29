import csv, shutil, tempfile, unittest
from pathlib import Path
from src.core import calculate_attribution, check_compliance, load_merchant, validate_plan, offline_plan, rank_content_opportunities, amount
from run_demo import run
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"

class TestCore(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.data=Path(self.tmp.name)/"data"; shutil.copytree(DATA,self.data)
    def tearDown(self):
        self.tmp.cleanup()
    def test_totals(self):
        t=calculate_attribution(self.data)["totals"]
        self.assertEqual((t["impressions"],t["saves"],t["claims"],t["redemptions"]),(12000,680,100,32))
        self.assertEqual(t["net_sales_hkd"],3840)
        self.assertEqual(t["redemption_rate_pct"],32)
        self.assertEqual(t["cost_hkd"],460)
        self.assertEqual(t["cost_per_redemption_hkd"],14.38)
    def test_rank(self):
        self.assertEqual(rank_content_opportunities(calculate_attribution(self.data)),["HKFOOD","HKSET","HKVISIT"])
    def test_feedback_changes_strategy(self):
        with (self.data/'redemptions.csv').open('a') as f:
            for i in range(5,21):
                f.write(f'HKVISIT-T{i:03},HKVISIT-C{i:03},HKVISIT,120.00\n')
        self.assertEqual(rank_content_opportunities(calculate_attribution(self.data))[0], 'HKVISIT')
    def test_duplicate_transaction(self):
        with (self.data/"redemptions.csv").open("a") as f: f.write("HKFOOD-T001,HKFOOD-C001,HKFOOD,120.00\n")
        r=calculate_attribution(self.data)
        self.assertEqual(r["rejected_rows"]["duplicate_transaction"],1)
        self.assertEqual(r["totals"]["net_sales_hkd"],3840)
    def test_duplicate_claim(self):
        with (self.data/"redemptions.csv").open("a") as f: f.write("NEW-T1,HKFOOD-C001,HKFOOD,120.00\n")
        self.assertEqual(calculate_attribution(self.data)["rejected_rows"]["duplicate_claim_redemption"],1)
    def test_unknown_claim(self):
        with (self.data/"redemptions.csv").open("a") as f: f.write("NEW-T1,UNKNOWN-C1,HKFOOD,120.00\n")
        self.assertEqual(calculate_attribution(self.data)["rejected_rows"]["unknown_claim"],1)
    def test_mismatch(self):
        with (self.data/"redemptions.csv").open("a") as f: f.write("NEW-T1,HKFOOD-C030,HKSET,120.00\n")
        self.assertEqual(calculate_attribution(self.data)["rejected_rows"]["campaign_mismatch"],1)
    def test_duplicate_claim_issuance(self):
        with (self.data/"claims.csv").open("a") as f: f.write("HKFOOD-C001,HKFOOD\n")
        with self.assertRaises(ValueError):calculate_attribution(self.data)
    def test_bad_schema(self):
        (self.data/"claims.csv").write_text("claim_id,campaign_code,name\nC1,HKFOOD,PERSON\n")
        with self.assertRaises(ValueError):calculate_attribution(self.data)
    def test_invalid_money(self):
        for bad in ["NaN","Infinity","-10","1.001"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):amount(bad)
    def test_policy(self):
        m=load_merchant(self.data/"merchant.json")
        self.assertEqual(check_compliance("全港第一！", "HKFOOD",m)["status"],"BLOCK")
        self.assertEqual(check_compliance(m["verified_offer"]+" HKFOOD","HKFOOD",m)["status"],"REVIEW_REQUIRED")
        self.assertEqual(check_compliance(m["verified_offer"]+" HKFOOD，另有HK$99", "HKFOOD",m)["status"],"BLOCK")
    def test_plan(self):
        m=load_merchant(self.data/"merchant.json")
        p=validate_plan(offline_plan(m),m)
        self.assertEqual(len(p["calendar"]),7)
        self.assertEqual(len(p["drafts"]),3)
        self.assertTrue(all(d["review"]["human_approval_required"] for d in p["drafts"]))
    def test_e2e(self):
        output=Path(self.tmp.name)/"out"
        r=run("offline",self.data,output)
        self.assertEqual(r["mode"],"offline")
        self.assertTrue((output/"campaign_report.html").is_file())
        self.assertIn("非实时大模型",(output/"campaign_report.html").read_text())
        self.assertEqual(r["safety_example"]["blocked"]["status"],"BLOCK")

if __name__=="__main__":unittest.main()
