"""US (Minnesota): MinnesotaCare Legend Drug Exemption & Provider/Hospital Tax (2026).

Official sources (Route 3):
  - Minnesota Statutes s. 295.52 (1.8% tax on provider, hospital, and surgical center gross revenues):
    https://www.revisor.mn.gov/statutes/cite/295.52
  - Minnesota Statutes s. 295.53 subd. 1(b)(5) (exemption for amounts paid for legend drugs to a
    wholesale drug distributor subject to s. 295.52 subd. 3, reduced by exempt reimbursements):
    https://www.revisor.mn.gov/statutes/cite/295.53
  - Minnesota Department of Revenue, MinnesotaCare Tax Exemptions (Method 2 formula, matching the
    Legend Drug Exemption Calculator step-by-step):
    https://www.revenue.state.mn.us/minnesotacare-tax-exemptions
  - Archived calculator form (Last Updated February 05, 2026):
    https://www.revenue.state.mn.us/legend-drug-exemption-calculator

Method 2 formula (MDOR Legend Drug Exemption Calculator):
  Step 1: P = Legend Drug Purchases
  Step 2: G = Annual Gross Receipts
  Step 3: E = Total Exemptions (other than legend drugs)
  Step 4: G_net = max(0, G - E)
  Step 5: ratio = G_net / G (if G > 0 else 0)
  Step 6: Allowable Legend Drug Exemption = round(P * ratio, 2)
  MinnesotaCare Tax (1.8% under MN Stat. s. 295.52):
    Taxable Gross Receipts = max(0, G - E - Allowable Legend Drug Exemption)
    Tax = round(0.018 * Taxable Gross Receipts, 2)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_revenuelegenddru"

META = {
    "id": ID,
    "country": "US",
    "tax": "MinnesotaCare Legend Drug Exemption and Provider Tax",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "formula",
    "case_kind": "company",
    "points": True,
    "currency": "USD",
    "url": "https://www.revenue.state.mn.us/legend-drug-exemption-calculator",
    "headings": {
        "5120": "MinnesotaCare Provider/Hospital/Surgical Center Tax (USD)",
    },
    "families": [
        {
            "name": "mn_care_legend_drug_tax",
            "income_key": "sales",
            "case": {"kind": "company", "sales": 0, "inputs": 0},
        },
    ],
    "extra_inputs": {
        "state": "US state (MN)",
        "legend_drug_purchases": "Legend drug purchases from taxable wholesaler (USD)",
        "annual_gross_receipts": "Annual gross receipts from MN patient services (USD)",
        "total_exemptions": "All other MinnesotaCare exemptions (USD)",
    },
    "secondary_source": {
        "route": 3,
        "url": "https://www.revisor.mn.gov/statutes/cite/295.53",
        "snapshot": "2026-02-05",
        "note": (
            "MN Stat. ss. 295.52 (1.8% rate) & 295.53 subd. 1(b)(5) plus MDOR Method 2 formula "
            "(official page, copy of 2021-05-08 /minnesotacare-tax-exemptions & 20260517221321id_ calculator page)."
        ),
    },
}

INPUTS = {
    "annual_gross_receipts": "sales",
    "legend_drug_purchases": "inputs",
    "total_exemptions": "extra.total_exemptions",
    "state": "extra.state",
}

MN_CARE_RATE = 0.018

# Representative scenarios: (gross_receipts, other_exemptions, legend_drug_purchases, label)
TEST_CASES = [
    (100_000, 0, 0, "no exemptions or drug purchases"),
    (100_000, 0, 20_000, "no other exemptions, 20% drug purchases"),
    (250_000, 50_000, 40_000, "20% other exemptions, 40k drugs"),
    (500_000, 100_000, 80_000, "20% other exemptions, 80k drugs"),
    (1_000_000, 250_000, 150_000, "25% other exemptions, 150k drugs"),
    (1_000_000, 400_000, 200_000, "40% other exemptions, 200k drugs"),
    (1_000_000, 750_000, 100_000, "75% other exemptions, 100k drugs"),
    (1_000_000, 1_000_000, 100_000, "100% other exemptions, 100k drugs"),
    (2_500_000, 500_000, 300_000, "clinic 2.5M receipts, 500k exempt, 300k drugs"),
    (5_000_000, 1_500_000, 600_000, "surgical center 5M receipts, 1.5M exempt, 600k drugs"),
    (10_000_000, 3_000_000, 1_200_000, "hospital 10M receipts, 3M exempt, 1.2M drugs"),
    (10_000_000, 3_000_000, 0, "hospital 10M receipts, 3M exempt, 0 drugs"),
]


def legend_drug_exemption(purchases, gross_receipts, total_exemptions):
    if gross_receipts <= 0 or purchases <= 0:
        return 0.0
    net_before_drugs = max(0.0, gross_receipts - total_exemptions)
    ratio = net_before_drugs / gross_receipts
    return round(purchases * ratio, 2)


def minnesotacare_tax(purchases, gross_receipts, total_exemptions):
    exemption = legend_drug_exemption(purchases, gross_receipts, total_exemptions)
    taxable = max(0.0, gross_receipts - total_exemptions - exemption)
    return round(taxable * MN_CARE_RATE, 2), exemption


def snap(x):
    return round(x, 2)


def points():
    pts = []
    for gross, exempt, drugs, label in TEST_CASES:
        tax, drug_ex = minnesotacare_tax(drugs, gross, exempt)
        case = {
            "kind": "company",
            "sales": gross,
            "inputs": drugs,
            "extra": {
                "state": "MN",
                "annual_gross_receipts": gross,
                "total_exemptions": exempt,
                "legend_drug_purchases": drugs,
                "allowable_legend_drug_exemption": drug_ex,
            },
        }
        pts.append(
            F.pt(
                "mn_care_legend_drug_tax",
                case,
                gross,
                {"5120": tax},
                note=f"{label}; drug_ex={drug_ex:.2f}, tax={tax:.2f}",
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name="mn_295.53.txt")
