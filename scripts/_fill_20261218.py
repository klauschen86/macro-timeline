#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-18 回填批：12-17 晚美初请 + BoE/ECB 议息 + 日历外补录 + BoJ/LPR/密歇根预填"""
import json, os, sys

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(PROJECT, "data", "calendar.json")

with open(PATH, encoding="utf-8") as f:
    d = json.load(f)
evs = d["events"] if isinstance(d, dict) else d
by_id = {e["id"]: e for e in evs}

def notes_append(e, text, marker):
    n = e.get("notes") or ""
    if marker in n or text[:15] in n:
        print(f"  [skip-dup] {e['id']}")
        return
    e["notes"] = (n + (" | " if n else "") + text)
    print(f"  [notes+] {e['id']}")

changes = []

# ============ 1. 回填 US_JOBLESS_CLAIMS_20261217 ============
e = by_id.get("US_JOBLESS_CLAIMS_20261217")
assert e is not None, "初请事件不存在"
assert e.get("actual") is None, "初请已有 actual，防重复"
assert e.get("forecast") == 19.5 and e.get("previous") == 19.3
e["actual"] = 18.1
e["status"] = "released"
notes_append(e,
    "【2026-12-18回填】至12-12当周初请18.1万（预期19.5大超✅好于、前值19.3原报保留，DOL修正至19.5）；环比-1.4万创逾57年来最低水平；四周均值续降；花旗提醒：多州失业保险系统遭网络攻击部分失业者或未及时申报、系统恢复后初请或反弹——低值部分系技术性扰动；就业强劲利好加息叙事（联储12月已加息、点阵图2027再加息2-3次）。来源：新华财经/cnfin早报+财联社(21:30)+每经/腾讯+东方财富+东方网 5源✅ [_fill_20261218]",
    "[_fill_20261218]")
changes.append("US_JOBLESS_CLAIMS_20261217")

# ============ 2. 补录 12-17 日历外 released 事件 ============
NEW = [
    dict(id="UK_BOE_20261217", country="UK", country_name="英国",
         indicator="英国央行利率决议", indicator_en="BOE Rate Decision",
         frequency=None, importance=3, release_date="2026-12-17", release_time="20:00",
         timezone="BJS", period="2026-12", source="Bank of England", source_url="",
         unit="%", actual=4.0, forecast=4.25, previous=4.0, status="released",
         notes="【2026-12-18补录·日历外】BoE 12-17年内最后一次决议意外维持4%不变（5-4微弱票数，4委员支持加息至4.25%含副行长隆巴尔代利/首席经济学家皮尔；贝利投决定性一票）——爆冷：会前市场定价加息概率约80%、路透调查多数预计加息；MPC称11月刚加息、新增证据不足以支持连续加息；声明删除'货币政策并非预设路径'、新增'最早在明年2月进一步加息也是有可能的'（下次会议2027-02-04）；下调2027年通胀峰值预期5%→4%（能源价格回落+第二轮传导证据有限），但峰值仍为2%目标两倍、能源账单预计涨26%；10月CPI 3.6%持平/核心2.8%低于预期；12月综合PMI 53.4→50.5大幅降温。市场：英镑波动，与其他主要央行紧缩步伐分歧。来源：BoE声明+新华财经/cnfin×2+中国基金报+21财经+上海证券报 5源✅ [_fill_20261218]"),
    dict(id="EU_ECB_20261217", country="EU", country_name="欧元区",
         indicator="欧洲央行利率决议（存款机制利率）", indicator_en="ECB Interest Rate Decision",
         frequency="月度（不定期）", importance=3, release_date="2026-12-17", release_time="21:15",
         timezone="BJS", period="2026-12", source="欧洲央行 ECB", source_url="",
         unit="%", actual="2.75%", forecast="2.75%", previous="2.50%", status="released",
         notes="【2026-12-18补录·日历外】ECB如期加息25bp：存款机制利率2.50→2.75%（2025-01来新高）、主要再融资2.90%、边际借贷3.15%，12-23生效——年内第三次加息（6月、9月后，累计75bp）；73位经济学家调查全数预计本次加息、市场完全定价；声明：始于3月的能源冲击比预想更持久、将带来更强通胀压力，加息以遏制传导；同步大幅上调预测：2026/2027通胀均3.1%（2027由2.5%大幅上调）、2028年2.3%、2029年才回落至2.0%；核心2027年2.8%（9月预测2.6%）；2026增长0.9%→1.1%（AI投资+国防基建）、2027年1.4%；重申逐次会议决定、未给路径指引；交易员押注明年仍有一次加息（3月窗口，38/73经济学家），财联社：拉加德任内加息大概率已结束（领导层面临更迭）；决议后德2Y收益率+7.7bp至3.000%、欧元冲高回落。背景：11月CPI终值3.7%（能源17.9%主导）、10月失业率升至6.6%。来源：ECB官网声明+新华社+新华财经/cnfin×2+财联社+腾讯/一财 5源✅ [_fill_20261218]"),
    dict(id="US_HOUSING_STARTS_20261217", country="US", country_name="美国",
         indicator="新屋开工（年化）", indicator_en="Housing Starts",
         frequency=None, importance=2, release_date="2026-12-17", release_time="21:30",
         timezone="BJS", period="2026-11", source="U.S. Census Bureau", source_url="",
         unit="百万套", actual=1.191, forecast=1.25, previous=1.309, status="released",
         notes="【2026-12-18补录·日历外】11月新屋开工年化119.1万套（预期125-126万miss⚠️、环比-7.1%，五个月内第四次下降；10月原报130.9万/下修至128.2万，previous保留原报口径）；独栋78.6万套环比-6.5%创2020年来最低；多户-8.2%；南部-22.7%最弱（西部独栋-25%或与加州洪灾相关）；高利率+负担能力不足持续压制，住宅投资将继续拖累2027 GDP（亚特兰大联储GDPNow已示Q4拖累）。来源：商务部普查局+新华财经/cnfin×2+新浪/腾讯(观点网) 4源✅ [_fill_20261218]"),
    dict(id="US_BUILDING_PERMITS_20261217", country="US", country_name="美国",
         indicator="营建许可（年化）", indicator_en="Building Permits",
         frequency=None, importance=2, release_date="2026-12-17", release_time="21:30",
         timezone="BJS", period="2026-11", source="U.S. Census Bureau", source_url="",
         unit="百万套", actual=1.191, forecast=1.31, previous=1.297, status="released",
         notes="【2026-12-18补录·日历外】11月营建许可年化119.1万套（预期131万miss⚠️、环比-8.2%；10月修订后129.7万）；创2020年来最低、剔除疫情期特殊年份为2016年来最低；独栋与多户许可均萎缩——未来建设先行指标同步走弱。来源：商务部普查局+新华财经/cnfin×2+新浪/腾讯 4源✅ [_fill_20261218]"),
    dict(id="US_IMPORT_PRICES_20261217", country="US", country_name="美国",
         indicator="进口物价指数（月率）", indicator_en="Import Price Index MoM",
         frequency=None, importance=2, release_date="2026-12-17", release_time="21:30",
         timezone="BJS", period="2026-11", source="BLS", source_url="",
         unit="%", actual=0.8, forecast=-0.4, previous=1.1, status="released",
         notes="【2026-12-18补录·日历外】11月进口价格环比+0.8%（预期-0.4大幅超✅、前值+1.1），同比+9.7%创2022年中以来最大；⭐资本品价格环比+1.8%创1989年有记录以来最大单月涨幅——计算机/半导体/通信设备主导=AI基建进口通胀新变量（与11月PPI电子元器件+12.3%互证）；进口食品+1.5%创2024年底来最大；出口价格环比-0.7%（预期-0.8、前值1.1修正1.3）、同比+11.9%四年多最大。来源：BLS+新华财经/证券时报+彭博/Yahoo+格隆汇 4源✅ [_fill_20261218]"),
    dict(id="US_PHILLY_FED_20261217", country="US", country_name="美国",
         indicator="费城联储制造业指数", indicator_en="Philly Fed Manufacturing Index",
         frequency=None, importance=2, release_date="2026-12-17", release_time="21:30",
         timezone="BJS", period="2026-12", source="Philadelphia Fed", source_url="",
         unit="指数", actual=2.3, forecast=12, previous=6.3, status="released",
         notes="【2026-12-18补录·日历外】12月费城联储制造业指数2.3（预期12大幅miss⚠️、11月6.3）——扩张动能显著放缓，与S&P PMI制造业十个月新低、工业产出连续两月收缩互证'硬数据走弱'。来源：费城联储+新华财经/cnfin 2源✅ [_fill_20261218]"),
    dict(id="US_PENDING_HOME_SALES_20261217", country="US", country_name="美国",
         indicator="成屋签约销售指数", indicator_en="Pending Home Sales Index",
         frequency="月度", importance=3, release_date="2026-12-17", release_time="23:00",
         timezone="BJS", period="2026-11", source="NAR", source_url="",
         unit="", actual=62.7, forecast=None, previous=63.1, status="released",
         notes="【2026-12-18补录·日历外】11月成屋签约销售指数62.7（环比-0.6%不及预期'基本持平'⚠️；previous=63.1系由环比-0.6%反推待核；10月值未单独核实）；创2001年有记录以来最低；南部-2%创历史新低、中西部2010年来最低，东北部/西部回暖；NAR Yun：负担能力为最大障碍+近期股市下跌财富缩水削弱购买力；与11月成屋销售史上第二低、12月建筑商信心24点（15年最低）互证楼市全面冻结。来源：NAR+新华财经/cnfin 2源✅ [_fill_20261218]"),
    dict(id="DE_IFO_20261217", country="DE", country_name="德国",
         indicator="IFO商业景气指数", indicator_en="Ifo Business Climate Index",
         frequency=None, importance=2, release_date="2026-12-17", release_time="17:00",
         timezone="BJS", period="2026-12", source="Ifo Institute", source_url="",
         unit="指数", actual=90.7, forecast=90.8, previous=90.6, status="released",
         notes="【2026-12-18补录·日历外】12月IFO商业景气指数90.7（前值90.6微升，创2023年5月来最高；预期口径分歧：观点网90.8未达⚠️/Reuters'符合预期90.7'）；现况89.9（前值89.4改善超预期）；预期指数91.5（预期92不及⚠️，前值下修至91.8，五连升中断）；分行业：服务业改善、制造/贸易/建筑走弱；Ifo本周一下调德国增长预测（2026年1.2%/2027年1.1%，因能源价格拖累）；Fuest：复苏温和。来源：Ifo+路透/Euronext+彭博+TE+观点网/腾讯 5源✅ [_fill_20261218]"),
    dict(id="EU_CPI_FINAL_20261217", country="EU", country_name="欧元区",
         indicator="CPI 终值（同比）", indicator_en="Euro Area CPI Final YoY",
         frequency="月度", importance=2, release_date="2026-12-17", release_time="18:00",
         timezone="BJS", period="2026-11", source="Eurostat", source_url="",
         unit="%", actual=3.7, forecast=3.7, previous=4.0, status="released",
         notes="【2026-12-18补录·日历外】11月CPI终值3.7%与初值一致（10月4.0%，回落主因能源涨幅17.9%收窄、能源贡献1.89→1.63pp）；核心2.4%与初值一致（10月2.6%）；服务3.1%/非能源工业品1.1%均与初值一致；食品烟酒1.6%（较初值下修0.1）；环比-0.6%符合预期；国别：德2.7/法3.1（下修0.1）/意5.6/西4.1（4.9→4.1回落最大）。同日欧央行加息至2.75%并上调2027通胀预期至3.1%。来源：Eurostat官方+新华财经/cnfin+央视/腾讯 4源✅ [_fill_20261218]"),
    dict(id="AU_UNEMPLOYMENT_20261217", country="AU", country_name="澳大利亚",
         indicator="失业率", indicator_en="Unemployment Rate",
         frequency="月度", importance=2, release_date="2026-12-17", release_time="08:30",
         timezone="BJS", period="2026-11", source="澳大利亚统计局 ABS", source_url="",
         unit="%", actual=4.8, forecast=None, previous=4.9, status="released",
         notes="【2026-12-18补录·日历外】11月失业率4.9%→4.8%（经季节调整，ABS 12-17公布）。来源：ABS+新华财经/cnfin早报 2源✅ [_fill_20261218]"),
]
for nd in NEW:
    assert nd["id"] not in by_id, f"{nd['id']} 已存在，防重复"
    evs.append(nd)
    by_id[nd["id"]] = nd
    changes.append(nd["id"] + "(新增)")

# ============ 3. 预填 pending 事件 ============
# 3a. BoJ 今日决议（午间公布，留待明日回填）
nd = dict(id="JP_BOJ_20261218", country="JP", country_name="日本",
          indicator="日本央行利率决议", indicator_en="BOJ Rate Decision",
          frequency=None, importance=3, release_date="2026-12-18", release_time="午间",
          timezone="BJS", period="2026-12", source="Bank of Japan", source_url="",
          unit="%", actual=None, forecast=1.5, previous=1.25, status="pending",
          notes="【2026-12-18预填】BoJ今日（周五）公布年内最后一次决议，市场基本消化加息25bp至1.5%预期（OIS隐含概率97-99%）——31年高位/1995年来最高、年内第三次（1989年来首次年内三次加息，6月、9月后）；焦点转植田和男记者会对2027加息节奏表态：OIS已完全计入2027-06前再加息25bp、彭博调查约3/4经济学家预计3月再加息、加息终点中值预测升至2%；12月短观大型制造业景气27创1991年来新高；11月核心CPI 2.6%一年最大涨幅超2%目标；日央行或保留'金融环境宽松'判断；日元161.6逼近干预敏感区、约八成经济学家预计仍有至少一票反对；9月JP_BOJ_20260918 actual=1.25。发布后以BoJ官方+多源回填 [_fill_20261218]")
assert nd["id"] not in by_id
evs.append(nd); by_id[nd["id"]] = nd
changes.append("JP_BOJ_20261218(预填新增)")

# 3b. 密歇根 12月终值（今晚 23:00 BJS）
nd = dict(id="US_MICHIGAN_SENTIMENT_20261218", country="US", country_name="美国",
          indicator="密歇根大学消费者信心指数（12月终值）", indicator_en="UMich Consumer Sentiment Final",
          frequency="月度", importance=2, release_date="2026-12-18", release_time="23:00",
          timezone="BJS", period="2026-12", source="University of Michigan", source_url="",
          unit="指数", actual=None, forecast=None, previous=55.7, status="pending",
          notes="【2026-12-18预填】今晚23:00 BJS公布12月终值；12月初值55.7（11月终值51.5，显著高于预期53.2，创10个月新高；1年通胀预期3.7→3.5%为2月来最低、5年3.3→3.2%持平2024年来最低）——华尔街见闻+新浪单一批次多源待终值日核实；前值口径=初值55.7（终值惯例常上修：11月初值→终值51.5、10月初值46.3→终值48.1）；焦点：通胀预期是否进一步回落=检验'通胀心理脱锚'近端窗口。发布后以UMich官方+多源回填 [_fill_20261218]")
assert nd["id"] not in by_id
evs.append(nd); by_id[nd["id"]] = nd
changes.append("US_MICHIGAN_SENTIMENT_20261218(预填新增)")

# 3c. LPR 12-20 预填 ×2
for lid, val, ind, ind_en in [
    ("CN_LPR_1Y_20261220", 3.0, "贷款市场报价利率 LPR（1年期）", "Loan Prime Rate 1Y"),
    ("CN_LPR_5Y_20261220", 3.5, "贷款市场报价利率 LPR（5年期以上）", "Loan Prime Rate 5Y+"),
]:
    e = by_id.get(lid)
    assert e is not None, f"{lid} 不存在"
    assert e.get("actual") is None and e.get("forecast") is None, f"{lid} 已有值，防重复"
    e["forecast"] = val
    e["previous"] = val
    notes_append(e,
        f"【2026-12-18预填】12-20（周日）09:00公布12月LPR，预期持平{val}%（预填推断⚠️：日历内8/20-11/20连续4期actual均{val}%不变+政策利率无变动信号，无2026年12月当日独立共识稿；发布后以央行授权全国银行间同业拆借中心公告回填） [_fill_20261218]",
        "[_fill_20261218]")
    changes.append(lid + "(预填)")

# ============ 回读 assert ============
with open(PATH, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
with open(PATH, encoding="utf-8") as f:
    d2 = json.load(f)
evs2 = d2["events"] if isinstance(d2, dict) else d2
by2 = {e["id"]: e for e in evs2}
ok = []
for cid in changes:
    base = cid.replace("(新增)", "").replace("(预填新增)", "").replace("(预填)", "")
    e = by2.get(base)
    assert e is not None, f"{base} 回读丢失"
    ok.append(f"{base}: actual={e.get('actual')} fc={e.get('forecast')} prev={e.get('previous')} status={e.get('status')}")
rel = sum(1 for e in evs2 if e.get("status") == "released")
print("ALL OK |", len(evs2), "events | Released", rel)
print("\n".join(ok))
