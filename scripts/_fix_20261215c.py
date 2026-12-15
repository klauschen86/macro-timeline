# -*- coding: utf-8 -*-
"""2026-12-15 批 prev 链预填：2027-01 中国经济数据 4 事件 prev = 11 月 actual。"""
import json

CAL = 'data/calendar.json'
MARK = '【2026-12-15 prev链预填'

with open(CAL, encoding='utf-8') as f:
    data = json.load(f)
evs = data['events'] if isinstance(data, dict) else data
by_id = {e['id']: e for e in evs}

chain = {
    'CN_INDUSTRIAL_20270115': 4.6,
    'CN_RETAIL_20270115': 0.5,
    'CN_FAI_20270115': -8.9,
    'CN_UNEMPLOYMENT_20270115': 5.1,
}
changed = []
for eid, prev in chain.items():
    e = by_id[eid]
    e['previous'] = prev
    if MARK not in (e.get('notes') or ''):
        e['notes'] = (e.get('notes') or '') + '；' + MARK + f'】prev=11月actual {prev}。'
    changed.append(eid)

with open(CAL, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

with open(CAL, encoding='utf-8') as f:
    chk = json.load(f)
ce = {e['id']: e for e in (chk['events'] if isinstance(chk, dict) else chk)}
for eid, prev in chain.items():
    assert ce[eid]['previous'] == prev, eid + ' prev 落盘失败'
print('prev chain:', changed, '| 回读 assert ALL OK')
