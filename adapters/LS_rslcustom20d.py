"""Lesotho: Revenue Services Lesotho (RSL) Customs Duty Estimator.
Calculator URL: https://www.rsl.org.ls/Custom%20Duty%20Estimator (iframe https://www.esupplychainportal.com/LES/duty.html)
Live API:
- POST https://svc.esupplychainportal.com/api/DutyCalculator/CalculateDuty
- GET  https://svc.esupplychainportal.com/api/DutyCalculator/GetDutyCalculation?dutyCalculatorId=<id>
Headings:
- 5121: Ordinary Customs Duty (OCD, Schedule 1 Part 1, LSL)
- 5111: Import Value Added Tax (VAT, LSL)
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
import _fixed as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch

ID = 'LS_rslcustom20d'
URL = 'https://www.rsl.org.ls/Custom%20Duty%20Estimator'
API = 'https://svc.esupplychainportal.com/api/DutyCalculator'
HDR = {
    'Authorization': 'Basic bGVzX29ubGluZTpuQ1VCbTVEc1gyQWhlSEJA',
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'Origin': 'https://www.esupplychainportal.com',
    'Referer': 'https://www.esupplychainportal.com/',
}

ORIGINS = {
    'CN': {'Id': 47, 'Code': 'CN', 'Description': 'CHINA', 'Display': 'CN - CHINA', 'Selected': False},
    'ZA': {'Id': 249, 'Code': 'ZA', 'Description': 'SOUTH AFRICA', 'Display': 'ZA - SOUTH AFRICA', 'Selected': False},
}

META = {
    'id': ID,
    'country': 'LS',
    'tax': 'Lesotho customs duty and import VAT estimator (RSL)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'supply',
    'points': True,
    'currency': 'LSL',
    'headings': {
        '5121': 'Ordinary Customs Duty (OCD, LSL)',
        '5111': 'Import Value Added Tax (VAT, LSL)',
    },
    'families': [
        {'name': 'hs62034290_CN_clothing_45pct_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs62034290_ZA_clothing_sacu_free_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
        {'name': 'hs84713090_CN_notebook_free_vat15', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other'}},
    ],
}

INPUTS = {
    'CustomsValue': 'customs value in LSL (freight/insurance/other = 0)',
    'TariffCode': 'HS 8-digit tariff code (62034290 clothing, 84713090 notebook computer)',
    'CountryOfOrigin': 'origin country (CN third-country MFN vs ZA SACU)',
    'SimulationDate': '2026-06-01',
}


def _query(hs, origin, customs_value):
    def _do():
        payload = {
            'ID': None,
            'DeclarationCountry': {'Id': 134, 'Code': 'LS', 'Description': 'LESOTHO', 'Display': 'LS - LESOTHO', 'Selected': False},
            'DeclarationCountryCurrency': {'Id': 33, 'Code': 'LSL', 'Description': 'LOTI', 'CodeDescription': 'LSL - LOTI', 'Display': 'LSL - LOTI'},
            'Currency': {'Id': 33, 'Code': '', 'Description': '', 'Display': '', 'Selected': False},
            'Reference': 'calc',
            'DateCosted': None,
            'SimulationDate': '2026-06-01',
            'TariffCode': hs,
            'TariffDescription': '',
            'CountryOfOrigin': ORIGINS[origin],
            'CustomsValue': customs_value,
            'FreightValue': 0,
            'InsuranceValue': 0,
            'OtherValue': 0,
            'AdditionalCodeList': None,
            'UnitOfMeasureList': None,
            'DutyList': None,
        }
        st, b = fetch(API + '/CalculateDuty', method='POST', data=json.dumps(payload), headers=HDR)
        if st != 200:
            raise RuntimeError(f'CalculateDuty HTTP {st}')
        did = json.loads(b.decode('utf-8'))['ID']
        st2, b2 = fetch(f'{API}/GetDutyCalculation?dutyCalculatorId={did}', headers=HDR)
        if st2 != 200:
            raise RuntimeError(f'GetDutyCalculation HTTP {st2}')
        return b2

    def _parse(b):
        data = json.loads(b.decode('utf-8'))
        by_code = {}
        for d in data.get('DutyList') or []:
            by_code[d.get('TaxTypeCode')] = float(d.get('Duty') or 0.0)
        return {
            '5121': round(by_code.get('OCD', 0.0), 2),
            '5111': round(by_code.get('VAT', 0.0), 2),
        }

    return cached(ID, {'hs': hs, 'origin': origin, 'val': customs_value, 'date': '2026-06-01'}, _do, _parse)['outputs']


def points():
    pts = []
    specs = [
        ('hs62034290_CN_clothing_45pct_vat15', '62034290', 'CN'),
        ('hs62034290_ZA_clothing_sacu_free_vat15', '62034290', 'ZA'),
        ('hs84713090_CN_notebook_free_vat15', '84713090', 'CN'),
    ]
    for fam, hs, orig in specs:
        for val in [1000, 5000, 10123, 50000]:
            out = _query(hs, orig, val)
            pts.append(F.pt(
                fam,
                {'kind': 'supply', 'good': 'other', 'net': val},
                val,
                out,
            ))
    return F.number(pts)


_run_pt = F.runner(ID, points)


def run(case):
    return _run_pt(case)
