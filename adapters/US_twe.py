"""IRS Tax Withholding Estimator (2026): the annual federal income tax it estimates, from the IRS 2026 figures, as fixed points
(29 Nov 2026; route: same official figure published elsewhere). Heading 1100 = 2026 income tax of a wage earner taking the standard deduction: tax on (wages - standard deduction) from the 2026 Tax
Rate Schedules (Form 1040-ES 2026; 16,100 / 32,200 / 24,150) minus the child tax credit (2,200 per child under 17, Form W-4 2026
Step 3). Points are chosen where nothing else enters: wages end in 25 so taxable income sits on a Tax Table band midpoint (Tax Table =
Rate Schedule there); couples and lone parents start above the 2026 EITC range and use the whole credit against tax; incomes stay
inside the credit's 200,000 / 400,000 limit; no AMT at these incomes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _us_irs_alt as U

ID = 'US_twe'
URL = 'https://www.irs.gov/individuals/tax-withholding-estimator'
RAW_FILE = os.path.join(U.RAW, ID, 'fw4_2026.pdf')
EDGES = {'single': [66500, 121800, 217875, 272325, 656700],
         'married_2children': [133000, 243600],
         'single_2children': [91600, 129850]}
WAGES = {'single': [25025, 30025, 40025, 50025, 66475, 66525, 80025, 100025, 121775, 121825, 150025, 200025, 217925, 250025, 272375, 400025, 656725, 700025],
         'married_2children': [75025, 90025, 110025, 132975, 133025, 150025, 200025, 243575, 243625, 300025, 399975],
         'single_2children': [68025, 80025, 91575, 91625, 100025, 129825, 129875, 150025, 199975]}
CASES = {'single': {'age': 40}, 'married_2children': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}, 'children': [5, 8]}, 'single_2children': {'age': 40, 'children': [5, 8]}}
META = {
    'id': ID, 'country': 'US', 'tax': 'IRS Tax Withholding Estimator (federal income tax withholding)', 'tax_year': '2026', 'model_year': 2026,
    'kind': 'pdf-example', 'url': URL, 'source_url': 'https://www.irs.gov/pub/irs-pdf/f1040es.pdf; https://www.irs.gov/pub/irs-pdf/fw4.pdf',
    'currency': 'USD', 'points': True,
    'headings': {'1100': '2026 federal income tax after the child tax credit (Form 1040-ES 2026 rate schedules, standard deduction; W-4 2026 Step 3)'},
    'families': [{'name': k, 'income_key': 'wages', 'case': v} for k, v in CASES.items()],
    'range': [25000, 700000], 'step': 1, 'edges': sorted({e for v in EDGES.values() for e in v}),
    'note': 'the estimator itself is not run; its 2026 tax figure is rebuilt from the IRS 2026 rate schedules, standard deduction and child tax credit; see alt/ALT.tsv',
}
INPUTS = {'wages (annual)': 'wages', 'filing status': 'married / children', 'qualifying children under 17': 'children'}


def points():
    out = []
    for fam, ws in WAGES.items():
        for w in ws:
            c = dict(CASES[fam], wages=w)
            out.append({'family': fam, 'case': c, 'amount': w, 'edges': EDGES[fam], 'outputs': {'1100': U.income_tax_2026(c)}})
    return out


def run(case):
    return {'outputs': {'1100': U.income_tax_2026(case)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
