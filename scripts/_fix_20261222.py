# -*- coding: utf-8 -*-
"""_fix_20261222.py — 2026-12-22 批：幽灵根治×4 + 补录 4 项 + 预填
1. EU_PMI_*_FLASH_20261223 → 20261216（圣诞周提前发布，12-16 17:00 BJS 已发布，回填 actual）
2. US_DURABLE_GOODS_20261228 → 20261223（BEA 日程 12-23，预填 fc/prev）
3. 新增 US_CB_CONSUMER_CONFIDENCE_20261222（今晚 23:00，日历无月度模式）
4. 新增 US_PCE/US_PCE_CORE/US_GDP_FINAL_20261223 + 预填
5. US_JOBLESS_CLAIMS_20261224 预填 prev + 圣诞周日期分歧标注
幂等：已处理则跳过。回读 assert 全过。
"""
import json, io

PATH = 'data/calendar.json'

def load():
    with io.open(PATH, encoding='utf-8') as f:
        return json.load(f)

def save(cal):
    with io.open(PATH, 'w', encoding='utf-8') as f:
        json.dump(cal, f, ensure_ascii=False, indent=2)

def find(cal, eid):
    for e in cal['events']:
        if e.get('id') == eid:
            return e
    return None

TAG = '[_fix_20261222]'

def append_notes(e, text):
    n = e.get('notes') or ''
    if TAG in n:
        return False
    e['notes'] = (n + ' ' + text).strip() if n else text
    return True

EU_MFG_NOTES = (
    "【2026-12-22幽灵根治+回填】⭐12月制造业PMI初值已于12-16（周三）17:00 BJS发布=52.1（预期52.9 miss⚠️，"
    "前值53.0=11月终值，创5个月新低）；法国持续低迷+德国增长放缓拖累；原模式12-23系幽灵——圣诞周S&P惯例提前，"
    "同日美国PMI初值亦12-16发布互证（US_PMI_FLASH_20261216已录）。period由2026-11修正为2026-12；"
    "release_time 10:00系模式重置bug、根治为17:00（冬令时，每次regen或回滚，notes层留痕）。"
    "来源: 格隆汇12-16 17:00快讯+mofcom驻波黑使馆经商处(12-17稿)+新浪/国开债市周报 3源 ✅ [_fix_20261222]"
)
EU_SVC_NOTES = (
    "【2026-12-22幽灵根治+回填】⭐12月服务业PMI初值已于12-16 17:00 BJS发布=50.9（预期51.5 miss⚠️，"
    "前值51.4=11月终值，创6个月新低）；较高利率对服务业影响显现（金融/房地产尤甚）。"
    "原模式12-23系幽灵（圣诞提前发布根治，见制造业条目）。来源: 格隆汇+mofcom+新浪 3源 ✅ [_fix_20261222]"
)
EU_COMP_NOTES = (
    "【2026-12-22幽灵根治+回填】⭐12月综合PMI初值已于12-16 17:00 BJS发布=51.3（预期52 miss⚠️，"
    "前值51.9=11月终值，创6个月新低）；新订单增速3个月最高+就业3个月来首增为亮点，销售价格涨幅连续3个月收窄"
    "（逼近ECB 2%目标）；S&P预计Q4欧元区GDP仅+0.2%；Williamson：产出增速6月来最低、经济或在新年初重新加快。"
    "原模式12-23系幽灵（圣诞提前发布根治）。来源: 格隆汇+mofcom+新浪 3源 ✅ [_fix_20261222]"
)
DURABLE_NOTES = (
    "【2026-12-22日期根治+预填】⭐11月耐用品订单初值实际12-23（周三）21:30 BJS发布（BEA日程，"
    "Yahoo财经下周備忘+同花顺CBCX周度前瞻+fxblue+heygotrade/TE 4源✅），原模式12-28错位根治"
    "（DATE_OVERRIDES已加）。预填fc=-0.5/prev=0.2（10月actual=0.2咬合✅，Yahoo備忘与TE双源fc一致）。"
    "同窗口：个人收支/新屋销售/Q3 GDP终值（均12-23） [_fix_20261222]"
)
CB_NOTES = (
    "【2026-12-22补录·日历外】今晚23:00 BJS发布12月谘商会消费者信心（世界大型企业联合会，"
    "jajx汇通周历+futunn一周前瞻+CBCX 3源✅；日历无月度模式、11-24发布亦从未入账）。"
    "prev=103.3=11月actual（vtv引Conference Board+TechPulse引CNBC·ABC+南华基金周报+至美通4源✅："
    "单月+11.4点创2025年1月来最高、就业'充足-难找'差值+12.4pct、中期选举后事件性溢价——12月数据为验证窗口；"
    "⚠️11-20批曾记10月=91.7，11月发布引前值91.9=10月修正值口径）。fc=101.6（汇通周历/CBCX，预期回落；"
    "与密歇根12月终值56.4连续回升形成反差观察点） [_fix_20261222]"
)
PCE_NOTES = (
    "【2026-12-22补录·日历外+预填】⭐11月PCE 12-23（周三）21:30 BJS发布（BEA官方日程，"
    "stocknews.ai日程表+Cleveland Fed nowcast+fxblue+CBCX 4源✅；日历无12月模式事件）。"
    "同比fc=3.7/prev=3.8（stocknews.ai 3.7+Cleveland nowcast 3.70双源✅；investing引路透'加速至3.4'口径分歧⚠️）；"
    "环比fc 0.0-0.1（TE 0.0，油价回落主导）。美联储12-9加息后首份PCE、2027加息定价核心窗口 [_fix_20261222]"
)
PCE_CORE_NOTES = (
    "【2026-12-22补录·日历外+预填】⭐11月核心PCE同比fc=3.3/prev=3.3（持平，stocknews.ai+fxblue 3.3-3.4；"
    "heygotrade引CNBC 3.2口径分歧⚠️）；环比fc=0.2放缓（TE+CBCX：连续三月0.3后预期0.2；大行区间0.20-0.26）。"
    "美联储最看重通胀指标——若核心环比如预期放缓则缓加息叙事增强，超预期则强化1月加息押注 [_fix_20261222]"
)
GDPF_NOTES = (
    "【2026-12-22补录·日历外+预填】⭐Q3 GDP终值12-23 21:30 BJS（investing+Yahoo備忘+CBCX+fxblue 4源✅）。"
    "fc=4.3/prev=4.3（二估4.3系11-25官方修正值、较初值3.4大幅上修——南华周报：个人消费+4.2%/非住宅固投+16.1%"
    "（设备+21.8%，AI与基建主推））；同窗口Q3核心PCE季率终值fc 2.5/平减指数终值1.9（Yahoo備忘）。"
    "增长强劲+通胀粘性=鹰派组合，与11月PCE同批发布 [_fix_20261222]"
)
CLAIMS_NOTES = (
    "【2026-12-22预填+日期分歧标注】prev=18.1（至12-18当周actual咬合✅）。⭐圣诞周发布日多源分歧："
    "TE/heygotrade报12-23与PCE同批提前一天、investing提示日历feed同时出现12-23/12-24（holiday quirk）、"
    "fxblue报12-24 21:30 BJS——晨间以DOL官方为准核实后修正日期或回填；上周18.1万创逾57年低位（⚠️花旗："
    "多州失业保险系统遭网络攻击致低值含技术性扰动，恢复后或反弹） [_fix_20261222]"
)
NHS_NOTES = (
    "【2026-12-22补录·日历外+预填】⭐11月新屋销售12-23 22:00 BJS（Census，Yahoo備忘+investing+CBCX 3源✅）。"
    "fc=65.5万套/prev=70.1万套（Yahoo備忘+investing 701K prior咬合✅；TE预期环比-5.8%方向一致）——"
    "高房贷利率（7.32%）压制，10月+14.2%跳升后回落 [_fix_20261222]"
)

def eu_rename(cal, old_id, new_id, actual, fc, prev, notes):
    e = find(cal, old_id)
    if e is None:
        e2 = find(cal, new_id)
        assert e2 is not None and TAG in (e2.get('notes') or ''), f'{old_id} neither found nor already done'
        return False
    e['id'] = new_id
    e['release_date'] = '2026-12-16'
    e['release_time'] = '17:00'
    e['period'] = '2026-12'
    e['actual'] = actual
    e['forecast'] = fc
    e['previous'] = prev
    e['status'] = 'released'
    append_notes(e, notes)
    return True

def new_event(eid, country, cname, indicator, indicator_en, rdate, rtime, period,
              source, fc, prev, notes, importance=2):
    return {
        "id": eid, "country": country, "country_name": cname,
        "indicator": indicator, "indicator_en": indicator_en,
        "frequency": "月度", "importance": importance,
        "release_date": rdate, "release_time": rtime, "timezone": "BJS",
        "period": period, "source": source, "unit": "",
        "actual": None, "forecast": fc, "previous": prev,
        "status": "upcoming", "notes": notes,
    }

def main():
    cal = load()
    changed = []

    # 1) EU PMI ×3 幽灵改名+回填
    if eu_rename(cal, 'EU_PMI_MFG_FLASH_20261223', 'EU_PMI_MFG_FLASH_20261216', 52.1, 52.9, 53.0, EU_MFG_NOTES):
        changed.append('EU_PMI_MFG_FLASH_20261223→20261216 actual=52.1')
    if eu_rename(cal, 'EU_PMI_SVC_FLASH_20261223', 'EU_PMI_SVC_FLASH_20261216', 50.9, 51.5, 51.4, EU_SVC_NOTES):
        changed.append('EU_PMI_SVC_FLASH_20261223→20261216 actual=50.9')
    if eu_rename(cal, 'EU_PMI_COMPOSITE_FLASH_20261223', 'EU_PMI_COMPOSITE_FLASH_20261216', 51.3, 52.0, 51.9, EU_COMP_NOTES):
        changed.append('EU_PMI_COMPOSITE_FLASH_20261223→20261216 actual=51.3')

    # 2) 耐用品 12-28→12-23 + 预填
    e = find(cal, 'US_DURABLE_GOODS_20261228')
    if e is not None:
        e['id'] = 'US_DURABLE_GOODS_20261223'
        e['release_date'] = '2026-12-23'
        if e.get('forecast') is None:
            e['forecast'] = -0.5
        if e.get('previous') is None:
            e['previous'] = 0.2
        append_notes(e, DURABLE_NOTES)
        changed.append('US_DURABLE_GOODS_20261228→20261223 fc=-0.5/prev=0.2')
    else:
        e2 = find(cal, 'US_DURABLE_GOODS_20261223')
        assert e2 is not None and TAG in (e2.get('notes') or ''), 'US_DURABLE_GOODS_20261228 not found'
        assert e2.get('forecast') == -0.5 and e2.get('previous') == 0.2, 'durable prefill polluted'

    # 3) 新增 4 项
    if find(cal, 'US_CB_CONSUMER_CONFIDENCE_20261222') is None:
        cal['events'].append(new_event(
            'US_CB_CONSUMER_CONFIDENCE_20261222', 'US', '美国', '谘商会消费者信心指数',
            'US Conference Board Consumer Confidence', '2026-12-22', '23:00', '2026-12',
            '世界大型企业联合会(Conference Board)', 101.6, 103.3, CB_NOTES))
        changed.append('+US_CB_CONSUMER_CONFIDENCE_20261222 fc=101.6/prev=103.3')
    if find(cal, 'US_PCE_20261223') is None:
        cal['events'].append(new_event(
            'US_PCE_20261223', 'US', '美国', 'PCE物价指数（同比）',
            'US PCE Price Index y/y', '2026-12-23', '21:30', '2026-11',
            '美国经济分析局(BEA)', 3.7, 3.8, PCE_NOTES))
        changed.append('+US_PCE_20261223 fc=3.7/prev=3.8')
    if find(cal, 'US_PCE_CORE_20261223') is None:
        cal['events'].append(new_event(
            'US_PCE_CORE_20261223', 'US', '美国', '核心PCE物价指数（同比）',
            'US Core PCE Price Index y/y', '2026-12-23', '21:30', '2026-11',
            '美国经济分析局(BEA)', 3.3, 3.3, PCE_CORE_NOTES))
        changed.append('+US_PCE_CORE_20261223 fc=3.3/prev=3.3')
    if find(cal, 'US_GDP_FINAL_20261223') is None:
        cal['events'].append(new_event(
            'US_GDP_FINAL_20261223', 'US', '美国', 'GDP终值（年化环比）',
            'US Q3 GDP Final Estimate', '2026-12-23', '21:30', '2026-Q3',
            '美国经济分析局(BEA)', 4.3, 4.3, GDPF_NOTES))
        changed.append('+US_GDP_FINAL_20261223 fc=4.3/prev=4.3')
    if find(cal, 'US_NEW_HOME_SALES_20261223') is None:
        cal['events'].append(new_event(
            'US_NEW_HOME_SALES_20261223', 'US', '美国', '新屋销售（年化总数）',
            'US New Home Sales', '2026-12-23', '22:00', '2026-11',
            '美国普查局(Census)', 65.5, 70.1, NHS_NOTES, importance=2))
        changed.append('+US_NEW_HOME_SALES_20261223 fc=65.5/prev=70.1')

    # 4) 初请预填 prev + 日期分歧标注
    e = find(cal, 'US_JOBLESS_CLAIMS_20261224')
    assert e is not None, 'US_JOBLESS_CLAIMS_20261224 not found'
    if e.get('previous') is None:
        e['previous'] = 18.1
        append_notes(e, CLAIMS_NOTES)
        changed.append('US_JOBLESS_CLAIMS_20261224 prev=18.1')

    save(cal)

    # read-back assert
    cal2 = load()
    for eid, a, fc, pv in [
        ('EU_PMI_MFG_FLASH_20261216', 52.1, 52.9, 53.0),
        ('EU_PMI_SVC_FLASH_20261216', 50.9, 51.5, 51.4),
        ('EU_PMI_COMPOSITE_FLASH_20261216', 51.3, 52.0, 51.9),
    ]:
        x = find(cal2, eid)
        assert x is not None and x['actual'] == a and x['forecast'] == fc and x['previous'] == pv \
            and x['status'] == 'released' and x['release_date'] == '2026-12-16' \
            and x['period'] == '2026-12' and TAG in x['notes'], f'{eid} read-back failed'
        assert find(cal2, eid.replace('20261216', '20261223')) is None, f'{eid} ghost remains'
    x = find(cal2, 'US_DURABLE_GOODS_20261223')
    assert x is not None and x['forecast'] == -0.5 and x['previous'] == 0.2 \
        and find(cal2, 'US_DURABLE_GOODS_20261228') is None and TAG in x['notes'], 'durable read-back failed'
    for eid, fc, pv in [
        ('US_CB_CONSUMER_CONFIDENCE_20261222', 101.6, 103.3),
        ('US_PCE_20261223', 3.7, 3.8),
        ('US_PCE_CORE_20261223', 3.3, 3.3),
        ('US_GDP_FINAL_20261223', 4.3, 4.3),
        ('US_NEW_HOME_SALES_20261223', 65.5, 70.1),
    ]:
        x = find(cal2, eid)
        assert x is not None and x['forecast'] == fc and x['previous'] == pv \
            and x['actual'] is None and TAG in x['notes'], f'{eid} read-back failed'
    x = find(cal2, 'US_JOBLESS_CLAIMS_20261224')
    assert x['previous'] == 18.1 and TAG in x['notes'], 'claims read-back failed'

    if not changed:
        print('IDEMPOTENT: already fixed, no changes')
    else:
        for c in changed:
            print('FIXED:', c)
    print('READ-BACK ALL OK')

if __name__ == '__main__':
    main()
