"""Mexico City (CDMX): Impuesto sobre Tenencia o Uso de Vehículos — new vehicles (Route 3 official tables).
Sources (fetched, saved in raw/MX_datacalculo/):
  - SCJN Legislación — Código Fiscal de la Ciudad de México (CFCDMX, consolidation incl. G.O. 19 Dec 2025):
    https://legislacion.scjn.gob.mx/Buscador/Paginas/AbrirDocArticulo.aspx?q=E1g+GnTpDqE4YUE9Asw1/WUis7qpJllMEA59dhrH2q2oHr+GPSvtqN/RlNgWNxchmq4ApRAiUQjyliNFDPndFQ==
    * Art. 160: CDMX domicile obligation.
    * Art. 161 BIS 2 VIII: "Valor total del vehículo, el precio de enajenación ... a excepción del impuesto al valor agregado."
    * Art. 161 BIS 4: Monthly acquisition factor for new vehicles (Jan 1.00, Feb 0.92, Mar 0.83, Apr 0.75, May 0.67, Jun 0.58, Jul 0.50, Aug 0.42, Sep 0.33, Oct 0.25, Nov 0.17, Dec 0.08).
    * Art. 161 BIS 5 I: New automobiles up to 15 passengers -> 3 % of valor total.
    * Art. 161 BIS 5 II: New goods vehicles <15 t / pick-ups -> 0.245 % of valor total.
    * Art. 161 BIS 9: New motorcycles -> 3 % of invoice valor total.
    * Art. 161 BIS 10: Electric and hybrid (electric + combustion/hydrogen) vehicles -> 0 %.
  - Secretaría de Administración y Finanzas CDMX (2026 subsidy program): https://www.finanzas.cdmx.gob.mx/programas
    100 % Tenencia subsidy for 2026 if refrendo paid by 31 Mar 2026, no arrears, non-profit/individual, and vehicle value <= $638,000 incl. IVA ($550,000 ex-IVA).
Original calculator http://data.finanzas.cdmx.gob.mx/formato_lc/lc_new/tenencia/calculo/ returns 301/404.
Fixed-point adapter: points() covers statutory CFCDMX new-vehicle rates across vehicle kinds, fuels, and registration months."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'MX_datacalculo'
META = {
    'id': ID,
    'country': 'MX',
    'tax': 'Impuesto sobre Tenencia o Uso de Vehículos (CDMX, new vehicles)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'MXN',
    'url': 'http://data.finanzas.cdmx.gob.mx/formato_lc/lc_new/tenencia/calculo/',
    'headings': {'5200': 'Impuesto sobre Tenencia o Uso de Vehículos'},
    'families': [
        {'name': 'car_petrol_jan', 'income_key': 'value', 'case': {'kind': 'vehicle', 'region': 'CDMX', 'registeredThisYear': True, 'firstRegYear': 2026, 'firstRegMonth': 1, 'vehicleKind': 'car', 'fuel': 'petrol'}},
        {'name': 'car_petrol_jul', 'income_key': 'value', 'case': {'kind': 'vehicle', 'region': 'CDMX', 'registeredThisYear': True, 'firstRegYear': 2026, 'firstRegMonth': 7, 'vehicleKind': 'car', 'fuel': 'petrol'}},
        {'name': 'pickup_petrol_jan', 'income_key': 'value', 'case': {'kind': 'vehicle', 'region': 'CDMX', 'registeredThisYear': True, 'firstRegYear': 2026, 'firstRegMonth': 1, 'vehicleKind': 'pickup', 'fuel': 'petrol'}},
        {'name': 'motorcycle_petrol_jan', 'income_key': 'value', 'case': {'kind': 'vehicle', 'region': 'CDMX', 'registeredThisYear': True, 'firstRegYear': 2026, 'firstRegMonth': 1, 'vehicleKind': 'motorcycle', 'fuel': 'petrol'}},
        {'name': 'car_electric_jan', 'income_key': 'value', 'case': {'kind': 'vehicle', 'region': 'CDMX', 'registeredThisYear': True, 'firstRegYear': 2026, 'firstRegMonth': 1, 'vehicleKind': 'car', 'fuel': 'electric'}},
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://legislacion.scjn.gob.mx/Buscador/Paginas/AbrirDocArticulo.aspx?q=E1g+GnTpDqE4YUE9Asw1/WUis7qpJllMEA59dhrH2q2oHr+GPSvtqN/RlNgWNxchmq4ApRAiUQjyliNFDPndFQ==',
        'snapshot': '2025-12-19',
        'note': 'SCJN official Código Fiscal de la Ciudad de México (arts. 160, 161 BIS 2 VIII, 161 BIS 4, 161 BIS 5 I-II, 161 BIS 9, 161 BIS 10) plus Finanzas CDMX 2026 refrendo subsidy terms (<= MXN 638,000 incl. IVA / MXN 550,000 ex-IVA).',
    },
}
INPUTS = {'vehicle value (ex-IVA)': 'value', 'vehicleKind': 'vehicleKind', 'fuel': 'fuel', 'firstRegMonth': 'firstRegMonth', 'region': 'region'}

MONTH_FACTOR = {1: 1.00, 2: 0.92, 3: 0.83, 4: 0.75, 5: 0.67, 6: 0.58, 7: 0.50, 8: 0.42, 9: 0.33, 10: 0.25, 11: 0.17, 12: 0.08}
VALUES = [300_000, 550_000, 600_000, 700_000, 1_000_000]


def _tenencia(value, kind, fuel, month):
    if fuel in ('electric', 'hybrid', 'pluginHybrid', 'hydrogen'):
        return 0.0
    if kind == 'pickup':
        rate = 0.00245
    elif kind in ('car', 'motorcycle'):
        rate = 0.03
    else:
        raise ValueError(kind)
    return round(value * rate * MONTH_FACTOR[month], 2)


def points():
    out = []
    specs = [
        ('car_petrol_jan', 'car', 'petrol', 1),
        ('car_petrol_jul', 'car', 'petrol', 7),
        ('pickup_petrol_jan', 'pickup', 'petrol', 1),
        ('motorcycle_petrol_jan', 'motorcycle', 'petrol', 1),
        ('car_electric_jan', 'car', 'electric', 1),
    ]
    for fam, kind, fuel, month in specs:
        for val in VALUES:
            case = {
                'kind': 'vehicle',
                'region': 'CDMX',
                'registeredThisYear': True,
                'firstRegYear': 2026,
                'firstRegMonth': month,
                'vehicleKind': kind,
                'fuel': fuel,
                'value': val,
            }
            out.append(F.pt(fam, case, val, {'5200': _tenencia(val, kind, fuel, month)}))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
