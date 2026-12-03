"""Adapter for Japan National Tax Agency (NTA) 2026 (Reiwa 8) Individual Income Tax + Reconstruction Special Income Tax.

Original calculator (https://www.keisan.nta.go.jp/) is an interactive multi-step web filing wizard (確定申告書等作成コーナー).
Official secondary sources (same authority, NTA, as of 令和8年4月1日現在法令等 / Reiwa 8 = 2026):
  1. Tax Answer No. 2260 (所得税の税率):
     https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/2260.htm
     Published 7-bracket progressive income tax schedule, 2.1% Reconstruction Special Income Tax (復興特別所得税),
     and worked example (具体例: 課税される所得金額 7,000,000円 -> 所得税 974,000円, 復興特別所得税 20,454円).
  2. Tax Answer No. 1199 (基礎控除):
     https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1199.htm
     Published Reiwa 8 (令和8年分) Basic Deduction schedule (¥1,040,000 / ¥670,000 / ¥620,000 / ¥480,000 /
     ¥320,000 / ¥160,000 / ¥0 by total income).

Held raw official HTML copies in raw/JP_flkeisanntag0/nta_2260.html and nta_1199.html.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "JP_flkeisanntag0"
URL_2260 = "https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/2260.htm"
URL_1199 = "https://www.nta.go.jp/taxes/shiraberu/taxanswer/shotoku/1199.htm"
FILE_2260 = os.path.join(F.raw_dir(ID), "nta_2260.html")
FILE_1199 = os.path.join(F.raw_dir(ID), "nta_1199.html")

HEAD_KEY = "1100:incomeTax,復興特別所得税"

META = {
    "id": ID,
    "country": "JP",
    "model_year": 2026,
    "tax_year": "2026",
    "tax": "Individual income tax and 2.1% reconstruction special income tax (NTA Tax Answer No. 2260 & No. 1199)",
    "currency": "JPY",
    "kind": "table",
    "case_kind": "household",
    "points": True,
    "families": [
        {"name": "worked_example_2260", "income_key": "selfEmployment", "case": {"age": 62}},
        {"name": "all_brackets_and_basic_tiers", "income_key": "selfEmployment", "case": {"age": 62}},
    ],
    "headings": {
        HEAD_KEY: "NTA Reiwa 8 (2026) Income Tax + 2.1% Reconstruction Special Income Tax (Tax Answer No. 2260 & No. 1199)",
    },
    "url": "https://www.keisan.nta.go.jp/",
    "secondary_source": {
        "route": 3,
        "url": URL_2260,
        "snapshot": "2026-12-03 (令和8年4月1日現在法令等)",
        "note": "NTA Tax Answer No. 2260 (brackets + 2.1% surtax + 7M worked example) and No. 1199 (Reiwa 8 basic deduction tiers) held in raw/JP_flkeisanntag0/.",
    },
}


def _strip_tags(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def _parse_2260(html):
    if "令和8年4月1日現在法令等" not in html:
        raise ValueError("NTA No. 2260 does not show 令和8年4月1日現在法令等 (2026)")
    brackets = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cells = [_strip_tags(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) != 3:
            continue
        m_rate = re.search(r"(\d+)\s*[%％]", cells[1])
        m_ded = re.search(r"([\d,]+)円", cells[2])
        if not m_rate or not m_ded:
            continue
        rate = int(m_rate.group(1))
        ded = int(m_ded.group(1).replace(",", ""))
        m_hi = re.search(r"([\d,]+)円(?:まで|以下)", cells[0])
        hi = int(m_hi.group(1).replace(",", "")) if m_hi else None
        brackets.append((hi, rate, ded))
    if len(brackets) != 7 or brackets[-1][1] != 45 or brackets[-1][2] != 4796000:
        raise ValueError(f"Unexpected NTA No. 2260 brackets parsed: {brackets}")
    return brackets


def _parse_1199(html):
    if "令和8年4月1日現在法令等" not in html:
        raise ValueError("NTA No. 1199 does not show 令和8年4月1日現在法令等 (2026)")
    text = _strip_tags(html)
    for token in ("令和8年分", "104万円", "67万円", "62万円", "48万円", "32万円", "16万円"):
        if token not in text:
            raise ValueError(f"NTA No. 1199 missing Reiwa 8 figure {token}")
    return [
        (4890000, 1040000),
        (6550000, 670000),
        (23500000, 620000),
        (24000000, 480000),
        (24500000, 320000),
        (25000000, 160000),
        (None, 0),
    ]


def _calc_tax(gross_income, brackets, basic_tiers):
    basic = 0
    for hi, ded in basic_tiers:
        if hi is None or gross_income <= hi:
            basic = ded
            break
    taxable = max(0, gross_income - basic)
    taxable = (taxable // 1000) * 1000
    if taxable <= 0:
        return 0
    base = 0
    for hi, rate, ded in brackets:
        if hi is None or taxable <= hi:
            base = (taxable * rate) // 100 - ded
            break
    total_exact = (base * 1021) // 1000
    return (total_exact // 100) * 100


def points():
    with open(FILE_2260, encoding="utf-8") as f:
        brackets = _parse_2260(f.read())
    with open(FILE_1199, encoding="utf-8") as f:
        basic_tiers = _parse_1199(f.read())

    # Sanity check against NTA No. 2260 published worked example (taxable 7,000,000 -> 974,000 base -> 994,400)
    assert _calc_tax(7620000, brackets, basic_tiers) == 994400

    incomes = [
        ("worked_example_2260", 7620000),
        ("all_brackets_and_basic_tiers", 1040000),
        ("all_brackets_and_basic_tiers", 2000000),
        ("all_brackets_and_basic_tiers", 3500000),
        ("all_brackets_and_basic_tiers", 4890000),
        ("all_brackets_and_basic_tiers", 5500000),
        ("all_brackets_and_basic_tiers", 9620000),
        ("all_brackets_and_basic_tiers", 15000000),
        ("all_brackets_and_basic_tiers", 20000000),
        ("all_brackets_and_basic_tiers", 23800000),
        ("all_brackets_and_basic_tiers", 24300000),
        ("all_brackets_and_basic_tiers", 25000000),
        ("all_brackets_and_basic_tiers", 40000000),
        ("all_brackets_and_basic_tiers", 50000000),
    ]
    pts = []
    for fam, inc in incomes:
        tax = _calc_tax(inc, brackets, basic_tiers)
        pts.append(F.pt(fam, {"selfEmployment": inc, "age": 62}, inc, {HEAD_KEY: tax}))
    return F.number(pts)


run = F.runner(ID, points, raw_name="nta_2260.html")
