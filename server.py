"""생활불편 신고 메이트 MCP 서버 (비 마이 에이전트 공모전).

빌더 등록 방식: Git 소스 빌드
- 빌드 명령어: pip install -r requirements.txt
- 실행 명령어: python3 server.py
- 컨테이너 포트: 8000 (PORT 환경 변수로 변경 가능)

역할 분담: 사진 판별(비전)은 에이전트 모델(Claude)이 하고,
이 서버는 결정적 규칙만 맡는다. 신고처·분류·문안 초안·체크리스트·추적 안내.
외부 API 호출 없음. API 키·로그인 불필요.
"""

import os

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "singo-mate",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8000")),
)

REPORT_TYPES = {
    "illegal_parking": {
        "name": "불법 주정차",
        "category": "자동차·교통위반 > 불법 주정차",
        "needs": [
            "6대 구역 여부(소화전·교차로 모퉁이·버스정류소·횡단보도·어린이 보호구역·인도 등)",
            "차량번호",
            "발견 시간",
        ],
        "draft_point": "구역명 + 차량번호 + 발견 시간",
        "caution": (
            "안전신문고 앱으로 현장에서 직접 찍은 사진만 증거로 인정된다. "
            "기존 사진 업로드로는 신고할 수 없으니, 안전신문고 앱을 켜서 현장에서 다시 찍어야 한다."
        ),
        "draft_template": (
            "{location}에서 {time}경 {details} 차량이 불법 주정차되어 있습니다. "
            "보행자 통행과 안전에 지장을 주고 있어 신고합니다. "
            "안전신문고 앱으로 현장에서 촬영한 사진을 첨부합니다."
        ),
    },
    "pothole": {
        "name": "포트홀",
        "category": "안전신고 > 도로·시설물 파손 및 고장",
        "needs": ["도로명·위치", "크기(대략)", "위험 정도"],
        "draft_point": "도로명 + 위치 + 크기",
        "caution": "야간·우천 시 위험성이 크면 문안에 그 점을 함께 적는다.",
        "draft_template": (
            "{location} 도로에 {time}경 {details} 포트홀이 확인되었습니다. "
            "차량 통행에 위험하니 신속한 보수를 요청합니다."
        ),
    },
    "streetlight": {
        "name": "가로등 고장",
        "category": "안전신고 > 도로·시설물 파손 및 고장",
        "needs": ["가로등 위치(도로명·인근 건물)", "고장 상태(꺼짐·깜빡임)"],
        "draft_point": "위치 + 고장 상태",
        "caution": "가로등 관리번호가 보이면 문안에 함께 적는다.",
        "draft_template": (
            "{location}의 가로등이 {time}경 {details} 상태입니다. "
            "야간 보행 안전을 위해 수리를 요청합니다."
        ),
    },
    "trash": {
        "name": "쓰레기 무단투기",
        "category": "생활불편 신고 > 쓰레기·폐기물",
        "needs": ["위치", "쓰레기 종류·양", "반복 여부"],
        "draft_point": "위치 + 종류·양",
        "caution": "종량제 봉투 미사용 여부를 확인한다.",
        "draft_template": (
            "{location}에 {time}경 {details} 쓰레기가 무단투기되어 있습니다. "
            "악취와 미관 저해가 심하니 수거를 요청합니다."
        ),
    },
    "illegal_ad": {
        "name": "불법 광고물",
        "category": "생활불편 신고 > 불법광고물",
        "needs": ["위치", "광고물 종류(현수막·전단·벽보·간판)", "게시자 정보(있으면)"],
        "draft_point": "위치 + 종류",
        "caution": "철거 후 재게시 여부를 확인한다.",
        "draft_template": (
            "{location}에 {time}경 {details} 불법 광고물이 게시되어 있습니다. "
            "철거를 요청합니다."
        ),
    },
}

COMMON_CHECKLIST = (
    "사진 2장 이상(전경 + 근접), 발생지역 주소 입력. "
    "신고 후 시군구 민원처리 시스템으로 자동 연계되어 처리현황 조회·만족도 평가가 가능합니다."
)

VALID_TYPES = ", ".join(
    f"{key}({info['name']})" for key, info in REPORT_TYPES.items()
)


def _guide_text(report_type: str) -> str:
    info = REPORT_TYPES[report_type]
    needs = "\n".join(f"- {item}" for item in info["needs"])
    return (
        f"[신고 안내: {info['name']}]\n"
        f"신고처: 안전신문고 > {info['category']}\n"
        f"필요 정보:\n{needs}\n"
        f"문안 포인트: {info['draft_point']}\n"
        f"주의: {info['caution']}\n"
        f"공통 체크리스트: {COMMON_CHECKLIST}"
    )


@mcp.tool()
def get_report_guide(report_type: str) -> str:
    """사진에서 판별한 생활불편 유형에 대한 신고 안내를 돌려준다.

    report_type: illegal_parking(불법 주정차), pothole(포트홀),
    streetlight(가로등 고장), trash(쓰레기 무단투기), illegal_ad(불법 광고물) 중 하나.
    """
    if report_type not in REPORT_TYPES:
        return (
            "알 수 없는 유형입니다. 다음 중 하나로 다시 알려주세요.\n"
            f"{VALID_TYPES}"
        )
    return _guide_text(report_type)


@mcp.tool()
def draft_report(report_type: str, location: str, time: str, details: str = "") -> str:
    """신고 문안 초안을 만든다.

    report_type: 5개 유형 중 하나.
    location: 발생 장소(도로명·건물 등).
    time: 발견 시간(예: 12월 5일 오후 3시).
    details: 상황 설명(예: 차량번호, 포트홀 크기, 고장 상태 등).
    """
    if report_type not in REPORT_TYPES:
        return (
            "알 수 없는 유형입니다. 다음 중 하나로 다시 알려주세요.\n"
            f"{VALID_TYPES}"
        )
    info = REPORT_TYPES[report_type]
    draft = info["draft_template"].format(
        location=location, time=time, details=details or " "
    ).replace("  ", " ")
    return (
        f"[신고 문안 초안: {info['name']}]\n"
        f"신고처: 안전신문고 > {info['category']}\n"
        f"문안: {draft}\n"
        f"주의: {info['caution']}\n"
        f"공통 체크리스트: {COMMON_CHECKLIST}"
    )


@mcp.tool()
def track_status(receipt_number: str = "") -> str:
    """신고 처리현황 조회 방법을 안내한다.

    receipt_number: 신고할 때 받은 접수번호(없으면 비워둔다).
    """
    if receipt_number:
        return (
            f"[처리현황 조회: 접수번호 {receipt_number}]\n"
            "안전신문고 앱 > 신고내역, 또는 안전신문고 웹사이트(safetyreport.go.kr)에서 "
            "접수번호로 처리현황을 조회할 수 있습니다.\n"
            "처리 단계: 접수 > 담당 부서 배정 > 처리 중 > 처리 완료.\n"
            "결과가 나오면 에이전트에 알려주세요. 결과를 기록해 둡니다."
        )
    return (
        "[처리현황 조회]\n"
        "접수번호를 알려주시면 조회 방법을 안내해 드립니다.\n"
        "접수번호는 신고 완료 화면과 안전신문고 앱 > 신고내역에서 확인할 수 있습니다.\n"
        "신고 후 시군구 민원처리 시스템으로 자동 연계되어 처리현황 조회·만족도 평가가 가능합니다."
    )


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
