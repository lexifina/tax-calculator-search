"""Brazil (Parana): Simples Nacional ICMS-PR calculator (SEFAZ-PR COMERCIO Anexo I).
case_kind supply (OECD 5111).
Exact spreadsheet formula implementation from SEFAZ-PR official calculator
(calc.xlsx, COMERCIO sheet: LC 123/2006 Anexo I effective ICMS rate capped at
+20% over the 2017 Parana RICMS Anexo XI nominal rate under PR Lei 15.562/2007 art. 9-A,
plus PR R$ 3,600,000 sublimite transition rule)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached

ID = 'BR_fazendaacessara'
URL = 'https://www.fazenda.pr.gov.br/servicos/Empresa/Simples-Nacional/Acessar-a-calculadora-Simples-Nacional-ICMS-PR-w5o7ey3M'
META = {
    'id': ID,
    'country': 'BR',
    'tax': 'Parana Simples Nacional ICMS-PR (Comercio Anexo I)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'fixed-point',
    'case_kind': 'supply',
    'currency': 'BRL',
    'headings': {'5111': 'ICMS-PR Simples Nacional due (BRL)'},
    'families': [
        {'name': 'sale', 'income_key': 'net', 'case': {'kind': 'supply', 'good': 'other', 'flags': {'consumptionTaxRegistered': True}}},
    ],
    'range': [60000, 4800000],
    'step': 300000,
    'edges': [180000, 360000, 720000, 1800000, 3600000],
    'law_urls': [
        'https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm',
        'https://www.fazenda.pr.gov.br/servicos/Empresa/Simples-Nacional/Consultar-tabelas-do-ICMS-PGDAS-D-jlNDvDrg',
    ],
    'law_keywords': ['Simples Nacional', 'ICMS', 'Parana', 'Lei Complementar 123/2006', 'Lei PR 15.562/2007']
}
INPUTS = {
    'RPA': 'net / 12 (monthly gross revenue across 12 months)',
    'RBT12': 'net (12-month trailing gross revenue)',
    'RBA_prev': 'm * (net / 12) for month m=0..11 (cumulative YTD prior revenue)',
    'Anexo': 'COMERCIO (Anexo I)',
}

_BRACKETS = [
    (180_000.0, 0.0, 0.0),
    (360_000.0, 0.0, 0.0),
    (720_000.0, 0.031825, 11457.0),
    (1_800_000.0, 0.035845, 14351.40),
    (3_600_000.0, 0.047905, 36059.40),
]

_RATE_2017 = [
    (180_000.0, 0.0),
    (360_000.0, 0.0),
    (540_000.0, 0.0067),
    (720_000.0, 0.0107),
    (900_000.0, 0.0133),
    (1_080_000.0, 0.0152),
    (1_260_000.0, 0.0183),
    (1_440_000.0, 0.0207),
    (1_620_000.0, 0.0227),
    (1_800_000.0, 0.0242),
    (1_980_000.0, 0.0256),
    (2_160_000.0, 0.0267),
    (2_340_000.0, 0.0276),
    (2_520_000.0, 0.0284),
    (2_700_000.0, 0.0292),
    (2_880_000.0, 0.0306),
    (3_060_000.0, 0.0319),
    (3_240_000.0, 0.0330),
    (3_420_000.0, 0.0340),
    (3_600_000.0, 0.0350),
]

_G29 = ((3_600_000.0 * 0.047905) - 36059.40) / 3_600_000.0  # 0.0378885

def _lookup_bracket(rbt12):
    for lim, b, c in _BRACKETS:
        if rbt12 <= lim:
            return b, c
    return _BRACKETS[-1][1], _BRACKETS[-1][2]

def _lookup_2017(rbt12):
    for lim, rate in _RATE_2017:
        if rbt12 <= lim:
            return rate
    return _RATE_2017[-1][1]

def _monthly_icms_pr(rpa, rba_prev, rbt12):
    if rpa <= 0 or rbt12 <= 0:
        return 0.0
    b4, c4 = _lookup_bracket(rbt12)
    d46 = (rbt12 * b4 - c4) / rbt12
    b8 = rba_prev + rpa
    d44 = _lookup_2017(rbt12) if b8 <= 3_600_000.0 else 0.0350
    d4 = min(d46, d44 * 1.2)
    l9 = b8
    if l9 <= 3_600_000.0:
        return rpa * d4
    l10 = l9 - 3_600_000.0
    l11 = rpa if rpa < l10 else l10
    l12 = 1.0 if rba_prev > 3_600_000.0 else (l11 / rpa)
    l13 = 1.0 - l12
    return (rpa * l13 * d4) + (rpa * l12 * _G29)

def _calc_annual(net):
    rpa = net / 12.0
    return sum(_monthly_icms_pr(rpa, m * rpa, net) for m in range(12))

def snap(x):
    return int(round(x))

def run(case):
    amount = snap(case.get('net', 0))
    key = {'amount': amount}

    def get():
        icms = _calc_annual(amount)
        return json.dumps({'input': amount, 'icms_pr': round(icms, 2)}).encode()

    def parse(b):
        d = json.loads(b)
        return {'5111': round(float(d['icms_pr']), 2)}
    return cached(ID, key, get, parse)
