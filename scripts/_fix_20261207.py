#!/usr/bin/env python3
"""2026-12-07 一体化脚本：污染还原(第12次) + 非农/失业率回填 + assert 锚点
白名单: US_NFP_20261204 / US_UNEMPLOYMENT_20261204 (12-04晚发布, 双源验证✅)
NEW 合法: US_NFP_20270205 / US_UNEMPLOYMENT_20270205 (模式前向生成)
"""
import json, subprocess, sys

PATH = "data/calendar.json"
head = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
cur = json.load(open(PATH, encoding="utf-8"))

WHITELIST = {"US_NFP_20261204", "US_UNEMPLOYMENT_20261204"}
h_idx = {e["id"]: e for e in head["events"]}
restored = 0
for e in cur["events"]:
    i = e["id"]
    if i in h_idx and i not in WHITELIST and e != h_idx[i]:
        cur["events"][cur["events"].index(e)] = h_idx[i]
        restored += 1

# 回填失业率 (mcp_inject 只填了 fc/prev, actual 缺失)
c_idx = {e["id"]: e for e in cur["events"]}
u = c_idx["US_UNEMPLOYMENT_20261204"]
u["actual"] = "4.0"
u["forecast"] = "4.1"
u["previous"] = "4.1"
u["status"] = "released"
u["source"] = "Bureau of Labor Statistics"
u["notes"] = ("2026-12-07回填: 11月失业率4.0%(预期4.1/前值4.1), 回落0.1pct; "
              "westock CLI+新华财经/上证报/中新社/央视多源✅; U6 7.5%, 参与率61.8%(前值61.9)")

n = c_idx["US_NFP_20261204"]
n["source"] = "Bureau of Labor Statistics"
n["notes"] = ("2026-12-07回填: 11月非农-0.6万(减少6000人, 预期+9万, 前值16.5万), 7月以来首度负增长; "
              "9月下修至+0.3万/10月下修至+14.4万, 两月合计下修7.8万; 私营+0.6万/政府部门-1.2万; "
              "时薪年率3.0%; westock CLI+新华财经/上证报/中新社/央视/腾讯 5源✅; "
              "FedWatch 12月加息25bp概率~97%, 2027年加息预期降温")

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

A("US_NFP_20261204", "actual", "-0.6"); A("US_NFP_20261204", "status", "released")
A("US_NFP_20261204", "forecast", "9"); A("US_NFP_20261204", "previous", "16.5")
A("US_UNEMPLOYMENT_20261204", "actual", "4.0"); A("US_UNEMPLOYMENT_20261204", "status", "released")
A("EU_CPI_FLASH_20261201", "actual", "3.7"); A("EU_CPI_FLASH_20261201", "forecast", "3.8")
A("US_GDP_2ND_20261125", "actual", "4.3")
A("US_CPI_20261110", "previous", "0.2"); A("US_CPI_20261110", "actual", "0.3")
A("US_CORE_CPI_20260911", "actual", "0.3"); A("US_CORE_CPI_20260911", "previous", "0.2")
A("US_PPI_20260414", "actual", "0.1"); A("US_PPI_20260414", "forecast", "0.5")
A("EU_CPI_FLASH_20260901", "actual", "2.1")
A("US_JOBLESS_CLAIMS_20261203", "previous", "19.1")
A("US_UNEMPLOYMENT_20261106", "forecast", "4.2")

# 全量复核: 白名单外不得有任何 MOD
head2 = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
h2 = {e["id"]: e for e in head2["events"]}
resid = [i for i, e in chk.items() if i in h2 and i not in WHITELIST and e != h2[i]]
if resid:
    errs.append(f"残留MOD: {resid}")

if errs:
    print("ASSERT FAIL:", "\n".join(errs)); sys.exit(1)
print(f"OK: restored={restored}, backfilled=2 (NFP -0.6万/失业率 4.0), asserts pass, NEW=2")
