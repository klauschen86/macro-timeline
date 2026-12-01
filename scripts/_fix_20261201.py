#!/usr/bin/env python3
"""2026-12-01 污染拦截修复（第10次同型复现）
mcp_inject 错期覆盖 28 项 + US_DURABLE_GOODS 日期回滚(复发第4次)。
从 HEAD 全对象就地还原 28 项；保留合法变更：US_DALLAS_FED_20261130 status upcoming->pending、
NEW: CN_CAIXIN_PMI_20270201 / US_ISM_MFG_20270201。
"""
import json
import os
import subprocess

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(PROJECT, "data", "calendar.json")

RESTORE = [
    "US_PPI_20260114", "US_NFP_20260206", "US_CORE_CPI_20260311", "US_CPI_20260311",
    "US_PPI_20260414", "US_CPI_20260512", "US_CORE_CPI_20260512",
    "EU_FF_Final_CPI_y_y_20260617", "EU_FF_Final_Core_CPI_y_y_20260617",
    "EU_FF_Core_CPI_Flash_Estimate_y_y_20260701",
    "US_FF_Core_CPI_m_m_20260714", "US_FF_Core_PPI_m_m_20260715",
    "EU_FF_Final_Core_CPI_y_y_20260717",
    "EU_CPI_FLASH_20260901", "US_NYFED_1Y_INFLATION_20260908",
    "US_PPI_20260910", "US_CPI_20260911", "US_CORE_CPI_20260911",
    "EU_CPI_FLASH_20261002", "US_CPI_20261014", "US_CORE_CPI_20261014",
    "US_PPI_20261015", "EU_CPI_FLASH_20261104", "US_PPI_20261113",
    "US_GDP_2ND_20261125", "US_JOBLESS_CLAIMS_20261126",
    "US_BEIGE_BOOK_20261126", "US_DURABLE_GOODS_20261126",
]

head_raw = subprocess.run(
    ["git", "show", "HEAD:data/calendar.json"],
    cwd=PROJECT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
head_cal = json.loads(head_raw)
head_idx = {e["id"]: e for e in head_cal["events"]}

cal = json.load(open(CAL, encoding="utf-8"))
evs = cal["events"]
idx = {e["id"]: e for e in evs}

n = 0
missing = []
for eid in RESTORE:
    if eid in head_idx:
        pos = next(i for i, e in enumerate(evs) if e["id"] == eid)
        evs[pos] = head_idx[eid]
        n += 1
    else:
        missing.append(eid)

with open(CAL, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False, indent=2)

# ── 回读 assert：还原项与 HEAD 完全一致 ──
cal2 = json.load(open(CAL, encoding="utf-8"))
idx2 = {e["id"]: e for e in cal2["events"]}
for eid in RESTORE:
    if eid in head_idx:
        assert json.dumps(idx2[eid], sort_keys=True, ensure_ascii=False) == \
               json.dumps(head_idx[eid], sort_keys=True, ensure_ascii=False), f"restore failed: {eid}"
# 合法保留项 sanity
assert idx2["US_DALLAS_FED_20261130"]["status"] == "pending"
assert idx2["US_JOBLESS_CLAIMS_20261126"]["actual"] == "18.9"
assert idx2["US_GDP_2ND_20261125"]["actual"] == "4.3"
assert idx2["US_DURABLE_GOODS_20261126"]["release_date"] == "2026-11-25"

released = sum(1 for e in cal2["events"] if e.get("status") == "released")
print(f"Restored {n}/{len(RESTORE)}; missing: {missing}; total {len(cal2['events'])}, released {released}")
