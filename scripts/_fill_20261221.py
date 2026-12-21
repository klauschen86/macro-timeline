# -*- coding: utf-8 -*-
"""_fill_20261221.py — 2026-12-21 晨间回填 12-21 09:00 发布 LPR ×2
1. CN_LPR_1Y_20261221: actual=3.0 (预填fc命中, 连续19个月不变)
2. CN_LPR_5Y_20261221: actual=3.5 (预填fc命中)
公告落款「2026年12月21日」= 12-20 批日期根治(周日→12-21)终审通过, override 无需回滚。
来源标注写入 notes, 回读 assert 全过。幂等: 已回填则跳过。
"""
import json, io

PATH = 'data/calendar.json'

LPR1Y_NOTES_APPEND = (
    "【2026-12-21回填】actual=3.0 ✅预填fc 3.0命中/prev 3.0。央行授权全国银行间同业拆借中心公布，"
    "连续第19个月不变（自2025年6月以来）。⭐公告落款「2026年12月21日」——12-20批日期根治"
    "（原模式12-20周日→12-21周一）终审通过，DATE_OVERRIDES 无需回滚（9-20周日特例未复现）。"
    "背景：央行行长潘功胜金融街论坛表态推动贷款利率定价基准改革，从单一参考LPR向多元定价基准转型"
    "（优质企业可选隔夜回购利率定价）；东方金诚王青：四季度增长动能上行、全年4.5-5.0%目标难度不大，"
    "总量货币政策保持定力。来源: 央视新闻(ysxw.cctv.cn)+央广网+腾讯/金融时报+腾讯/央视财经+中新经纬 5源 ✅；"
    "westock CLI 当日值未入库（FormerValue 3.0 与 prev 咬合✅），以拆借中心公告+5源Web替代双源 ✅ [_fill_20261221]"
)

LPR5Y_NOTES_APPEND = (
    "【2026-12-21回填】actual=3.5 ✅预填fc 3.5命中/prev 3.5。央行授权全国银行间同业拆借中心公布，"
    "连续第19个月不变（自2025年6月以来）。⭐公告落款「2026年12月21日」——12-20批日期根治终审通过，"
    "override 无需回滚。与1年期均与上月持平。来源: 央视新闻+央广网+腾讯/金融时报+腾讯/央视财经+中新经纬 5源 ✅；"
    "westock CLI 当日值未入库（FormerValue 3.5 与 prev 咬合✅），以拆借中心公告+5源Web替代双源 ✅ [_fill_20261221]"
)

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

def append_notes(e, text):
    n = e.get('notes') or ''
    if '[_fill_20261221]' in n:
        return False  # idempotent
    e['notes'] = (n + ' ' + text).strip() if n else text
    return True

def main():
    cal = load()
    changed = []

    e = find(cal, 'CN_LPR_1Y_20261221')
    assert e is not None, 'CN_LPR_1Y_20261221 not found'
    if e.get('actual') is None:
        e['actual'] = 3.0
        e['status'] = 'released'
        assert append_notes(e, LPR1Y_NOTES_APPEND)
        changed.append('CN_LPR_1Y_20261221 actual=3.0')

    e = find(cal, 'CN_LPR_5Y_20261221')
    assert e is not None, 'CN_LPR_5Y_20261221 not found'
    if e.get('actual') is None:
        e['actual'] = 3.5
        e['status'] = 'released'
        assert append_notes(e, LPR5Y_NOTES_APPEND)
        changed.append('CN_LPR_5Y_20261221 actual=3.5')

    save(cal)

    # read-back assert
    cal2 = load()
    a = find(cal2, 'CN_LPR_1Y_20261221')
    b = find(cal2, 'CN_LPR_5Y_20261221')
    assert a['actual'] == 3.0 and a['status'] == 'released' and '[_fill_20261221]' in a['notes'], 'LPR1Y read-back failed'
    assert b['actual'] == 3.5 and b['status'] == 'released' and '[_fill_20261221]' in b['notes'], 'LPR5Y read-back failed'
    assert a['forecast'] == 3.0 and a['previous'] == 3.0, 'LPR1Y fc/prev polluted'
    assert b['forecast'] == 3.5 and b['previous'] == 3.5, 'LPR5Y fc/prev polluted'

    if not changed:
        print('IDEMPOTENT: already filled, no changes')
    else:
        for c in changed:
            print('FILLED:', c)
    print('READ-BACK ALL OK')

if __name__ == '__main__':
    main()
