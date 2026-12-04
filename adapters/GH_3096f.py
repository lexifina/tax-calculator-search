"""Ghana: GRA ICUMS General Tax Calculator (customs import duty).

Official source: Ghana Revenue Authority (GRA) — Integrated Customs Management System (ICUMS / UNI-PASS)
Form URL: https://external.unipassghana.com/cl/tm/tax/selectGeneralTaxCalculate.do?decorator=popup&MENU_ID=IIM01S03V01
POST URL: https://external.unipassghana.com/cl/tm/tax/calculateGeneralTax.do?MENU_ID=IIM01S03V01

Live stateless HTML-form adapter (2026 live tariff schedule; responses stamp current 2026 transactionNo).
Evaluates Direct Home Consumption import (CPC 40D00, origin US, currency GHS, NCY base) for a standard dutiable good
(HS 6109100000, cotton T-shirts) across CIF values (GHS).
Model comparison uses household ext.consumption with imported=True and hs/origin/customsValue (heading 5120 Import Duty;
import VAT 5111 and import levies 5112 are explicitly unpriced in GhGlobal/Consumption.lean).
"""
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'GH_3096f'
URL = 'https://external.unipassghana.com/cl/tm/tax/selectGeneralTaxCalculate.do?decorator=popup&MENU_ID=IIM01S03V01'
POST_URL = 'https://external.unipassghana.com/cl/tm/tax/calculateGeneralTax.do?MENU_ID=IIM01S03V01'

DEFAULT_HS = '6109100000'   # T-shirts, singlets and other vests, knitted or crocheted, of cotton
DEFAULT_CPC = '40D00'       # Direct home consumption (general)
DEFAULT_ORIGIN = 'US'

CIF_GRID = [
    1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000,
    11000, 12000, 13000, 14000, 15000, 16000, 17000, 18000, 19000, 20000,
    21000, 22000, 23000, 24000, 25000, 27000, 28000, 30000, 31000, 33000,
    35000, 37000, 39000, 41000, 43000, 45000, 48000, 50000, 53000, 56000,
    59000, 62000, 65000, 69000, 72000, 76000, 80000, 85000, 89000, 94000,
    99000, 100000, 110000, 120000, 130000, 140000, 150000, 160000, 170000, 180000,
    190000, 200000, 210000, 220000, 230000, 240000, 250000, 270000, 280000, 300000,
    310000, 330000, 350000, 370000, 390000, 410000, 430000, 450000, 470000, 500000,
]

META = {
    'id': ID,
    'country': 'GH',
    'tax': 'customs import duty (GRA ICUMS General Tax Calculator)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'household',
    'points': True,
    'currency': 'GHS',
    'headings': {
        '5120': 'Import Duty (ICUMS Tax amount by tax code), GHS',
    },
    'families': [{'name': 'standard_import_hs6109100000'}],
    'range': [1000, 500000],
    'step': 1000,
    'edges': [],
    'law_urls': [],
    'law_keywords': ['Customs Act', 'Import Duty', 'Tariff', 'ICUMS'],
}

INPUTS = {
    'amountBase': 'ncy (fixed)',
    'currencyCd': 'GHS (fixed)',
    'hsCd[]': '6109100000 (standard dutiable cotton T-shirts, fixed)',
    'cpc[]': '40D00 (Direct Home Consumption - General, fixed)',
    'countryCd[]': 'US (fixed)',
    'cifNcy[]': 'ext.consumption[0].customsValue (CIF value in GHS)',
    'fobNcy[]': 'ext.consumption[0].customsValue (set equal to CIF in GHS)',
    'netWgt / itemNetWgt[]': '100 (kg, fixed)',
}


def snap(x):
    return max(1000, int(round(x / 1000.0)) * 1000)


def points():
    out = []
    for cif in CIF_GRID:
        out.append({
            'family': 'standard_import_hs6109100000',
            'case': {
                'kind': 'household',
                'wages': 0,
                'ext': {
                    'consumption': [{
                        'good': 'other',
                        'hs': DEFAULT_HS,
                        'origin': DEFAULT_ORIGIN,
                        'customsValue': cif,
                        'imported': True,
                    }],
                },
            },
            'amount': cif,
            'edges': [],
        })
    return out


def _strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def _parse_money(s):
    return float(s.replace(',', '').strip())


def _parse_response(raw_bytes):
    html = raw_bytes.decode('utf-8', errors='replace')
    m = re.search(
        r'Tax amount by tax code\s*</h4>\s*<table[^>]*id="listTbl"[^>]*>.*?<tbody>(.*?)</tbody>',
        html,
        re.S | re.I,
    )
    if not m:
        raise ValueError('ICUMS response missing "Tax amount by tax code" table')
    tbody = m.group(1)
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', tbody, re.S | re.I)
    if not rows:
        raise ValueError('ICUMS "Tax amount by tax code" table has no rows')

    duty = 0.0
    found_any = False

    for tr in rows:
        tds = [_strip_tags(td) for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S | re.I)]
        if len(tds) < 2:
            continue
        label = tds[0].lower()
        try:
            payable = _parse_money(tds[-1])
        except ValueError:
            continue
        found_any = True
        if label.startswith('[01]') or 'import duty' in label or 'customs duty' in label:
            duty += payable

    if not found_any:
        raise ValueError('ICUMS tax table had no parseable tax rows')

    return {
        '5120': round(duty, 2),
    }


def run(case):
    cons = (case.get('ext') or {}).get('consumption') or []
    item = cons[0] if cons and isinstance(cons[0], dict) else {}
    cif = float(snap(item.get('customsValue', case.get('net', case.get('wages', 10000)))))
    hs = str(item.get('hs', case.get('hs', DEFAULT_HS)))
    cpc = str(case.get('cpc', DEFAULT_CPC))
    origin = str(item.get('origin', case.get('origin', DEFAULT_ORIGIN)))

    key = {
        'v': 2,
        'hs': hs,
        'cpc': cpc,
        'origin': origin,
        'cif': cif,
    }

    def fetch_fn():
        params = [
            ('decorator', 'popup'),
            ('MENU_ID', 'IIM01S03V01'),
            ('amountBase', 'ncy'),
            ('currencyCd', 'GHS'),
            ('netWgt', '100'),
            ('itemNo[]', '1'),
            ('hsCd[]', hs),
            ('cpc[]', cpc),
            ('countryCd[]', origin),
            ('cifNcy[]', f'{cif:.2f}'),
            ('fobNcy[]', f'{cif:.2f}'),
            ('itemNetWgt[]', '100'),
            ('itemPkgUnitCd[]', 'PK'),
            ('supplyUnit1Qty[]', '1'),
        ]
        body = urllib.parse.urlencode(params).encode('utf-8')
        st, b = net.fetch(
            POST_URL,
            method='POST',
            data=body,
            headers={'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'},
        )
        if st != 200:
            raise net.FetchError(f'ICUMS HTTP {st}')
        return b

    return cached(ID, key, fetch_fn, _parse_response, ext='html')
