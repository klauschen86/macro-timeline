#!/usr/bin/env python3
"""
宏观数据日历生成器
基于已知发布规律，自动生成未来N个月的宏观数据发布日历
"""

import json
import os
from datetime import date, datetime, timedelta
from calendar import monthrange


# ============================================================
# 数据发布规律定义
# ============================================================

# 辅助函数：获取某月第N个星期X的日期
def nth_weekday(year, month, weekday, n):
    """返回 year/month 的第n个 weekday (0=Mon, 6=Sun)"""
    first_day = date(year, month, 1)
    first_wd = first_day.weekday()
    days_until = (weekday - first_wd) % 7
    result = first_day + timedelta(days=days_until + (n - 1) * 7)
    if result.month != month:
        return None
    return result


def last_weekday(year, month, weekday):
    """返回 year/month 的最后一个 weekday"""
    last_day = date(year, month, monthrange(year, month)[1])
    offset = (last_day.weekday() - weekday) % 7
    return last_day - timedelta(days=offset)


def first_business_day(year, month):
    """返回 year/month 的第一个工作日（周一至周五，跳过假设的节假日）"""
    d = date(year, month, 1)
    while d.weekday() >= 5:  # 周六或周日
        d += timedelta(days=1)
    return d


def nth_business_day(year, month, n):
    """返回 year/month 的第n个工作日（跳过周末；2026-09-03 新增，财新服务业PMI用）"""
    d = date(year, month, 1)
    count = 0
    last = monthrange(year, month)[1]
    while d.day <= last:
        if d.weekday() < 5:
            count += 1
            if count == n:
                return d
        d += timedelta(days=1)
    return None


def last_business_day(year, month):
    """月末最后一个工作日（仅跳过周末；日本年末休市等节假日靠 DATE_OVERRIDES 处理）"""
    if month == 12:
        d = date(year, 12, 31)
    else:
        d = date(year, month + 1, 1) - timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def around_day(year, month, day, max_adjust=2):
    """返回某月大致第day天，自动调整到工作日"""
    last = monthrange(year, month)[1]
    actual_day = min(day, last)
    d = date(year, month, actual_day)
    # 如果是周末，往后调整
    attempts = 0
    while d.weekday() >= 5 and attempts < max_adjust:
        d += timedelta(days=1)
        attempts += 1
    return d


def friday_after_day(year, month, day):
    """返回某月第day天（含）之后的首个周五（日本CPI等发布日规律）"""
    last = monthrange(year, month)[1]
    actual_day = min(day, last)
    d = date(year, month, actual_day)
    while d.weekday() != 4:  # 4=Friday
        d += timedelta(days=1)
    return d


# ============================================================
# 指标定义
# ============================================================

INDICATORS = {
    # ---- 中国 ----
    "CN_PMI_MFG": {
        "country": "CN", "country_name": "中国",
        "indicator": "官方制造业PMI", "indicator_en": "Manufacturing PMI",
        "frequency": "月度", "importance": 3,
        "release_time": "09:30", "timezone": "BJS",
        "source": "国家统计局", "source_url": "https://www.stats.gov.cn/",
        "unit": "",
        # NBS 官方发布日程：每月最后一日 9:30 发布当月 PMI（含周末，先例 2024-08-31 周六、2026-08-31 周一）。
        # 2026-09-22 根治：原"最后一个周一"算式致 6/29、9/28、11/1 等日期错位 + 7月整月缺事件
        "calc": lambda y, m: date(y, m, monthrange(y, m)[1]),
        # PMI 为当月调查当月发布：period = 发布月（+1 相对默认"发布月-1"）
        "period_extra_offset": 1,
    },
    "CN_PMI_NONMFG": {
        "country": "CN", "country_name": "中国",
        "indicator": "官方非制造业PMI", "indicator_en": "Non-Manufacturing PMI",
        "frequency": "月度", "importance": 3,
        "release_time": "09:30", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "",
        # 同 CN_PMI_MFG：每月最后一日 9:30 发布当月值（2026-09-22 根治）
        "calc": lambda y, m: date(y, m, monthrange(y, m)[1]),
        "period_extra_offset": 1,
    },
    "CN_CAIXIN_PMI": {
        "country": "CN", "country_name": "中国",
        "indicator": "财新制造业PMI", "indicator_en": "Caixin Manufacturing PMI",
        "frequency": "月度", "importance": 2,
        "release_time": "09:45", "timezone": "BJS",
        "source": "财新/Markit",
        "unit": "",
        "calc": lambda y, m: around_day(y, m, 1, 2)
    },
    "CN_CAIXIN_SERVICES_PMI": {
        "country": "CN", "country_name": "中国",
        "indicator": "财新服务业PMI", "indicator_en": "Caixin Services PMI",
        "frequency": "月度", "importance": 2,
        "release_time": "09:45", "timezone": "BJS",
        "source": "财新/S&P Global",
        "unit": "",
        # 2026-09-03 新增：实测发布日=数据月次月第3个工作日（8月数据9/3发、7月数据8/5发；制造业后1-2个工作日）
        "calc": lambda y, m: nth_business_day(y, m, 3)
    },
    "CN_CPI": {
        "country": "CN", "country_name": "中国",
        "indicator": "CPI 居民消费价格指数（同比）", "indicator_en": "CPI YoY",
        "frequency": "月度", "importance": 3,
        "release_time": "09:30", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 9, 2)
    },
    "CN_PPI": {
        "country": "CN", "country_name": "中国",
        "indicator": "PPI 工业生产者出厂价格指数（同比）", "indicator_en": "PPI YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "09:30", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 9, 2)
    },
    "CN_TRADE": {
        "country": "CN", "country_name": "中国",
        "indicator": "进出口贸易数据", "indicator_en": "Trade Balance",
        "frequency": "月度", "importance": 2,
        "release_time": "11:00", "timezone": "BJS",
        "source": "海关总署",
        "unit": "亿美元",
        "calc": lambda y, m: around_day(y, m, 10, 3)
    },
    "CN_M2": {
        "country": "CN", "country_name": "中国",
        "indicator": "M2 货币供应量（同比）", "indicator_en": "M2 Money Supply YoY",
        "frequency": "月度", "importance": 3,
        "release_time": "16:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 12, 3)
    },
    "CN_SOCIAL_FINANCING": {
        "country": "CN", "country_name": "中国",
        "indicator": "社会融资规模", "indicator_en": "Aggregate Financing",
        "frequency": "月度", "importance": 3,
        "release_time": "16:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "亿元",
        "calc": lambda y, m: around_day(y, m, 12, 3)
    },
    "CN_NEW_LOANS": {
        "country": "CN", "country_name": "中国",
        "indicator": "新增人民币贷款", "indicator_en": "New Yuan Loans",
        "frequency": "月度", "importance": 2,
        "release_time": "16:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "亿元",
        "calc": lambda y, m: around_day(y, m, 12, 3)
    },
    "CN_GDP": {
        "country": "CN", "country_name": "中国",
        "indicator": "GDP 国内生产总值（同比）", "indicator_en": "GDP YoY",
        "frequency": "季度", "importance": 3,
        "release_time": "10:00", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, {1: 1, 4: 4, 7: 7, 10: 10}[m], 16, 3) if m in (1, 4, 7, 10) else None
    },
    "CN_INDUSTRIAL": {
        "country": "CN", "country_name": "中国",
        "indicator": "规模以上工业增加值（同比）", "indicator_en": "Industrial Production YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 15, 3)
    },
    "CN_RETAIL": {
        "country": "CN", "country_name": "中国",
        "indicator": "社会消费品零售总额（同比）", "indicator_en": "Retail Sales YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 15, 3)
    },
    "CN_FAI": {
        "country": "CN", "country_name": "中国",
        "indicator": "固定资产投资（累计同比）", "indicator_en": "Fixed Asset Investment YTD YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 15, 3)
    },
    "CN_LPR_1Y": {
        "country": "CN", "country_name": "中国",
        "indicator": "贷款市场报价利率 LPR（1年期）", "indicator_en": "Loan Prime Rate 1Y",
        "frequency": "月度", "importance": 3,
        "release_time": "09:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 20, 2)
    },
    "CN_LPR_5Y": {
        "country": "CN", "country_name": "中国",
        "indicator": "LPR（5年期以上）", "indicator_en": "Loan Prime Rate 5Y",
        "frequency": "月度", "importance": 3,
        "release_time": "09:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 20, 2)
    },
    "CN_FX_RESERVES": {
        "country": "CN", "country_name": "中国",
        "indicator": "外汇储备", "indicator_en": "FX Reserves",
        "frequency": "月度", "importance": 2,
        "release_time": "16:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "亿美元",
        "calc": lambda y, m: around_day(y, m, 7, 2)
    },
    "CN_GOLD_RESERVES": {
        "country": "CN", "country_name": "中国",
        "indicator": "黄金储备（万盎司）", "indicator_en": "Gold Reserves",
        "frequency": "月度", "importance": 2,
        "release_time": "16:00", "timezone": "BJS",
        "source": "中国人民银行",
        "unit": "万盎司",
        # 2026-09-07 新增：与外汇储备同日发布（每月7日左右，遇周末顺延），实测 8/7 发布 7 月末 7608 万盎司
        "calc": lambda y, m: around_day(y, m, 7, 2)
    },
    "CN_UNEMPLOYMENT": {
        "country": "CN", "country_name": "中国",
        "indicator": "城镇调查失业率", "indicator_en": "Surveyed Unemployment Rate",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "BJS",
        "source": "国家统计局",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 15, 3)
    },

    # ---- 美国 ----
    "US_ISM_MFG": {
        "country": "US", "country_name": "美国",
        "indicator": "ISM 制造业PMI", "indicator_en": "ISM Manufacturing PMI",
        "frequency": "月度", "importance": 3,
        "release_time": "10:00", "timezone": "EST",
        "source": "Institute for Supply Management",
        "unit": "",
        "calc": lambda y, m: first_business_day(y, m)
    },
    "US_ISM_SERVICES": {
        "country": "US", "country_name": "美国",
        "indicator": "ISM 非制造业PMI", "indicator_en": "ISM Services PMI",
        "frequency": "月度", "importance": 3,
        "release_time": "10:00", "timezone": "EST",
        "source": "Institute for Supply Management",
        "unit": "",
        "calc": lambda y, m: around_day(y, m, 3, 2)
    },
    "US_ADP": {
        "country": "US", "country_name": "美国",
        "indicator": "ADP 就业人数", "indicator_en": "ADP Employment Change",
        "frequency": "月度", "importance": 3,
        "release_time": "20:15", "timezone": "BJS",
        "source": "ADP", "source_url": "https://adpemploymentreport.com/",
        "unit": "万",
        # 2026-09-03 新增：实测每月首个周三发布（9/2 发布8月、8/5 发布7月），BJS 20:15
        "calc": lambda y, m: nth_weekday(y, m, 2, 1)
    },
    "US_NFP": {
        "country": "US", "country_name": "美国",
        "indicator": "非农就业人数", "indicator_en": "Non-Farm Payrolls",
        "frequency": "月度", "importance": 3,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Labor Statistics",
        "unit": "万人",
        "calc": lambda y, m: nth_weekday(y, m, 4, 1)
    },
    "US_UNEMPLOYMENT": {
        "country": "US", "country_name": "美国",
        "indicator": "失业率", "indicator_en": "Unemployment Rate",
        "frequency": "月度", "importance": 3,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Labor Statistics",
        "unit": "%",
        "calc": lambda y, m: nth_weekday(y, m, 4, 1)
    },
    "US_CPI": {
        "country": "US", "country_name": "美国",
        "indicator": "CPI 消费者物价指数（同比）", "indicator_en": "CPI YoY",
        "frequency": "月度", "importance": 3,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Labor Statistics",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 12, 3)
    },
    "US_CORE_CPI": {
        "country": "US", "country_name": "美国",
        "indicator": "核心CPI（同比）", "indicator_en": "Core CPI YoY",
        "frequency": "月度", "importance": 3,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Labor Statistics",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 12, 3)
    },
    "US_PPI": {
        "country": "US", "country_name": "美国",
        "indicator": "PPI 生产者物价指数（同比）", "indicator_en": "PPI YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Labor Statistics",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 14, 3)
    },
    "US_RETAIL": {
        "country": "US", "country_name": "美国",
        "indicator": "零售销售（环比）", "indicator_en": "Retail Sales MoM",
        "frequency": "月度", "importance": 2,
        "release_time": "08:30", "timezone": "EST",
        "source": "Census Bureau",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 16, 3)
    },
    "US_FOMC": {
        "country": "US", "country_name": "美国",
        "indicator": "美联储利率决议", "indicator_en": "FOMC Rate Decision",
        "frequency": "每年8次", "importance": 3,
        "release_time": "14:00", "timezone": "EST",
        "source": "Federal Reserve",
        "unit": "%",
        "calc": lambda y, m: None  # FOMC需要特殊处理
    },
    "US_GDP": {
        "country": "US", "country_name": "美国",
        "indicator": "GDP 环比折年率（初值）", "indicator_en": "GDP QoQ Annualized (Advance)",
        "frequency": "季度", "importance": 3,
        "release_time": "08:30", "timezone": "EST",
        "source": "Bureau of Economic Analysis",
        "unit": "%",
        "calc": lambda y, m: around_day(y, {1: 25, 4: 29, 7: 30, 10: 29}[m], 0) if m in (1, 4, 7, 10) else None
    },
    "US_DURABLE_GOODS": {
        "country": "US", "country_name": "美国",
        "indicator": "耐用品订单（环比）", "indicator_en": "Durable Goods Orders MoM",
        "frequency": "月度", "importance": 2,
        "release_time": "08:30", "timezone": "EST",
        "source": "Census Bureau",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 26, 3)
    },
    "US_CONSUMER_CONF": {
        "country": "US", "country_name": "美国",
        "indicator": "谘商会消费者信心指数", "indicator_en": "Consumer Confidence",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "EST",
        "source": "Conference Board",
        "unit": "",
        "calc": lambda y, m: last_weekday(y, m, 1)  # Last Tuesday
    },
    "US_NEW_HOME_SALES": {
        "country": "US", "country_name": "美国",
        "indicator": "新屋销售（年化）", "indicator_en": "New Home Sales",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "EST",
        "source": "Census Bureau",
        "unit": "万套",
        "calc": lambda y, m: around_day(y, m, 25, 3)
    },
    "US_EXISTING_HOME": {
        "country": "US", "country_name": "美国",
        "indicator": "成屋销售（年化）", "indicator_en": "Existing Home Sales",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "EST",
        "source": "National Association of Realtors",
        "unit": "万套",
        # 2026-09-20 根治：NAR 惯例于次月 10 日左右 10:00 ET（22:00 BJS）发布上月数据
        # （实测：8月数据 9/10 发布、7月数据 8/11、5月数据 6/9），原 21 日系模式错误
        "calc": lambda y, m: around_day(y, m, 10, 3)
    },
    "US_JOBLESS_CLAIMS": {
        "country": "US", "country_name": "美国",
        "indicator": "初请失业金人数", "indicator_en": "Initial Jobless Claims",
        "frequency": "周度", "importance": 2,
        "release_time": "08:30", "timezone": "EST",
        "source": "Department of Labor",
        "unit": "万人",
        "calc": lambda y, m: None  # 每周四，需要特殊处理
    },

    # ---- 欧元区 ----
    "EU_CPI_FLASH": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "CPI 初值（同比）", "indicator_en": "CPI Flash Estimate YoY",
        "frequency": "月度", "importance": 3,
        "release_time": "11:00", "timezone": "CET",
        "source": "Eurostat",
        "unit": "%",
        "calc": lambda y, m: last_weekday(y, m, 0)  # Last working day of month
    },
    "EU_GDP_FLASH": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "GDP 环比初值", "indicator_en": "GDP QoQ Flash",
        "frequency": "季度", "importance": 3,
        "release_time": "11:00", "timezone": "CET",
        "source": "Eurostat",
        "unit": "%",
        "calc": lambda y, m: around_day(y, {1: 30, 4: 30, 7: 31, 10: 31}[m], 0) if m in (1, 4, 7, 10) else None
    },
    "EU_PMI_MFG_FLASH": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "制造业PMI 初值", "indicator_en": "Manufacturing PMI Flash",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "CET",
        "source": "S&P Global / HCOB",
        "unit": "",
        "calc": lambda y, m: around_day(y, m, 23, 2)
    },
    # 2026-09-23 新增：S&P Global/HCOB 每月同日同刻发布服务业+综合初值（此前只有制造业）
    "EU_PMI_SVC_FLASH": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "服务业PMI 初值", "indicator_en": "Services PMI Flash",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "CET",
        "source": "S&P Global / HCOB",
        "unit": "",
        "calc": lambda y, m: around_day(y, m, 23, 2)
    },
    "EU_PMI_COMPOSITE_FLASH": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "综合PMI 初值", "indicator_en": "Composite PMI Flash",
        "frequency": "月度", "importance": 2,
        "release_time": "10:00", "timezone": "CET",
        "source": "S&P Global / HCOB",
        "unit": "",
        "calc": lambda y, m: around_day(y, m, 23, 2)
    },
    "EU_ECB": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "欧洲央行利率决议", "indicator_en": "ECB Rate Decision",
        "frequency": "约6周", "importance": 3,
        "release_time": "14:15", "timezone": "CET",
        "source": "European Central Bank",
        "unit": "%",
        "calc": lambda y, m: None  # 需要特殊处理
    },
    "EU_RETAIL": {
        "country": "EU", "country_name": "欧元区",
        "indicator": "零售销售（环比）", "indicator_en": "Retail Sales MoM",
        "frequency": "月度", "importance": 1,
        "release_time": "11:00", "timezone": "CET",
        "source": "Eurostat",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 6, 2)
    },

    # ---- 美国·地方联储调查（当月数据当月发布，period=发布月 → period_extra_offset=1）----
    "US_DALLAS_FED": {
        "country": "US", "country_name": "美国",
        "indicator": "达拉斯联储制造业指数", "indicator_en": "Dallas Fed Manufacturing Business Index",
        "frequency": "月度", "importance": 3,
        "release_time": "22:30", "timezone": "BJS",
        "source": "Dallas Fed",
        "source_url": "https://www.dallasfed.org/research/survey/tmos",
        "unit": "",
        # 当月最后周一 10:30 ET=22:30 BJS 发布（TE/investing：2026 Jun 6/29、Jul 7/27、Aug 8/31、Sep 9/28 吻合）；
        # Memorial Day 周一休市顺延周二（2026-05 实为 5/26，investing 确认）；数据期=发布月
        "period_extra_offset": 1,
        "calc": lambda y, m: last_weekday(y, m, 0)
    },
    "US_DALLAS_FED_SERVICES": {
        "country": "US", "country_name": "美国",
        "indicator": "达拉斯联储服务业活动指数", "indicator_en": "Dallas Fed Services Business Activity Index",
        "frequency": "月度", "importance": 2,
        "release_time": "22:30", "timezone": "BJS",
        "source": "Dallas Fed",
        "source_url": "https://www.dallasfed.org/research/survey/tsos",
        "unit": "",
        # 发布日=制造业版次日（TE：2026 Jul 7/28、Aug 9/1[8/31+1 跨月]、Sep 9/29 三点吻合）；
        # ⚠️ 5月 Memorial Day 特例：mfg 顺延周二 → svc 实际或为周三，未核实，模式仍按"末周一+1"
        "period_extra_offset": 1,
        "calc": lambda y, m: last_weekday(y, m, 0) + timedelta(days=1)
    },

    # ---- 日本 ----
    "JP_CPI": {
        "country": "JP", "country_name": "日本",
        "indicator": "CPI 全国（同比）", "indicator_en": "National CPI YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "08:30", "timezone": "JST",
        "source": "Statistics Bureau of Japan",
        "unit": "%",
        # 日本 CPI 发布规律：每月19日之后的首个周五（实测 2026-01-23/03-20/04-24/05-22/08-21 均为周五）
        "calc": lambda y, m: friday_after_day(y, m, 19)
    },
    "JP_BOJ": {
        "country": "JP", "country_name": "日本",
        "indicator": "日本央行利率决议", "indicator_en": "BOJ Rate Decision",
        "frequency": "约6周", "importance": 3,
        "release_time": "11:00", "timezone": "JST",
        "source": "Bank of Japan",
        "unit": "%",
        "calc": lambda y, m: None
    },
    "JP_GDP": {
        "country": "JP", "country_name": "日本",
        "indicator": "GDP 环比折年率（初值）", "indicator_en": "GDP QoQ Annualized (Prelim)",
        "frequency": "季度", "importance": 2,
        "release_time": "08:50", "timezone": "JST",
        "source": "Cabinet Office",
        "unit": "%",
        "calc": lambda y, m: around_day(y, {2: 16, 5: 17, 8: 15, 11: 15}[m], 0) if m in (2, 5, 8, 11) else None
    },
    "JP_INDUSTRIAL": {
        "country": "JP", "country_name": "日本",
        "indicator": "工业产出（环比初值）", "indicator_en": "Industrial Production MoM Prelim",
        "frequency": "月度", "importance": 2,
        "release_time": "08:50", "timezone": "JST",
        "source": "METI",
        "unit": "%",
        # METI 速报真实规律=次月最后营业日 08:50 JST（X月数据于X+1月末发布），
        # 原模式"最后周一"系统性错位（2026-09-28 investing 全表+FXBlue+Econoday 三源根治）：
        "calc": lambda y, m: last_business_day(y, m)
    },

    # ---- 英国 ----
    "UK_CPI": {
        "country": "UK", "country_name": "英国",
        "indicator": "CPI（同比）", "indicator_en": "CPI YoY",
        "frequency": "月度", "importance": 2,
        "release_time": "07:00", "timezone": "BST",
        "source": "Office for National Statistics",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 17, 3)
    },
    "UK_BOE": {
        "country": "UK", "country_name": "英国",
        "indicator": "英国央行利率决议", "indicator_en": "BOE Rate Decision",
        "frequency": "约6周", "importance": 3,
        "release_time": "12:00", "timezone": "BST",
        "source": "Bank of England",
        "unit": "%",
        "calc": lambda y, m: None
    },
    "UK_GDP": {
        "country": "UK", "country_name": "英国",
        "indicator": "GDP 环比", "indicator_en": "GDP MoM",
        "frequency": "月度", "importance": 2,
        "release_time": "07:00", "timezone": "BST",
        "source": "Office for National Statistics",
        "unit": "%",
        "calc": lambda y, m: around_day(y, m, 13, 3),
        # ONS 月度 GDP 滞后约 6 周：9/11 发布 7 月数据（period = 发布月 - 2）
        "period_extra_offset": -1,
    },
}


# ============================================================
# 官方日历日期覆盖（根治模式日期偏差回滚 · 2026-09-12 落地）
# 依据：BLS 官方日历 bls.gov/schedule/2026/ + FRED 双源核实（2026-09-10）、
#       ONS 月度 GDP 实际发布（2026-09-11 发布 2026-07 数据）。
# 背景：around_day 模式推算与真实发布日有偏差（如 9 月 CPI 实际 9/11 而非 9/14），
#       此前靠事后补丁修改 release_date，但 run_daily 重生成时按模式日期回滚（踩坑 3 次）。
#       现改为生成期直接产出正确日期（id 含日期也随之正确），merge 按 id 合并不再回滚。
# key: (INDICATORS key, "YYYY-MM") -> 真实发布日 ISO
# ============================================================
DATE_OVERRIDES = {
    ("US_CPI", "2026-09"): "2026-09-11",
    ("US_CORE_CPI", "2026-09"): "2026-09-11",
    ("US_PPI", "2026-09"): "2026-09-10",
    ("UK_GDP", "2026-09"): "2026-09-11",
    ("US_CPI", "2026-10"): "2026-10-14",
    ("US_CORE_CPI", "2026-10"): "2026-10-14",
    ("US_PPI", "2026-10"): "2026-10-15",
    # 2026-10-16 补充（央行 10/14 官网披露 2026 年前三季度金融统计数据报告——新华财经/央广网/
    # 中新网 3 源一致，早于模式日期 10/15；美 9 月零售销售 Census 10/15 20:30 BJS 与 PPI 同日发布
    # （21财经/财闻快讯多源），原模式日期 10/16 错位）：
    ("CN_M2", "2026-10"): "2026-10-14",
    ("CN_SOCIAL_FINANCING", "2026-10"): "2026-10-14",
    ("CN_NEW_LOANS", "2026-10"): "2026-10-14",
    ("US_RETAIL", "2026-10"): "2026-10-15",
    # 2026-10-13 补充（ONS 官方 release 页 ons.gov.uk/releases/gdpmonthlyestimateukaugust2026timeseries：
    # 8月 GDP 于 15 October 2026 7:00am（伦敦时间 BST）发布、页面明示"not yet published"，
    # marketbusinessnews+siften 双源佐证（10/15 随 Blue Book 2026 年度国民账户修订重开全时间序列）；
    # 9月数据 Gate.io 日历 11/12 15:00 BJS（07:00 GMT，单源，届时以 ONS 官方核实）：
    ("UK_GDP", "2026-10"): "2026-10-15",
    ("UK_GDP", "2026-11"): "2026-11-12",
    # 2026-12-14 补充（ONS 12-11 周五发布 10 月 GDP 环比 0.0%，bizbritain 引 ONS "11 December" +
    # 同花顺"上周五"+prometheus 3 源✅，原模式 around_day(13,3) 生成 12-14 偏早）：
    ("UK_GDP", "2026-12"): "2026-12-11",
    # 2026-09-13 补充（多源核实：央广网/新华财经/JEC 3源确认2月CPI于3/11发布；
    # 金融时报+智汇研Wind确认7月金融数据于8/14发布）：
    ("US_CPI", "2026-03"): "2026-03-11",
    ("US_CORE_CPI", "2026-03"): "2026-03-11",
    ("CN_M2", "2026-08"): "2026-08-14",
    ("CN_SOCIAL_FINANCING", "2026-08"): "2026-08-14",
    ("CN_NEW_LOANS", "2026-08"): "2026-08-14",
    # 2026-09-17 补充（ONS 官方 16 September 2026 发布 8 月 CPI，中新社伦敦9/16电+ONS官网 2 源）：
    ("UK_CPI", "2026-09"): "2026-09-16",
    # 2026-12-17 补充（ONS 12-16 周三 07:00 GMT 发布 11 月 CPI 同比 3.6%，新华财经+中新社+cnfin
    # 早知道+新浪 4 源✅；10月 CPI 亦系 11-18 周三发布（11-19 批核实，新华财经/中新社/央视/财联社/
    # 新华社 5 源），原模式 around_day(17,3) 系统性偏早——11月遗留根治一并落地）：
    ("UK_CPI", "2026-11"): "2026-11-18",
    ("UK_CPI", "2026-12"): "2026-12-16",
    # 2026-09-17 补充（MoneyDJ 2026-09-16：日本 8 月全国 CPI 于 9/18 07:30 BJS 发布）：
    ("JP_CPI", "2026-09"): "2026-09-18",
    # 2026-09-20 补充（US_EXISTING_HOME 全系列日期错位根治，FRED/TE/NAR官方 3源核实）：
    # 8月数据 9/10 发布（FRED Updated Sep 10 + TE 2026-09-10 14:00 GMT）、
    # 7月数据 8/11（TE）、5月数据 6/9（NAR 官方新闻稿 WASHINGTON June 9, 2026）、
    # 10月发布日 10/13（FRED Next Release Date: Oct 13, 2026）：
    ("US_EXISTING_HOME", "2026-06"): "2026-06-09",
    ("US_EXISTING_HOME", "2026-08"): "2026-08-11",
    ("US_EXISTING_HOME", "2026-09"): "2026-09-10",
    ("US_EXISTING_HOME", "2026-10"): "2026-10-13",
    ("US_EXISTING_HOME", "2026-11"): "2026-11-12",
    # 2026-09-21 补充（LPR 发布规则：每月20日 09:00，遇法定节假日顺延、周末不顺延
    # —— PBOC 官网 2024-07-22 公告"发布时间由每月20日上午9:15调整为9:00"；
    # 9月LPR 5源（央广网/中国经济网/新浪/东财债市早参/forexhsn，均引全国银行间同业拆借中心）
    # 确认 9/20 周日照常发布；先例：2024-01-20 周六照发。12/20 为周日，同规则预置）：
    # 2026-12-20 修正（原地改值）：12月LPR实际12-21（周一）发布——腾讯新闻今日稿明确"12月21日公布"，
    # 今日09:47过发布时点无快讯；官方大事记2026-06-20周六→6/22发布、2025-12-20周六→12/22发布，
    # 遇周末顺延惯例（2026-09-20周日当日发布系历史特例）：
    ("CN_LPR_1Y", "2026-09"): "2026-09-20",
    ("CN_LPR_5Y", "2026-09"): "2026-09-20",
    ("CN_LPR_1Y", "2026-12"): "2026-12-21",
    ("CN_LPR_5Y", "2026-12"): "2026-12-21",
    # 2026-09-22 补充（NY Fed 官方日历 i-sep26print：Census 新屋销售 9/24、耐用品订单初值 9/25；
    # Eurostat 官方 euro-indicators 日历：8月 flash 于 9/1 11:00 CEST 发布——注意欧元区 flash
    # 并非"发布月最后一日"而是次月初：9月 flash 10/2（Eurostat 日历 + 英国下议院图书馆双源）、
    # 10月 flash 11/4、11月 flash 12/1（financecalendar.com 全表交叉核实）；
    # 2026-09 无任何 flash 发布 → 用 "SKIP" 抑制模式误生成）：
    ("US_NEW_HOME_SALES", "2026-09"): "2026-09-24",
    ("US_DURABLE_GOODS", "2026-09"): "2026-09-25",
    # 2026-09-23 补充（欧元区 PMI 初值真实发布日多源核实：wealthbranch 日历 +
    # investing.com HK 双源一致——7月 flash 7/24 16:00 HKT、8月 flash 8/21 16:00 HKT，
    # 9月 9/23 与模式日期吻合；发布时点 10:00 CEST=16:00 BJS=4:00 AM ET 三源交叉✅。
    # EU_PMI_SVC_FLASH / EU_PMI_COMPOSITE_FLASH 与制造业初值同日同刻发布）：
    ("EU_PMI_MFG_FLASH", "2026-07"): "2026-07-24",
    ("EU_PMI_MFG_FLASH", "2026-08"): "2026-08-21",
    ("EU_PMI_SVC_FLASH", "2026-07"): "2026-07-24",
    ("EU_PMI_SVC_FLASH", "2026-08"): "2026-08-21",
    ("EU_PMI_COMPOSITE_FLASH", "2026-07"): "2026-07-24",
    ("EU_PMI_COMPOSITE_FLASH", "2026-08"): "2026-08-21",
    ("EU_CPI_FLASH", "2026-08"): "2026-09-01",
    ("EU_CPI_FLASH", "2026-09"): "SKIP",
    ("EU_CPI_FLASH", "2026-10"): "2026-10-02",
    ("EU_CPI_FLASH", "2026-11"): "2026-11-04",
    ("EU_CPI_FLASH", "2026-12"): "2026-12-01",
    # 2026-09-27 补充（ADP 真实规律=非农发布日前周三，非机械"每月首个周三"：
    # 9月 ADP 于 9/30 20:15 BJS 发布（Homebuyer 日历；10/2 周五非农前）——
    # 10月首个周三 10/7 晚于 10/2 非农，模式生成 US_ADP_20261007 为幽灵事件，
    # override 改写为真实发布日 9/30；11月（11/4）与 12月（12/2）模式日期
    # 恰与非农前周三吻合，无需处理。US_ADP_20261007 生成后 id 随日期同步改为 20260930）：
    ("US_ADP", "2026-10"): "2026-09-30",
    # 2026-09-28 补充（JP_INDUSTRIAL 全系列日期根治：METI 速报=次月最后营业日 08:50 JST，
    # 原模式"最后周一"系统性错位——investing.com 历史全表 + FXBlue + Econoday 三源核实：
    # 6月数据 7/31、7月数据 8/31、8月数据 9/30（Econoday 9/29 19:50 ET=9/30 08:50 JST）、
    # 9月数据 10/30；2025-12 因日本年末休市（12/29-31）提前至 12/26。
    # calc 已改 last_business_day，override 为防回滚双保险；2026-08 模式日期 8/31 本就正确）：
    ("JP_INDUSTRIAL", "2025-12"): "2025-12-26",
    ("JP_INDUSTRIAL", "2026-01"): "2026-01-30",
    ("JP_INDUSTRIAL", "2026-02"): "2026-02-27",
    ("JP_INDUSTRIAL", "2026-03"): "2026-03-31",
    ("JP_INDUSTRIAL", "2026-04"): "2026-04-30",
    ("JP_INDUSTRIAL", "2026-05"): "2026-05-29",
    ("JP_INDUSTRIAL", "2026-06"): "2026-06-30",
    ("JP_INDUSTRIAL", "2026-07"): "2026-07-31",
    ("JP_INDUSTRIAL", "2026-09"): "2026-09-30",
    ("JP_INDUSTRIAL", "2026-10"): "2026-10-30",
    # 2026-09-28 补充（达拉斯联储 Memorial Day 特例：2026-05 最后周一 5/25 为联邦假日，
    # 制造业版实际 5/26 周二发布（investing 确认）、服务业版按 mfg+1 规律推算 5/27）：
    ("US_DALLAS_FED", "2026-05"): "2026-05-26",
    ("US_DALLAS_FED_SERVICES", "2026-05"): "2026-05-27",
    # 2026-10-06 补充（财新 9 月双 PMI 提前至 9/30 发布：国庆假期惯例，
    # 2025-09-30 发布 2025 年 9 月服务业 52.9（新浪历史链）+ 2026-09-30 发布 2026 年 9 月
    # 制造业 52.1 / 服务业 51.6（AAstocks 9/30 10:17 + 橙新闻 + 信报 + Lloyds 多源），
    # 双年同惯例，勿再按"次月第 N 工作日"推到 10 月）：
    # 2026-10-07 修正：override key 语义=迭代月(发布月)——制造业 calc=around_day(m,1)，
    # 服务业 calc=nth_business_day(m,3)，均为"当月发布上月数据"。9 月数据提前至 9/30 发布
    # 应覆盖 10 月迭代（10/1、10/5），而非 9 月迭代（9/1、9/3 发布 8 月数据，历史正确勿动）。
    # 10-06 误写 2026-09 导致 10/1、10/5 幽灵事件每日复活（第2天验证发现）。
    ("CN_CAIXIN_PMI", "2026-10"): "2026-09-30",
    ("CN_CAIXIN_SERVICES_PMI", "2026-10"): "2026-09-30",
    # 2026-10-08 补充（澎湃新闻 10/7 引国家统计局：9月物价数据 10/14 9:30 发布，
    # 国庆月惯例推迟——原模式日期 10/9 系日历偏差；机构预测已写入事件 notes）：
    ("CN_CPI", "2026-10"): "2026-10-14",
    ("CN_PPI", "2026-10"): "2026-10-14",
    # 2026-10-12 补充（10月中旬中国数据模式日期系统性偏早，三组官方源核实）：
    # ① 贸易数据：国新办采访通知（中国网 2026-10-10）——10/14（周三）上午10:00 海关总署
    #    新闻发布会介绍 2026 年前三季度进出口情况；统计局官网发布预告栏 + 央广财经
    #    "下周看点"（10/11）双源印证。原模式 10/12 偏早。
    # ② 金融数据（M2/社融/新增贷款）：央行无官方预告，窗口 10/13-10/16（央广财经 10/11
    #    "9月金融数据或将在下周公布"；2025 年同期 9 月数据 10/15 发布先例；机构前瞻
    #    研报 10/4-10/11 密集发布）→ 暂按 10/15，实际发布后按真实日期修正。
    # ③ 经济数据 4 项 + GDP：国家统计局官网《2026年国家统计局主要统计信息发布日程表》
    #    官方确证——10/19（周一）10:00 国民经济运行情况（含 Q3 GDP/工业/社零/固投/失业率），
    #    10/20 9:30 季度主要行业增加值初步核算；原模式 10/15、10/16 偏早。
    ("CN_TRADE", "2026-10"): "2026-10-14",
    # 2026-10-16 修正: 央行 10/14 官网已实际发布(新华财经/央广网/中新网 3源), 10/15 暂按值作废;
    # 注意本条目在后,覆盖同 dict 前方 615-617 行同 key 条目(后赋值生效)
    ("CN_M2", "2026-10"): "2026-10-14",
    ("CN_SOCIAL_FINANCING", "2026-10"): "2026-10-14",
    ("CN_NEW_LOANS", "2026-10"): "2026-10-14",
    ("CN_INDUSTRIAL", "2026-10"): "2026-10-19",
    ("CN_RETAIL", "2026-10"): "2026-10-19",
    ("CN_FAI", "2026-10"): "2026-10-19",
    ("CN_UNEMPLOYMENT", "2026-10"): "2026-10-19",
    ("CN_GDP", "2026-10"): "2026-10-19",
    # 2026-11-09 补充（外管局 11/7 周六实际发布 10 月末外储与黄金储备——人民网 11/7 电+中证网+央广网
    # 3 源一致；模式 around_day(7,2) 遇周末顺延到 11-9（周一）错位，实际周六照发）：
    ("CN_FX_RESERVES", "2026-11"): "2026-11-07",
    ("CN_GOLD_RESERVES", "2026-11"): "2026-11-07",
    # 2026-12-22 补充（圣诞周提前发布根治）：
    # ① 欧元区12月PMI初值×3实际12-16（周三）17:00 BJS发布（格隆汇12-16 17:00快讯+
    #    mofcom驻波黑使馆经商处12-17稿+新浪/国开债市周报 3源✅）——圣诞周S&P惯例提前，
    #    同日美国PMI初值12-16发布互证（US_PMI_FLASH_20261216已录），原模式12-23系幽灵；
    # ② 11月耐用品订单初值12-23（周三）21:30 BJS（BEA日程，Yahoo财经下周備忘+同花顺CBCX
    #    +fxblue+heygotrade/TE 4源✅），原模式12-28错位。
    ("EU_PMI_MFG_FLASH", "2026-12"): "2026-12-16",
    ("EU_PMI_SVC_FLASH", "2026-12"): "2026-12-16",
    ("EU_PMI_COMPOSITE_FLASH", "2026-12"): "2026-12-16",
    ("US_DURABLE_GOODS", "2026-12"): "2026-12-23",
    # 2026-12-23 补充（初请圣诞周提前：DOL 惯例圣诞/感恩节周提前至周三，goldprice
    # 12-20~12-23 周预览"December 23 at 8:30am EST"+TE/heygotrade 多源✅，fxblue 报
    # 12-24 少数口径；与 2026-11-25 感恩节周先例一致。注意：初请系周度模式
    # generate_weekly_jobless_claims 独立生成、不走本 override，12-24 幽灵以
    # calendar.json notes 标注处理，此条仅作日期裁决记录）：
    ("US_JOBLESS_CLAIMS", "2026-12"): "2026-12-23",
}


# ============================================================
# FOMC 2026 会议日期（官方公布）
# ============================================================
FOMC_2026 = [
    ("2026-01-28", "2026-01-29"),
    ("2026-03-18", "2026-03-19"),
    ("2026-04-29", "2026-04-30"),
    ("2026-06-17", "2026-06-18"),
    ("2026-07-29", "2026-07-30"),
    ("2026-09-16", "2026-09-17"),
    ("2026-10-28", "2026-10-29"),
    ("2026-12-09", "2026-12-10"),
]


def generate_fomc_events():
    """生成FOMC事件"""
    events = []
    for start_str, end_str in FOMC_2026:
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
        events.append({
            "id": f"US_FOMC_{end_str}",
            "country": "US", "country_name": "美国",
            "indicator": "美联储利率决议（FOMC）", "indicator_en": "FOMC Rate Decision",
            "frequency": "每年8次", "importance": 3,
            "release_date": end_str,
            "release_time": "14:00", "timezone": "EST",
            "period": start_str[:7],
            "source": "Federal Reserve",
            "source_url": "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
            "unit": "%",
        })
    return events


def generate_weekly_jobless_claims(start_date, end_date):
    """生成每周初请失业金数据"""
    events = []
    current = start_date
    while current <= end_date:
        # 每个周四
        if current.weekday() == 3:
            events.append({
                "id": f"US_JOBLESS_CLAIMS_{current.strftime('%Y%m%d')}",
                "country": "US", "country_name": "美国",
                "indicator": "初请失业金人数", "indicator_en": "Initial Jobless Claims",
                "frequency": "周度", "importance": 2,
                "release_date": current.strftime("%Y-%m-%d"),
                "release_time": "08:30", "timezone": "EST",
                "period": (current - timedelta(days=7)).strftime("%Y-%m-%d"),
                "source": "Department of Labor",
                "source_url": "https://www.dol.gov/",
                "unit": "万人",
            })
        current += timedelta(days=1)
    return events


def generate_calendar(num_months=3, lookback_months=6):
    """生成未来N个月 + 回顾lookback_months个月的宏观数据日历"""
    today = date.today()
    events = []

    # 计算需要覆盖的月份范围：从 lookback_months 个月前开始
    start_month = today.replace(day=1)
    for _ in range(lookback_months):
        start_month = (start_month.replace(day=1) - timedelta(days=1)).replace(day=1)
    end_month = (today.replace(day=28) + timedelta(days=4 * 31)).replace(day=1)
    end_month = (end_month.replace(day=28) + timedelta(days=(num_months - 3) * 31)).replace(day=1)

    months = []
    current = start_month
    while current <= end_month:
        months.append((current.year, current.month))
        current = (current.replace(day=28) + timedelta(days=4)).replace(day=1)

    # 生成各指标事件
    for key, info in INDICATORS.items():
        calc_func = info.get("calc")
        if calc_func is None:
            continue
        for year, month in months:
            try:
                release_date = calc_func(year, month)
            except Exception:
                continue
            if release_date is None:
                continue
            # 官方日历覆盖：模式推算日期与真实发布日偏差时，以官方核实日期为准；
            # "SKIP" = 该月无真实发布，抑制模式误生成（2026-09-22 新增）
            _override = DATE_OVERRIDES.get((key, f"{year}-{month:02d}"))
            if _override == "SKIP":
                continue
            if _override:
                release_date = datetime.strptime(_override, "%Y-%m-%d").date()
            # 只保留从今天起的事件（以及过去30天内的历史事件）
            cutoff = today - timedelta(days=180)
            if release_date < cutoff:
                continue
            if release_date > today + timedelta(days=num_months * 31):
                continue

            # 计算数据期间
            if info["frequency"] == "月度":
                # period_extra_offset：部分指标真实数据期比"发布月-1"更早
                # （如英国月度 GDP：9/11 发布的是 7 月数据，滞后约 6 周）
                extra = info.get("period_extra_offset", 0)
                _total = year * 12 + (month - 1) - 1 + extra
                data_year, data_month = divmod(_total, 12)
                data_month += 1
                period = f"{data_year}-{data_month:02d}"
            elif info["frequency"] == "季度":
                quarter = (month - 1) // 3
                prev_quarter = quarter - 1 if quarter > 0 else 3
                prev_year = year if quarter > 0 else year - 1
                period = f"{prev_year}-Q{prev_quarter + 1}"
            else:
                period = f"{year}-{month:02d}"

            event = {
                "id": f"{key}_{release_date.strftime('%Y%m%d')}",
                "country": info["country"],
                "country_name": info["country_name"],
                "indicator": info["indicator"],
                "indicator_en": info["indicator_en"],
                "frequency": info["frequency"],
                "importance": info["importance"],
                "release_date": release_date.strftime("%Y-%m-%d"),
                "release_time": info["release_time"],
                "timezone": info["timezone"],
                "period": period,
                "source": info["source"],
                "source_url": info.get("source_url", ""),
                "unit": info.get("unit", ""),
            }
            events.append(event)

    # 生成 FOMC
    events.extend(generate_fomc_events())

    # 生成每周初请
    events.extend(generate_weekly_jobless_claims(today, today + timedelta(days=num_months * 31)))

    # 按发布日期排序
    events.sort(key=lambda e: e["release_date"])

    return events


def load_existing_calendar(filepath):
    """加载已有日历"""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("events", [])
    return []


def load_existing_results(filepath):
    """加载已有结果数据"""
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def merge_calendars(existing_events, new_events):
    """合并日历：保留已有事件的所有数据，永不覆盖 actual/forecast/previous"""
    existing_map = {e["id"]: e for e in existing_events}
    merged_ids = set()
    merged = []

    # 第一步：处理新事件（基于规则生成的），保留已有数据
    for new_event in new_events:
        eid = new_event["id"]
        merged_ids.add(eid)
        if eid in existing_map:
            old = existing_map[eid]
            # 核心铁律：如果 old 有 actual/forecast/previous，绝不能覆盖
            for field in ("actual", "forecast", "previous"):
                old_val = old.get(field)
                if old_val is not None and old_val != "":
                    new_event[field] = old_val
            # 状态：保留旧状态（released > pending > upcoming）
            old_status = old.get("status", "")
            if old_status in ("released", "pending"):
                new_event["status"] = old_status
            elif new_event.get("actual") is not None:
                new_event["status"] = "released"
            else:
                new_event["status"] = old_status if old_status else "upcoming"
            # 保留备注
            new_event["notes"] = old.get("notes", "")
        else:
            # 新事件，设为 upcoming
            new_event["status"] = "upcoming"
        merged.append(new_event)

    # 第二步：保留旧日历中不在新日历的事件（它们是已经收集的历史数据）
    for eid, old_event in existing_map.items():
        if eid not in merged_ids:
            merged.append(old_event)

    # 按日期排序
    merged.sort(key=lambda e: e.get("release_date", ""))

    return merged


def main():
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    calendar_file = os.path.join(data_dir, "calendar.json")

    # 生成新日历
    new_events = generate_calendar(num_months=2)

    # 合并已有数据
    existing_events = load_existing_calendar(calendar_file)
    merged_events = merge_calendars(existing_events, new_events)

    # 统计
    today = date.today()
    upcoming = [e for e in merged_events if e["release_date"] >= today.strftime("%Y-%m-%d")]
    past = [e for e in merged_events if e["release_date"] < today.strftime("%Y-%m-%d")]
    by_country = {}
    for e in merged_events:
        cn = e["country_name"]
        by_country[cn] = by_country.get(cn, 0) + 1

    output = {
        "meta": {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "generated_by": "generate_calendar.py",
            "timezone": "BJS (UTC+8)",
            "total_events": len(merged_events),
            "upcoming_events": len(upcoming),
            "past_30d_events": len(past),
            "by_country": by_country,
        },
        "events": merged_events,
    }

    with open(calendar_file, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"日历已生成: {calendar_file}")
    print(f"总计: {len(merged_events)} 条事件")
    print(f"即将发布: {len(upcoming)} 条")
    print(f"过去30天: {len(past)} 条")
    print(f"按国家分布: {by_country}")

    # 打印未来30天重要事件
    print("\n=== Next 30 Days Key Events ===")
    next_30 = [e for e in upcoming if e["release_date"] <= (today + timedelta(days=30)).strftime("%Y-%m-%d")]
    # Write summary to file to avoid encoding issues
    summary_lines = []
    for e in next_30[:30]:
        importance_star = "*" * e.get("importance", 1)
        line = f"  {e['release_date']} {importance_star} [{e['country_name']}] {e['indicator']}"
        summary_lines.append(line)
        print(line.encode('ascii', errors='replace').decode('ascii'))

    summary_file = os.path.join(data_dir, "summary.txt")
    with open(summary_file, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))
    print(f"\nSummary written to {summary_file}")


if __name__ == "__main__":
    main()
