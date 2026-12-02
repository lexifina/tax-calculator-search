"""Switzerland (Valais / VS): Barème d'impôt sur les véhicules automobiles dès le 01.01.2015.
URL: https://www.vs.ch/documents/18119/658097/Bar%C3%AAme+d%27imp%C3%B4t+d%C3%A8s+le+01.01.2015.pdf/7107a82f-d992-4a84-ba34-2352a312e5b7?t=1732804483827&v=1.0
Fixed-point adapter (reviewer b44, 30 Nov 2026).
Source saved once: raw/CH_vs7107a82fd/source.txt.
Loi sur l'imposition des véhicules automobiles du 16.12.2014, Art. 5 al. 1 ch. 1.1:
Voitures automobiles destinées au transport de personnes jusqu'à 9 places au plus (y compris celle du conducteur).
Heading 5200 (motor vehicle tax).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'CH_vs7107a82fd'
META = {
    'id': ID,
    'country': 'CH',
    'tax': 'Valais motor vehicle tax (Loi sur l’imposition des véhicules automobiles)',
    'tax_year': '2026 (dès 01.01.2015)',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'CHF',
    'url': 'https://www.vs.ch/documents/18119/658097/Bar%C3%AAme+d%27imp%C3%B4t+d%C3%A8s+le+01.01.2015.pdf/7107a82f-d992-4a84-ba34-2352a312e5b7?t=1732804483827&v=1.0',
    'headings': {'5200': 'Impôt annuel sur les véhicules automobiles, CHF'},
    'families': [
        {'name': 'passenger_car', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'region': 'VS', 'household': {'region': 'VS'}}},
    ],
    'edges': [1000, 1300, 1400, 2900, 3000],
}

INPUTS = {
    'cylindrée (cm3)': 'engineCcm',
    'genre de véhicule': 'vehicleKind',
    'canton': 'household.region / region',
}

CCM_POINTS = [
    600, 800, 1000,
    1001, 1050, 1100, 1101, 1200, 1201, 1300,
    1301, 1350, 1400,
    1401, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900,
    2901, 2950, 3000,
    3001, 3100, 3200, 3500, 4000, 4500, 5000
]


def valais_tax(ccm):
    if ccm <= 1000:
        return 145.0
    elif ccm <= 1300:
        tranches = (ccm - 1001) // 100 + 1
        return 145.0 + tranches * 11.50
    elif ccm <= 1400:
        return 200.0
    elif ccm <= 2900:
        tranches = (ccm - 1401) // 100 + 1
        return 200.0 + tranches * 11.50
    elif ccm <= 3000:
        return 400.0
    else:
        tranches = (ccm - 3001) // 100 + 1
        return 400.0 + tranches * 11.50


def points():
    pts = []
    edges = META['edges']
    for ccm in CCM_POINTS:
        case = {
            'kind': 'vehicle',
            'vehicleKind': 'car',
            'engineCcm': ccm,
            'fuel': 'petrol',
            'region': 'VS',
            'household': {'region': 'VS'}
        }
        tax = valais_tax(ccm)
        pts.append(F.pt('passenger_car', case, ccm, {'5200': tax}, edges))
    return F.number(pts)


run = F.runner(ID, points)
