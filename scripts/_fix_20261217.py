# -*- coding: utf-8 -*-
"""_fix_20261217.py — 2026-12-17 批：回填 12-16 晚美 3 项 + UK CPI 改名回填(日期根治) + FOMC 幽灵标注 + 预填"""
import json, io

PATH = 'data/calendar.json'
with io.open(PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)
events = data['events'] if isinstance(data, dict) else data

by_id = {e.get('id'): e for e in events}
M = '[_fix_20261217]'

# ---------- 1. US_RETAIL_20261216 回填 ----------
e = by_id['US_RETAIL_20261216']
assert e.get('actual') is None, 'US_RETAIL actual already filled: %s' % e.get('actual')
e['actual'] = 0.0
e['status'] = 'released'
append = ('【2026-12-17回填】actual=0.0环比持平=符合预期（商务部官方+新华财经/cnfin+财联社+华尔街见闻+央广网 5源✅）；'
          '零售+食品服务销售总额7487亿美元；10月由0.2上修至0.3（previous字段保留原报0.2口径）；'
          '除汽车0.0好于预期-0.1；除汽油+0.7超预期0.4；控制组+0.7超预期0.4（接近两倍，创8月来最大），'
          '控制组同比6.1%创2022-09以来新高=GDP上修预期升温；'
          '汽油站销售-5.3%（拖累整体约0.48pct，油价下跌掩盖消费韧性：加油少花约36亿美元恰被其他零售餐饮+36亿美元对冲）；'
          '13个分项9升2平，仅建材与汽油站下降；餐饮/百货/线上均增。'
          '市场：FedWatch明年1月加息25bp概率80.4%（21财经引CME），10Y美债4.903%；'
          '增速轨迹8月1.5→9月0.8→10月0.3→11月0.0连续第三个月放缓 ' + M)
if M not in e['notes']:
    e['notes'] = e['notes'] + append
print('1. US_RETAIL_20261216: actual=%s status=%s' % (e['actual'], e['status']))

# ---------- 2. 补录 US_INDUSTRIAL_OUTPUT_20261216（日历外）----------
assert 'US_INDUSTRIAL_OUTPUT_20261216' not in by_id, 'already exists'
events.append({
    "id": "US_INDUSTRIAL_OUTPUT_20261216",
    "country": "US", "country_name": "美国",
    "indicator": "工业产出（环比）", "indicator_en": "Industrial Production MoM",
    "frequency": "月度", "importance": 2,
    "release_date": "2026-12-16", "release_time": "22:15", "timezone": "BJS",
    "period": "2026-11", "source": "美联储（G.17）", "unit": "%",
    "actual": -0.1, "forecast": 0.1, "previous": -0.4, "status": "released",
    "notes": ("【2026-12-17补录·日历外】11月工业产出环比-0.1%（预期+0.1 miss⚠️，连续两月收缩，10月-0.4）；"
              "同比+1.84%为2022-09以来最快（年度修订下调部分历史增速）；制造业产值-0.2%（预期+0.1 miss，"
              "8月来最大降幅，10月由0.3上修至0.4；同比+2.0%）；采矿业+2.1%（2月来最大）、公用事业-2.2%；"
              "剔除矿业约-0.4%；产能利用率76.7%符合预期（10月76.9上修）；"
              "商业设备-1.1%（2024-10来最大）、耐用品-0.6%、汽车-1.6%（组装量1088→1071万辆年率）；"
              "来源：美联储G.17+新华财经/cnfin+财联社+中国基金报+SMM 5源✅ " + M)
})
print('2. US_INDUSTRIAL_OUTPUT_20261216 补录 OK')

# ---------- 3. 补录 US_PMI_FLASH_20261216（日历外）----------
assert 'US_PMI_FLASH_20261216' not in by_id, 'already exists'
events.append({
    "id": "US_PMI_FLASH_20261216",
    "country": "US", "country_name": "美国",
    "indicator": "S&P Global 综合PMI 初值", "indicator_en": "S&P Global US Composite PMI Flash",
    "frequency": "月度", "importance": 2,
    "release_date": "2026-12-16", "release_time": "21:45", "timezone": "BJS",
    "period": "2026-12", "source": "S&P Global", "unit": "",
    "actual": 51.3, "forecast": None, "previous": 53.7, "status": "released",
    "notes": ("【2026-12-17补录·日历外】12月综合PMI初值51.3（11月53.7，显著走低）；"
              "制造业52.2（预期54不及⚠️，11月53.8，创十个月新低，低于彭博调查所有经济学家预期）；"
              "服务业51.7（预期54.5 miss⚠️，11月53.8）；制造业产出分项跌入收缩区间创21个月新低；"
              "需求放缓同时投入成本通胀再加速、销售价格涨幅收窄=利润率承压；"
              "Williamson：对应12月GDP年化仅约1.0%——与11月工业产出-0.1%互证'软硬数据'同步走弱；"
              "来源：S&P Global+新华财经/cnfin+SMM+央广网 4源✅ " + M)
})
print('3. US_PMI_FLASH_20261216 补录 OK')

# ---------- 4. UK CPI 改名 + 回填（日期根治：实际12-16发布）----------
old = by_id['UK_CPI_20261217']
assert old.get('actual') is None, 'UK_CPI_20261217 already filled'
old['id'] = 'UK_CPI_20261216'
old['release_date'] = '2026-12-16'
old['actual'] = 3.6
old['forecast'] = 3.7
old['previous'] = 3.6
old['status'] = 'released'
old['notes'] = ('【2026-12-17回填】ONS 12-16周三07:00 GMT=15:00 BJS发布11月CPI：同比3.6%持平前值（低于市场预期3.7-3.8⚠️，'
                '一年来最高水平持平）；环比-0.3%（预期-0.1 miss，前值+0.5）；核心CPI同比2.8%（低于预期2.9⚠️，与前值持平）、'
                '核心环比-0.2%（略低于预期-0.1）；RPI同比4.5%（前值4.2）；输入PPI年率10%（前值修正11%）、'
                '输出PPI年率5.0%、核心输出3.1%——上游压力仍在积累。'
                '结构：燃油价格大幅回落压制通胀上行，服装（零售商缩减折扣）与食品通胀回升；服务业通胀持平。'
                '分析：暂缓或系短期现象——明年1月受监管能源资费上调+油气成本滞后传导，反弹风险仍存。'
                '市场：BoE 12-17决议（年内最后一次）加息预期略降温但连续第二月加息概率仍偏高（路透12-11调查34/60预计加息至4.25%）；'
                '11月BoE已8:1加息25bp至4.00%（三年多来首次）。'
                '来源：ONS+新华财经/cnfin+中新社伦敦电+新浪 4源✅；'
                '日期根治：模式around_day(17,3)偏早（第6次同型），UK_CPI_20261217改名20261216+DATE_OVERRIDES 2026-12→12-16；'
                '10月CPI同类遗留一并根治（UK_CPI_20261117改名20261118，实际11-18发布） ' + M)
print('4a. UK_CPI_20261217 -> UK_CPI_20261216, actual=3.6')

old10 = by_id['UK_CPI_20261117']
old10['id'] = 'UK_CPI_20261118'
old10['release_date'] = '2026-11-18'
if '日期根治' not in (old10.get('notes') or ''):
    old10['notes'] = (old10.get('notes') or '') + '；【2026-12-17日期根治】10月CPI实际11-18周三发布（11-19批5源核实），id由20261117改名+DATE_OVERRIDES 2026-11→11-18 ' + M
print('4b. UK_CPI_20261117 -> UK_CPI_20261118 (日期根治)')

# ---------- 5. 初请 fc 预填 ----------
e = by_id['US_JOBLESS_CLAIMS_20261217']
assert e.get('forecast') is None, 'claims fc already filled'
e['forecast'] = 19.5
e['notes'] = (e.get('notes') or '') + ('；【2026-12-17预填】fc=19.5万（金十日历预期19.5/前值19.3咬合✅单源⚠️；'
                                        '富拓稿"22.5万"与前值19.3矛盾且日期锚点错乱（自称12-18）系旧稿弃用）；'
                                        '今晚21:30 BJS发布；背景：续请166.1万低位+裁员意愿极低"低招聘低裁员"格局延续 ' + M)
print('5. US_JOBLESS_CLAIMS_20261217: fc=19.5')

# ---------- 6. FOMC 幽灵标注（12-17 遗留清偿）----------
e = by_id['US_FOMC_2026-12-17']
if '不采数' not in (e.get('notes') or ''):
    e['notes'] = ('【2026-12-17幽灵标注】12月议息实际12-8/9举行、决议12-9 14:00 ET=12-10 03:00 BJS，'
                  '已回填于US_FOMC_2026-12-10（12:0全票加息25bp至4.00-4.25%）；本事件系模式幽灵，不采数。'
                  '后续：点阵图2027年末中值4.6%指向明年再加息2-3次（9人2次/8人3次/1人降息），'
                  'FedWatch 1月加息25bp概率80.4%；市场预计2027年1月与3月各加息25bp ' + M)
print('6a. US_FOMC_2026-12-17 幽灵标注 OK')

e = by_id['US_FOMC_2026-11-05']
if '不采数' not in (e.get('notes') or ''):
    e['notes'] = ('【2026-12-17幽灵标注·遗留清偿】11月无FOMC会议：10月会议10/27-28（纪要US_FOMC_MINUTES_20261118）、'
                  '12月会议12/8-9（US_FOMC_2026-12-10）；本事件系模式幽灵，不采数 ' + M)
print('6b. US_FOMC_2026-11-05 幽灵标注 OK（遗留清偿）')

# ---------- 7. prev 链预填 ----------
e = by_id.get('UK_CPI_20270118')
assert e is not None, 'UK_CPI_20270118 not found'
assert e.get('previous') is None, 'already filled'
e['previous'] = 3.6
e['notes'] = '【2026-12-17预填】previous=3.6（UK_CPI_20261216 actual，11月口径） ' + M
print('7a. UK_CPI_20270118 prev=3.6')

e = by_id.get('US_RETAIL_20270118')
assert e is not None, 'US_RETAIL_20270118 not found'
assert e.get('previous') is None, 'already filled'
e['previous'] = 0.0
e['notes'] = '【2026-12-17预填】previous=0.0（US_RETAIL_20261216 actual，11月环比原报口径） ' + M
print('7b. US_RETAIL_20270118 prev=0.0')

with io.open(PATH, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- 回读 assert ----------
with io.open(PATH, 'r', encoding='utf-8') as f:
    d2 = json.load(f)
ev2 = {e['id']: e for e in (d2['events'] if isinstance(d2, dict) else d2)}
assert ev2['US_RETAIL_20261216']['actual'] == 0.0 and ev2['US_RETAIL_20261216']['status'] == 'released'
assert ev2['US_INDUSTRIAL_OUTPUT_20261216']['actual'] == -0.1
assert ev2['US_PMI_FLASH_20261216']['actual'] == 51.3
assert ev2['UK_CPI_20261216']['actual'] == 3.6 and ev2['UK_CPI_20261216']['release_date'] == '2026-12-16'
assert 'UK_CPI_20261217' not in ev2, 'old id still present!'
assert ev2['UK_CPI_20261118']['actual'] == 3.6 and 'UK_CPI_20261117' not in ev2
assert ev2['US_JOBLESS_CLAIMS_20261217']['forecast'] == 19.5
assert '不采数' in ev2['US_FOMC_2026-12-17']['notes'] and '不采数' in ev2['US_FOMC_2026-11-05']['notes']
assert ev2['UK_CPI_20270118']['previous'] == 3.6 and ev2['US_RETAIL_20270118']['previous'] == 0.0
rel = sum(1 for e in (d2['events'] if isinstance(d2, dict) else d2) if e.get('actual') is not None)
print('回读 assert ALL OK, events=%d, Released=%d' % (len(ev2), rel))
