#!/usr/bin/env python3
"""2026-12-02 批数据层回填+预填（mcp_inject 后运行，勿再跑 run_daily merge）
回填 12-01 三项（昨日发布，网络多源核实）：
- CN_CAIXIN_PMI_20261201    51.6 / fc 51.4 / prev 52.0   tradays+MQL5(S&P Global 双平台✅)
- EU_CPI_FLASH_20261201     3.7  / fc 3.8  / prev 4.0    央视/腾讯+新浪/汇通前瞻+investing 3源✅
- US_DALLAS_FED_SERVICES_20261201 -2.1 / fc 无 / prev 4.0  财联社+新浪/证券时报+东财 3源✅
预填明日 12-03 三项：
- CN_CAIXIN_SERVICES_PMI_20261203  fc 52.1(单源⚠️) / prev 50.8
- US_ISM_SERVICES_20261203         fc 54.3(cme区间中值⚠️) / prev 54.5
- US_JOBLESS_CLAIMS_20261203       fc 19.1(Kalshi共识⚠️) / prev 18.9
并对 8 项事件写入来源 notes；最后只重生成 JS（防 pattern 重置）。
"""
import json
import os
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT, "scripts"))
CAL = os.path.join(PROJECT, "data", "calendar.json")

cal = json.load(open(CAL, encoding="utf-8"))
idx = {e["id"]: e for e in cal["events"]}

# ── 回填 12-01 ──
fills = {
    "CN_CAIXIN_PMI_20261201": {
        "actual": "51.6", "forecast": "51.4", "previous": "52.0", "status": "released",
        "note": ("11月财新制造业PMI 51.6（预期51.4/前值52.0，回落0.4仍处扩张区间，连续第8个月>50；"
                 "与官方49.4走势背离——财新样本中小企出口链更敏感）。"
                 "来源: tradays+MQL5（S&P Global 双平台一致✅，财新官方稿未检索命中）；"
                 "发布: 12-01 09:45 BJS。"),
    },
    "EU_CPI_FLASH_20261201": {
        "actual": "3.7", "forecast": "3.8", "previous": "4.0", "status": "released",
        "note": ("欧元区11月调和CPI初值同比 3.7%（预期3.8/前值4.0，五个月来首次回落，仍远高于ECB 2%目标）；"
                 "核心CPI 2.4%（低于预期2.6，回到中东冲突爆发前水平）；"
                 "分项: 能源+18.1%（10月+21.0%）仍是主推手、服务+3.1%、食品烟酒+1.7%、非能源工业品+1.1%。"
                 "德国11月CPI 2.6%（前值2.8%）。市场预计ECB 12-17 加息25bp（存款利率2.5%→2.75%），2027上半年或再加息。"
                 "来源: 央视总台/腾讯+新浪/汇通前瞻+investing 3源✅；发布: 12-01 18:00 BJS。"),
    },
    "US_DALLAS_FED_SERVICES_20261201": {
        "actual": "-2.1", "forecast": None, "previous": "4.0", "status": "released",
        "note": ("11月达拉斯联储德州服务业商业活动指数 -2.1（前值+4.0 转负，商业环境恶化；"
                 "收入指数4.5微升（10月4.4）——收入温和增长与情绪减弱并存，服务业展望转负面。"
                 "来源: 财联社+证券时报/新浪+东方财富 3源✅；发布: 12-01 22:30 BJS。"),
    },
}

# ── 预填 12-03 ──
prefills = {
    "CN_CAIXIN_SERVICES_PMI_20261203": {
        "forecast": "52.1", "previous": "50.8",
        "note": ("预填: 11月财新服务业PMI 预期52.1（tradays 单源⚠️）；前值50.8（10月实际，自9月51.6连降、创阶段新低）。"
                 "明日09:45 BJS 发布，以财新官方稿回填核对。"),
    },
    "US_ISM_SERVICES_20261203": {
        "forecast": "54.3", "previous": "54.5",
        "note": ("预填: 11月ISM非制造业PMI 预期54.3（CMEliteGroup 共识区间54.0-54.6 取中值，单源⚠️）；"
                 "前值54.5（10月实际）。明日22:00/23:00 BJS（冬令时23:00）发布。"),
    },
    "US_JOBLESS_CLAIMS_20261203": {
        "forecast": "19.1", "previous": "18.9",
        "note": ("预填: 初请失业金（截至11-28当周）预期19.1万（Kalshi 共识19.095万，单源⚠️）；"
                 "前值18.9万（上期实际，连10周<21万）。明日21:30 BJS 发布。"),
    },
}

n_changed = 0
for eid, fields in {**fills, **prefills}.items():
    ev = idx.get(eid)
    if not ev:
        print(f"[MISS] {eid}")
        continue
    note = fields.pop("note", None)
    for k, v in fields.items():
        if v is not None and ev.get(k) != v:
            ev[k] = v
            n_changed += 1
    if note:
        # 追加段去重：按段首60字符判断是否已存在
        old = ev.get("notes") or ""
        seg_head = note[:60]
        if seg_head not in old:
            ev["notes"] = (old + "\n" + note).strip() if old else note
            n_changed += 1

# ── 已注入项补 notes ──
extra_notes = {
    "US_ISM_MFG_20261201": (
        "11月ISM制造业PMI 55.4（预期约55.0/前值55.5，连续扩张且加速）；"
        "分项: 新订单56.9、就业54.2（预期52.5）、物价支付70.2（高位回落，10月75.2）、产出54.8、库存51.0。"
        "来源: westock CLI + CMEliteGroup共识 双源✅；发布: 12-01 23:00 BJS（冬令时口径）。"),
    "US_ADP_20261202": (
        "预填: 11月ADP就业 预期+8.0万（Econoday 共识80K区间75-95K + Kalshi 80K + CMElite 7.8-8.0万 3源✅）；"
        "前值+8.6万（10月实际，9月亦+9万）。今晚21:15 BJS 发布（冬令时；日历20:15系夏令时旧口径）。"
        "前瞻: 12-04(周五) 11月非农（10月+16.5万 → 共识约+8.2~9.0万）+失业率4.1%；FOMC 12-9 决议。"),
    "US_BEIGE_BOOK_20261126": (
        "美联储褐皮书为定性报告，无数值字段，按惯例维持 pending，不回填。"),
}
for eid, note in extra_notes.items():
    ev = idx.get(eid)
    if not ev:
        continue
    old = ev.get("notes") or ""
    if note[:60] not in old:
        ev["notes"] = (old + "\n" + note).strip() if old else note
        n_changed += 1

with open(CAL, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False, indent=2)

# ── 回读 assert ──
cal2 = json.load(open(CAL, encoding="utf-8"))
idx2 = {e["id"]: e for e in cal2["events"]}
assert idx2["CN_CAIXIN_PMI_20261201"]["actual"] == "51.6"
assert idx2["EU_CPI_FLASH_20261201"]["actual"] == "3.7"
assert idx2["US_DALLAS_FED_SERVICES_20261201"]["actual"] == "-2.1"
assert idx2["US_ISM_MFG_20261201"]["actual"] == "55.4"
assert idx2["US_ADP_20261202"]["forecast"] == "8.0"
assert idx2["CN_CAIXIN_SERVICES_PMI_20261203"]["forecast"] == "52.1"
assert idx2["US_ISM_SERVICES_20261203"]["previous"] == "54.5"
assert idx2["US_JOBLESS_CLAIMS_20261203"]["forecast"] == "19.1"
NEW_NOTES = [fills[k].get("note", "") for k in fills] + list(extra_notes.values()) \
    + [p.get("note", "") for p in prefills.values()]
all_notes = "".join(e.get("notes") or "" for e in idx2.values())
assert not any(n[:60] in all_notes and all_notes.count(n[:60]) > 1 for n in NEW_NOTES if n), "notes 段重复"

released = sum(1 for e in cal2["events"] if e.get("status") == "released")
print(f"changed fields+notes: {n_changed}; total {len(cal2['events'])}, released {released}")

# ── 只重生成 JS（防 run_daily pattern 重置）──
from run_daily import generate_js, load_calendar
generate_js(load_calendar())
print("calendar_data.js regenerated (未再跑 run_daily merge).")
