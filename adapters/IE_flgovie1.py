"""Ireland: PRSI (2026) — Route 3 official tables from Citizens Information & Irish Statute Book.

Replaces the Gov.ie SW14 guide
`https://www.gov.ie/en/publication/14299b-the-prsi-contribution-rates-and-user-guide-sw14/`
with Citizens Information's 2026 PRSI pages (paying_social_insurance.html edited 9 Oct 2026,
social_insurance_classes.html, class_s_prsi.html edited 11 Nov 2026) and the National
Training Fund (Amendment) Act 2018 s.2 (1% NTF levy included in published employer PRSI rates).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_flgovie1'

META = {
    'id': ID,
    'country': 'IE',
    'model_year': 2026,
    'tax_year': '2026',
    'tax': 'PRSI (Class A employee, Class A employer, Class S self-employed)',
    'currency': 'EUR',
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'families': [
        {'name': 'class_a_employee'},
        {'name': 'class_a_employer'},
        {'name': 'class_s'},
    ],
    'headings': {
        '2100:employeeSocial': 'Irish Employee / Class S PRSI (2026 blended 4.2% Jan-Sep, 4.35% Oct-Dec)',
        '2200:Employer PRSI (Class A),National Training Fund levy (1%)': 'Irish Employer Class A PRSI incl. 1% NTF levy (2026 blended)',
    },
    'source_url': 'https://www.gov.ie/en/publication/14299b-the-prsi-contribution-rates-and-user-guide-sw14/',
    'secondary_source': {
        'route': 3,
        'url': 'https://www.citizensinformation.ie/en/social-welfare/irish-social-welfare-system/social-insurance-prsi/paying-social-insurance/',
        'snapshot': '2026-11-11',
        'note': (
            'Citizens Information statutory public-body guide (Paying Social Insurance edited 9 Oct 2026; '
            'Social Insurance Classes; Class S PRSI edited 11 Nov 2026) plus Irish Statute Book '
            'National Training Fund (Amendment) Act 2018 s.2. Original gov.ie SW14 page is not machine-readableED_FETCHES.'
        ),
    },
    'notes': (
        '2026 Class A employee (under 66): 0% if <= EUR 352/wk (EUR 18,304/yr); above EUR 352/wk, '
        '4.20% Jan-Sep + 4.35% Oct-Dec (annualised 4.2375%), less tapered weekly credit '
        'max(0, 12 - (weekly - 352.01)/6) up to EUR 424/wk. '
        'Class A employer (incl. 1% NTF levy): <= EUR 552/wk (EUR 28,704/yr) 9.00% Jan-Sep / 9.15% Oct-Dec '
        '(annualised 9.0375%); > EUR 552/wk 11.25% Jan-Sep / 11.40% Oct-Dec (annualised 11.2875%). '
        'Class S self-employed: 0 if < EUR 5,000/yr; max(EUR 650, income * 4.2375%) if >= EUR 5,000/yr.'
    ),
}

INPUTS = {'kind': 'household'}

# 39 weeks at pre-Oct 2026 rate + 13 weeks at 1 Oct 2026 rate (+0.15 pp)
_EMP_RATE = (39 * 0.042 + 13 * 0.0435) / 52.0       # 0.042375
_ER_LOW_RATE = (39 * 0.090 + 13 * 0.0915) / 52.0    # 0.090375
_ER_HIGH_RATE = (39 * 0.1125 + 13 * 0.1140) / 52.0  # 0.112875


def _class_a_employee(wages):
    weekly = wages / 52.0
    if weekly <= 352.0:
        return 0
    gross = wages * _EMP_RATE
    if weekly <= 424.0:
        weekly_credit = max(0.0, 12.0 - max(0.0, weekly - 352.01) / 6.0)
        credit = weekly_credit * 52.0
    else:
        credit = 0.0
    return round(max(0.0, gross - credit))


def _class_a_employer(wages):
    if wages <= 0:
        return 0
    weekly = wages / 52.0
    if weekly < 38.0:
        return 0
    rate = _ER_LOW_RATE if weekly <= 552.0 else _ER_HIGH_RATE
    return round(wages * rate)


def _class_s(se_income):
    if se_income < 5000:
        return 0
    return round(max(650.0, se_income * _EMP_RATE))


_EMPLOYEE_WAGES = [10000, 18304, 19000, 20000, 22048, 25000, 28704, 40000, 75000, 100000]
_EMPLOYER_WAGES = [10000, 18304, 25000, 28704, 28756, 40000, 75000, 100000]
_CLASS_S_INCOMES = [4000, 4999, 5000, 10000, 15340, 25000, 40000, 80000]


def points():
    pts = []
    for w in _EMPLOYEE_WAGES:
        pts.append(
            F.pt(
                'class_a_employee',
                {'wages': w, 'age': 35},
                w,
                {
                    '2100:employeeSocial': _class_a_employee(w),
                    '2200:Employer PRSI (Class A),National Training Fund levy (1%)': _class_a_employer(w),
                },
                note=f'employee wages={w} (weekly={w/52:.2f})',
            )
        )
    for w in _EMPLOYER_WAGES:
        pts.append(
            F.pt(
                'class_a_employer',
                {'wages': w, 'age': 35},
                w,
                {
                    '2100:employeeSocial': _class_a_employee(w),
                    '2200:Employer PRSI (Class A),National Training Fund levy (1%)': _class_a_employer(w),
                },
                note=f'employer threshold wages={w} (weekly={w/52:.2f})',
            )
        )
    for se in _CLASS_S_INCOMES:
        pts.append(
            F.pt(
                'class_s',
                {'selfEmployment': se, 'age': 35},
                se,
                {
                    '2100:employeeSocial': _class_s(se),
                    '2200:Employer PRSI (Class A),National Training Fund levy (1%)': 0,
                },
                note=f'selfEmployment={se}',
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='paying_social_insurance.html')
