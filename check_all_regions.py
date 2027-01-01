"""
전 지역 x 이동수단 조합으로 실제 한국관광공사 API를 호출해서 여행지를 뽑아보고,
카테고리(식당/카페/레포츠 등) 분류가 잘 되는지 한눈에 확인하는 스크립트.

실행: python3 check_all_regions.py
(지역 하나만 자세히 보고 싶으면 check_recommendation_category.py 사용)
"""
from collections import Counter

from app.recommendation.engine import get_recommendations
from app.recommendation.schemas import PreferenceInput
from app.recommendation.mapping import AREA_CODE_TO_LDONG_REGN_CD

# 지역코드 참고: 1=서울 2=인천 3=대전 4=대구 5=광주 6=부산 7=울산 8=세종
#              31=경기 32=강원 33=충북 34=충남 35=경북 36=경남 37=전북 38=전남 39=제주
AREA_NAMES = {
    "1": "서울", "2": "인천", "3": "대전", "4": "대구", "5": "광주",
    "6": "부산", "7": "울산", "8": "세종", "31": "경기", "32": "강원",
    "33": "충북", "34": "충남", "35": "경북", "36": "경남", "37": "전북",
    "38": "전남", "39": "제주",
}

THEME_WEIGHTS = {
    "ocean": 20.0,
    "nature": 30.0,
    "activity": 20.0,
    "healing": 10.0,
    "urban": 20.0,
}


def run_one(area_code: str, mobility_choice: str):
    pref = PreferenceInput(
        area_code=area_code,
        theme_weights=THEME_WEIGHTS,
        mobility_choice=mobility_choice,
        activity_intensity=3,
        indoor_choice=None,
        budget_level=2,
    )
    result = get_recommendations(pref)

    area_name = AREA_NAMES.get(area_code, area_code)
    if not result.candidates:
        print(f"[{area_name:4}/{mobility_choice:12}] 결과 없음")
        return

    spot = result.candidates[0]
    # nearby_spots[0]은 앵커스팟(실제 추천된 장소) 자신 (engine.py에서 맨 앞에 포함시킴)
    anchor_name = spot.nearby_spots[0].name if spot.nearby_spots else "?"
    labels = Counter(s.category_label for s in spot.nearby_spots)
    print(
        f"[{area_name:4}/{mobility_choice:12}] 지역={spot.name} "
        f"추천장소={anchor_name} "
        f"주변스팟={len(spot.nearby_spots)}개 분포={dict(labels)}"
    )


if __name__ == "__main__":
    for area_code in AREA_CODE_TO_LDONG_REGN_CD:
        for mobility in ["walk_transit", "car"]:
            run_one(area_code, mobility)
