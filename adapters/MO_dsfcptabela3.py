"""Macau: Direcção dos Serviços de Finanças (DSF) Imposto Profissional practical calculation table.
Document: CP_tabela_pratica_para_calculo_2011.pdf (Tabela Prática para Cálculo do Imposto Profissional).
URL: https://www.dsf.gov.mo/uploads/download/profissional/CP_tabela_pratica_para_calculo_2011.pdf
Statutory source: Regulamento do Imposto Profissional (Lei n.º 2/78/M, alterada pela Lei n.º 15/2010, com efeitos desde 1 de Janeiro de 2011).

Brackets for annual taxable income (MOP):
  Up to $144,000.00: exempt (tax 0)
  $144,000.01 - $164,000.00 (bracket $20,000): 7%  (max bracket tax $1,400, cumulative $1,400)
  $164,000.01 - $184,000.00 (bracket $20,000): 8%  (max bracket tax $1,600, cumulative $3,000)
  $184,000.01 - $224,000.00 (bracket $40,000): 9%  (max bracket tax $3,600, cumulative $6,600)
  $224,000.01 - $304,000.00 (bracket $80,000): 10% (max bracket tax $8,000, cumulative $14,600)
  $304,000.01 - $424,000.00 (bracket $120,000): 11% (max bracket tax $13,200, cumulative $27,800)
  Above $424,000.00: 12% on excess over $424,000.00
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "MO_dsfcptabela3"
URL = "https://www.dsf.gov.mo/uploads/download/profissional/CP_tabela_pratica_para_calculo_2011.pdf"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
RAW_FILE = os.path.join(RAW_DIR, "page.html")

META = {
    "id": ID,
    "country": "CN-MO",
    "tax": "Macau Professional Tax practical withholding table (Tabela Prática do Imposto Profissional 2011)",
    "tax_year": "2011 (in force from 2011-01-01)",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "MOP",
    "headings": {
        "1100": "Macau Professional Tax (Imposto Profissional)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [40000, 1000000],
    "step": 20000,
    "points": True,
    "note": "Official Macau DSF practical calculation table for Imposto Profissional (effective 2011-01-01).",
}

INPUTS = {
    "wages": "wages (annual taxable income in MOP)",
}

BRACKETS = [
    # (upper_limit, rate, base, cumulative_tax_before_bracket)
    (144000.0, 0.0, 0.0, 0.0),
    (164000.0, 0.07, 144000.0, 0.0),
    (184000.0, 0.08, 164000.0, 1400.0),
    (224000.0, 0.09, 184000.0, 3000.0),
    (304000.0, 0.10, 224000.0, 6600.0),
    (424000.0, 0.11, 304000.0, 14600.0),
    (float("inf"), 0.12, 424000.0, 27800.0),
]

POINT_WAGES = [
    40000,
    80000,
    120000,
    144000,
    150000,
    160000,
    164000,
    170000,
    180000,
    184000,
    200000,
    220000,
    224000,
    250000,
    280000,
    304000,
    350000,
    400000,
    424000,
    450000,
    500000,
    600000,
    800000,
    1000000,
]


def points():
    pts = []
    for w in POINT_WAGES:
        pts.append({
            "family": "employee",
            "case": {"wages": w, "age": 40, "married": False, "children": []},
            "amount": w,
            "edges": [],
        })
    return pts


def run(case):
    w = float(case.get("wages", 0))
    if w <= 144000.0:
        tax = 0.0
    else:
        for limit, rate, base, cum_tax in BRACKETS[1:]:
            if w <= limit:
                tax = cum_tax + (w - base) * rate
                break
    raw_rel = os.path.relpath(RAW_FILE, os.path.dirname(RAW_DIR)) if os.path.exists(RAW_FILE) else ""
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": raw_rel,
    }


def snap(x):
    return int(round(x / 1000.0)) * 1000
