# -*- coding: utf-8 -*-
"""2026-12-23 批补充：初请周度模式幽灵标注（周度函数不走 DATE_OVERRIDES，
12-24 模式幽灵按 FOMC 幽灵先例 notes 标注不采数）"""
import json, io

CAL = 'data/calendar.json'
data = json.load(io.open(CAL, encoding='utf-8'))
evs = data['events'] if isinstance(data, dict) else data

# 1) 12-23 真条：纠正"DATE_OVERRIDES 已加防回滚"表述
for e in evs:
    if e.get('id') == 'US_JOBLESS_CLAIMS_20261223':
        n = e.get('notes') or ''
        n = n.replace(
            'DATE_OVERRIDES 已加防回滚。',
            '注：周度模式（generate_weekly_jobless_claims）不走 DATE_OVERRIDES，12-24 模式幽灵以 notes 标注处理（FOMC 幽灵先例）。'
        )
        e['notes'] = n

# 2) 12-24 幽灵：标注不采数
hit = 0
for e in evs:
    if e.get('id') == 'US_JOBLESS_CLAIMS_20261224':
        e['notes'] = (
            '【模式幽灵·不采数】圣诞周初请实际提前至 12-23（周三）21:30 BJS 发布（goldprice 周预览'
            '+TE/heygotrade 多源✅，与 2026-11-25 感恩节周先例一致），以 US_JOBLESS_CLAIMS_20261223 为准；'
            '本条系周度模式（周四）按日历机械生成的幽灵，周度函数不走 DATE_OVERRIDES 无法根治，'
            'FOMC 幽灵先例（US_FOMC_2026-11-05）同型处理。 [_fix_20261223b]'
        )
        hit += 1
assert hit == 1, 'ghost 20261224 not found or duplicated: %d' % hit

json.dump(data, io.open(CAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# 回读验证
d2 = json.load(io.open(CAL, encoding='utf-8'))
evs2 = d2['events'] if isinstance(d2, dict) else d2
g = [x for x in evs2 if x.get('id') == 'US_JOBLESS_CLAIMS_20261224'][0]
assert '不采数' in g['notes']
t = [x for x in evs2 if x.get('id') == 'US_JOBLESS_CLAIMS_20261223'][0]
assert '不走 DATE_OVERRIDES' in t['notes']
print('FIX OK: ghost annotated, notes corrected')
