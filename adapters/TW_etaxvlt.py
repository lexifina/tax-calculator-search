"""Taiwan: Ministry of Finance e-Tax portal, vehicle license tax (使用牌照稅) table for passenger cars, as updated 115-04-09 (9 Apr 2026).
URL: https://www.etax.nat.gov.tw/etwmain/tax-info/understanding/tax-saving-manual/local/vehicle-license-tax/2Jv5NBY
Fixed-point adapter (op_manual, 30 Nov 2026). Source saved once: raw/TW_etaxvlt/page.html, source.txt.
Converts the URL-less manual row TW_0bee3 (使用牌照稅應納稅額試算, full-year path) into a check on the MOF's own published table.
Published (小客車, 9 seats or fewer, 自用 = private use, NTD a year): up to 500 cc 1,620; 501-600 2,160; 601-1200 4,320;
1201-1800 7,120; 1801-2400 11,230; 2401-3000 15,210; 3001-4200 28,220; 4201-5400 46,170; 5401-6600 69,690; 6601-7800 117,000;
7801 and above 151,200. Fully electric cars are exempt from 6 Jan 2012 to 31 Dec 2030 (民國101年1月6日至119年12月31日).
The 營業用 (commercial-use) column needs a use input the vehicle case does not carry: extra_points()."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TW_etaxvlt'
META = {'id': ID, 'country': 'TW', 'tax': 'Vehicle license tax (使用牌照稅), private passenger cars, MOF e-Tax table', 'tax_year': '2026', 'model_year': 2026,
        'kind': 'table', 'case_kind': 'vehicle', 'points': True, 'currency': 'TWD',
        'url': 'https://www.etax.nat.gov.tw/etwmain/tax-info/understanding/tax-saving-manual/local/vehicle-license-tax/2Jv5NBY',
        'headings': {'5200': 'vehicle license tax, private passenger car (自用小客車), NTD a year'},
        'families': [{'name': 'private_car', 'income_key': 'engineCcm', 'case': {'kind': 'vehicle', 'vehicleKind': 'car'}},
                     {'name': 'electric_car', 'income_key': 'engineKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric'}}],
        'extra_inputs': {'use': 'commercial use (營業用) column of the same table'},
        'note': 'Table page updated 115-04-09 (2026). Cars of 9 seats or fewer; the case gives seats 5.'}
INPUTS = {'汽缸總排氣量 (engine cc)': 'engineCcm', '自用 (private use)': 'vehicleKind car, seats 5'}
BANDS = [(500, 1620), (600, 2160), (1200, 4320), (1800, 7120), (2400, 11230), (3000, 15210), (4200, 28220), (5400, 46170),
         (6600, 69690), (7800, 117000), (None, 151200)]
COMM = [900, 1260, 2160, 3060, 6480, 9900, 16380, 24300, 33660, 44460, 56700]
EDGES = [b for b, _ in BANDS if b]
CCS = [400, 500, 501, 600, 601, 1000, 1200, 1201, 1600, 1800, 1801, 2000, 2400, 2401, 3000, 3001, 3500, 4200, 4201, 5400, 5401, 6600, 6601, 7800, 7801, 9000]


def tax(cc, table=None):
    for i, (up, t) in enumerate(BANDS):
        if up is None or cc <= up:
            return t if table is None else table[i]


def _case(cc, **kw):
    return dict({'kind': 'vehicle', 'vehicleKind': 'car', 'value': 800000, 'engineCcm': cc, 'fuel': 'petrol', 'firstRegYear': 2024, 'seats': 5}, **kw)


def points():
    out = [F.pt('private_car', _case(cc), cc, {'5200': tax(cc)}, EDGES) for cc in CCS]
    for kw in (50, 100, 150, 250):   # fully electric: exempt to 31 Dec 2030 (page note)
        out.append(F.pt('electric_car', _case(0, fuel='electric', engineKw=kw), kw, {'5200': 0}))
    return F.number(out)


def extra_points():
    return [F.pt('commercial_car', _case(cc, extra={'use': 'commercial'}), cc, {'5200': tax(cc, COMM)}) for cc in CCS]


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
