# -*- coding: utf-8 -*-
"""2026-12-15 批回填：中国 11 月经济数据 4 项（统计局官方附表 + 央广网/mysteel/新华社 4 源✅）。"""
import json

CAL = 'data/calendar.json'
MARK = '【2026-12-15回填✅'

with open(CAL, encoding='utf-8') as f:
    data = json.load(f)
evs = data['events'] if isinstance(data, dict) else data
by_id = {e['id']: e for e in evs}

changed = []

def backfill(eid, actual, note):
    e = by_id[eid]
    e['actual'] = actual
    if MARK not in (e.get('notes') or ''):
        e['notes'] = (e.get('notes') or '') + '；' + MARK + '】' + note
    changed.append(eid)

backfill('CN_INDUSTRIAL_20261215', 4.6,
    '11月规上工业增加值同比+4.6%(预期5.0不及⚠️,较10月4.8%回落0.2pct); 环比+0.31%; 1-11月累计+5.2%; '
    '制造业4.8%/采矿0.3%/电热气水7.3%; 装备制造+10.2%/高技术+18.3%; 出口交货值+18.6%外需拉动; '
    '私营企业2.5%偏弱。来源: 统计局官方附表+央广网+我的钢铁网+新华社/腾讯 4源✅(官方一手锚定,超双源标准)。')

backfill('CN_RETAIL_20261215', 0.5,
    '11月社零同比+0.5%(预期1.0不及⚠️,较10月0.4%微升; 总额44096亿); 除汽车外+2.8%,汽车类-20.5%大拖累'
    '(中汽协11月产销同比-10.2%/-9.9%); 餐饮+0.8%; 限额以上-4.4%; 1-11月累计+1.0%; 服务零售额+4.9%'
    '(新华社另口径"商品和服务零售总额+2.5%")。来源同工业增加值4源✅。')

backfill('CN_FAI_20261215', -8.9,
    '1-11月固投累计同比-8.9%(预期-8.2不及⚠️,较1-10月-8.1%降幅扩大0.8pct; 总额39.51万亿); '
    '二产-4.4%/三产-11.7%/一产-7.8%; 房地产开发投资-22.1%(销售额-14.7%/新开工-24.8%/到位资金-22.5%); '
    '华泰预期-8.3,实际更弱。来源同上4源✅。')

backfill('CN_UNEMPLOYMENT_20261215', 5.1,
    '11月城镇调查失业率5.1%(与10月持平); 1-11月平均5.2%; 31个大城市5.0%(较上月降0.1pct)。来源同上4源✅。')

with open(CAL, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open(CAL, encoding='utf-8') as f:
    chk = json.load(f)
ce = {e['id']: e for e in (chk['events'] if isinstance(chk, dict) else chk)}
assert ce['CN_INDUSTRIAL_20261215']['actual'] == 4.6
assert ce['CN_RETAIL_20261215']['actual'] == 0.5
assert ce['CN_FAI_20261215']['actual'] == -8.9
assert ce['CN_UNEMPLOYMENT_20261215']['actual'] == 5.1
for k in ('CN_INDUSTRIAL_20261215','CN_RETAIL_20261215','CN_FAI_20261215','CN_UNEMPLOYMENT_20261215'):
    assert MARK in ce[k]['notes'], k + ' notes 缺失'
print('backfilled:', changed, '| 回读 assert ALL OK')
