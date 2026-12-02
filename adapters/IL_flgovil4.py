"""Israel: Real Estate Purchase Tax (מס רכישה, 2026) on residential dwellings.

Official statutory consolidation (Route 3 — Hebrew Wikisource consolidation of
Real Estate Taxation Law (Appreciation and Purchase), 5723-1963, art. 9(ג1ג), 9(ג1ו), 9(ג2),
revision 3085765, timestamp 2026-09-30T07:01:06Z):
  https://he.wikisource.org/wiki/חוק_מיסוי_מקרקעין_(שבח_ורכישה)
Original calculator URL:
  https://www.gov.il/he/service/simulator-calculating-purchase-tax

Rates for 2025-2027 (frozen by art. 9(ג2); temporary order art. 9(ג1ו)(1) extended to 31.12.2026):
  - Single dwelling for Israeli resident (art. 9(ג1ג)(3)):
      0% up to 1,978,745 NIS; 3.5% to 2,347,040; 5% to 6,055,070; 8% to 20,183,565; 10% above.
  - Other dwelling / additional home / non-resident (art. 9(ג1ו)(1)):
      8% up to 6,055,070 NIS; 10% above.
"""
import os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "IL_flgovil4"
URL = "https://www.gov.il/he/service/simulator-calculating-purchase-tax"
ALT_URL = "https://he.wikisource.org/w/api.php?action=query&titles=" + urllib.parse.quote("חוק_מיסוי_מקרקעין_(שבח_ורכישה)") + "&prop=revisions&rvprop=timestamp|ids|content&format=json"
HEAD = "4400:מס רכישה"

META = {
    "id": ID,
    "country": "IL",
    "tax": "Real estate purchase tax (מס רכישה)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "transfer",
    "points": True,
    "url": URL,
    "secondary_source": {
        "route": 3,
        "url": ALT_URL,
        "snapshot": "2026-09-30T07:01:06Z (revid 3085765)",
        "note": "Hebrew Wikisource statutory consolidation of RETL 5723-1963 art. 9(ג1ג)(3), 9(ג1ו)(1), 9(ג2) publishing the frozen 2025-2027 residential purchase tax schedules.",
    },
    "currency": "ILS",
    "headings": {
        HEAD: "Purchase tax on residential dwelling (מס רכישה, ILS)",
    },
    "families": [
        {
            "name": "single_dwelling",
            "income_key": "price",
            "case": {"kind": "transfer", "asset_kind": "home", "additional_home": False, "non_resident": False},
        },
        {
            "name": "additional_home",
            "income_key": "price",
            "case": {"kind": "transfer", "asset_kind": "home", "additional_home": True, "non_resident": False},
        },
        {
            "name": "non_resident",
            "income_key": "price",
            "case": {"kind": "transfer", "asset_kind": "home", "additional_home": False, "non_resident": True},
        },
    ],
    "note": (
        "Fixed-point adapter from RETL 5723-1963 art. 9(ג1ג)(3) and 9(ג1ו)(1) (2025-2027 frozen brackets). "
        "Covers single dwelling (Israeli resident), additional dwelling, and non-resident dwelling purchases."
    ),
}

INPUTS = {
    "price": "Purchase consideration / property value (ILS)",
    "asset_kind": "Asset kind (home)",
    "additional_home": "True if buyer already owns a residential dwelling",
    "non_resident": "True if buyer is not an Israeli resident",
}

SINGLE_BRACKETS = [
    (1978745, 0.0),
    (2347040, 0.035),
    (6055070, 0.05),
    (20183565, 0.08),
    (None, 0.10),
]

OTHER_BRACKETS = [
    (6055070, 0.08),
    (None, 0.10),
]


def points():
    pts = []
    single_prices = [1000000, 1978745, 2000000, 2347040, 2500000, 4000000, 6055070, 8000000, 20183565, 25000000]
    for p in single_prices:
        tax = round(F.brackets(p, SINGLE_BRACKETS))
        pts.append(F.pt(
            "single_dwelling",
            {"kind": "transfer", "asset_kind": "home", "price": p, "value": p, "additional_home": False, "non_resident": False},
            p,
            {HEAD: tax},
            edges=[1978745, 2347040, 6055070, 20183565],
        ))
    other_prices = [1000000, 1978745, 2500000, 6055070, 7055070, 10000000]
    for p in other_prices:
        tax = round(F.brackets(p, OTHER_BRACKETS))
        pts.append(F.pt(
            "additional_home",
            {"kind": "transfer", "asset_kind": "home", "price": p, "value": p, "additional_home": True, "non_resident": False},
            p,
            {HEAD: tax},
            edges=[6055070],
        ))
    for p in [1978745, 2500000, 7055070]:
        tax = round(F.brackets(p, OTHER_BRACKETS))
        pts.append(F.pt(
            "non_resident",
            {"kind": "transfer", "asset_kind": "home", "price": p, "value": p, "additional_home": False, "non_resident": True},
            p,
            {HEAD: tax},
            edges=[6055070],
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return x
