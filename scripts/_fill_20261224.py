#!/usr/bin/env python3
"""2026-12-24 回填：12-23 晚美盘 6 项（PCE/核心PCE/GDP终值/耐用品/新屋/初请）+ 新屋 12-25 幽灵标注"""
import json, os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'calendar.json')
data = json.load(open(P, encoding='utf-8'))
events = data['events'] if isinstance(data, dict) else data
ev = {e['id']: e for e in events}

def _num(v):
    if v is None: return None
    try: return float(v)
    except (TypeError, ValueError): return v  # 历史字符串数值兼容

FILLS = [
    # (id, actual, forecast, previous, status, notes_append)
    ("US_PCE_20261223", 3.8, None, None, "released",
     "【2026-12-24回填】11月PCE同比 actual=3.8（预期3.7 miss⚠️超预期；环比+0.1% vs fc 0.0%超预期；10月3.8上修至3.9，previous保留原报3.8口径）；个人收入+0.3%/名义消费+0.4%/实际消费+0.3%/储蓄率4.2%。市场：CME 2027年1月加息25bp概率85%、3月再加息概率>50%（12-9加息后首份PCE，紧缩叙事强化，12-9已加息至4.00-4.25%）。BEA官方(Personal Income and Outlays Nov 2026)+新华英文+央视财经+新华财经cnfin+大河财立方 5源✅（妙想/tdx MCP未暴露，官方+多源替代双源）"),
    ("US_PCE_CORE_20261223", 3.4, None, None, "released",
     "【2026-12-24回填】11月核心PCE同比 actual=3.4（预期3.3 miss⚠️，前值3.3，创2023-11以来新高=三年新高；环比+0.2%符合预期、低于前值0.3%=能源回落放缓月度涨价但同比仍抬）。⚠️央视财经稿称3.4\"符合预期\"口径分歧（新华英文/上证报/智通均3.4 vs 预期3.3 miss，采信后者）。能源回落未传导=企业捂价（FHN Financial：夏季墨西哥湾停火U型反转后企业推迟降价直至成本确定性回落）。BEA官方+新华英文+上证报+智通 4源✅"),
    ("US_GDP_FINAL_20261223", 4.3, None, None, "released",
     "【2026-12-24回填】Q3 GDP终值年化季率 actual=4.3 ✅fc命中（与二估持平，较Q2 2.2明显加快；初值3.4→二估4.3→终值4.3）；投资/出口上修抵消消费下修、进口下修。同窗口：Q3核心PCE季率终值2.6%（上修0.1）/PCE价格指数2.2%（上修0.1）/国内购买价格指数2.8%（上修0.1）/实际最终私人国内销售5.5%（下修0.3）；企业利润+2009亿（下修52亿）。经济韧性+通胀顽固=CME 1月加息85%。BEA官方(GDP Third Estimate)+新华CRI+上证报 3源✅"),
    ("US_DURABLE_GOODS_20261223", -1.6, None, None, "released",
     "【2026-12-24回填】11月耐用品订单初值环比 actual=-1.6%（预期-0.5~-0.6大miss⚠️，五连增终结，总额3406亿-57亿；10月0.2下修0.1，previous保留原报0.2口径）；运输设备-4.3%（-51亿占降幅~90%，近4月3降）；剔运输-0.2%/剔国防-2.1%（国防为主要支撑）；核心资本品订单(非国防剔飞机)-1.5%至880亿=9月以来最低（5-10月连增终结，同比仍+14.1%）；发货-0.2%/未交付+0.5%=在手需求未减。总降幅主体系飞机订单波动，企业设备订单单月转负更值得关注但尚不足以判断资本开支趋势逆转。Census官方+智通+DowJones/Morningstar+新华财经+investinglive 5源✅"),
    ("US_NEW_HOME_SALES_20261223", 56.2, None, None, "released",
     "【2026-12-24回填】11月新屋销售年化 actual=56.2万套（预期65.5大miss⚠️=56.2万套远逊预期；10月70.1下修至63.2，previous保留原报70.1口径）；高房贷利率（7.32%）压制，10月+14.2%跳升后大幅回落。Census（新华财经引商务部+cnfin 2源✅，当月值非CLI覆盖惯例）"),
    ("US_JOBLESS_CLAIMS_20261223", 18.1, 18.8, None, "released",
     "【2026-12-24回填】初请(至12-19当周)actual=18.1万，与前值18.1持平不变（DOL官方：unchanged from previous week's unrevised level；连续2周处57年低位区=花旗提示网络攻击技术性扰动后反弹未现，圣诞周未现预期反弹）；四周均值18.45万（前值18.7降0.25万）；续请(12-12当周)165.2万降1.9万（前值下修167.1）；预期口径分歧：财联社18.8/cnfin 19（fc取18.8）。DOL官方新闻稿(20261898)+财联社+cnfin/新华财经+大河财立方 4源✅"),
]

ok = 0
for eid, actual, fc, prev, status, note in FILLS:
    e = ev.get(eid)
    assert e is not None, f"missing {eid}"
    assert e.get('status') != 'released', f"{eid} already released"
    old_actual = e.get('actual')
    if old_actual is not None:
        assert False, f"{eid} has actual={old_actual}"
    e['actual'] = _num(actual)
    if fc is not None and e.get('forecast') in (None, ''):
        e['forecast'] = _num(fc)
    if prev is not None and e.get('previous') in (None, ''):
        e['previous'] = _num(prev)
    e['status'] = status
    e['notes'] = (e.get('notes') or '') + note
    ok += 1
    print(f"  filled {eid}: actual={e['actual']} fc={e.get('forecast')} prev={e.get('previous')} status={e['status']}")

# 新屋 12-25 幽灵标注（真实11月数据已于12-23发布）
g = ev.get('US_NEW_HOME_SALES_20261225')
if g and '幽灵' not in (g.get('notes') or ''):
    g['notes'] = (g.get('notes') or '') + "【2026-12-24幽灵标注·不采数】11月新屋销售实际已于12-23（周三）发布（US_NEW_HOME_SALES_20261223 actual=56.2万套），本条系月度模式机械生成的幽灵，且12-25圣诞全球休市无发布，以US_NEW_HOME_SALES_20261223为准 [_fill_20261224]"
    print("  ghost-annotated US_NEW_HOME_SALES_20261225")

# 回读验证
json.dump(data, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
d2 = json.load(open(P, encoding='utf-8'))
ev2 = {e['id']: e for e in (d2['events'] if isinstance(d2, dict) else d2)}
for eid, actual, *_ in FILLS:
    e = ev2[eid]
    assert e.get('actual') == actual, f"{eid} actual mismatch: {e.get('actual')}"
    assert e.get('status') == 'released', f"{eid} status"
g2 = ev2.get('US_NEW_HOME_SALES_20261225')
assert g2 and '幽灵' in (g2.get('notes') or ''), "ghost note missing"
rel = sum(1 for e in (d2['events'] if isinstance(d2, dict) else d2) if e.get('status') == 'released')
print(f"ALL OK: {len(FILLS)} fills + 1 ghost annotation verified; total events={len(d2['events']) if isinstance(d2, dict) else len(d2)}, released={rel}")
