"""United States (West Virginia): West Virginia Tax Division Interest & Additions to Tax Calculator.

Landing page: https://tax.wv.gov/Individuals/Pages/IndividualsTaxCalculator.aspx
Live POST endpoint: https://www.state.wv.us/tax/TaxCalculator/cintpen_proc.cfm
Statute:
  - W. Va. Code § 11-10-17(a) & § 11-10-17a (underpayment interest);
    Administrative Notice 2025-14 (2026 underpayment interest rate = 11.50% p.a.)
  - W. Va. Code § 11-10-18(a)(1) (failure to file: 5%/month, max 25% aggregate)
  - W. Va. Code § 11-10-18(a)(2) (failure to pay: 0.5%/month, max 25% aggregate)
  - W. Va. Code § 11-10-18(b)(1)(A) (concurrent month reduction: FTF reduced by FTP)
Heading 6000 (other taxes / statutory interest and additions to tax; model gap).
"""
import datetime
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'US_taxindividual'
PAGE_URL = 'https://tax.wv.gov/Individuals/Pages/IndividualsTaxCalculator.aspx'
POST_URL = 'https://www.state.wv.us/tax/TaxCalculator/cintpen_proc.cfm'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'West Virginia interest and additions to tax (W. Va. Code §§ 11-10-17, 11-10-18)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'form-post',
    'case_kind': 'household',
    'currency': 'USD',
    'points': True,
    'headings': {
        '6000': 'Interest and additions to tax (USD)',
    },
    'families': [
        {'name': 'pay_only_2mo'},
        {'name': 'both_3mo'},
        {'name': 'file_only_5mo'},
        {'name': 'both_5mo'},
        {'name': 'both_6mo'},
    ],
    'edges': [],
    'law_urls': [
        'https://code.wvlegislature.gov/11-10-17/',
        'https://code.wvlegislature.gov/11-10-17A/',
        'https://code.wvlegislature.gov/11-10-18/',
        'https://tax.wv.gov/Documents/AdministrativeNotices/2025/AdministrativeNotice.2025-14.pdf',
    ],
    'law_keywords': ['11-10-17', '11-10-18', 'Administrative Notice 2025-14', '11.50', 'twenty-five percent'],
}

INPUTS = {
    'taxamtdue': 'tax amount due (whole USD)',
    'dtetaxdue': 'tax due date (MM/DD/YYYY, in 2026)',
    'dtetaxfld': 'return filed date (MM/DD/YYYY, in 2026)',
    'dtetaxmde': 'payment made date (MM/DD/YYYY, in 2026)',
}


def points():
    pts = []
    configs = [
        ('pay_only_2mo',  '04/15/2026', '04/15/2026', '06/15/2026', [1_000, 10_000, 50_000]),
        ('both_3mo',      '04/15/2026', '07/15/2026', '07/15/2026', [1_000, 10_000, 50_000]),
        ('file_only_5mo', '04/15/2026', '09/15/2026', '04/15/2026', [1_000, 10_000, 50_000]),
        ('both_5mo',      '04/15/2026', '09/15/2026', '09/15/2026', [1_000, 10_000, 50_000]),
        ('both_6mo',      '04/15/2026', '10/15/2026', '10/15/2026', [1_000, 10_000, 50_000]),
    ]
    for fam, d_due, d_fld, d_mde, amts in configs:
        for amt in amts:
            pts.append({
                'family': fam,
                'label': f'amt_{amt}',
                'amount': amt,
                'edges': [],
                'case': {
                    'wages': amt,
                    'household': {'usState': 'WV'},
                    'extra': {
                        'taxamtdue': amt,
                        'dtetaxdue': d_due,
                        'dtetaxfld': d_fld,
                        'dtetaxmde': d_mde,
                    },
                },
            })
    return pts


def _parse_date(s):
    return datetime.datetime.strptime(s, '%m/%d/%Y').date()


def _parse_money(s):
    cleaned = str(s).replace('$', '').replace(',', '').strip()
    return float(cleaned)


def _extract_input(html, name):
    m = re.search(
        r'<input[^>]*\bname=["\']?' + re.escape(name) + r'["\']?[^>]*\bvalue=["\']([^"\']*)["\']',
        html,
        re.IGNORECASE,
    )
    if not m:
        m = re.search(
            r'<input[^>]*\bvalue=["\']([^"\']*)["\'][^>]*\bname=["\']?' + re.escape(name) + r'["\']?',
            html,
            re.IGNORECASE,
        )
    if not m:
        raise FetchError(f'US_taxindividual: field {name} not found in response')
    return _parse_money(m.group(1))


def run(case):
    ex = case.get('extra') or {}
    amt = int(round(ex.get('taxamtdue', case.get('wages', 0))))
    d_due_s = ex.get('dtetaxdue', '04/15/2026')
    d_fld_s = ex.get('dtetaxfld', '04/15/2026')
    d_mde_s = ex.get('dtetaxmde', '06/15/2026')
    key = {'taxamtdue': amt, 'dtetaxdue': d_due_s, 'dtetaxfld': d_fld_s, 'dtetaxmde': d_mde_s}

    def _fetch():
        d_due = _parse_date(d_due_s)
        d_fld = _parse_date(d_fld_s)
        d_mde = _parse_date(d_mde_s)
        form = {
            'taxamtdue': str(amt),
            'dtetaxdue': d_due_s,
            'dtetaxfld': d_fld_s,
            'dtetaxmde': d_mde_s,
            'daysdiff': str((d_mde - d_due).days),
            'Tdtepaydue': d_due.strftime('%Y%m%d'),
            'Tdteretfld': d_fld.strftime('%Y%m%d'),
            'Tdtepaymde': d_mde.strftime('%Y%m%d'),
            'yeardue': d_due.strftime('%Y'),
            'yearfld': d_fld.strftime('%Y'),
            'yearmde': d_mde.strftime('%Y'),
        }
        body = urllib.parse.urlencode(form).encode('utf-8')
        st, raw_bytes = fetch(
            POST_URL,
            method='POST',
            data=body,
            headers={
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': 'https://www.state.wv.us/tax/TaxCalculator/cintpen.cfm?submit=Continue',
            },
        )
        if st != 200:
            raise FetchError(f'US_taxindividual: HTTP {st}')
        return raw_bytes

    def _parse(raw_bytes):
        html = raw_bytes.decode('latin-1', errors='replace')
        ftf = _extract_input(html, 'flate_file')
        ftp = _extract_input(html, 'flate_pay')
        tot_adds = _extract_input(html, 'tot-adds')
        interest = _extract_input(html, 'interest2')
        tot_int_adds = _extract_input(html, 'tot_int_adds')
        grand_tot = _extract_input(html, 'grand_tot')
        return {
            '6000': round(tot_int_adds, 2),
            'total': round(tot_int_adds, 2),
            'raw': {
                'flate_file': round(ftf, 2),
                'flate_pay': round(ftp, 2),
                'tot_adds': round(tot_adds, 2),
                'interest2': round(interest, 2),
                'tot_int_adds': round(tot_int_adds, 2),
                'grand_tot': round(grand_tot, 2),
            },
        }

    return cached(ID, key, _fetch, _parse)
