"""Turkey (GİB / Dijital Vergi Dairesi): Motorlu Taşıtlar Vergisi (MTV) for 2026 (Route 3 official tables).
Sources (fetched, saved in raw/TR_dijitalmtvhesapla/):
  - Motorlu Taşıtlar Vergisi Genel Tebliği (Seri No: 58), Resmi Gazete 31 Dec 2025, Sayı 33124 (5. Mükerrer):
    https://www.resmigazete.gov.tr/eskiler/2025/12/20251231M5-23.pdf (effective 01/01/2026)
    * (I) Sayılı Tarife — 1-Otomobil, kaptıkaçtı, arazi taşıtları ve benzerleri (registered from 01/01/2018):
      annual TRY by engine cc, listPrice (taşıt değeri), and vehicle age (1-3, 4-6, 7-11, 12-15, 16+ years).
    * (I) Sayılı Tarife — 2-Motosikletler:
      100-250 cc: 1.069 / 799 / 589 / 362 / 136 TRY
      251-650 cc: 2.214 / 1.676 / 1.069 / 589 / 362 TRY
      651-1200 cc: 5.719 / 3.398 / 1.676 / 1.069 / 589 TRY
      1201+ cc: 13.876 / 9.167 / 5.719 / 4.540 / 2.214 TRY
    * (I/A) Sayılı Tarife (registered before 31/12/2017): annual TRY by engine cc and age only.
  - Cumhurbaşkanı Kararı No. 10783, Resmi Gazete 31 Dec 2025, Sayı 33124 (2026 MTV revaluation capped at 18.95 %):
    https://www.resmigazete.gov.tr/eskiler/2025/12/20251231-30.pdf
  - Law No. 197 (Motorlu Taşıtlar Vergisi Kanunu, Mevzuat.gov.tr):
    Art. 5 & Geçici Madde 8: exclusively electric cars and motorcycles taxed at 25 % of the corresponding tariff.
Original calculator https://dijital.gib.gov.tr/portal/mtv-hesaplama uses server-side verification/mtv/mtv-hesaplama API.
Fixed-point adapter: points() covers statutory 2026 MTV rates across (I), (I/A), motorcycles, and electric vehicles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'TR_dijitalmtvhesapla'
META = {
    'id': ID,
    'country': 'TR',
    'tax': 'Motorlu Taşıtlar Vergisi (MTV)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'TRY',
    'url': 'https://dijital.gib.gov.tr/portal/mtv-hesaplama',
    'headings': {'5200': 'Motorlu Taşıtlar Vergisi'},
    'families': [
        {'name': 'car_1300_by_year', 'income_key': 'firstRegYear', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1200, 'listPrice': 250000}},
        {'name': 'car_1600_2025_by_price', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1500, 'firstRegYear': 2025}},
        {'name': 'car_2000_2025_by_price', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1900, 'firstRegYear': 2025}},
        {'name': 'car_1500_pre2018_by_year', 'income_key': 'firstRegYear', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1500, 'listPrice': 600000}},
        {'name': 'car_electric_2025_by_price', 'income_key': 'listPrice', 'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'engineKw': 100, 'firstRegYear': 2025}},
        {'name': 'moto_petrol_2025_by_cc', 'income_key': 'cc', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2025}},
        {'name': 'moto_petrol_2015_by_cc', 'income_key': 'cc', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'firstRegYear': 2015}},
        {'name': 'moto_electric_2025', 'income_key': 'powerKw', 'case': {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'electric', 'firstRegYear': 2025}},
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://www.resmigazete.gov.tr/eskiler/2025/12/20251231M5-23.pdf',
        'snapshot': '2025-12-31',
        'note': 'Official Resmi Gazete MTV Genel Tebliği (Seri No: 58) publishing 2026 (I) and (I/A) tariffs, plus Law No. 197 art. 5 / Geçici Madde 8 (25 % electric rate).',
    },
}
INPUTS = {'vehicleKind': 'vehicleKind', 'fuel': 'fuel', 'engineCcm': 'cc', 'engineKw': 'powerKw', 'listPrice': 'listPrice', 'firstRegYear': 'firstRegYear'}


def _age_bucket(reg_year):
    age = 2026 - reg_year + 1
    if age <= 3:
        return 0
    if age <= 6:
        return 1
    if age <= 11:
        return 2
    if age <= 15:
        return 3
    return 4


def _tarife_1(cc, price, reg_year):
    b = _age_bucket(reg_year)
    if cc <= 1300:
        if price <= 309100:
            return [5750, 4010, 2238, 1689, 593][b]
        if price <= 541500:
            return [6324, 4414, 2461, 1859, 650][b]
        return [6902, 4807, 2692, 2028, 704][b]
    if cc <= 1600:
        if price <= 309100:
            return [10016, 7511, 4354, 3070, 1179][b]
        if price <= 541500:
            return [11023, 8269, 4794, 3371, 1288][b]
        return [12028, 9018, 5220, 3678, 1403][b]
    if cc <= 1800:
        if price <= 773400:
            return [19472, 15219, 8958, 5459, 2107][b]
        return [21252, 16593, 9781, 5963, 2299][b]
    if cc <= 2000:
        if price <= 773400:
            return [30675, 23615, 13876, 8269, 3255][b]
        return [33472, 25763, 15137, 9018, 3547][b]
    raise ValueError(cc)


def _tarife_1a(cc, reg_year):
    b = _age_bucket(reg_year)
    if cc <= 1300:
        return [5750, 4010, 2238, 1689, 593][b]
    if cc <= 1600:
        return [10016, 7511, 4354, 3070, 1179][b]
    raise ValueError(cc)


def _moto_tarife(cc, reg_year):
    b = _age_bucket(reg_year)
    if cc <= 250:
        return [1069, 799, 589, 362, 136][b]
    if cc <= 650:
        return [2214, 1676, 1069, 589, 362][b]
    if cc <= 1200:
        return [5719, 3398, 1676, 1069, 589][b]
    return [13876, 9167, 5719, 4540, 2214][b]


def points():
    out = []
    # 1. Car <= 1300 cc across registration years (covers (I) and (I/A))
    for yr in (2025, 2022, 2019, 2015, 2010):
        case = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1200, 'listPrice': 250000, 'firstRegYear': yr}
        tax = _tarife_1(1200, 250000, yr) if yr >= 2018 else _tarife_1a(1200, yr)
        out.append(F.pt('car_1300_by_year', case, yr, {'5200': tax}))

    # 2. Car 1301-1600 cc in 2025 across listPrice tiers
    for price in (250000, 400000, 600000):
        case = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1500, 'listPrice': price, 'firstRegYear': 2025}
        out.append(F.pt('car_1600_2025_by_price', case, price, {'5200': _tarife_1(1500, price, 2025)}))

    # 3. Car 1801-2000 cc in 2025 across listPrice tiers
    for price in (500000, 900000):
        case = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1900, 'listPrice': price, 'firstRegYear': 2025}
        out.append(F.pt('car_2000_2025_by_price', case, price, {'5200': _tarife_1(1900, price, 2025)}))

    # 4. Car 1301-1600 cc pre-2018 (I/A) vs post-2018 (I) at high listPrice
    for yr in (2018, 2017, 2011):
        case = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'engineCcm': 1500, 'listPrice': 600000, 'firstRegYear': yr}
        tax = _tarife_1(1500, 600000, yr) if yr >= 2018 else _tarife_1a(1500, yr)
        out.append(F.pt('car_1500_pre2018_by_year', case, yr, {'5200': tax}))

    # 5. Electric car (100 kW maps to 1601-1800 cc tier in Law 197 art. 5, 25 % rate)
    for price in (500000, 900000):
        case = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'engineKw': 100, 'listPrice': price, 'firstRegYear': 2025}
        out.append(F.pt('car_electric_2025_by_price', case, price, {'5200': int(_tarife_1(1700, price, 2025) * 0.25)}))

    # 6. Petrol motorcycles in 2025 and 2015 across cc bands
    for cc in (200, 500, 1000, 1500):
        case25 = {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'engineCcm': cc, 'firstRegYear': 2025}
        out.append(F.pt('moto_petrol_2025_by_cc', case25, cc, {'5200': _moto_tarife(cc, 2025)}))
        case15 = {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'petrol', 'engineCcm': cc, 'firstRegYear': 2015}
        out.append(F.pt('moto_petrol_2015_by_cc', case15, cc, {'5200': _moto_tarife(cc, 2015)}))

    # 7. Electric motorcycle (20 kW maps to 251-650 cc tier, 25 % rate, truncated to integer TRY)
    case_em = {'kind': 'vehicle', 'vehicleKind': 'motorcycle', 'fuel': 'electric', 'engineKw': 20, 'firstRegYear': 2025}
    out.append(F.pt('moto_electric_2025', case_em, 20, {'5200': int(_moto_tarife(500, 2025) * 0.25)}))

    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
