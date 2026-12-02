"""Israel, National Insurance Institute (Bituach Leumi) rates for salaried employees aged 18 to retirement age, 2026, as fixed points
(29 Nov 2026). Source: the the
rates page (Insurance/Rates, "for salaried employees"), copied to raw/IL_flbtlgovil3/employees.html. Rates (from 01.02.2025) and bands
(from 01.01.2026): monthly pay up to 7,703 NIS: employee national insurance 1.04 % + health insurance 3.23 %, employer 4.51 %; above it up
to the maximum insurable 51,910 NIS: employee 7 % + 5.17 %, employer 7.6 %. Heading 2100 = employee national + health insurance,
2200 = employer national insurance; annual = 12 x the monthly figure for a steady monthly pay (wages / 12)."""
import os

ID = 'IL_flbtlgovil3'
URL = 'https://www.btl.gov.il/Insurance/Rates/Pages/default.aspx'
RAW_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, 'employees.html')
LOW, MAX = 7703.0, 51910.0
EMP = (0.0104 + 0.0323, 0.07 + 0.0517)
ER = (0.0451, 0.076)
MONTHLY = [2000, 4000, 6000, 7600, 7703, 7800, 9000, 12000, 15000, 20000, 25000, 30000, 40000, 51800, 51910, 52100, 60000, 80000]
META = {
    'id': ID, 'country': 'IL', 'tax': 'National Insurance and health insurance contributions, salaried employees (BTL rates table)', 'tax_year': '2026',
    'model_year': 2026, 'kind': 'table', 'url': URL, 'currency': 'ILS', 'points': True,
    'headings': {'2100': 'employee national + health insurance (BTL 2026 rates) x 12', '2200': 'employer national insurance (BTL 2026 rates) x 12'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [24000, 960000], 'step': 1, 'edges': [LOW * 12, MAX * 12],
    'note': 'BTL rates page; see alt/ALT.tsv',
}
INPUTS = {'monthly pay (wages / 12)': 'wages'}


def contrib(wages):
    m = float(wages) / 12.0
    lo, hi = min(m, LOW), max(0.0, min(m, MAX) - LOW)
    return {'2100': round(12 * (EMP[0] * lo + EMP[1] * hi), 2), '2200': round(12 * (ER[0] * lo + ER[1] * hi), 2)}


def points():
    return [{'family': 'employee', 'case': {'wages': m * 12, 'age': 40}, 'amount': m * 12, 'edges': META['edges'], 'outputs': contrib(m * 12)} for m in MONTHLY]


def run(case):
    return {'outputs': contrib(case.get('wages', 0)), 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
