"""
실제 한국관광공사 API로 여행지를 뽑아서, 주변 스팟 카테고리(식당/카페/레포츠 등)가
제대로 분류되는지 눈으로 확인하는 스크립트.

area_code / mobility_choice / theme_weights만 바꿔가며 여러 번 실행해보면 됨.
(서버 DB에 접속해서 실제 추천 로직을 그대로 태우므로, .env의 DB/API 키가 유효해야 함)
"""
from collections import Counter

from app.recommendation.engine import get_recommendations
from app.recommendation.schemas import PreferenceInput

# 지역코드 참고: 1=서울 2=인천 3=대전 4=대구 5=광주 6=부산 7=울산 8=세종
#              31=경기 32=강원 33=충북 34=충남 35=경북 36=경남 37=전북 38=전남 39=제주
AREA_CODE = "8"
MOBILITY_CHOICE = "walk_transit"  # "walk_transit" 또는 "car"
THEME_WEIGHTS = {
    "ocean": 20.0,
    "nature": 30.0,
    "activity": 20.0,
    "healing": 10.0,
    "urban": 20.0,
}


def run(area_code: str, mobility_choice: str, theme_weights: dict):
    pref = PreferenceInput(
        area_code=area_code,
        theme_weights=theme_weights,
        mobility_choice=mobility_choice,
        activity_intensity=3,
        indoor_choice=None,
        budget_level=2,
    )

    result = get_recommendations(pref)
    if not result.candidates:
        print(f"[area={area_code} mobility={mobility_choice}] 결과 없음 (후보가 전부 탈락했거나 지역에 데이터가 없음)")
        return

    spot = result.candidates[0]
    # nearby_spots[0]은 앵커스팟(실제 추천된 장소) 자신 (engine.py에서 맨 앞에 포함시킴)
    anchor_name = spot.nearby_spots[0].name if spot.nearby_spots else "?"
    print(f"\n=== 지역: {spot.name} (area={area_code}, mobility={mobility_choice}) ===")
    print(f"추천된 장소: {anchor_name}")
    print(f"주변 스팟 수: {len(spot.nearby_spots)}")

    labels = Counter(s.category_label for s in spot.nearby_spots)
    print("카테고리 분포:", dict(labels))

    # 카테고리별로 실제 스팟 이름을 보여줘서, 엉뚱하게 분류된 게 없는지 눈으로 확인
    by_label = {}
    for s in spot.nearby_spots:
        by_label.setdefault(s.category_label, []).append(s.name)

    for label, names in by_label.items():
        sample = names[:5]
        print(f"  [{label}] ({len(names)}개) 예시: {sample}")


if __name__ == "__main__":
    run(AREA_CODE, MOBILITY_CHOICE, THEME_WEIGHTS)

    # 여러 지역을 한 번에 돌려보고 싶으면 아래처럼 run()을 여러 번 호출
    # run("6", "car", THEME_WEIGHTS)
    # run("39", "walk_transit", THEME_WEIGHTS)
