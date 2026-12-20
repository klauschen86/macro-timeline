# -*- coding: utf-8 -*-
"""_fix_20261220.py — 2026-12-20 批：LPR×2 日期根治（12-20周日→12-21周一，遇周末顺延）

依据：
1) 腾讯新闻今日稿（news.qq.com/rain/a/20261220A066M700，2026-12-20发布）明确："12月21日，1年、5年期
   贷款市场报价利率(LPR)将公布"。
2) 今日09:47已过09:00发布时点47分钟，两轮多源搜索均无今日LPR发布快讯（若当日发布必有财联社级快讯）。
3) 官方《2026年前三季度中国货币政策大事记》：2026-06-20为周六→6月22日（周一）发布；
   2025-12-20为周六→12月22日（周一）发布（gov.cn/央视财经）。12-20周日顺延至12-21周一与此惯例一致。
   注：2026-09-20（周日）LPR当日发布系官方大事记确证的历史特例，不构成12月先例。
执行：本脚本 → run_daily.py → 验证12-20无幽灵复活/12-21事件fc/prev在位 → commit push。
"""
import json, io

PATH = 'data/calendar.json'
with io.open(PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)
events = data['events'] if isinstance(data, dict) else data
by_id = {e.get('id'): e for e in events}
M = '[_fix_20261220]'

FIX_NOTE = ('【2026-12-20日期根治】12月LPR实际12-21（周一）09:00发布，原模式日期12-20（周日）错位，'
            '已改名+DATE_OVERRIDES 2026-12→12-21。依据：①腾讯新闻今日稿明确"12月21日公布"；'
            '②今日09:47已过发布时点无任何快讯（两轮多源搜索）；③官方大事记：2026-06-20周六→6/22发布、'
            '2025-12-20周六→12/22发布，遇周末顺延惯例一致（2026-09-20周日当日发布系历史特例）。'
            '明晨（12-21批）以央行授权全国银行间同业拆借中心公告回填，核对预填fc 3.0/3.5 ' + M)

# ---------- 1. CN_LPR_1Y_20261220 改名 ----------
e = by_id['CN_LPR_1Y_20261220']
assert e.get('actual') is None, 'LPR 1Y actual already filled'
assert e.get('forecast') == 3.0 and e.get('previous') == 3.0, 'LPR 1Y fc/prev changed: %s/%s' % (e.get('forecast'), e.get('previous'))
e['id'] = 'CN_LPR_1Y_20261221'
e['release_date'] = '2026-12-21'
if '【2026-12-20日期根治】' not in e['notes']:
    e['notes'] = e['notes'] + '；' + FIX_NOTE
print('1. CN_LPR_1Y_20261220 -> CN_LPR_1Y_20261221 (fc=3.0/prev=3.0 保留)')

# ---------- 2. CN_LPR_5Y_20261220 改名 ----------
e = by_id['CN_LPR_5Y_20261220']
assert e.get('actual') is None, 'LPR 5Y actual already filled'
assert e.get('forecast') == 3.5 and e.get('previous') == 3.5, 'LPR 5Y fc/prev changed: %s/%s' % (e.get('forecast'), e.get('previous'))
e['id'] = 'CN_LPR_5Y_20261221'
e['release_date'] = '2026-12-21'
if '【2026-12-20日期根治】' not in e['notes']:
    e['notes'] = e['notes'] + '；' + FIX_NOTE
print('2. CN_LPR_5Y_20261220 -> CN_LPR_5Y_20261221 (fc=3.5/prev=3.5 保留)')

with io.open(PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- 回读 assert ----------
with io.open(PATH, 'r', encoding='utf-8') as f:
    d2 = json.load(f)
ev2 = {e['id']: e for e in (d2['events'] if isinstance(d2, dict) else d2)}
assert 'CN_LPR_1Y_20261220' not in ev2 and 'CN_LPR_5Y_20261220' not in ev2, 'old id still present!'
assert ev2['CN_LPR_1Y_20261221']['release_date'] == '2026-12-21' and ev2['CN_LPR_1Y_20261221']['forecast'] == 3.0
assert ev2['CN_LPR_5Y_20261221']['release_date'] == '2026-12-21' and ev2['CN_LPR_5Y_20261221']['forecast'] == 3.5
assert ev2['CN_LPR_1Y_20261221'].get('actual') is None and ev2['CN_LPR_5Y_20261221'].get('actual') is None
print('回读 assert 全部通过')
