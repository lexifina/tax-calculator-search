"""CRA Form ON428 (2025), line 89: Ontario Health Premium chart, as fixed points compared with the model's own head
OntarioHealthPremium (named heading 1100:OntarioHealthPremium; 30 Nov 2026).
Chart by taxable income: 0 up to 20,000; 6 % of the excess to 300 (25,000); 300 to 36,000; 6 % to 450 (38,500); 450 to 48,000;
25 % to 600 (48,600); 600 to 72,000; 25 % to 750 (72,600); 750 to 200,000; 25 % to 900 (200,600); 900 above.
Points sit inside the flat bands, at least 1,500 inside them, because the model's taxable income is pay less the enhanced CPP
deduction, which this chart does not know (so the phase-in bands are not compared)."""
import os

ID = 'CA_canada'
URL = 'https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.pdf'
RAW_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID, '5006-c-25e.pdf')
KEY = '1100:OntarioHealthPremium'
STEPS = [(20000, 0.06, 0, 300), (36000, 0.06, 300, 450), (48000, 0.25, 450, 600), (72000, 0.25, 600, 750), (200000, 0.25, 750, 900)]
WAGES = [8000, 15000, 27500, 31000, 34000, 41000, 45000, 51000, 60000, 69000, 76000, 100000, 150000, 195000, 205000, 300000, 500000]
META = {
    'id': ID, 'country': 'CA', 'tax': 'Form ON428 (2025) line 89: Ontario Health Premium chart', 'tax_year': '2025', 'model_year': 2025,
    'kind': 'pdf-example', 'url': URL, 'currency': 'CAD', 'points': True,
    'headings': {KEY: 'Ontario Health Premium, ON428 (2025) line 89 chart; model head OntarioHealthPremium'},
    'families': [{'name': 'single_employee_ON', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [8000, 500000], 'step': 1, 'edges': [20000, 25000, 36000, 38500, 48000, 48600, 72000, 72600, 200000, 200600],
    'note': 'ON428 line 89 chart from the row PDF (rendered route); see alt/ALT.tsv',
}
INPUTS = {'taxable income (line 1)': 'wages (pay; the model deducts the enhanced CPP itself)'}


def ohp(ti):
    t = float(ti); v = 0.0
    for start, rate, base, cap in STEPS:
        if t > start: v = min(cap, base + rate * (t - start))
    return round(v, 2)


def points():
    return [{'family': 'single_employee_ON', 'case': {'wages': w, 'age': 40}, 'amount': w, 'edges': META['edges'], 'outputs': {KEY: ohp(w)}} for w in WAGES]


def run(case):
    return {'outputs': {KEY: ohp(case.get('wages', 0))}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
