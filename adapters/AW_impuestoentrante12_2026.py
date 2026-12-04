"""Aruba: Inkomstenbelasting / loonbelasting 2026 (Belastingtabel 2026 v1 & Calculator IB-LB 2026 v1).
Source: Departamento di Impuesto (DIMP) official page
URL: https://www.impuesto.aw/tarief-inkomstenbelasting-en-loonbelasting
Fixed-point adapter.
Tax-free allowance (belastingvrij bedrag / suma liber di impuesto): Afl. 30,000.
2026 brackets on tabelinkomen (gross - 30,000): 0% up to 34,930; 21% to 63,904; 42% to 135,527; 52% above.
Tax rounded down to whole florins (FLOOR(tax, 1)).
Heading 1100: Inkomstenbelasting / Loonbelasting.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "AW_impuestoentrante12_2026"
META = {
    "id": ID,
    "country": "AW",
    "tax": "Inkomstenbelasting / loonbelasting 2026",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "case_kind": "household",
    "points": True,
    "currency": "AWG",
    "url": "https://www.impuesto.aw/tarief-inkomstenbelasting-en-loonbelasting",
    "headings": {"1100": "Inkomstenbelasting / Loonbelasting"},
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [10000, 300000],
    "step": 1000,
    "edges": [30000, 64930, 93904, 165527],
    "note": "Aruba DIMP 2026 IB/LB table (Belastingtabel 2026 v1 & Calculator IB-LB 2026 v1). Tax-free allowance Afl. 30,000; 0%/21%/42%/52% brackets; floored to whole AWG.",
}

INPUTS = {
    "Entrada fiscal / belastbaar inkomen": "wages",
}

# (gross wages / belastbaar inkomen in AWG, annual IB/LB in AWG per DIMP Calculator IB-LB 2026 v1)
POINTS = [
    (10000, 0),
    (20000, 0),
    (30000, 0),
    (40000, 0),
    (50000, 0),
    (60000, 0),
    (64930, 0),
    (65000, 14),
    (70000, 1064),
    (75000, 2114),
    (80000, 3164),
    (85000, 4214),
    (90000, 5264),
    (93904, 6084),
    (95000, 6544),
    (100000, 8644),
    (110000, 12844),
    (125000, 19144),
    (140000, 25444),
    (150000, 29644),
    (160000, 33844),
    (165527, 36166),
    (170000, 38492),
    (180000, 43692),
    (200000, 54092),
    (250000, 80092),
    (300000, 106092),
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
