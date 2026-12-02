"""United Kingdom: GOV.UK 'Rates and thresholds for employers 2026 to 2027' (PAYE Income Tax and Class 1 NIC).
URL: https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2026-to-2027
Fixed-point adapter (b65, 30 Nov 2026). Source saved once: raw/GB_flgovuk2_2026/source.txt.
Published (England, Northern Ireland, Wales; 6 April 2026 to 5 April 2027): personal allowance 12,570; basic 20 % on the
first 37,700 of taxable pay, higher 40 % from 37,701 to 125,140, additional 45 % above 125,140; employee Class 1 NIC
category A: 0 % up to primary threshold 12,570, 8 % up to upper earnings limit 50,270, 2 % above. Annual figures for a
1257L employee. Income tax points stop at 100,000 (the page does not state the personal allowance taper); NIC points run
to 200,000. Scotland's rows need a region input: extra_points()."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_flgovuk2_2026'
META = {'id': ID, 'country': 'UK', 'tax': 'PAYE Income Tax and Class 1 National Insurance', 'tax_year': '2026-27', 'model_year': 2026,
        'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'GBP',
        'url': 'https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2026-to-2027',
        'headings': {'1100': 'PAYE income tax (England/NI/Wales, 1257L)', '2100': 'employee Class 1 NIC (category A)'},
        'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
        'extra_inputs': {'region': 'Scotland (starter 19 % to 3,967; basic 20 % to 16,956; intermediate 21 % to 31,092; higher 42 % to 62,430; advanced 45 % to 125,140; top 48 % above)'}}
INPUTS = {'annual gross pay': 'wages'}
PA, UEL = 12_570, 50_270
IT = [(37_700, 0.20), (125_140, 0.40), (None, 0.45)]
NIC = [(PA, 0.0), (UEL, 0.08), (None, 0.02)]
WAGES = [8_000, 12_570, 13_000, 20_000, 30_000, 40_000, 50_270, 50_300, 60_000, 80_000, 100_000, 125_000, 150_000, 200_000]


def points():
    out = []
    for w in WAGES:
        o = {'2100': F.brackets(w, NIC)}
        if w <= 100_000: o['1100'] = F.brackets(max(0, w - PA), IT)
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, o, [PA, UEL, PA + 37_700]))
    return F.number(out)


SCOT = [(3_967, 0.19), (16_956, 0.20), (31_092, 0.21), (62_430, 0.42), (125_140, 0.45), (None, 0.48)]


def extra_points():
    out = []
    for w in WAGES:
        if w <= 100_000:
            out.append(F.pt('scotland', {'wages': w, 'age': 40, 'extra': {'region': 'Scotland'}}, w, {'1100': F.brackets(max(0, w - PA), SCOT)}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
