"""Brazil: Receita Federal — Tabelas do IRPF / IRRF 2026 & Exemplos Oficiais (Lei 15.270/2025).

Official URL (registry):
  https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas
Linked 2026 table & worked-examples pages (saved in raw/BR_flgovbr0/):
  - tabelas_2026.html: https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas/2026
  - exemplos_0.html: https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas/exemplos-de-aplicacao-da-lei-15-270-2025

Includes the 4 expressible official CLT employee worked examples published by Receita Federal
for January 2026 (Exemplos 1-4; Exemplo 5 assumes an artificial zero-INSS taxpayer outside
standard CLT employment). Monthly figures published by Receita Federal are annualized (* 12).
"""
import os
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "BR_flgovbr0"
URL = "https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/tabelas"
RAW_REL = "BR_flgovbr0/exemplos_0.html"

# Verbatim monthly figures from Receita Federal Lei 15.270/2025 worked examples (02/01/2026):
# (example_name, monthly_gross_brl, monthly_inss_brl, monthly_irrf_after_reduction_brl)
PUBLISHED_EXAMPLES = [
    ("ex1_joao_3036", 3036.00, 257.73, 0.00),
    ("ex2_jose_4000", 4000.00, 373.41, 0.00),
    ("ex3_maria_5000", 5000.00, 509.60, 0.00),
    ("ex4_rita_6000", 6000.00, 649.60, 382.88),
]

_BY_WAGE = {
    round(gross_m * 12, 2): (round(irrf_m * 12, 2), round(inss_m * 12, 2))
    for _, gross_m, inss_m, irrf_m in PUBLISHED_EXAMPLES
}

META = {
    "id": ID,
    "country": "BR",
    "tax": "IRPF / IRRF e Contribuição Previdenciária (Tabelas 2026 - Lei 15.270/2025)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "table",
    "url": URL,
    "currency": "BRL",
    "points": True,
    "headings": {
        "1100:Withholding: IRRF sobre rendimentos do t": "Imposto sobre a Renda Retido na Fonte (IRRF) com Redução (mensal * 12, BRL)",
        "2100": "Contribuição previdenciária oficial do empregado (mensal * 12, BRL)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": [], "household": {"withholdingPeriod": "year"}}},
    ],
    "range": [36432, 72000],
    "step": 12000,
}

INPUTS = {
    "salário bruto mensal (* 12)": "wages",
}


def snap(x):
    return round(float(x), 2)


def points():
    out = []
    for name, gross_m, _, _ in PUBLISHED_EXAMPLES:
        w = round(gross_m * 12, 2)
        out.append({
            "family": "single",
            "case": {"wages": w, "age": 40, "married": False, "children": [], "household": {"withholdingPeriod": "year"}},
            "amount": w,
            "edges": [],
        })
    return out


def run(case):
    w = round(float(case.get("wages", 0.0)), 2)
    if w not in _BY_WAGE:
        raise KeyError(f"BR_flgovbr0 fixed-point wage {w} not in published examples: {sorted(_BY_WAGE)}")
    irrf_y, inss_y = _BY_WAGE[w]
    return {
        "outputs": {
            "1100:Withholding: IRRF sobre rendimentos do t": irrf_y,
            "2100": inss_y,
        },
        "raw_file": RAW_REL,
    }
