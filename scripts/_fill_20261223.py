# -*- coding: utf-8 -*-
"""2026-12-23 批：
1) 回填 US_CB_CONSUMER_CONFIDENCE_20261222（昨晚 23:00 BJS 发布，8 源核实）
2) 初请圣诞周日期根治：US_JOBLESS_CLAIMS_20261224 -> 20261223（goldprice+TE/heygotrade
   多源支持 12-23 周三提前；fxblue 报 12-24 系少数，DOL 惯例圣诞/感恩节周提前周三发布，
   与 2026-11-25 感恩节周先例一致）
"""
import json, io, sys

CAL = 'data/calendar.json'

data = json.load(io.open(CAL, encoding='utf-8'))
evs = data['events'] if isinstance(data, dict) else data

# --- 1) 回填谘商会 ---
tgt = None
for e in evs:
    if e.get('id') == 'US_CB_CONSUMER_CONFIDENCE_20261222':
        tgt = e
        break
assert tgt is not None, 'US_CB_CONSUMER_CONFIDENCE_20261222 not found'
assert tgt.get('actual') is None, 'already filled? actual=%r' % tgt.get('actual')

tgt['actual'] = 92.2
tgt['status'] = 'released'
notes = (
    "12月谘商会消费者信心 92.2（预期 102 大幅 miss⚠️，单月 -10.2 点=2020-04 疫情封锁来最大降幅、"
    "剔除疫情则 2011-08 来最大；几乎抹去 11 月中期选举后全部涨幅）；前值 103.3 下修至 102.4"
    "（previous 保留原报口径）；现况 119.9（预期 130.6，-11.4 点）、预期指数 73.8（-9.2 点，"
    "预期 82.2，再度跌破 80 衰退警戒线）；调查期 12-01~12-16 覆盖美股抛售（标普 -6%）+ Fed 12-9 "
    "加息 25bp 至 4.00-4.25%；就业差值（充足 26.3% vs 难找 20.4%）收窄至 5.9pct（11月 12.2pct）；"
    "通胀预期中值 4.4%（11月 4.5%）、平均 5.4% 连续 3 个月回落；超 2/3 受访者预期利率再走高、"
    "48% 预期美股上涨=3 月来最低；购房购车度假意愿全线降温；与密歇根 12 月终值 56.4 十个月新高显著分化；"
    "财联社+央视总台+华尔街见闻+新浪+Yahoo港/东财/cls/网易 多源✅（路透预期 102.0/彭博 44 位中值 101.8，"
    "fc 预填 101.6 对齐共识但 miss 严重）。2026-12-23 回填。"
)
tgt['notes'] = notes

# --- 2) 初请改名 20261224 -> 20261223 ---
old = None
for i, e in enumerate(evs):
    if e.get('id') == 'US_JOBLESS_CLAIMS_20261224':
        old = i
        break
assert old is not None, 'US_JOBLESS_CLAIMS_20261224 not found'
e = evs.pop(old)
assert e.get('release_date') == '2026-12-24', e.get('release_date')
e['id'] = 'US_JOBLESS_CLAIMS_20261223'
e['release_date'] = '2026-12-23'
old_notes = e.get('notes') or ''
e['notes'] = (old_notes + ' | ' if old_notes else '') + (
    '2026-12-23 日期根治：圣诞周提前发布（周三 21:30 BJS），goldprice 12-20~12-23 周预览'
    '（"December 23 at 8:30am EST"）+TE/heygotrade 多源支持 12-23，fxblue 报 12-24 少数口径；'
    'DOL 惯例圣诞/感恩节周提前至周三，与 2026-11-25 感恩节周先例一致；prev=18.1（至 12-12 当周，'
    '57 年来最低，花旗提示网络攻击致低值含技术性扰动）。DATE_OVERRIDES 已加防回滚。'
)

# 防重复：若 20261223 已存在则合并
for x in evs:
    if x.get('id') == 'US_JOBLESS_CLAIMS_20261223':
        raise SystemExit('US_JOBLESS_CLAIMS_20261223 already exists — manual check needed')
evs.append(e)

out = data if isinstance(data, dict) else evs
if isinstance(data, dict):
    data['events'] = evs
json.dump(data, io.open(CAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# 回读验证
data2 = json.load(io.open(CAL, encoding='utf-8'))
evs2 = data2['events'] if isinstance(data2, dict) else data2
c = [x for x in evs2 if x.get('id') == 'US_CB_CONSUMER_CONFIDENCE_20261222'][0]
assert c['actual'] == 92.2 and c['status'] == 'released' and c['forecast'] == 101.6 and c['previous'] == 103.3
j = [x for x in evs2 if x.get('id') == 'US_JOBLESS_CLAIMS_20261223'][0]
assert j['release_date'] == '2026-12-23' and j.get('previous') == 18.1
assert not [x for x in evs2 if x.get('id') == 'US_JOBLESS_CLAIMS_20261224']
print('FILL OK: CB confidence 92.2 released; claims renamed to 20261223; total events =', len(evs2))
