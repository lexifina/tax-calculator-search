"""Liechtenstein: Steuerverwaltung Fürstentum Liechtenstein - Quellensteuer / Lohnsteuer.
URL: https://www.llv.li/de/privatpersonen/steuern/lohn-quellensteuer-personalvorsorge/lohn-quellensteuer
Fixed-point adapter (b43, 30 Nov 2026).
Sources saved: raw/LI_flllvli0/quellensteuer-lohnsteuer-unselbstaendige-taetigkeit-und-ersatzeinkuenfte-orientierung.pdf
and quellensteuer-lohnsteuer-unselbstaendige-taetigkeit-und-ersatzeinkuenfte-merkblatt.pdf (Februar 2026).

Published withholding schedule (Steuerabzug Lohnsteuer):
- Alleinstehende Arbeitnehmer (Single):
  bis 40,000 CHF: 4%
  40,000 bis 60,000 CHF: 5%
  60,000 bis 80,000 CHF: 7%
  80,000 bis 120,000 CHF: 9%
  120,000 bis 160,000 CHF: 11%
  160,000 bis 200,000 CHF: 13%
  200,000 bis 300,000 CHF: 15%
  300,000 bis 500,000 CHF: 17%
  über 500,000 CHF: 19%

- Verheiratete Arbeitnehmer (Married):
  bis 80,000 CHF: 4%
  80,000 bis 140,000 CHF: 5%
  140,000 bis 200,000 CHF: 7%
  200,000 bis 250,000 CHF: 9%
  250,000 bis 350,000 CHF: 11%
  350,000 bis 450,000 CHF: 13%
  450,000 bis 600,000 CHF: 15%
  600,000 bis 1,000,000 CHF: 17%
  über 1,000,000 CHF: 19%
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "LI_flllvli0_2026"
META = {
    "id": ID,
    "country": "LI",
    "tax": "Quellensteuer / Lohnsteuer",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "pdf-example",
    "case_kind": "household",
    "points": True,
    "currency": "CHF",
    "url": "https://www.llv.li/de/privatpersonen/steuern/lohn-quellensteuer-personalvorsorge/lohn-quellensteuer",
    "headings": {"1100": "Quellensteuer / Lohnsteuer"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"married": False}},
        {"name": "married", "income_key": "wages", "case": {"married": True}},
    ],
}
INPUTS = {"annual gross wage": "wages", "marital status": "married"}

SINGLE_THRESHOLDS = [40_000, 60_000, 80_000, 120_000, 160_000, 200_000, 300_000, 500_000]
MARRIED_THRESHOLDS = [80_000, 140_000, 200_000, 250_000, 350_000, 450_000, 600_000, 1_000_000]

WAGES_SINGLE = [
    10_000, 25_000, 40_000, 50_000, 60_000, 70_000, 80_000, 100_000,
    120_000, 140_000, 160_000, 180_000, 200_000, 250_000, 300_000, 400_000, 500_000, 600_000
]

WAGES_MARRIED = [
    20_000, 50_000, 80_000, 110_000, 140_000, 170_000, 200_000, 225_000,
    250_000, 300_000, 350_000, 400_000, 450_000, 525_000, 600_000, 800_000, 1_000_000, 1_200_000
]


def rate_single(w):
    if w <= 40_000: return 0.04
    if w <= 60_000: return 0.05
    if w <= 80_000: return 0.07
    if w <= 120_000: return 0.09
    if w <= 160_000: return 0.11
    if w <= 200_000: return 0.13
    if w <= 300_000: return 0.15
    if w <= 500_000: return 0.17
    return 0.19


def rate_married(w):
    if w <= 80_000: return 0.04
    if w <= 140_000: return 0.05
    if w <= 200_000: return 0.07
    if w <= 250_000: return 0.09
    if w <= 350_000: return 0.11
    if w <= 450_000: return 0.13
    if w <= 600_000: return 0.15
    if w <= 1_000_000: return 0.17
    return 0.19


def points():
    pts = []
    for w in WAGES_SINGLE:
        tax = round(w * rate_single(w), 2)
        pts.append(F.pt("single", {"wages": w, "married": False}, w, {"1100": tax}, SINGLE_THRESHOLDS))
    for w in WAGES_MARRIED:
        tax = round(w * rate_married(w), 2)
        pts.append(F.pt("married", {"wages": w, "married": True}, w, {"1100": tax}, MARRIED_THRESHOLDS))
    return F.number(pts)


run = F.runner(ID, points, raw_name="quellensteuer-lohnsteuer-unselbstaendige-taetigkeit-und-ersatzeinkuenfte-orientierung.pdf")


def snap(x):
    return int(round(x))
