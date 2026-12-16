# -*- coding: utf-8 -*-
"""_fill_20261216.py — 2026-12-16 批：US 11月PPI 回填 + 美零售/初请预填（fill 直写，不走 mcp_inject）"""
import json, io, sys

PATH = 'data/calendar.json'
with io.open(PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)
events = data['events'] if isinstance(data, dict) else data

def num(v):
    try:
        return float(v)
    except Exception:
        return v

by_id = {e.get('id'): e for e in events}

# ---------- 1. US_PPI_20261215 回填 ----------
e = by_id['US_PPI_20261215']
assert e.get('actual') is None, 'US_PPI actual already filled: %s' % e.get('actual')
e['actual'] = -0.1
e['status'] = 'released'
marker = '[_fill_20261216]'
append = ('【2026-12-16回填】actual=-0.1=环比口径（BLS官方+央广+新华财经+财联社+中证网/腾讯 6源✅；westock CLI双源✅ PPI月率-0.1/fc-0.2/former0.3）；'
          '同比+5.7%（预期5.9不及，前值6.5下修至6.3）；核心PPI环比+0.4%（预期0.2两倍超预期，10月下修至持平）、核心同比4.9%（预期5.1）；'
          '五个月来首次环比下降：汽油-15.6%贡献商品跌幅80%+/能源-6.8%主导，但服务+0.5%反弹（贸易服务+0.8%）、'
          '电子元器件及配件环比+12.3%（10月4.1加速）/同比47.8%、印刷电路组件等环比+31.2%=AI产业链涨价成新通胀变量；'
          '10月环比由0.3下修至0.1（previous字段保留原报0.3口径）；市场：美元指数106.077创2025-03来新高，CME明年1月加息25bp概率85%，'
          '圣路易斯联储穆萨勒姆：需加息至春季 ' + marker)
if marker not in e['notes']:
    e['notes'] = e['notes'] + append
print('US_PPI_20261215: actual=%s fc=%s prev=%s' % (e['actual'], e['forecast'], e['previous']))

# ---------- 2. US_RETAIL_20261216 预填 ----------
e = by_id['US_RETAIL_20261216']
assert e.get('forecast') is None and e.get('previous') is None, 'US_RETAIL already prefilled'
e['forecast'] = 0.0
e['previous'] = 0.2
append = ('【2026-12-16预填】fc=0.0持平（新浪引观点网+腾讯+富途引华尔街见闻 3源✅；昨批"约0.0"命中），prev=0.2（10月环比）；'
          '今晚21:30 BJS发布（恐怖数据）；分项共识：除汽车-0.1（前值0.6）/除汽车汽油+0.4/控制组+0.4（前值0.6）；'
          '汽车10月-1.6后11月或回升，汽油价跌（11月-8.6%）+黑五网一折扣=下行风险（Jefferies）；'
          '背景：美元106高位/FOMC上周加息25bp至4.00-4.25%/CME 1月加息85% [_fill_20261216]')
if append[:20] not in e['notes']:
    e['notes'] = append
print('US_RETAIL_20261216: fc=%s prev=%s' % (e['forecast'], e['previous']))

# ---------- 3. US_JOBLESS_CLAIMS_20261217 prev 链 ----------
e = by_id['US_JOBLESS_CLAIMS_20261217']
assert e.get('previous') is None, 'claims 12-17 prev already filled'
e['previous'] = 19.3
e['notes'] = '【2026-12-16预填】previous=19.3万（US_JOBLESS_CLAIMS_20261210 actual，period 12-03当周原报口径）[_fill_20261216]'
print('US_JOBLESS_CLAIMS_20261217: prev=%s' % e['previous'])

with io.open(PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- 回读 assert ----------
with io.open(PATH, 'r', encoding='utf-8') as f:
    d2 = json.load(f)
ev2 = {e['id']: e for e in (d2['events'] if isinstance(d2, dict) else d2)}
assert ev2['US_PPI_20261215']['actual'] == -0.1
assert marker in ev2['US_PPI_20261215']['notes']
assert ev2['US_RETAIL_20261216']['forecast'] == 0.0 and ev2['US_RETAIL_20261216']['previous'] == 0.2
assert ev2['US_JOBLESS_CLAIMS_20261217']['previous'] == 19.3
rel = sum(1 for e in (d2['events'] if isinstance(d2, dict) else d2) if e.get('actual') is not None)
print('回读 assert ALL OK, Released=%d' % rel)
