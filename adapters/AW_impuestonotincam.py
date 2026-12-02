"""Aruba: Inkomstenbelasting y loonbelasting tarifa 2022.
Departamento di Impuesto (DIMP) Aruba.
URL: https://www.impuesto.aw/no-tin-cambio-den-e-tarifa-di-inkomstenbelasting-y-loonbelasting-pa-ana-2022
Fixed-point adapter.
Heading 1100: Inkomstenbelasting / Loonbelasting.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "AW_impuestonotincam"
META = {
    "id": ID,
    "country": "AW",
    "tax": "Inkomstenbelasting y loonbelasting tarifa 2022",
    "tax_year": "2022",
    "model_year": 2025,
    "kind": "table",
    "case_kind": "household",
    "points": True,
    "currency": "AWG",
    "url": "https://www.impuesto.aw/no-tin-cambio-den-e-tarifa-di-inkomstenbelasting-y-loonbelasting-pa-ana-2022",
    "headings": {"1100": "Inkomstenbelasting / Loonbelasting"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [10000, 300000],
    "step": 1000,
    "edges": [28861, 63791, 94765, 176315],
    "note": "Aruba 2022 wage tax / income tax table. Tax-free allowance Afl. 28,861, brackets 12%, 23%, 42%, 52% (unchanged from 2021).",
}

INPUTS = {
    "Entrada fiscal": "wages",
}

# (gross wages / entrada fiscal in AWG, annual wage tax / inkomstenbelasting)
# Tax-free allowance: 28,861
# Bracket 1 (taxable <= 34,930, i.e. wages <= 63,791): 12%
# Bracket 2 (taxable <= 65,904, i.e. wages <= 94,765): 4,191.50 + 23%
# Bracket 3 (taxable <= 147,454, i.e. wages <= 176,315): 11,315.62 + 42%
# Bracket 4 (taxable > 147,454, i.e. wages > 176,315): 45,566.62 + 52%
POINTS = [
    (10000, 0),
    (15000, 0),
    (20000, 0),
    (25000, 0),
    (28861, 0),
    (30000, 136),
    (35000, 736),
    (40000, 1336),
    (45000, 1936),
    (50000, 2536),
    (55000, 3136),
    (60000, 3736),
    (63791, 4191),
    (65000, 4469),
    (68864, 5358),  # Official worked example from DIMP page
    (75000, 6769),
    (80000, 7919),
    (85000, 9069),
    (90000, 10219),
    (94765, 11315),
    (100000, 13514),
    (110000, 17714),
    (125000, 24014),
    (140000, 30314),
    (150000, 34514),
    (160000, 38714),
    (176315, 45566),
    (180000, 47482),
    (200000, 57882),
    (250000, 83882),
    (300000, 109882),
]


def points():
    pts = []
    edges = META["edges"]
    for inc, tax in POINTS:
        case = {"wages": inc, "age": 40, "married": False, "children": []}
        pts.append(F.pt("single", case, inc, {"1100": tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
