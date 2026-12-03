"""Tanzania (TRA): Motor Vehicle First Registration Fees & Section 5A HIV Response Levy (2026).

Official secondary source:
  https://www.tra.go.tz/page/motor
  (saved verbatim in raw/TZ_taxpayerpo/source.html and stripped text in
  raw/TZ_taxpayerpo/source.txt; original taxpayerportal.tra.go.tz/#/umvvs/calculator
  requires TRA identity portal login).
Combines the three TRA statutory first-registration charges for petrol cars (>= 501 cc):
  1. Motor Vehicle License Fee on First Registration (501-1500 cc: 200,000; 1501-2500 cc: 250,000; 2501+: 300,000 TZS)
  2. Registration Tax in respect of a motor vehicle of any cylinder capacity (250,000 TZS)
  3. HIV Response Levy on First Registration under Section 5A (0-1000 cc: 50,000; 1001-1500 cc: 100,000; 1501-2500 cc: 150,000; 2501+: 200,000 TZS)
Fixed-point adapter.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TZ_taxpayerpo'
HEAD = '5200'
URL = 'https://www.tra.go.tz/page/motor'

META = {
    'id': ID,
    'country': 'TZ',
    'tax': 'TRA Motor Vehicle First Registration (License Fee + Registration Tax + s.5A HIV Response Levy)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'TZS',
    'url': URL,
    'headings': {HEAD: 'TRA Motor Vehicle First Registration (License Fee + Registration Tax + s.5A HIV Response Levy, TZS)'},
    'families': [
        {
            'name': 'tz_car_first_reg',
            'income_key': 'engineCcm',
            'case': {
                'kind': 'vehicle',
                'vehicleKind': 'car',
                'fuel': 'petrol',
                'registeredThisYear': True,
            },
        },
    ],
}

SAMPLE_CC = [600, 800, 1000, 1001, 1200, 1500, 1501, 2000, 2500, 2501, 3000, 4000]


def _int_from(s):
    m = re.search(r'(\d[\d,]*)', s)
    if not m:
        raise ValueError(f'No integer found in {s!r}')
    return int(m.group(1).replace(',', ''))


def _load_params():
    raw_path = os.path.join(F.raw_dir(ID), 'source.txt')
    with open(raw_path, encoding='utf-8') as f:
        lines = [l.strip() for l in f if l.strip()]

    def next_val(pattern):
        rx = re.compile(pattern, re.I)
        for i, line in enumerate(lines[:-1]):
            if rx.search(line):
                return _int_from(lines[i + 1])
        raise ValueError(f'Pattern not found in TRA source: {pattern}')

    lic_501_1500 = next_val(r'501\s*[–-]\s*1500\s*cc')
    lic_1501_2500 = next_val(r'1501\s*[–-]\s*2500\s*cc')
    lic_2501_up = next_val(r'^2501\s+and\s+above$')
    reg_any = next_val(r'A motor vehicle of any cylinder capacity')
    hiv_0_1000 = next_val(r'0\s*cc\s*[-–]\s*1000\s*cc')
    hiv_1001_1500 = next_val(r'1001\s*cc\s*[-–]\s*1500\s*cc')
    hiv_1501_2500 = next_val(r'1501\s*cc\s*[-–]\s*2500\s*cc')
    hiv_2501_up = next_val(r'2501\s*cc\s*[-–]\s*and\s+above')

    return {
        'lic': [(1500, lic_501_1500), (2500, lic_1501_2500), (None, lic_2501_up)],
        'reg': reg_any,
        'hiv': [(1000, hiv_0_1000), (1500, hiv_1001_1500), (2500, hiv_1501_2500), (None, hiv_2501_up)],
    }


def _lookup(cc, tiers):
    for hi, val in tiers:
        if hi is None or cc <= hi:
            return val
    raise ValueError(cc)


def points():
    p = _load_params()
    base = META['families'][0]['case']
    pts = []
    for cc in SAMPLE_CC:
        total = _lookup(cc, p['lic']) + p['reg'] + _lookup(cc, p['hiv'])
        edges = [1000, 1500, 2500]
        case = dict(base, engineCcm=cc)
        pts.append(F.pt('tz_car_first_reg', case, cc, {HEAD: float(total)}, edges))
    return F.number(pts)


run = F.runner(ID, points)
