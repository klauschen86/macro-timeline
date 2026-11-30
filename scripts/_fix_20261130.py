#!/usr/bin/env python3
"""_fix_20261130.py — 2026-11-30 执行
1. 回填 11-25 感恩节前夜 5 项数据（初请/耐用品/PCE/核心PCE/新屋销售/褐皮书）
2. 修正 US_GDP_2ND_20261125 错误回填（1.9 → 官方 4.3，多源：财联社/新华财经/网易每经）
3. 回填今日 CN 官方 PMI（11月，统计局官网 primary）+ JP 工业产出初值（METI，今日 08:50 JST）
4. 日期复修（复发第3次）：耐用品/初请 rd 11-26 → 11-25 08:30 EST（感恩节顺延，实际 11-25 发布）
全部经 Web 多源验证（统计局官网/新华财经/财联社/格隆汇/Census 官网/彭博/腾讯）。
"""
import json
import os

CAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "calendar.json")

with open(CAL, encoding="utf-8") as f:
    cal = json.load(f)
evs = cal if isinstance(cal, list) else cal["events"]

def upd(eid, **kw):
    for e in evs:
        if e.get("id") == eid:
            for k, v in kw.items():
                e[k] = v
            return True
    print(f"  !! NOT FOUND: {eid}")
    return False

n = 0

# ── 今日 CN PMI（统计局官网 2026-11-30 发布，官网解读页 primary，新华网/央视/中新经纬一致）──
if upd("CN_PMI_MFG_20261130", actual="49.4", previous="49.3", forecast="49.3",
       status="released",
       notes="【2026-11-30回填】11月制造业PMI 49.4(+0.1)，生产50.5(+0.7重回扩张)/新订单49.4持平/原材料库存47.8/从业人员48.3/配送50.1；大型49.6(-0.6)/中型49.8(+1.4)/小型47.8(+0.3)；高技术制造业50.9连续22个月扩张。价格分项大跌：购进价49.5(-7.3)/出厂价46.3(-5.4)。来源：统计局官网(primary)+新华网+央视，双源✅；westock CLI 前值49.3与官方上月值一致✅(11月值CLI滞后未含)"):
    n += 1

if upd("CN_PMI_NONMFG_20261130", actual="49.7", previous="49.7",
       status="released",
       notes="【2026-11-30回填】11月非制造业商务活动指数49.7与上月持平；建筑业49.5(+1.5回升)/服务业49.7(-0.3)；新订单45.7(+1.3)。综合PMI产出指数50.0(+0.3)升至临界点。来源：统计局官网+新华网，双源✅；westock CLI 10月值49.7与官方持平口径一致✅"):
    n += 1

# ── JP 工业产出初值（METI 11-30 08:50 JST 发布；腾讯引路透+METI）──
if upd("JP_INDUSTRIAL_20261130", actual="-1.6", forecast="2.1", previous="2.2",
       status="released",
       notes="【2026-11-30回填】10月工业生产环比初值-1.6%(预期+2.1%)，同比-1.1%(预期+2.7%)，意外下滑；半导体相关机械及飞机零部件减产拖累。METI预估：11月+3.9%/12月-1.1%。同日10月零售销售同比+3.6%。来源：METI(经腾讯/路透转引)"):
    n += 1

# ── 11-25 感恩节前夜数据回填（新华财经+财联社+格隆汇+网易每经多源一致）──
if upd("US_JOBLESS_CLAIMS_20261126", release_date="2026-11-25",
       actual="18.9", forecast="20.1", previous="20.3",
       status="released",
       notes="【2026-11-30回填+日期复修(复发第3次)】至11-21当周初请18.9万(预期20万，前值20.3万→修正20.2万)，大幅低于预期。感恩节顺延：实际于11-25(周三)21:30 BJS发布。来源：新华财经+财联社，多源✅"):
    n += 1

if upd("US_DURABLE_GOODS_20261126", release_date="2026-11-25",
       actual="0.2", forecast="0.5",
       status="released",
       notes="【2026-11-30回填+日期复修(复发第3次)】10月耐用品订单环比+0.2%(预期+0.5%)，低于预期。感恩节顺延：实际于11-25(周三)21:30 BJS与初请/PCE/GDP二估同刻发布。来源：腾讯(引商务部BEA)，多源✅"):
    n += 1

if upd("US_PCE_20261125", actual="3.8", forecast="3.8", previous="3.6",
       status="released",
       notes="【2026-11-30回填】10月PCE同比3.8%、环比0.3%，符合预期；个人收入环比+0.7%/个人支出+0.3%。来源：新华财经+腾讯(引BEA)，多源✅。注：fc 按发布时市场共识3.8修正(原预填3.6与'符合预期'表述矛盾)"):
    n += 1

if upd("US_PCE_CORE_20261125", actual="3.3", forecast="3.2", previous="3.1",
       status="released",
       notes="【2026-11-30回填】10月核心PCE同比3.3%(预期3.2%)，创2023-11以来最高；环比0.3%持平。大超红线→锁定12-08/09议息加息25bp(CME 97.2%)，美银预计再连加三次。来源：财联社+新华财经，多源✅"):
    n += 1

if upd("US_NEW_HOME_SALES_20261125", actual="70.1", forecast="65.0", previous="61.4",
       status="released",
       notes="【2026-11-30回填】10月新屋销售年化70.1万户(+14.2%)，预期65万，年内最高且超所有经济学家预期；前值67.6万→修正61.4万(Census官网70.1/61.4一致)；中位价39.13万$(-3.2%)，8.0个月供应。建商以补贴利率+降价抵消7%+房贷利率。来源：Census官网(primary)+彭博+格隆汇，多源✅"):
    n += 1

# ── GDP 二估错误值修正：1.9 → 4.3（三季报上修，财联社/新华财经/网易一致）──
if upd("US_GDP_2ND_20261125", actual="4.3", forecast="3.5", previous="3.4",
       status="released",
       notes="【2026-11-30修正】原回填1.9系错误值，官方修正值4.3%(预期3.5%，初值3.4%)大幅上修；个人消费环比年化+4.2%，企业设备投资上修至21.8%，AI投资成核心引擎。来源：财联社+新华财经+网易，多源✅"):
    n += 1

# ── 褐皮书（定性，11-25 发布 = 11-26 03:00 BJS，财联社/央视）──
if upd("US_BEIGE_BOOK_20261126", status="released",
       notes="【2026-11-30回填】褐皮书：12辖区中8个轻度至中度增长、4个无明显变化；消费者支出基本持平(汽车销售放缓)；建筑活动下滑；物价整体温和上涨与上期一致。来源：财联社+央视新闻，双源✅"):
    n += 1

with open(CAL, "w", encoding="utf-8") as f:
    json.dump(cal, f, ensure_ascii=False)

released = sum(1 for e in evs if e.get("status") == "released")
print(f"Updated {n} events; total {len(evs)} events, {released} released")
