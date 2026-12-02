"""South Korea: Automobile Tax (자동차세) + Local Education Tax (지방교육세) on non-business passenger cars (비영업용 승용자동차).
Local Tax Act (지방세법) Art. 127(1)1 (cc rates 80/140/200 KRW/cc), Art. 127(1)2 (age reduction 5%/yr from 3rd year, max 50%),
Art. 127(1)3 (EV/other 100,000 KRW), Art. 128(1) (semi-annual), Art. 151(1)7 (지방교육세 30% of 자동차세),
National Treasury Funds Management Act Art. 47 (truncate below 10 KRW per installment -> 20 KRW annual).
Original URL (requires WeTax/Hometax login): https://www.wetax.go.kr/main/?cmd=LPTIHA0R2
Official alternative URL: https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701 (국가법령정보센터 지방세법)
Fixed-point adapter (b02, 2026-11-30). Source saved in raw/KR_flwetaxgokr8_alt/source.txt.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'KR_flwetaxgokr8'
META = {
    'id': ID,
    'country': 'KR',
    'tax': 'Automobile Tax (자동차세) + Local Education Tax (지방교육세) on non-business passenger cars',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'vehicle',
    'points': True,
    'currency': 'KRW',
    'url': 'https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701',
    'headings': {'5200': 'Automobile tax + Local education tax (자동차세 + 지방교육세), KRW'},
    'families': [
        {
            'name': 'car_ice_new',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2026},
        },
        {
            'name': 'car_ice_aged',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'petrol', 'firstRegYear': 2020},
        },
        {
            'name': 'car_ev',
            'income_key': 'engineCcm',
            'case': {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': 'electric', 'firstRegYear': 2025},
        },
    ],
    'law_urls': ['https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=282559&efYd=20260701'],
}
INPUTS = {'engine displacement (cc)': 'engineCcm', 'fuel': 'fuel', 'first registration year': 'firstRegYear'}


def kr_vehicle_tax(fuel, ccm, first_reg_year):
    if fuel == 'electric':
        # 제127조 ① 3: 비영업용 100,000원 + 제151조 ① 7 지방교육세 30% (30,000원)
        return 130000
    rate = 80 if ccm <= 1000 else (140 if ccm <= 1600 else 200)
    age = 2026 - first_reg_year
    if age < 2:
        age_bp = 10000
    elif age >= 11:
        age_bp = 5000
    else:
        age_bp = 10000 - 500 * (age - 1)
    # Two semi-annual installments, each truncated below 10 KRW (국고금 관리법 제47조 -> downTo 20 annually)
    base_half = ((ccm * rate * age_bp) // 10000) // 2 // 10 * 10
    edu_half = ((ccm * rate * age_bp * 3000) // 100000000) // 2 // 10 * 10
    return 2 * (base_half + edu_half)


CASES = [
    ('car_ice_new', 'petrol', 800, 2026, ['le_1000cc']),
    ('car_ice_new', 'petrol', 998, 2026, ['le_1000cc']),
    ('car_ice_new', 'petrol', 1398, 2025, ['1001_1600cc']),
    ('car_ice_new', 'petrol', 1598, 2026, ['1001_1600cc']),
    ('car_ice_new', 'petrol', 1999, 2026, ['gt_1600cc']),
    ('car_ice_new', 'petrol', 2497, 2025, ['gt_1600cc']),
    ('car_ice_aged', 'petrol', 1598, 2024, ['age_2_95pct']),
    ('car_ice_aged', 'petrol', 1999, 2023, ['age_3_90pct']),
    ('car_ice_aged', 'petrol', 1999, 2020, ['age_6_75pct']),
    ('car_ice_aged', 'petrol', 1999, 2018, ['age_8_65pct']),
    ('car_ice_aged', 'petrol', 1999, 2014, ['age_12_50pct']),
    ('car_ev', 'electric', 0, 2025, ['ev_fixed']),
]


def points():
    out = []
    for fam, fuel, ccm, yr, tags in CASES:
        c = {'kind': 'vehicle', 'vehicleKind': 'car', 'fuel': fuel, 'engineCcm': ccm, 'firstRegYear': yr}
        out.append(F.pt(fam, c, ccm, {'5200': kr_vehicle_tax(fuel, ccm, yr)}, [], ','.join(tags)))
    return F.number(out)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
