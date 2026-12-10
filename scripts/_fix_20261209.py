#!/usr/bin/env python3
"""2026-12-09 一体化脚本：污染还原(第13次) + CN CPI/PPI + 外储/黄金/EU零售 回填 + assert 锚点
白名单(回填): CN_CPI_20261209 / CN_PPI_20261209 (今日9:30发布)
             CN_FX_RESERVES_20261207 / CN_GOLD_RESERVES_20261207 / EU_RETAIL_20261207 (12-07晚发布)
NEW 合法: CN_FX_RESERVES_20270208 / CN_GOLD_RESERVES_20270208 / EU_RETAIL_20270208 /
         CN_CPI_20270209 / CN_PPI_20270209 (模式前向生成)
"""
import json, subprocess, sys

PATH = "data/calendar.json"
head = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
cur = json.load(open(PATH, encoding="utf-8"))

WHITELIST = {
    "CN_CPI_20261209", "CN_PPI_20261209",
    "CN_FX_RESERVES_20261207", "CN_GOLD_RESERVES_20261207", "EU_RETAIL_20261207",
}
h_idx = {e["id"]: e for e in head["events"]}
restored = 0
for k in range(len(cur["events"])):
    e = cur["events"][k]
    i = e["id"]
    if i in h_idx and i not in WHITELIST and e != h_idx[i]:
        cur["events"][k] = h_idx[i]
        restored += 1

c_idx = {e["id"]: e for e in cur["events"]}

def fill(eid, actual=None, forecast=None, previous=None, status=None, source=None, notes=None):
    e = c_idx[eid]
    if actual is not None: e["actual"] = actual
    if forecast is not None: e["forecast"] = forecast
    if previous is not None: e["previous"] = previous
    if status is not None: e["status"] = status
    if source is not None: e["source"] = source
    if notes is not None: e["notes"] = notes

fill("CN_CPI_20261209", actual="0.6", forecast="0.6", previous="0.7", status="released",
     source="国家统计局",
     notes=("2026-12-09回填: 11月CPI同比+0.6%(预期0.6/前值0.7, 符合预期), 环比-0.2%; "
            "食品-3.7%/非食品+1.6%; 城市+0.7%/农村+0.6%; 1-11月平均+0.9%; "
            "鲜菜-23.6%/猪肉-9.0%; 交通通信+6.1%; "
            "国家统计局官网primary+央视/财联社/证券时报/每经多源✅; "
            "westock CLI cpi_ppi未更新至11月, MCP工具不在索引(妙想/tdx不可用)→以官方+官媒多源替代双源验证"))

fill("CN_PPI_20261209", actual="5.3", forecast="5.2", previous="5.7", status="released",
     source="国家统计局",
     notes=("2026-12-09回填: 11月PPI同比+5.3%(预期5.2/前值5.7, 涨幅回落0.4pct, 高于预期), 环比-0.3%; "
            "购进价格同比+8.4%; 生产资料+6.8%(采掘+22.8%/原材料+11.6%), 生活资料-0.4%; "
            "煤炭开采+29.9%/油气开采+29.8%涨幅回落, 石油加工+32.0%/化学原料+17.5%涨幅扩大; "
            "国家统计局官网primary+央视/中新经纬多源✅"))

fill("CN_FX_RESERVES_20261207", actual="33841", forecast="33900", previous="34051.78", status="released",
     source="国家外汇管理局",
     notes=("2026-12-09回填: 11月末外汇储备33841亿美元, 较10月末-210亿/-0.62%, 不及金十预期33900; "
            "主因汇率折算负估值效应(美元指数11月+2.4%至104.4, 非美货币普跌)+全球股债价格波动; "
            "继续稳定在3.3万亿美元以上; 外汇局12-07发布; 新华财经/中国经济网/证券时报多源✅"))

fill("CN_GOLD_RESERVES_20261207", actual="7894", previous="7830", status="released",
     source="中国人民银行",
     notes=("2026-12-09回填: 11月末黄金储备7894万盎司(约2455吨), 环比+64万盎司(约19.9吨), "
            "央行连续第25个月增持黄金; 2026年购金阶梯式抬升, 10月83万盎司创年内新高; "
            "央行12-07发布; 新华财经/中国经济网/证券时报多源✅"))

fill("EU_RETAIL_20261207", actual="0.1", forecast="0.4", previous="0.2", status="released",
     source="Eurostat",
     notes=("2026-12-09回填: 10月欧元区零售销售同比+0.1%(预期0.4/前值由0.4下修至0.2, 不及预期); "
            "环比+0.4%扭转9月下降态势(非食品+0.7%/食品+0.1%/汽车燃料-1.2%); "
            "欧盟统计局发布; 财联社快讯(12-04)+新华财经详报(12-07)多源✅"))

json.dump(cur, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---- assert 锚点 ----
chk = {e["id"]: e for e in json.load(open(PATH, encoding="utf-8"))["events"]}
errs = []
def A(i, field, val):
    a = str(chk[i].get(field))
    b = str(val)
    try:
        ok = abs(float(a) - float(b)) < 1e-9
    except ValueError:
        ok = a == b
    if not ok:
        errs.append(f"{i}.{field}={chk[i].get(field)} != {val}")

A("CN_CPI_20261209", "actual", "0.6"); A("CN_CPI_20261209", "status", "released")
A("CN_CPI_20261209", "forecast", "0.6"); A("CN_CPI_20261209", "previous", "0.7")
A("CN_PPI_20261209", "actual", "5.3"); A("CN_PPI_20261209", "status", "released")
A("CN_PPI_20261209", "forecast", "5.2"); A("CN_PPI_20261209", "previous", "5.7")
A("CN_FX_RESERVES_20261207", "actual", "33841"); A("CN_FX_RESERVES_20261207", "status", "released")
A("CN_GOLD_RESERVES_20261207", "actual", "7894"); A("CN_GOLD_RESERVES_20261207", "status", "released")
A("EU_RETAIL_20261207", "actual", "0.1"); A("EU_RETAIL_20261207", "status", "released")
A("US_GDP_2ND_20261125", "actual", "4.3"); A("US_GDP_2ND_20261125", "forecast", "3.5")
A("EU_CPI_FLASH_20261201", "actual", "3.7"); A("EU_CPI_FLASH_20261201", "forecast", "3.8")
A("US_CPI_20261110", "actual", "0.3"); A("US_CPI_20261110", "previous", "0.2")
A("US_NFP_20261204", "actual", "-0.6"); A("US_NFP_20261204", "previous", "16.5")
A("US_UNEMPLOYMENT_20261204", "actual", "4.0")
A("US_PPI_20261015", "actual", "1.3")
A("EU_CPI_FLASH_20261104", "actual", "0.3")
A("US_GDP_FINAL_20260930", "actual", "5.6")

# 全量复核: 白名单外不得有任何 MOD
head2 = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
h2 = {e["id"]: e for e in head2["events"]}
resid = [i for i, e in chk.items() if i in h2 and i not in WHITELIST and e != h2[i]]
if resid:
    errs.append(f"残留MOD: {resid}")

if errs:
    print("ASSERT FAIL:", "\n".join(errs)); sys.exit(1)
print(f"OK: restored={restored}, backfilled=5 (CPI 0.6/PPI 5.3/外储33841/黄金7894/EU零售0.1), asserts pass")
