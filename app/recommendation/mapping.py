CAT1_TO_THEME = {
    "A01": "nature",
    "A02": "urban",
    "A03": "activity",
    "A04": "urban",
}

# 자연(A01) 안에서 바다 세분화용 소분류(cat3) 코드
OCEAN_CAT3_CODES = [
    "A01010800",  # 폭포
    "A01010900",  # 계곡
    "A01011100",  # 해안절경
    "A01011200",  # 해수욕장
    "A01011300",  # 섬
    "A01011400",  # 항구/포구
    "A01011600",  # 등대
    "A01011700",  # 호수
    "A01011800",  # 강
]

# 바다에 접한 지역 (해안 시/도)
COASTAL_AREA_CODES = [
    "2",   # 인천
    "6",   # 부산
    "7",   # 울산
    "32",  # 강원
    "36",  # 충남
    "38",  # 전남
    "39",  # 제주
]

# 내륙 지역 (바다 접하지 않음)
# 세종(8)은 한국관광공사 API에 데이터가 거의 없어(법정동코드로 조회해도 0건)
# 가챠 후보 풀에서 제외함.
INLAND_AREA_CODES = [
    "1",   # 서울
    "3",   # 대전
    "4",   # 대구
    "5",   # 광주
    "31",  # 경기
    "33",  # 충북
    "35",  # 경북
    "37",  # 전북
]

ALL_THEMES = ["nature", "activity", "urban", "healing", "ocean"]

THEME_TO_CAT1 = {
    "nature": ["A01"],
    "healing": ["A01"],
    "activity": ["A03"],
    "urban": ["A02", "A04"],
    "ocean": ["A01"],
}

# 한국관광공사가 areaCode/cat1을 단계적으로 폐지 중이라, 후보(앵커스팟) 조회도
# 법정동 코드 + 신분류체계(lclsSystm1)로 전환. THEME_TO_CAT1과 같은 구조로 대응.
THEME_TO_LCLS_SYSTM1 = {
    "nature": ["NA"],
    "healing": ["NA"],
    "activity": ["LS"],
    "urban": ["VE", "SH"],
    "ocean": ["NA"],
}

# 기존 area_code(1,2,3...) → 법정동 시도코드. 공공데이터포털 lDongRegnCd 파라미터로
# 실제 데이터를 조회해 직접 검증한 값 (areaCode는 이미 대부분 죽어서 신뢰 불가).
# 광주(5)/전남(38)은 "전남광주통합특별시"(12)로 통합되어 같은 코드로 매핑.
AREA_CODE_TO_LDONG_REGN_CD = {
    "1": "11",   # 서울
    "2": "28",   # 인천
    "3": "30",   # 대전
    "4": "27",   # 대구
    "5": "12",   # 광주 (전남과 통합)
    "6": "26",   # 부산
    "7": "31",   # 울산
    "8": "36",   # 세종 (데이터 자체가 매우 적음)
    "31": "41",  # 경기
    "32": "51",  # 강원
    "33": "43",  # 충북
    "34": "44",  # 충남
    "35": "47",  # 경북
    "36": "48",  # 경남
    "37": "52",  # 전북
    "38": "12",  # 전남 (광주와 통합)
    "39": "50",  # 제주
}

CAT1_LABELS = {
    "A01" : "자연",
    "A02" : "문화시설",
    "A03" : "레포츠",
    "A04" : "쇼핑",
}

CAT3_LABELS = {
    "A05020900" : "카페",
}

# 한국관광공사가 cat1/cat2/cat3를 단계적으로 폐지 중(locationBasedList2는 이미 빈 값).
# cat1이 없을 때는 항상 내려오는 content_type_id로 대체 판정한다.
CONTENT_TYPE_LABELS = {
    "12": "자연",     # 관광지 (구 A01 위주)
    "14": "문화시설",  # 구 A02
    "28": "레포츠",    # 구 A03
    "32": "숙박",      # 구 B02
    "38": "쇼핑",      # 구 A04
    "39": "식당",      # 구 A05 (카페는 lclsSystm3로 별도 판정)
}

CONTENT_TYPE_TO_THEME = {
    "12": "nature",
    "14": "urban",
    "28": "activity",
    "38": "urban",
}

CAFE_LCLS_SYSTM3 = "FD050100"  # 신분류체계의 카페 코드 (구 cat3=A05020900)


def get_theme_from_cat3(cat1: str, cat3: str, content_type_id: str = None) -> str:
    """
    자연(A01) 카테고리 안에서, cat3(소분류) 코드로 바다를 세분화.
    나머지(산/계곡 등)는 nature로 처리.
    cat1이 없는 경우(분류체계 개편 과도기) content_type_id로 대체 판정.
    """
    if not cat1:
        return CONTENT_TYPE_TO_THEME.get(content_type_id, "nature")

    if cat1 != "A01":
        return CAT1_TO_THEME.get(cat1, "nature")

    if cat3 in OCEAN_CAT3_CODES:
        return "ocean"
    return "nature"

def get_category_label(cat1: str, cat3: str = None, content_type_id: str = None, lcls_systm3: str = None) -> str:
    """
    cat1(대분류)/cat3(소분류) 코드를 사람이 읽을 수 있는 카테고리명으로 변환.
    카페만 소분류로 세분화하고, 나머지 음식점은 "식당"으로 통일.
    cat1/cat3이 없는 경우(분류체계 개편 과도기) content_type_id / lclsSystm3로 대체 판정.
    """
    if cat3 == "A05020900" or lcls_systm3 == CAFE_LCLS_SYSTM3:
        return "카페"
    if cat1 == "A05":
        return "식당"
    if cat1:
        return CAT1_LABELS.get(cat1, "기타")
    return CONTENT_TYPE_LABELS.get(content_type_id, "기타")

THEME_TO_CONTENT_TYPE = {
    "nature": "12",
    "healing": "12",
    "urban": "12",
    "activity": "28",
    "ocean": "12",
}