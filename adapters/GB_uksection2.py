"""United Kingdom (England): GOV.UK 'Building Safety Levy guidance - Section 2: Levy rates and calculations'.
URL: https://www.gov.uk/guidance/building-safety-levy-guidance/section-2-levy-rates-and-calculations
Fixed-point adapter (b110, 2 Dec 2026). Source saved: raw/GB_uksection2/source.html.
Effective 1 October 2026 under Building Safety Levy (England) Regulations 2025 (SI 2025/1236, Regs 16 & 20 & Schedule 3).
Formula (Reg 16(2)): Levy = (A + C) * R, where A = chargeable accommodation floorspace (m^2), C = chargeable communal
floorspace (m^2), R = applicable area rate (GBP/m^2) for the collecting local authority (Previously Developed Land or
Non-Previously Developed Land). All 298 English local authority rates in GOV.UK table verified against SI 2025/1236 Schedule 3.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GB_uksection2'
URL = 'https://www.gov.uk/guidance/building-safety-levy-guidance/section-2-levy-rates-and-calculations'
META = {
    'id': ID,
    'country': 'UK',
    'tax': 'Building Safety Levy (England)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'GBP',
    'url': URL,
    'headings': {'4500': 'Building Safety Levy (England, SI 2025/1236)'},
    'families': [
        {'name': 'pdl_site'},
        {'name': 'non_pdl_site'},
    ],
}
INPUTS = {
    'local_authority': 'collecting local authority (England)',
    'land_type': 'pdl_site (previously developed land) or non_pdl_site',
    'chargeable_floorspace_m2': 'A + C (m^2)',
}

# Published rates (GBP/m^2) from GOV.UK Section 2 table (matching SI 2025/1236 Schedule 3 Table 1):
# (local_authority, pdl_rate, non_pdl_rate, chargeable_floorspace_m2)
CASES = [
    ('Adur', 19.45, 38.91, 1000),
    ('Barnsley', 8.30, 16.60, 1000),
    ('Birmingham', 14.62, 29.23, 1000),
    ('Bournemouth, Christchurch and Poole', 17.65, 35.29, 1000),
    ('Camden', 43.56, 87.12, 500),
    ('Kensington and Chelsea', 50.17, 100.35, 1000),
    ('Manchester', 14.22, 28.44, 2500),
    ('Westminster', 49.01, 98.01, 500),
    ('York', 15.81, 31.61, 1500),
]


def points():
    out = []
    for la, pdl, non_pdl, area in CASES:
        for fam, rate in (('pdl_site', pdl), ('non_pdl_site', non_pdl)):
            levy = round(area * rate, 2)
            case = {
                'wages': 0,
                'household': {},
                'extra': {
                    'local_authority': la,
                    'land_type': fam,
                    'chargeable_floorspace_m2': area,
                    'area_rate_gbp_m2': rate,
                },
            }
            out.append(F.pt(fam, case, area, {'4500': levy}))
    return F.number(out)


run = F.runner(ID, points)
