"""India (NCT of Delhi) Revenue Department circular on stamp duty on share certificates / dematerialized securities.
Official source: https://delhi.gov.in/sites/default/files/centralized-cos/stamp_act_4.pdf
Saved copy: raw/IN_delhi/source.txt
Circular No. F.10(166)/COS(HQ)/Stamp.Br./2025/... (referencing 29 July 2025 circular): directs NSDL/CSDL that
stamp duty under Article 19 of Schedule I-A of the Indian Stamp Act, 1899 as applicable to NCT of Delhi
on share certificates or documents evidencing right or title to shares (physical or DEMAT/digital) of
companies incorporated or with registered offices in NCT of Delhi is 0.1% of the value of such shares.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IN_delhi'
META = {
    'id': ID,
    'country': 'IN',
    'tax': 'Stamp duty on share certificates / allotment (NCT of Delhi)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'access': 'pdf-example',
    'case_kind': 'document',
    'points': True,
    'currency': 'INR',
    'url': 'https://delhi.gov.in/sites/default/files/centralized-cos/stamp_act_4.pdf',
    'headings': {'4400': 'Stamp duty on share certificates / allotment (NCT of Delhi)'},
    'families': [
        {
            'name': 'delhi_share_issue',
            'income_key': 'amount',
            'case': {'kind': 'document', 'document': 'shareTransfer', 'region': 'Delhi'},
        },
    ],
    'note': 'NCT of Delhi Revenue Dept circular: 0.1% under Art. 19 Sch. I-A Indian Stamp Act (Delhi) for physical or DEMAT share certificates.',
}

INPUTS = {'value of shares': 'amount'}
AMOUNTS = [10_000, 100_000, 1_000_000, 10_000_000, 100_000_000]


def points():
    pts = []
    for amt in AMOUNTS:
        case = {'kind': 'document', 'document': 'shareTransfer', 'region': 'Delhi', 'amount': amt}
        pts.append(F.pt('delhi_share_issue', case, amt, {'4400': round(amt * 0.001)}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
