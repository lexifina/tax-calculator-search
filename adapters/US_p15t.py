"""IRS Publication 15-T (2026), Worksheet 1A, Percentage Method Tables for Automated Payroll Systems: annual federal income tax
withholding as fixed points (29 Nov 2026).
2020-or-later Form W-4, Step 2 box not checked, no Step 4 entries; Step 3 = 2,200 per child under 17 (Form W-4 2026).
Heading 1100 = annual withholding (Worksheet 1A line 2g less Step 3, floored at 0). For these cases it equals the 2026 tax
(line 1g + the table's 0 % band = the standard deduction): wages end in 25, couples and lone parents start above the EITC range."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _us_irs_alt as U

ID = 'US_p15t'
URL = 'https://www.irs.gov/pub/irs-pdf/p15t.pdf'
RAW_FILE = os.path.join(U.RAW, ID, 'p15t_2026.pdf')
EDGES = {'single': [66500, 121800, 217875, 272325, 656700], 'married': [76300, 152300, 262900, 455050], 'single_2children': [91600, 129850]}
WAGES = {'single': [22025, 30025, 45025, 66475, 66525, 90025, 121775, 121825, 175025, 217925, 260025, 272375, 450025, 656725, 800025],
         'married': [36025, 50025, 76275, 76325, 120025, 152275, 152325, 200025, 262875, 262925, 350025, 455025, 455075, 600025],
         'single_2children': [68025, 85025, 91575, 91625, 110025, 129825, 129875, 175025]}
CASES = {'single': {'age': 40}, 'married': {'age': 40, 'married': True, 'spouse': {'wages': 0, 'age': 40}}, 'single_2children': {'age': 40, 'children': [5, 8]}}
META = {
    'id': ID, 'country': 'US', 'tax': 'IRS Publication 15-T federal income tax withholding methods and tables', 'tax_year': '2026', 'model_year': 2026,
    'kind': 'table', 'url': URL, 'currency': 'USD', 'points': True,
    'headings': {'1100': 'annual federal income tax withholding, Pub 15-T 2026 Worksheet 1A (equals the 2026 tax for these cases)'},
    'families': [{'name': k, 'income_key': 'wages', 'case': v} for k, v in CASES.items()],
    'range': [22000, 800000], 'step': 1, 'edges': sorted({e for v in EDGES.values() for e in v}),
    'note': 'fixed points from the row PDF itself; see alt/ALT.tsv',
}
INPUTS = {'annual wages (1a x 1b)': 'wages', 'filing status (W-4 Step 1c)': 'married / children', 'Step 3 dependents': 'children'}


def points():
    out = []
    for fam, ws in WAGES.items():
        for w in ws:
            c = dict(CASES[fam], wages=w)
            out.append({'family': fam, 'case': c, 'amount': w, 'edges': EDGES[fam], 'outputs': {'1100': U.p15t_withholding_2026(c)}})
    return out


def run(case):
    return {'outputs': {'1100': U.p15t_withholding_2026(case)}, 'raw_file': RAW_FILE}


def snap(x):
    return int(round(x))
