# -*- coding: utf-8 -*-
"""_fill_20261219.py — 2026-12-19 晨间回填 12-18 晚发布 2 项
1. JP_BOJ_20261218: actual=1.5 (加息25bp, 7-2投票, 预填fc命中)
2. US_MICHIGAN_SENTIMENT_20261218: actual=56.4 (初值55.7上修, 超预期), forecast=55.8 补填(财联社/东财口径, 新浪7x24口径55.7分歧标注)
来源标注写入 notes, 回读 assert 全过。幂等: 已回填则跳过。
"""
import json, io, sys

PATH = 'data/calendar.json'

BOJ_NOTES_APPEND = (
    "【2026-12-19回填】actual=1.5 ✅预填fc 1.5命中/prev 1.25。加息25bp至1.5%，1995年来最高（31年高位），"
    "年内第三次（6月/9月后，1989年来首次一年三次），植田任内第7次加息=战后纪录；7-2投票（浅田统一郎、佐藤绫野再度反对）。"
    "声明:将继续根据经济物价情况酌情加息；金融环境仍宽松；警惕中东局势/AI发展/汇率波动等物价上行风险，"
    "潜在通胀存在超2%风险。植田记者会鹰派但无预设节奏：汇率是政策判断'非常重要的因素之一'；"
    "'所謂每次會議，當然也包括下一次會議'（1月会议不排除）；春斗薪资谈判是重要观察项；"
    "当日11月核心CPI 2.6%（2025-11来最高，连续63个月同比上涨）决议前落地。"
    "来源: cnfin新华财经×2+中新经纬+证券时报+中央社×2+新华社/京报+腾讯/金融时报+共同网+新京报 9源 ✅ [_fill_20261219]"
)

UMICH_NOTES_APPEND = (
    "【2026-12-19回填】actual=56.4 ✅超预期（终值由初值55.7上修，预期55.8财联社/东财口径、新浪7x24口径55.7分歧标注；"
    "11月终值51.5，连续第二个月回升=10个月高点；增幅集中在民主党与独立选民=中期选举后政治分化）。"
    "分项: 现况指数五个月高点/预期指数2025-02来最高/5年经济前景2025-06来最高；仅8%消费者预计未来一年商业环境良好（持平上月）。"
    "通胀预期: 1年3.5%（预期3.4，与初值持平、为2月来最低；上月3.7%）；5-10年3.2%（初值3.2持平）。"
    "汽油价格下跌+假日折扣支撑耐用品购买意愿。来源: 财联社+东方财富+新浪×2+格隆汇+网易/智通+中财网 6源 ✅ [_fill_20261219]"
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
    if '[_fill_20261219]' in n:
        return False  # idempotent
    e['notes'] = (n + ' ' + text).strip() if n else text
    return True

def main():
    cal = load()
    changed = []

    # 1) BoJ
    e = find(cal, 'JP_BOJ_20261218')
    assert e is not None, 'JP_BOJ_20261218 not found'
    if e.get('actual') is None:
        e['actual'] = 1.5
        e['status'] = 'released'
        assert append_notes(e, BOJ_NOTES_APPEND)
        changed.append('JP_BOJ_20261218 actual=1.5')

    # 2) Michigan final
    e = find(cal, 'US_MICHIGAN_SENTIMENT_20261218')
    assert e is not None, 'US_MICHIGAN_SENTIMENT_20261218 not found'
    if e.get('actual') is None:
        e['actual'] = 56.4
        if e.get('forecast') is None:
            e['forecast'] = 55.8
        e['status'] = 'released'
        assert append_notes(e, UMICH_NOTES_APPEND)
        changed.append('US_MICHIGAN_SENTIMENT_20261218 actual=56.4 fc=55.8')

    save(cal)

    # read-back assert
    cal2 = load()
    a = find(cal2, 'JP_BOJ_20261218')
    b = find(cal2, 'US_MICHIGAN_SENTIMENT_20261218')
    assert a['actual'] == 1.5 and a['status'] == 'released' and '[_fill_20261219]' in a['notes'], 'BoJ read-back failed'
    assert b['actual'] == 56.4 and b['status'] == 'released' and '[_fill_20261219]' in b['notes'], 'UMich read-back failed'
    assert a['forecast'] == 1.5 and a['previous'] == 1.25, 'BoJ fc/prev polluted'
    assert b['previous'] == 55.7, 'UMich prev polluted'

    if not changed:
        print('IDEMPOTENT: already filled, no changes')
    else:
        for c in changed:
            print('FILLED:', c)
    print('READ-BACK ALL OK')

if __name__ == '__main__':
    main()
