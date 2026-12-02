"""US self-employment tax (SECA): official IRS figures as fixed points (29 Nov 2026; route: same official figure published elsewhere).
Figures: 2026 Self-Employment Tax and Deduction Worksheet (Form 1040-ES 2026 p. 8): 92.35 % of net profit, 2.9 % Medicare,
12.4 % social security up to $184,500; no SE tax under $400 of net earnings. Heading 2100 = SE tax (the model's employeeSocial).
Points stay below $216,000 of profit (net earnings < $200,000), so the Additional Medicare Tax (Form 8959) never applies."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _us_irs_alt as U

ID = 'US_irs_9168'
URL = 'https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes'
RAW_FILE = os.path.join(U.RAW, ID, 'f1040es_2026.pdf')
META = {
    'id': ID, 'country': 'US', 'tax': 'Self-employment tax (SECA, IRC Chapter 2)', 'tax_year': '2026', 'model_year': 2026,
    'kind': 'pdf-example', 'url': URL, 'source_url': 'https://www.irs.gov/pub/irs-pdf/f1040es.pdf', 'currency': 'USD', 'points': True,
    'headings': {'2100': 'self-employment tax (Form 1040-ES 2026 SE worksheet line 10)'},
    'families': [{'name': 'self_employed', 'income_key': 'selfEmployment', 'case': {'age': 40}}],
    'range': [300, 215000], 'step': 1, 'edges': [433.14, 199783.43],
    'note': 'fixed points from the IRS 2026 Form 1040-ES SE worksheet (same rates and wage base as the IRS SE tax page); see alt/ALT.tsv',
}
INPUTS = {'expected net profit subject to SE tax (line 1a)': 'selfEmployment'}
PROFITS = [300, 433, 434, 1000, 5000, 10000, 20000, 30000, 45000, 60000, 80000, 100000, 125000, 150000, 175000, 190000,
           199000, 199783, 200500, 205000, 215000]


def points():
    return [{'family': 'self_employed', 'case': {'selfEmployment': p, 'age': 40}, 'amount': p, 'edges': META['edges'],
             'outputs': {'2100': U.se_tax_2026({'selfEmployment': p})}} for p in PROFITS]


def run(case):
    return {'outputs': {'2100': U.se_tax_2026(case)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
