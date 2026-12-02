"""Romania: Fiscal Code (Legea 227/2015) as consolidated and published by ANAF (static.anaf.ro, Cod_fiscal_norme_2023.htm; held copy fetched
28 Nov 2026, so the text in force for tax year 2026). Source saved once (lawget.sh, HELD route): raw/RO_anafcf_2026/source.txt.
Fixed-point adapter (op_manual, 30 Nov 2026). Opened while re-triaging the URL-less manual row RO_22375
(personal income tax and social security deduction on salaries): Romania had no working check and no official salary calculator exists.
Printed rules used: art. 138 a) employee social insurance contribution (CAS) 25 %; art. 156 health contribution (CASS) 10 %; art. 78 (2) a)
monthly wage tax = 10 % of gross less the compulsory contributions less the personal deduction; art. 64 (1) b) rate 10 %; art. 77 (3) the
basic personal deduction is given only up to 2,000 lei a month above the gross minimum wage. Points are monthly gross pay of 6,400 lei and
more (above 4,325 + 2,000), age 40, no dependants, so no personal deduction applies and tax = 10 % x 65 % of gross. Lower pay needs the
art. 77 (4) deduction table and the minimum-wage relief: not used."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'RO_anafcf_2026'
META = {'id': ID, 'country': 'RO', 'tax': 'Personal income tax on salaries and employee social contributions (CAS 25 %, CASS 10 %), Fiscal Code arts. 64, 77, 78, 138, 156',
        'tax_year': '2026', 'model_year': 2026, 'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'RON',
        'url': 'https://static.anaf.ro/static/10/Anaf/legislatie/Cod_fiscal_norme_2023.htm',
        'headings': {'1100': 'wage tax 10 % of gross less CAS and CASS (no personal deduction above minimum wage + 2,000 lei a month)',
                     '2100': 'employee CAS 25 % + CASS 10 % of gross'},
        'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
        'note': 'Annual figures = 12 equal months. Basic-function employee, not in construction, agriculture or other special regimes.'}
INPUTS = {'venit lunar brut (monthly gross)': 'wages / 12'}
MONTHLY = [6_400, 7_000, 8_000, 10_000, 12_500, 15_000, 20_000, 25_000, 40_000, 60_000]


def points():
    out = []
    for m in MONTHLY:
        w = 12 * m
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, {'2100': w * 0.35, '1100': w * 0.65 * 0.10}, [12 * 6_325]))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
