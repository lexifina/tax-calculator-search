"""Jersey: Class 1 Social Security Contributions Calculator (gov.je).

Official source: Government of Jersey (gov.je)
URL: https://www.gov.je/Working/Contributions/Employers/Pages/Tables.aspx
Live JSON settings: https://www.gov.je/Datasets/ListOpenData?ListName=CCSettings&type=json
Note: The page publishes 2026 Class 1 thresholds (SEL GBP 6,312/mo, UEL GBP 28,766/mo, min GBP 647/mo),
but its embedded calculator reads CCSettings JSON which currently still returns 2025 thresholds
(stdTh=6062, uppTh=27632, mTh=618). This adapter reproduces the live calculator's exact JS output.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'JE_xtablesasp'
URL = 'https://www.gov.je/Working/Contributions/Employers/Pages/Tables.aspx'
API = 'https://www.gov.je/Datasets/ListOpenData?ListName=CCSettings&type=json'

META = {
    'id': ID,
    'country': 'JE',
    'tax': 'Class 1 Social Security Contributions (gov.je)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'household',
    'currency': 'GBP',
    'headings': {
        '2100:Class 1 Social Security (employee)': 'Employee Class 1 Social Security contribution (annualised from monthly), GBP',
        '2200:Class 1 Social Security (employer)': 'Employer Class 1 Social Security contribution (annualised from monthly), GBP',
    },
    'families': [
        {'name': 'single_employee', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [6000, 400000],
    'step': 1200,
    'edges': [7416, 7764, 72744, 75744, 331584, 345192],
    'law_urls': [URL],
    'law_keywords': ['Social Security (Jersey) Law 1974', 'Class 1 contributions', 'Standard Earnings Limit', 'Upper Earnings Limit'],
}


def _fetch_settings_bytes():
    status, body = fetch(API)
    if status != 200:
        raise FetchError(f'HTTP {status} from {API}')
    return body


def _parse_calc(body, wages):
    data = json.loads(body.decode('utf-8'))
    s = {row['Var']: float(row['Value']) for row in data['CCSettings']}
    monthly = wages / 12.0
    salary = math.floor(math.floor(monthly * 4.0) / 4.0)
    ee = 0.0
    er = 0.0
    if salary >= s['mTh']:
        ee = min(salary, s['stdTh']) * s['epBSEL'] / 100.0
        er_lo = min(salary, s['stdTh']) * s['cpBSEL'] / 100.0
        er_hi = 0.0
        if salary > s['stdTh']:
            er_hi = min(salary - s['stdTh'], s['uppTh'] - s['stdTh']) * s['cpASEL'] / 100.0
        er = er_lo + er_hi
    return {
        '2100:Class 1 Social Security (employee)': round(ee * 12.0, 2),
        '2200:Class 1 Social Security (employer)': round(er * 12.0, 2),
    }


def run(case):
    wages = float(case.get('wages', 0))
    return cached(ID, {'endpoint': 'CCSettings'}, _fetch_settings_bytes, lambda b: _parse_calc(b, wages))


def snap(x):
    return int(round(x))
