"""Switzerland: Informationsstelle AHV/IV, Synoptische Tabelle der anwendbaren Beitrags- und Prämiensätze (Stand 1.1.2026).
URL: https://www.ahv-iv.ch/de/Merkbl%C3%A4tter-Formulare/Diverse-Listen
Fixed-point adapter (b24, 30 Nov 2026). Source: raw/CH_flahvivch2/synoptische.pdf.
Published (Stand 1.1.2026):
1. Säule (AHV/IV/EO und ALV) Arbeitnehmer/innen:
  - AHV (Alters- und Hinterlassenenversicherung): 4.35%
  - IV (Invalidenversicherung): 0.70%
  - EO (Erwerbsersatzordnung): 0.25%
  Total AHV/IV/EO: 5.3% uncapped.
  - ALV (Arbeitslosenversicherung): 1.1% on income up to 148,200 CHF (0% above 148,200 CHF).
Employee social contributions (OECD 2100) are AHV/IV/EO + ALV."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_flahvivch2'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Social security contributions (AHV/IV/EO and ALV)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.ahv-iv.ch/de/Merkbl%C3%A4tter-Formulare/Diverse-Listen',
    'headings': {'2100': 'Arbeitnehmerbeiträge (AHV/IV/EO und ALV)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'note': 'Statutory contribution rates for employees: AHV/IV/EO 5.30% uncapped, ALV 1.10% up to 148,200 CHF.'
}
INPUTS = {'annual gross wage': 'wages'}

ALV_CEILING = 148_200
ALV_RATE = 0.011
AHV_IV_EO_RATE = 0.053

WAGES = [
    5_000, 10_000, 20_000, 30_000, 50_000, 75_000, 100_000,
    120_000, 140_000, 148_200, 150_000, 160_000, 180_000, 200_000, 250_000, 300_000
]


def employee_social(w):
    ahv_iv_eo = w * AHV_IV_EO_RATE
    alv = min(w, ALV_CEILING) * ALV_RATE
    return ahv_iv_eo + alv


def points():
    out = []
    for w in WAGES:
        o = {'2100': employee_social(w)}
        out.append(F.pt('employee', {'wages': w, 'age': 40}, w, o, [ALV_CEILING]))
    return F.number(out)


run = F.runner(ID, points, raw_name='synoptische.pdf')


def snap(x):
    return int(round(x))
