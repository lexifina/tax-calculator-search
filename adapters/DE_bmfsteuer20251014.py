"""Germany: BMF Tarifhistorie Steuerrechner (2025_10_14_Tarifhistorie_Steuerrechner.pdf.xhtml) - § 32a EStG 2026 schedule.
URL: https://bmf-steuerrechner.de/javax.faces.resource/2025_10_14_Tarifhistorie_Steuerrechner.pdf.xhtml
Fixed-point adapter. Source saved once: raw/DE_bmfsteuer20251014/source.txt.
Published 2026 formula (§ 32a EStG, Seite 34-36):
  - zvE <= 12,348: 0
  - 12,349..17,799: (914.51 * y + 1,400) * y, y = (zvE - 12,348) / 10,000
  - 17,800..69,878: (173.10 * z + 2,397) * z + 1,034.87, z = (zvE - 17,799) / 10,000
  - 69,879..277,825: 0.42 * zvE - 11,135.63
  - >= 277,826: 0.45 * zvE - 19,470.38
  Rounding (ab 2004): zvE floored to integer EUR, tax floored to integer EUR. Splitting-Verfahren: 2 * ESt(floor(zvE / 2)).
  Mapping: DE model deducts § 10c EStG Sonderausgaben-Pauschbetrag (36 single / 72 married) from selfEmployment to form zvE."""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'DE_bmfsteuer20251014'
META = {
    'id': ID,
    'country': 'DE',
    'tax': 'Einkommensteuer (§ 32a EStG 2026, Tarifhistorie)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'url': 'https://bmf-steuerrechner.de/javax.faces.resource/2025_10_14_Tarifhistorie_Steuerrechner.pdf.xhtml',
    'headings': {
        '1100:incomeTax': 'Einkommensteuer nach § 32a EStG 2026 (EUR)',
    },
    'families': [
        {'name': 'single', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': False}},
        {'name': 'married', 'income_key': 'selfEmployment', 'case': {'age': 40, 'married': True, 'spouse': {'age': 40, 'wages': 0}}},
    ],
    'note': '2026 § 32a EStG formula on zvE mapped via selfEmployment = zvE + 36 (single) / 72 (married) to offset § 10c EStG flat deduction.',
}
INPUTS = {'zvE (zu versteuerndes Einkommen, EUR)': 'selfEmployment - 36 (single) or selfEmployment - 72 (married)'}

ZVES = [0, 12348, 12349, 15000, 17799, 17800, 30000, 50000, 69878, 69879, 100000, 200000, 277825, 277826, 350000]
EDGES_S = [12348 + 36, 17799 + 36, 69878 + 36, 277825 + 36]
EDGES_M = [2 * 12348 + 72, 2 * 17799 + 72, 2 * 69878 + 72, 2 * 277825 + 72]


def _est_2026(zve):
    z = math.floor(zve)
    if z <= 12348:
        t = 0.0
    elif z <= 17799:
        y = (z - 12348) / 10000.0
        t = (914.51 * y + 1400.0) * y
    elif z <= 69878:
        w = (z - 17799) / 10000.0
        t = (173.10 * w + 2397.0) * w + 1034.87
    elif z <= 277825:
        t = 0.42 * z - 11135.63
    else:
        t = 0.45 * z - 19470.38
    return math.floor(t)


def points():
    out = []
    for z in ZVES:
        amt_s = z + 36
        out.append(F.pt('single', {'age': 40, 'married': False, 'selfEmployment': amt_s}, amt_s, {'1100:incomeTax': _est_2026(z)}, EDGES_S))
    for z in ZVES:
        amt_m = z + 72
        out.append(F.pt('married', {'age': 40, 'married': True, 'selfEmployment': amt_m, 'spouse': {'age': 40, 'wages': 0}}, amt_m, {'1100:incomeTax': 2 * _est_2026(z // 2)}, EDGES_M))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
