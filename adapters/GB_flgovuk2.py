"""United Kingdom: GOV.UK 'Rates and thresholds for employers 2024 to 2025' (PAYE Income Tax and Class 1 NIC).
URL: https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2024-to-2025
Fixed-point adapter (29 Nov 2026). Source saved once: raw/GB_flgovuk2/source.txt.
Published (England and Northern Ireland): personal allowance 12,570; basic 20 % on the first 37,700 of taxable pay, higher 40 %
to 125,140, additional 45 % above; employee Class 1 NIC 8 % from the primary threshold 12,570 to the upper earnings limit 50,270,
2 % above. Annual figures for a 1257L employee. Income tax points stop at 100,000 (the page does not state the allowance taper);
NIC points run to 200,000. Scotland's and Wales' rows (the page's own tables) need a region input: extra_points()."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_flgovuk2'
META = {'id': ID, 'country': 'UK', 'tax': 'PAYE Income Tax and Class 1 National Insurance', 'tax_year': '2024-25', 'model_year': 2024,
        'kind': 'table', 'case_kind': 'household', 'points': True, 'currency': 'GBP',
        'url': 'https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2024-to-2025',
        'headings': {'1100': 'PAYE income tax (England, 1257L)', '2100': 'employee Class 1 NIC (category A)'},
        'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
        'extra_inputs': {'region': 'Scotland (starter 19 %, basic 20 %, intermediate 21 %, higher 42 %, advanced 45 %, top 48 %)'},
        'note': 'Employee figures for 2024-25 equal 2025-26 (thresholds frozen; NIC 8 % / 2 % both years).'}
INPUTS = {'annual gross pay': 'wages'}
PA, UEL = 12_570, 50_270
IT = [(37_700, 0.20), (125_140, 0.40), (None, 0.45)]   # bands of taxable pay, as printed
NIC = [(PA, 0.0), (UEL, 0.08), (None, 0.02)]
WAGES = [8_000, 12_570, 13_000, 20_000, 30_000, 40_000, 50_270, 50_300, 60_000, 80_000, 100_000, 125_000, 150_000, 200_000]


def points():
    out = []
    for w in WAGES:
        o = {'2100': F.brackets(w, NIC)}
        if w <= 100_000: o['1100'] = F.brackets(max(0, w - PA), IT)
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, o, [PA, UEL, PA + 37_700]))
    return F.number(out)


SCOT = [(2_306, 0.19), (13_991, 0.20), (31_092, 0.21), (62_430, 0.42), (125_140, 0.45), (None, 0.48)]


def extra_points():
    # Scottish bands as printed (taxable pay above the allowance): 19 % to 2,306; 20 % to 13,991; 21 % to 31,092; 42 % to 62,430; 45 % to 125,140; 48 % above
    out = []
    for w in WAGES:
        if w <= 100_000:
            out.append(F.pt('scotland', {'wages': w, 'age': 40, 'extra': {'region': 'Scotland'}}, w, {'1100': F.brackets(max(0, w - PA), SCOT)}))
    return out


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
