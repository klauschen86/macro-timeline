#!/usr/bin/env python3
"""2026-12-03 批数据层回填+notes（mcp_inject 后运行）
回填 2 项（昨日/今晨发布，多源核实）：
- US_ADP_20261202            actual 7.6万 / fc 8.0 / prev 8.6   westock CLI + 新华财经/央视/证券时报 3源✅
- CN_CAIXIN_SERVICES_PMI_20261203  actual 51.4（mcp_inject 已注入数值）/ fc 修正为共识 50.6 / prev 50.8
  注: 预填 fc 52.1 系 tradays 单源偏差，市场共识 50.6（新浪快讯口径），以 50.6 为准。
最后只重生成 JS 的步骤由 run_daily.py 完成（本脚本不动 JS）。
"""
import json
import os
import sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(PROJECT, "data", "calendar.json")

cal = json.load(open(CAL, encoding="utf-8"))
idx = {e["id"]: e for e in cal["events"]}

fills = {
    "US_ADP_20261202": {
        "actual": "7.6", "forecast": "8.0", "previous": "8.6", "status": "released",
        "note": ("11月ADP就业 +7.6万（预期8.0/前值8.6，略不及预期；10月由8.6万下修至6.7万，11月实际环比多增约0.9万）。"
                 "结构: 服务业贡献约96%增量（净增7.3万，教育医疗+4.0万/休闲酒店+1.8万/金融+1.3万），"
                 "商品生产仅+0.3万（制造-0.5万）；薪酬同比中位3.2%→3.3%。"
                 "市场: 路透调查93位经济学家全部预计FOMC 12-09加息25bp至4.00%-4.25%（加息概率88.9%）。"
                 "来源: westock CLI + 新华财经+央视财经/腾讯+证券时报 4源✅；发布: 12-02 21:15 BJS（冬令时）。"),
    },
}

n_changed = 0
for eid, fields in fills.items():
    ev = idx.get(eid)
    if not ev:
        print(f"[MISS] {eid}")
        continue
    note = fields.pop("note", None)
    for k, v in fields.items():
        if ev.get(k) != v:
            ev[k] = v
            n_changed += 1
    if note:
        old = ev.get("notes") or ""
        if note[:60] not in old:
            ev["notes"] = (old + "\n" + note).strip() if old else note
            n_changed += 1

# 财新服务业PMI: 修正 forecast 为共识 50.6 + notes
ev = idx.get("CN_CAIXIN_SERVICES_PMI_20261203")
if ev:
    if ev.get("forecast") != "50.6":
        ev["forecast"] = "50.6"
        n_changed += 1
    if ev.get("actual") != "51.4" or ev.get("previous") != "50.8" or ev.get("status") != "released":
        ev["actual"], ev["previous"], ev["status"] = "51.4", "50.8", "released"
        n_changed += 1
    note = ("11月财新（RatingDog）服务业PMI 51.4（预期50.6/前值50.8，超预期0.8但扩张放缓——10月50.8为前值口径；"
            "本事件更名注: 财新服务业PMI 2026年起编制方为 RatingDog，媒体口径一致）。"
            "预填勘误: 昨批预填 fc 52.1 系 tradays 单源偏差，今日共识 50.6（新浪+同花顺 双源✅）已修正。"
            "来源: 新浪7x24+同花顺 双源✅（westock CLI 中国区无此指标，未覆盖）；发布: 12-03 09:45 BJS。")
    old = ev.get("notes") or ""
    if note[:60] not in old:
        ev["notes"] = (old + "\n" + note).strip() if old else note
        n_changed += 1

with open(CAL, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False, indent=2)

# 回读 assert
cal2 = json.load(open(CAL, encoding="utf-8"))
idx2 = {e["id"]: e for e in cal2["events"]}
assert idx2["US_ADP_20261202"]["actual"] == "7.6"
assert idx2["US_ADP_20261202"]["status"] == "released"
assert idx2["CN_CAIXIN_SERVICES_PMI_20261203"]["actual"] == "51.4"
assert idx2["CN_CAIXIN_SERVICES_PMI_20261203"]["forecast"] == "50.6"
assert idx2["CN_CAIXIN_SERVICES_PMI_20261203"]["status"] == "released"
print(f"OK: {n_changed} changes, asserts passed")
