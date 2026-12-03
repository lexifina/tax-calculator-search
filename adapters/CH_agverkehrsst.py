"""Switzerland (Aargau / AG): Neue Verkehrssteuer ab 1. Januar 2026.

Official source:
  https://www.ag.ch/de/themen/mobilitaet-verkehr/strassenverkehr/steuern-gebuehren/steuern/neue-verkehrssteuer-ab-2026
  (saved verbatim in raw/CH_agverkehrsst/source.txt; original calculator URL
  verkehrssteuer-rechner redirects to Smart Login Service /login/sls/auth).
Statute: Verkehrssteuergesetz (VStG), §§ 4-5, effective 1 January 2026.
Fixed-point adapter.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_agverkehrsst'
HEAD = '5200'
URL = (
    'https://www.ag.ch/de/themen/mobilitaet-verkehr/strassenverkehr/'
    'steuern-gebuehren/steuern/neue-verkehrssteuer-ab-2026'
)

META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Aargau motor vehicle tax (Verkehrssteuer ab 1. Januar 2026, VStG §§ 4-5)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'CHF',
    'url': URL,
    'headings': {HEAD: 'Verkehrssteuer Kanton Aargau 2026 (VStG §§ 4-5, CHF)'},
    'families': [
        {
            'name': 'ag_car_petrol',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol',
                'region': 'AG', 'household': {'region': 'AG'},
            },
        },
        {
            'name': 'ag_motorcycle',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol',
                'region': 'AG', 'household': {'region': 'AG'},
            },
        },
        {
            'name': 'ag_car_bev',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric',
                'region': 'AG', 'household': {'region': 'AG'},
            },
        },
        {
            'name': 'ag_car_phev',
            'income_key': 'massKg',
            'case': {
                'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'phev',
                'region': 'AG', 'household': {'region': 'AG'},
            },
        },
    ],
    'edges': [330, 1400, 1750, 2120, 2650],
    'note': (
        'Official Kanton Aargau 2026 Verkehrssteuer page (VStG §§ 4-5) with worked '
        'examples for Personenwagen, Motorraeder, BEV (-20% kg / -30% kW) and PHEV '
        '(-10% kg / -15% kW).'
    ),
}


def _half_up(x):
    return int(math.floor(x + 0.5 + 1e-9))


def _load_params():
    text = open(os.path.join(F.raw_dir(ID), 'source.txt'), encoding='utf-8').read()
    m_cw = re.search(
        r"Bis\s+1'400\s+kg\s+Gesamtgewicht\s+werden\s+(\d+)\s+Franken\s+erhoben\."
        r".*?Fr\.\s+([\d.]+)\s+dazu\s+\(§\s*4\s+Abs\.\s*1\s+lit\.\s*a\)",
        text, re.S,
    )
    m_cp = re.search(
        r"Bis\s+(\d+)\s+Kilowatt\s+Normleistung\s+werden\s+(\d+)\s+Franken\s+erhoben\."
        r".*?Fr\.\s+([\d.]+)\s+dazu\s+\(§\s*4\s+Abs\.\s*1\s+lit\.\s*b\)",
        text, re.S,
    )
    mc_text = text.split('Motorräder\nSchritt 1:', 1)[1]
    m_mw = re.search(
        r"Bis\s+(\d+)\s+kg\s+Gesamtgewicht\s+werden\s+(\d+)\s+Franken\s+erhoben\."
        r".*?Fr\.\s+([\d.]+)\s+dazu\s+\(§\s*5\s+Abs\.\s*1\s+lit\.\s*a\)",
        mc_text, re.S,
    )
    m_mp = re.search(
        r"Bis\s+(\d+)\s+Kilowatt\s+Normleistung\s+werden\s+(\d+)\s+Franken\s+erhoben\."
        r".*?Fr\.\s+([\d.]+)\s+dazu\s+\(§\s*5\s+Abs\.\s*1\s+lit\.\s*b\)",
        mc_text, re.S,
    )
    m_bev_w = re.search(r"Abzug\s+von\s+(\d+)\s*%\s+vorzunehmen\s+\(§\s*4\s+Abs\.\s*2", text)
    m_bev_p = re.search(r"Normleistung\s+von\s+(\d+)\s*%\s+vorzunehmen\s+\(§\s*4\s+Abs\.\s*3", text)
    if not all((m_cw, m_cp, m_mw, m_mp, m_bev_w, m_bev_p)):
        raise ValueError(f'Could not parse VStG 2026 parameters from raw/{ID}/source.txt')
    return {
        'car_w_thr': 1400, 'car_w_base': int(m_cw.group(1)), 'car_w_rate': float(m_cw.group(2)),
        'car_p_thr': int(m_cp.group(1)), 'car_p_base': int(m_cp.group(2)), 'car_p_rate': float(m_cp.group(3)),
        'mc_w_thr': int(m_mw.group(1)), 'mc_w_base': int(m_mw.group(2)), 'mc_w_rate': float(m_mw.group(3)),
        'mc_p_thr': int(m_mp.group(1)), 'mc_p_base': int(m_mp.group(2)), 'mc_p_rate': float(m_mp.group(3)),
        'bev_w_disc': int(m_bev_w.group(1)) / 100.0, 'bev_p_disc': int(m_bev_p.group(1)) / 100.0,
        'phev_w_disc': 0.10, 'phev_p_disc': 0.15,
    }


def _calc_tax(kind, fuel, kg, kw, p):
    if kind == 'motorcycle':
        tw = p['mc_w_base'] + _half_up(max(0, kg - p['mc_w_thr']) * p['mc_w_rate'])
        tp = p['mc_p_base'] + _half_up(max(0, kw - p['mc_p_thr']) * p['mc_p_rate'])
        return tw + tp
    eff_kg, eff_kw = float(kg), float(kw)
    if fuel == 'electric':
        eff_kg = kg * (1.0 - p['bev_w_disc'])
        eff_kw = kw * (1.0 - p['bev_p_disc'])
    elif fuel == 'phev':
        eff_kg = kg * (1.0 - p['phev_w_disc'])
        eff_kw = kw * (1.0 - p['phev_p_disc'])
    tw = p['car_w_base'] + _half_up(max(0.0, eff_kg - p['car_w_thr']) * p['car_w_rate'])
    tp = p['car_p_base'] + _half_up(max(0.0, eff_kw - p['car_p_thr']) * p['car_p_rate'])
    return tw + tp


# (family, vehicleKind, fuel, massKg, engineKw, expected_if_published_example)
CASES = [
    ('ag_car_petrol', 'car', 'petrol', 1200, 50, None),
    ('ag_car_petrol', 'car', 'petrol', 1400, 60, None),
    ('ag_car_petrol', 'car', 'petrol', 1800, 100, None),
    ('ag_car_petrol', 'car', 'petrol', 2120, 110, 291),   # published example
    ('ag_car_petrol', 'car', 'petrol', 2500, 150, None),
    ('ag_motorcycle', 'motorcycle', 'petrol', 250, 10, None),
    ('ag_motorcycle', 'motorcycle', 'petrol', 330, 12, None),
    ('ag_motorcycle', 'motorcycle', 'petrol', 480, 45, 97),   # published example
    ('ag_car_bev', 'car', 'electric', 1750, 80, None),
    ('ag_car_bev', 'car', 'electric', 2650, 250, 356),   # published example
    ('ag_car_phev', 'car', 'phev', 2000, 100, None),
    ('ag_car_phev', 'car', 'phev', 2650, 320, 476),   # published example
]


def points():
    p = _load_params()
    pts = []
    for fam, vkind, fuel, kg, kw, expected in CASES:
        tax = _calc_tax(vkind, fuel, kg, kw, p)
        if expected is not None and tax != expected:
            raise AssertionError(f'{fam} {kg}kg/{kw}kW: got {tax}, published {expected}')
        case = {
            'kind': 'vehicle',
            'vehicleKind': vkind,
            'fuel': fuel,
            'massKg': kg,
            'engineKw': kw,
            'region': 'AG',
            'household': {'region': 'AG'},
        }
        pts.append(F.pt(fam, case, kg, {HEAD: float(tax)}, []))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
