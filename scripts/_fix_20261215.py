# -*- coding: utf-8 -*-
"""2026-12-15 批预填补丁：US_PPI 共识 + CN_FAI 共识。回读 assert + 幂等。"""
import json

CAL = 'data/calendar.json'
MARK = '【2026-12-15预填'

with open(CAL, encoding='utf-8') as f:
    data = json.load(f)
evs = data['events'] if isinstance(data, dict) else data

by_id = {e['id']: e for e in evs}

changed = []

# 1) US_PPI_20261215: fc = -0.2 (环比共识；系列惯例 actual/fc 字段存环比，同比记 notes)
e = by_id['US_PPI_20261215']
e['forecast'] = -0.2
note = ('；' + MARK + '】11月PPI共识(今晚21:30 BJS): 环比-0.2%(10月+0.3%,油价回落主导)/同比5.8%(前值6.5%)/'
        '核心环比+0.2%/核心同比5.0%持平; 中国基金报+富途+东财外汇 3源一致✅; '
        '注:本系列 actual/forecast 字段沿既有惯例存环比,同比记录于 notes(遗留口径问题)。')
if MARK not in (e.get('notes') or ''):
    e['notes'] = (e.get('notes') or '') + note
    changed.append('US_PPI_20261215')

# 2) CN_FAI_20261215: fc = -8.2 (一财调研均值; 华泰 -8.3 分歧)
e = by_id['CN_FAI_20261215']
e['forecast'] = -8.2
note = ('；' + MARK + '】固投共识: 一财首席调研均值 -8.2%(10月 -8.1%,降幅略扩); 华泰 -8.3/招商"三驾马车同步走弱"分歧标注; '
        '中国财经报+东方财富财富号 2源✅。')
if MARK not in (e.get('notes') or ''):
    e['notes'] = (e.get('notes') or '') + note
    changed.append('CN_FAI_20261215')

with open(CAL, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# 回读 assert
with open(CAL, encoding='utf-8') as f:
    chk = json.load(f)
ce = {e['id']: e for e in (chk['events'] if isinstance(chk, dict) else chk)}
assert ce['US_PPI_20261215']['forecast'] == -0.2, 'US_PPI fc 落盘失败'
assert MARK in ce['US_PPI_20261215']['notes'], 'US_PPI notes 落盘失败'
assert ce['CN_FAI_20261215']['forecast'] == -8.2, 'CN_FAI fc 落盘失败'
assert MARK in ce['CN_FAI_20261215']['notes'], 'CN_FAI notes 落盘失败'
print('changed:', changed, '| 回读 assert ALL OK')
