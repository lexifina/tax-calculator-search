"""Mongolia: Mongolian Tax Administration (MTA) Firearms Owner Tax calculator.
URL: https://mta.gov.mn/tax-calculate/guntax
Fixed-point adapter from the MTA SPA calculator bundle (Rm component).

Annual firearms tax rates (MNT, same for citizens and legal entities):
  - Exhibition, collection, sport-training firearms: 15,000 MNT
  - All firearms up to 6.4 mm calibre: 30,000 MNT
  - All firearms of 6.5 mm calibre and above: 60,000 MNT
  - Shotgun / pellet firearms (үрлэн сумтай галт зэвсэг): 30,000 MNT
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MN_mtaguntax'
URL = 'https://mta.gov.mn/tax-calculate/guntax'

META = {
    'id': ID,
    'country': 'MN',
    'tax': 'Mongolia firearms owner tax (Галт зэвсэг эзэмшигчийн татвар)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'case_kind': 'household',
    'points': True,
    'currency': 'MNT',
    'url': URL,
    'headings': {
        '5200': 'Галт зэвсгийн албан татвар (Annual firearms owner tax, MNT)',
    },
    'families': [
        {'name': 'firearm_citizen'},
        {'name': 'firearm_entity'},
    ],
    'extra_inputs': {
        'firearm_type': '0=exhibition/sport, 1=calibre<=6.4mm, 2=calibre>=6.5mm, 3=shotgun/pellet',
        'owner_type': 'citizen or legal_entity',
    },
    'law_urls': [
        'https://mta.gov.mn/tax-calculate/guntax',
        'https://legalinfo.mn/mn/detail?lawId=148',
    ],
    'law_keywords': [
        'Галт зэвсгийн албан татварын тухай хууль',
        'Галт зэвсэг эзэмшигчийн татвар',
    ],
}

INPUTS = {
    'firearm_type': 'ext.assets[0].firearmType (0..3)',
    'owner_type': 'citizen or legal_entity',
}

RATES = [
    ('0', 'exhibition_sport', 15_000, 0),
    ('1', 'calibre_le_6_4mm', 30_000, 6),
    ('2', 'calibre_ge_6_5mm', 60_000, 7),
    ('3', 'shotgun_pellet', 30_000, 12),
]


def _case(ftype, owner, cal):
    return {
        'kind': 'household',
        'household': {'ownerType': owner},
        'ext': {'assets': [{'kind': 'firearm', 'firearmType': ftype, 'calibreMm': cal}]},
    }


def points():
    pts = []
    for ftype, label, tax, cal in RATES:
        pts.append(F.pt('firearm_citizen', _case(ftype, 'citizen', cal), cal, {'5200': tax}, [6, 7], note=label))
    return F.number(pts)


def extra_points():
    pts = []
    for ftype, label, tax, cal in RATES:
        pts.append(F.pt('firearm_entity', _case(ftype, 'legal_entity', cal), cal, {'5200': tax}, [6, 7], note=label))
    return pts


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
