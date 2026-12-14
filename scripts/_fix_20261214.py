# -*- coding: utf-8 -*-
"""2026-12-14 回填批：
1) CN 11月金融数据 3 项（央行 12-14 发布，官方4渠道多源✅）
2) UK_GDP_20261214 → 20261211 改名 + 回填（ONS 12-11 发布，3源✅）+ DATE_OVERRIDES
3) US_CPI/US_CORE_CPI/US_PPI_20261214 幽灵/重复事件 notes 标注（按 12-12 批留档指示）
4) 12-15 预填 prev 链（CN 经济数据 4 项 + US PPI）+ fc 共识（工业/社零）
"""
import json, sys, io

PATH = 'data/calendar.json'
with io.open(PATH, encoding='utf-8') as f:
    data = json.load(f)
events = data['events'] if isinstance(data, dict) else data

def find(eid):
    for e in events:
        if e.get('id') == eid:
            return e
    return None

changes = []

def patch(eid, updates, notes_append=None):
    e = find(eid)
    assert e is not None, f'{eid} not found'
    old_notes = e.get('notes') or ''
    for k, v in updates.items():
        e[k] = v
    if notes_append:
        marker = notes_append.split('；')[0].lstrip('；')
        if marker and marker[:15] in old_notes:
            pass  # 幂等：已存在跳过
        else:
            e['notes'] = (old_notes + ('；' if old_notes and not old_notes.endswith('；') else '') + notes_append) if old_notes else notes_append
    changes.append((eid, updates))

# ============ 1) CN 11月金融数据（央行 12-14 发布）============
patch('CN_M2_20261214', {
    'actual': 7.1, 'previous': 7.1, 'status': 'released',
}, notes_append='【2026-12-14回填】央行12-14发布11月金融统计：M2同比+7.1%（10月7.1%持平），11月末M2余额361.04万亿元；M1 +4.2%（10月4.4%回落0.2pct）、M0 +10.1%。westock CLI库仅更新至10月、妙想/tdx MCP未暴露，以央行官方报告（新华财经cnfin/中新网/中国网/金融时报腾讯 4渠道转述一致）多源替代双源✅')

patch('CN_SOCIAL_FINANCING_20261214', {
    'actual': 16000, 'previous': 11429, 'status': 'released',
}, notes_append='【2026-12-14回填】11月单月新增社融1.6万亿元（16000亿，10月11429亿环比回升）；前11个月社融增量累计30.21万亿（同比少3.18万亿）；11月末社融存量470.67万亿元、同比+7.0%（10月+7.2%回落0.2pct）；直接融资占比54.42%超信贷。来源：央行官方报告4渠道✅')

patch('CN_NEW_LOANS_20261214', {
    'actual': 2200, 'previous': -1000, 'status': 'released',
}, notes_append='【2026-12-14回填】11月新增人民币贷款约+2200亿（前11月累计11.64万亿−前10月11.42万亿；贷款余额283.33→283.55万亿咬合✅），10月-1000亿后转正；贷款余额同比+4.6%（10月4.7%）。来源：央行官方报告4渠道✅')

# ============ 2) UK GDP 日期根治 + 回填 ============
e = find('UK_GDP_20261214')
if e is None:
    e = find('UK_GDP_20261211')
assert e is not None, 'UK_GDP_20261214/20261211 both not found'
assert find('UK_GDP_20261211') is e or find('UK_GDP_20261211') is None, 'duplicate UK_GDP_20261211!'
e['id'] = 'UK_GDP_20261211'
e['release_date'] = '2026-12-11'
e['actual'] = 0.0
e['forecast'] = 0.1
e['previous'] = 0.2
e['status'] = 'released'
gdp_notes = '【2026-12-14回填·日期根治】ONS 12-11（周五）发布10月GDP环比0.0%（预期0.1不及、9月+0.2%；bizbritain引ONS"11 December"+同花顺"上周五"+prometheus 3源✅），原模式日期12-14偏早已改名+DATE_OVERRIDES根治。分项：服务业-0.1%/生产+0.3%/建筑+0.7%；汽车销售及维修-4.6%最大拖累；3个月滚动+0.6%连续第10次三个月扩张。BoE 12-17议息加息25bp至4.25%预期升温（路透60位经济学家34位预计加息）'
if gdp_notes[:15] not in (e.get('notes') or ''):
    e['notes'] = gdp_notes
changes.append(('UK_GDP_20261211(rename)', {'actual': 0.0, 'forecast': 0.1, 'previous': 0.2}))

# ============ 3) 美国幽灵/重复事件标注 ============
patch('US_CPI_20261214', {}, notes_append='【2026-12-14标注】模式幽灵事件：美11月CPI已于12-10发布（US_CPI_20261210 同比+3.7%），本事件不采数')
patch('US_CORE_CPI_20261214', {}, notes_append='【2026-12-14标注】模式幽灵事件：美11月核心CPI已于12-10发布（同比+2.9%，2026年5月来新高），本事件不采数')
patch('US_PPI_20261214', {}, notes_append='【2026-12-14标注】重复事件：美11月PPI以US_PPI_20261215（BLS官方12-15 08:30 ET=21:30 BJS）为准，本事件不采数')

# ============ 4) 12-15 预填 prev 链 + fc 共识 ============
patch('CN_INDUSTRIAL_20261215', {
    'previous': 4.8, 'forecast': 5.0,
}, notes_append='【2026-12-14预填】fc=5.0%（一财首席调研均值，苏剑5.2/长江约5.0分歧标注）；previous=10月值4.8%。11月经济数据12-15 10:00国新办发布会发布（westock日历✅），发布后回填')
patch('CN_RETAIL_20261215', {
    'previous': 0.4, 'forecast': 1.0,
}, notes_append='【2026-12-14预填】fc=1.0%（一财首席调研均值，长江0.8分歧标注）；previous=10月值0.4%；秋假+双十一或带动消费边际回暖')
patch('CN_FAI_20261215', {
    'previous': -8.1,
}, notes_append='【2026-12-14预填】previous=10月累计同比-8.1%（10月当月口径长江预计降幅收窄至9%左右、一财"降幅或继续扩大"分歧，累计口径无共识fc留空）')
patch('CN_UNEMPLOYMENT_20261215', {
    'previous': 5.1,
}, notes_append='【2026-12-14预填】previous=10月值5.1%')
patch('US_PPI_20261215', {
    'previous': 0.3,
}, notes_append='【2026-12-14预填】previous=10月值0.3%（US_PPI_20261113）；BLS官方12-15 08:30 ET=21:30 BJS发布')

# ============ 写回 + 回读验证 ============
with io.open(PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with io.open(PATH, encoding='utf-8') as f:
    chk = json.load(f)
cevents = chk['events'] if isinstance(chk, dict) else chk
byid = {e['id']: e for e in cevents}

assert 'UK_GDP_20261214' not in byid, 'ghost UK_GDP_202614 still present'
assert byid['UK_GDP_20261211']['actual'] == 0.0
assert byid['UK_GDP_20261211']['release_date'] == '2026-12-11'
assert byid['CN_M2_20261214']['actual'] == 7.1 and byid['CN_M2_20261214']['status'] == 'released'
assert byid['CN_SOCIAL_FINANCING_20261214']['actual'] == 16000
assert byid['CN_NEW_LOANS_20261214']['actual'] == 2200 and byid['CN_NEW_LOANS_20261214']['previous'] == -1000
assert '模式幽灵事件' in byid['US_CPI_20261214']['notes']
assert '本事件不采数' in byid['US_PPI_20261214']['notes']
assert byid['CN_INDUSTRIAL_20261215']['previous'] == 4.8 and byid['CN_INDUSTRIAL_20261215']['forecast'] == 5.0
assert byid['US_PPI_20261215']['previous'] == 0.3

# prev 链咬合断言
assert byid['CN_M2_20261112']['actual'] == byid['CN_M2_20261214']['previous'] == 7.1
assert byid['CN_SOCIAL_FINANCING_20261112']['actual'] == byid['CN_SOCIAL_FINANCING_20261214']['previous']
assert byid['CN_NEW_LOANS_20261112']['actual'] == byid['CN_NEW_LOANS_20261214']['previous'] == -1000
assert byid['UK_GDP_20261112']['actual'] == byid['UK_GDP_20261211']['previous'] == 0.2
def _num(v):
    if v is None: return None
    try: return float(v)
    except (TypeError, ValueError): return v

assert _num(byid['US_PPI_20261113']['actual']) == _num(byid['US_PPI_20261215']['previous']) == 0.3
assert byid['CN_INDUSTRIAL_20261116']['actual'] == byid['CN_INDUSTRIAL_20261215']['previous'] == 4.8

released = sum(1 for e in cevents if e.get('status') == 'released' and e.get('actual') is not None)
print('ALL OK; total changes:', len(changes))
print('total events:', len(cevents), '| released:', released)
