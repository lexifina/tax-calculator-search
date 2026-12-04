"""Surat Municipal Corporation (Gujarat, India) Property Tax Calculator adapter.

Official calculator: https://www.suratmunicipal.gov.in/Departments/PropertyTaxCalculator
Live HTTP POST form adapter (ASP.NET MVC form; ward and market location
populated from /Departments/getPTaxWards and /Departments/getPTaxWardLocations).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'IN_suratmunicpropertyta'
URL = 'https://www.suratmunicipal.gov.in/Departments/PropertyTaxCalculator'
WARDS_URL = 'https://www.suratmunicipal.gov.in/Departments/getPTaxWards'
LOCS_URL = 'https://www.suratmunicipal.gov.in/Departments/getPTaxWardLocations'

META = {
    'id': ID,
    'country': 'IN',
    'tax': 'Surat Municipal Corporation Property Tax (Residential, Gujarat)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'access': 'live-http',
    'case_kind': 'household',
    'points': True,
    'currency': 'INR',
    'url': URL,
    'families': [
        {'name': 'zone2_pt4'},
        {'name': 'zone2_pt1'},
        {'name': 'zone3_pt4'},
        {'name': 'zone3_pt1'},
        {'name': 'zone7_pt4'},
        {'name': 'zone7_pt1'},
    ],
    'headings': {
        '4100': 'Annual municipal property tax (Surat Municipal Corporation, INR)',
    },
    'note': (
        'Live Surat Municipal Corporation property tax calculator (2026 live portal; '
        'residential flats and bungalows across zones, areas, ages, and occupancy).'
    ),
}

_LOC_CACHE = {}
_FIRST_ERR = None


def _get_ward_loc(zone_code):
    if zone_code in _LOC_CACHE:
        return _LOC_CACHE[zone_code]
    hdr = {'Referer': URL, 'X-Requested-With': 'XMLHttpRequest'}
    st, body = net.fetch(WARDS_URL, method='POST', data={'zonecode': str(zone_code)}, headers=hdr)
    if st != 200:
        raise RuntimeError(f'getPTaxWards zone={zone_code} HTTP {st}')
    j = json.loads(body.decode('utf-8', 'replace'))
    wards = j.get('data') or []
    if not wards:
        raise RuntimeError(f'getPTaxWards zone={zone_code} empty data')
    ward = str(wards[0]['Ward'])
    st2, body2 = net.fetch(LOCS_URL, method='POST', data={'WardsCode': ward}, headers=hdr)
    if st2 != 200:
        raise RuntimeError(f'getPTaxWardLocations ward={ward} HTTP {st2}')
    j2 = json.loads(body2.decode('utf-8', 'replace'))
    locs = j2.get('data') or []
    if not locs:
        raise RuntimeError(f'getPTaxWardLocations ward={ward} empty data')
    loc = str(locs[0]['MarketLoc'])
    _LOC_CACHE[zone_code] = (ward, loc)
    return ward, loc


def _parse_total_tax(html):
    # Focus on divResult if present
    sub = html
    m_res = re.search(r'id=["\']divResult["\'][^>]*>(.*)', html, re.I | re.S)
    if m_res:
        sub = m_res.group(1)[:15000]
    # Strip tags to inspect table rows cleanly
    # Look for table rows with "Total" and a numeric value
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', sub, re.I | re.S)
    candidates = []
    for r in rows:
        cells = [re.sub(r'<[^>]+>', ' ', c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.I | re.S)]
        cells = [re.sub(r'\s+', ' ', c).strip() for c in cells if c.strip()]
        if not cells:
            continue
        joined = ' | '.join(cells)
        if re.search(r'\b(total|net\s+tax|payable|grand\s+total)\b', joined, re.I):
            nums = re.findall(r'(\d[\d,]*(?:\.\d+)?)', cells[-1])
            if nums:
                val = float(nums[-1].replace(',', ''))
                candidates.append((joined, val))
    if candidates:
        return candidates[-1][1]
    # Fallback: text search for Total Tax / Property Tax followed by number
    text = re.sub(r'<[^>]+>', ' ', sub)
    text = re.sub(r'\s+', ' ', text)
    m = re.search(r'(?:Total\s+(?:Property\s+)?Tax|Net\s+(?:Tax|Payable)|Annual\s+Tax)[^0-9]{0,40}(\d[\d,]*(?:\.\d+)?)', text, re.I)
    if m:
        return float(m.group(1).replace(',', ''))
    # Diagnostic snippet
    diag_m = re.search(r'id=["\']hiddenId["\'][^>]*', html, re.I)
    hid = diag_m.group(0) if diag_m else 'no-hiddenId'
    idx = html.lower().find('divresult')
    snip = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html[idx:idx+1200])) if idx != -1 else text[:400]
    raise RuntimeError(f'parse_failed ({hid}): {snip[:350]}')


def points():
    out = []
    # (label, zone, prop_type, area_sqm, age_code, occupancy, water_meter)
    grid = [
        ('west_flat_50_new_self',   '2', '4', 50,  '0',  '1', 'No'),
        ('west_flat_100_new_self',  '2', '4', 100, '0',  '1', 'No'),
        ('west_flat_150_new_self',  '2', '4', 150, '0',  '1', 'No'),
        ('west_flat_250_new_self',  '2', '4', 250, '0',  '1', 'No'),
        ('west_flat_400_new_self',  '2', '4', 400, '0',  '1', 'No'),
        ('west_flat_100_old11_self','2', '4', 100, '11', '1', 'No'),
        ('west_flat_100_old21_self','2', '4', 100, '21', '1', 'No'),
        ('west_flat_100_new_rent',  '2', '4', 100, '0',  '2', 'No'),
        ('west_flat_100_new_wm',    '2', '4', 100, '0',  '1', 'Yes'),
        ('west_bung_100_new_self',  '2', '1', 100, '0',  '1', 'No'),
        ('west_bung_200_new_self',  '2', '1', 200, '0',  '1', 'No'),
        ('west_bung_300_new_rent',  '2', '1', 300, '0',  '2', 'No'),
        ('cent_flat_100_new_self',  '3', '4', 100, '0',  '1', 'No'),
        ('cent_flat_200_new_self',  '3', '4', 200, '0',  '1', 'No'),
        ('cent_bung_150_old16_self','3', '1', 150, '16', '1', 'No'),
        ('athwa_flat_100_new_self', '7', '4', 100, '0',  '1', 'No'),
        ('athwa_flat_200_new_self', '7', '4', 200, '0',  '1', 'No'),
        ('athwa_bung_250_new_self', '7', '1', 250, '0',  '1', 'No'),
    ]
    for cid, zone, ptype, area, age, occ, wm in grid:
        out.append({
            'id': cid,
            'family': f'zone{zone}_pt{ptype}',
            'amount': area,
            'edges': [50, 100, 150, 200, 300, 400],
            'case': {
                'wages': 0,
                'age': 45,
                'married': False,
                'children': [],
                'zone': zone,
                'prop_type': ptype,
                'area': area,
                'prop_age': age,
                'occupancy': occ,
                'water_meter': wm,
            },
        })
    return out


def run(case):
    global _FIRST_ERR
    if _FIRST_ERR is not None:
        raise RuntimeError(f'aborted after first error: {_FIRST_ERR}')
    try:
        ward, loc = _get_ward_loc(case['zone'])
        form = {
            'ZoneCode': str(case['zone']),
            'WardCode': ward,
            'MarketLocation': loc,
            'PropertyType': str(case['prop_type']),
            'PTaxArea': str(case['area']),
            'AgeOfProperty': str(case['prop_age']),
            'Occupancy': str(case['occupancy']),
            'UsageCategory': '1',
            'WaterMeter': str(case['water_meter']),
        }
        st, body = net.fetch(URL, method='POST', data=form, headers={'Referer': URL})
        if st != 200:
            raise RuntimeError(f'POST HTTP {st}: {body[:200]!r}')
        html = body.decode('utf-8', 'replace')
        tax = _parse_total_tax(html)
        return {'outputs': {'4100': round(tax, 2)}, 'raw_file': 'surat_post.html'}
    except Exception as e:
        _FIRST_ERR = str(e)[:400]
        raise
