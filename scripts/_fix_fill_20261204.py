#!/usr/bin/env python3
"""2026-12-04 批：污染还原 + 回填 2 项（一体脚本）
1) 还原: mcp_inject 错期污染（同 12-01 型）——除白名单外全部 MOD 事件字段从 HEAD 还原（含 notes）。
2) 回填（昨晚发布，多源核实）:
- US_JOBLESS_CLAIMS_20261203  actual 18.1万 / fc 19.5（westock+路透共识，勘误预填19.1 Kalshi单源）/ prev 19.1（前周上修后）
- US_ISM_SERVICES_20261203    actual 55.8 / fc 54.6（共识，勘误预填54.3 cme单源）/ prev 54.5
白名单保留: US_ISM_SERVICES_20261203(status pending), US_JOBLESS_CLAIMS_20261203(actual/fc/status),
NEW US_JOBLESS_CLAIMS_20270204。
最后 JS 重生成由 run_daily.py 完成。
"""
import json
import os
import subprocess

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(PROJECT, "data", "calendar.json")

head = json.loads(subprocess.run(["git", "show", "HEAD:data/calendar.json"],
                                 capture_output=True, text=True, encoding="utf-8").stdout)
cal = json.load(open(CAL, encoding="utf-8"))
h = {e["id"]: e for e in head["events"]}
cur = cal["events"]

FIELDS = ["actual", "forecast", "previous", "status", "release_date", "period", "indicator", "notes"]

# 白名单: 允许保留当前值(非HEAD)的 (id, field)
KEEP = {
    ("US_ISM_SERVICES_20261203", "status"),
    ("US_JOBLESS_CLAIMS_20261203", "actual"),
    ("US_JOBLESS_CLAIMS_20261203", "forecast"),
    ("US_JOBLESS_CLAIMS_20261203", "status"),
}

n_restored = 0
for e in cur:
    o = h.get(e["id"])
    if o is None:
        continue  # NEW 事件保留
    for k in FIELDS:
        if e.get(k) != o.get(k) and (e["id"], k) not in KEEP:
            e[k] = o.get(k)
            n_restored += 1

# ---- 回填 ----
n_fill = 0
idx = {e["id"]: e for e in cur}

def add_note(ev, note):
    global n_fill
    old = ev.get("notes") or ""
    if note[:60] not in old:
        ev["notes"] = (old + "\n" + note).strip() if old else note
        n_fill += 1

ev = idx.get("US_JOBLESS_CLAIMS_20261203")
if ev:
    if ev.get("previous") != "19.1":
        ev["previous"] = "19.1"; n_fill += 1
    add_note(ev, ("初请失业金人数（11-28当周）18.1万（预期19.5/前值上修后19.1，减1万，创1969年5月以来最低；"
                  "四周均值19.4万同为数十年最低。统计期含感恩节，假日前波动或放大单周降幅。"
                  "续请（11-21当周）173.0万（+4.4万，高于预期172万）。预填勘误: fc 19.1 系 Kalshi 单源，"
                  "以路透/westock 共识 19.5 修正。"
                  "来源: westock CLI + 新华财经(cnfin)+财联社+腾讯 4源✅；发布: 12-03 21:30 BJS。"
                  "市场: 初请强劲强化 FOMC 12-09 加息25bp 预期（利率市场定价约93%，另含4.5%概率加息50bp）。"))

ev = idx.get("US_ISM_SERVICES_20261203")
if ev:
    for k, v in [("actual", "55.8"), ("forecast", "54.6"), ("previous", "54.5"), ("status", "released")]:
        if ev.get(k) != v:
            ev[k] = v; n_fill += 1
    add_note(ev, ("11月ISM非制造业PMI 55.8（预期54.6/前值54.5，+1.3点创九个月最快扩张，连续29个月>50）。"
                  "分项: 新订单61.9（55.9→，近五年最快）/商业活动59.4（三个月高点）/就业分项下降；"
                  "支付价格指数降至6月以来最低但仍高位。预填勘误: fc 54.3 系 cme 区间中值单源，"
                  "以市场共识 54.6 修正。"
                  "来源: 财联社+格隆汇+腾讯+AASTOCKS 4源✅（westock CLI 无此指标）；发布: 12-03 23:00 BJS。"
                  "指向: 非农共识+9万（FOMC 12-9 决议前最后非农），低裁员+低招聘并存。"))

with open(CAL, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False, indent=2)

# ---- 回读 assert ----
cal2 = json.load(open(CAL, encoding="utf-8"))
i2 = {e["id"]: e for e in cal2["events"]}
# 污染锚点
assert i2["US_GDP_2ND_20261125"]["actual"] == "4.3", i2["US_GDP_2ND_20261125"]["actual"]
assert i2["EU_CPI_FLASH_20261201"]["actual"] == "3.7"
assert i2["US_CPI_20260311"]["actual"] == "0.200000"
assert i2["US_JOBLESS_CLAIMS_20261126"]["forecast"] == "20.1"
# 回填锚点
assert i2["US_JOBLESS_CLAIMS_20261203"]["actual"] == "18.1"
assert i2["US_JOBLESS_CLAIMS_20261203"]["previous"] == "19.1"
assert i2["US_JOBLESS_CLAIMS_20261203"]["forecast"] == "19.5"
assert i2["US_JOBLESS_CLAIMS_20261203"]["status"] == "released"
assert i2["US_ISM_SERVICES_20261203"]["actual"] == "55.8"
assert i2["US_ISM_SERVICES_20261203"]["forecast"] == "54.6"
assert i2["US_ISM_SERVICES_20261203"]["status"] == "released"
assert any("US_JOBLESS_CLAIMS_20270204" == e["id"] for e in cal2["events"]), "NEW pattern event lost"
print(f"OK: restored {n_restored} fields, filled {n_fill} changes, all asserts passed")
