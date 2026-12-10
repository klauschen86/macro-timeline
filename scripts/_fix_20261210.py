#!/usr/bin/env python3
"""2026-12-10 一体化脚本：污染还原(第14次) + FOMC决议 + CN 11月贸易顺差 回填 + assert 锚点
白名单(回填): US_FOMC_2026-12-10 (今晨03:00 BJS决议) / CN_TRADE_20261210 (12-08海关已发布)
NEW 合法(模式前向生成): CN_TRADE_20270210 / US_EXISTING_HOME_20270210
"""
import json, subprocess, sys

PATH = "data/calendar.json"
head = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
cur = json.load(open(PATH, encoding="utf-8"))

WHITELIST = {
    "US_FOMC_2026-12-10", "CN_TRADE_20261210",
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

def fill(eid, actual=None, forecast=None, previous=None, status=None, notes=None):
    e = c_idx[eid]
    if actual is not None: e["actual"] = actual
    if forecast is not None: e["forecast"] = forecast
    if previous is not None: e["previous"] = previous
    if status is not None: e["status"] = status
    if notes is not None: e["notes"] = notes

fill("US_FOMC_2026-12-10", actual="4.25", forecast="4.25", previous="4.0", status="released",
     notes=("2026-12-10回填: FOMC会议12/8-9, 决议12/9 14:00 ET=12/10 03:00 BJS; "
            "12:0全票加息25bp至4.00%-4.25%(年内第二次加息, 符合预期, 决议前FedWatch加息概率95%/50bp仅5%); "
            "点阵图: 2026年底中值4.1%, 2027年底中值4.6%(较9月预测4.1%上调, 17位官员预计2027加息两次或三次, 2028年才重启降息); "
            "声明: 经济强劲扩张/通胀仍处高位, 加息推动通胀及时回归2%; 决议后美股跳水后收复(道指-3.63点/纳指+0.16%), "
            "美元指数短线拉升50点, 10Y美债最低4.92%后反弹4.96%, 现货黄金+2.03%报3835美元; "
            "特朗普再度施压呼吁降息, 沃什: 美联储不特别关注股市涨跌/抗通胀最重要; "
            "美联储官网Implementation Note primary+央视/证券时报/中新经纬/每经多源✅"))

fill("CN_TRADE_20261210", actual="1175.4", previous="1052.8", status="released",
     notes=("2026-12-10回填: 11月贸易顺差1175.4亿美元(11月共识预期未成形, 未录forecast); "
            "出口4297.3亿+30.2%(前值35.2%回落5.0pct, 上年同期基数抬高, 连续3个月30%+高位)/"
            "进口3121.9亿+41.8%(前值41.6%加快0.2pct, 原油进口额+74.7%拉动8.3pct)/进出口7419.1亿+34.9%; "
            "人民币计: 顺差7910.3亿元/出口2.89万亿+23.4%/进口2.1万亿+34.3%/进出口4.99万亿+27.8%; "
            "前11月: 进出口7.26万亿美元+26.2%(人民币49.8万亿+20.8%)/顺差1.16万亿美元; "
            "结构: 集成电路出口+122.1%(数量仅+2.3%, 价格驱动)/汽车出口额+52.0%/对美+40.2%/对欧盟+24.6%; "
            "⚠️实际发布12-08(海关总署), 本事件rd=12-10系模式日期, 按惯例只回填不改rd; "
            "海关总署官网primary+界面新闻/腾讯新闻/新华社多源✅"))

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

A("US_FOMC_2026-12-10", "actual", "4.25"); A("US_FOMC_2026-12-10", "status", "released")
A("US_FOMC_2026-12-10", "previous", "4.0"); A("US_FOMC_2026-12-10", "forecast", "4.25")
A("CN_TRADE_20261210", "actual", "1175.4"); A("CN_TRADE_20261210", "status", "released")
A("CN_TRADE_20261210", "previous", "1052.8")
# 历史锚点(昨日assert沿用)
A("US_GDP_2ND_20261125", "actual", "4.3"); A("US_GDP_2ND_20261125", "forecast", "3.5")
A("EU_CPI_FLASH_20261201", "actual", "3.7"); A("EU_CPI_FLASH_20261201", "forecast", "3.8")
A("US_CPI_20261110", "actual", "0.3"); A("US_CPI_20261110", "previous", "0.2")
A("US_NFP_20261204", "actual", "-0.6"); A("US_NFP_20261204", "previous", "16.5")
A("US_UNEMPLOYMENT_20261204", "actual", "4.0")
A("US_PPI_20261015", "actual", "1.3")
A("EU_CPI_FLASH_20261104", "actual", "0.3")
A("US_GDP_FINAL_20260930", "actual", "5.6")
A("CN_CPI_20261209", "actual", "0.6"); A("CN_PPI_20261209", "actual", "5.3")
A("CN_TRADE_20261110", "actual", "1052.8")

# 全量复核: 白名单外不得有任何 MOD
head2 = json.loads(subprocess.check_output(["git", "show", "HEAD:data/calendar.json"], encoding="utf-8"))
h2 = {e["id"]: e for e in head2["events"]}
resid = [i for i, e in chk.items() if i in h2 and i not in WHITELIST and e != h2[i]]
if resid:
    errs.append(f"残留MOD: {resid}")

if errs:
    print("ASSERT FAIL:", "\n".join(errs)); sys.exit(1)
print(f"OK: restored={restored}, backfilled=2 (FOMC 4.00-4.25%/CN_TRADE 顺差1175.4亿), asserts pass")
