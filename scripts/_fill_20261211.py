#!/usr/bin/env python3
"""2026-12-11 回填 12-10 晚发布的 4 项事件（fill 直写，不走 mcp_inject 防错期污染）。
1. US_CPI_20261210        11月CPI 同比 3.7%（预期3.7；环比-0.1% 6月来首负，汽油-8.6%主导）
2. US_CORE_CPI_20261210   11月核心CPI 同比 2.9%（预期2.9，5月来新高；环比+0.2% 7月来新低）
3. US_JOBLESS_CLAIMS_20261210  12-05当周初请 19.3万（预期19.1/前值18.1）
4. US_EXISTING_HOME_20261210   11月成屋销售 349万套（预期360 miss，2010-07来最低；NAR 实际12-09发布）
"""
import json

PATH = "data/calendar.json"

with open(PATH, encoding="utf-8") as f:
    cal = json.load(f)
events = {e["id"]: e for e in cal["events"]}

def _num(v):
    return float(str(v))

# ---- 前置锚点 assert（防错期污染；兼容历史字符串数值）----
assert _num(events["US_JOBLESS_CLAIMS_20261203"]["actual"]) == 18.1
assert _num(events["US_CPI_20261110"]["actual"]) == 0.3
assert _num(events["US_EXISTING_HOME_20261112"]["actual"]) == 375
assert _num(events["US_FOMC_2026-12-10"]["actual"]) == 4.25

UPDATES = {
    "US_CPI_20261210": {
        "actual": 3.7, "forecast": 3.7, "previous": None, "status": "released",
        "notes": (
            "2026-12-11回填: 11月CPI同比+3.7%(预期3.7, 符合预期); 季调环比-0.1%(预期-0.1/前值+0.4), "
            "6月以来首次环比转负, 汽油-8.6%主导, 食品+0.5%/住房+0.4%仍具粘性。"
            "⚠️前值口径: 10月官方同比因2025-10政府停摆缺基期未发布(美银插值估算≈3.8), 媒体称同比与10月持平。"
            "背景: FOMC 12-9加息25bp至4.00-4.25%(年内第二次)后发布, 通胀仍高印证鹰派; FedWatch 1月加息概率76%→80%; "
            "数据公布当日道指/纳指跌超3%, 美元指数105.70上方创2025-03来新高, 现货黄金跌近4%。"
            "来源: 中国财富网(新华社系)+网易/朝鲜日报引劳工部+Reuters 多源✅(westock CLI采集时点未公布)"
        ),
    },
    "US_CORE_CPI_20261210": {
        "actual": 2.9, "forecast": 2.9, "previous": None, "status": "released",
        "notes": (
            "2026-12-11回填: 11月核心CPI同比+2.9%(预期2.9, 创2026年5月以来新高); 核心环比+0.2%(预期0.2/前值0.3, 7月以来新低)。"
            "⚠️前值口径: 10月官方核心同比因2025-10停摆缺基期未发布(美银估算≈2.7, 非官方)。"
            "来源: 中国财富网+网易/朝鲜日报引劳工部+Reuters 多源✅"
        ),
    },
    "US_JOBLESS_CLAIMS_20261210": {
        "actual": 19.3, "forecast": 19.1, "previous": 18.1, "status": "released",
        "notes": (
            "2026-12-11回填: 初请失业金(12-05当周)19.3万(预期19.1/前值18.1, +1.2万); 四周均值19.18万; "
            "续请(11-29当周)166.1万(预期171.5/前值173, 明显回落)。低雇佣低裁员格局延续。"
            "westock CLI+朝鲜日报引劳工部(19.3万/+1.2万) 双源✅"
        ),
    },
    "US_EXISTING_HOME_20261210": {
        "actual": 349, "forecast": 360, "previous": 375, "status": "released",
        "notes": (
            "2026-12-11回填: 11月成屋销售年化349万套(预期360, miss; 前值10月375), 环比-6.2%/同比-14.7%, "
            "2010年7月以来最低(16年低点), 四大区域环同比全线双降。中位价40.94万美元(-0.1% YoY, 连续2个月同比下降); "
            "库存150万套(环比-3.2%/同比+4.2%)=5.2个月供应; 首购占比31%。"
            "推手: 30Y房贷利率10月中旬7.4%(2023-11来最高)+负担能力恶化+业主锁定低利率惜售。"
            "⚠️NAR实际12-09发布(新浪/中新社), rd=12-10系模式日期, 按惯例只回填不改rd。"
            "来源: 中新社(腾讯转载)+新浪看点(NAR)+香港经济日报 3源✅"
        ),
    },
}

for eid, upd in UPDATES.items():
    e = events[eid]
    for k, v in upd.items():
        e[k] = v
    print(f"updated {eid}: actual={e['actual']} fc={e['forecast']} prev={e['previous']} status={e['status']}")

with open(PATH, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False)

# ---- 回读 assert ----
with open(PATH, encoding="utf-8") as f:
    cal2 = json.load(f)
ev2 = {e["id"]: e for e in cal2["events"]}
for eid, upd in UPDATES.items():
    for k, v in upd.items():
        got = ev2[eid][k]
        if k in ("actual", "forecast", "previous") and v is not None and got is not None:
            assert _num(got) == _num(v), f"{eid}.{k} mismatch"
        else:
            assert got == v, f"{eid}.{k} mismatch"
print("re-read assert PASS; total events:", len(cal2["events"]))
