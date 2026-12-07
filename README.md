# 생활불편 신고 메이트 MCP 서버

비 마이 에이전트 공모전 출품작 "생활불편 신고 메이트"의 MCP 서버.
사진 판별(비전)은 에이전트 모델(Claude)이 하고, 이 서버는 결정적 규칙만 맡는다.
외부 API 호출 없음. API 키·로그인 불필요.

## 도구 3개

- `get_report_guide(report_type)` — 유형별 신고 안내(신고처·필요 정보·문안 포인트·주의·체크리스트)
- `draft_report(report_type, location, time, details)` — 신고 문안 초안 생성
- `track_status(receipt_number)` — 처리현황 조회 방법 안내

유형 5개: `illegal_parking`(불법 주정차), `pothole`(포트홀), `streetlight`(가로등 고장),
`trash`(쓰레기 무단투기), `illegal_ad`(불법 광고물). 근거: 안전신문고 공식 분류.

## 빌더 등록 방법 (Git 소스 빌드)

빌더 > 리소스 > MCP Server > MCP Server 생성 > Git 소스 빌드

- Git 저장소 URL: 이 디렉터리를 담은 GitHub 저장소 URL (main 브랜치)
- 빌더가 저장소 루트의 `Dockerfile` 기준으로 이미지를 만든다 (등록 폼에 언어·빌드·실행 명령 입력란은 없음)
  - 베이스 이미지 python:3.12-slim, `pip install -r requirements.txt`로 의존성 설치, `python3 server.py` 실행
- 컨테이너 포트: 8000 (PORT 환경 변수로 변경 가능)

## 로컬 테스트

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PORT=8000 .venv/bin/python server.py   # 별도 터미널
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u all_proxy no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost .venv/bin/python test_client.py
```

주의: 이 VM의 이그레스 프록시 환경 변수(`no_proxy`에 `[::1]` 포함)가 있으면
테스트 클라이언트의 httpx가 localhost 연결에 프록시를 타려다 실패한다.
프록시 변수를 비우고 실행하면 된다. 빌더 컨테이너에서는 해당 없음.

2026-12-05 테스트 통과: 도구 3개 목록 확인, 불법 주정차 안내·포트홀 문안 초안·
접수번호 없는 추적 안내·잘못된 유형 처리 전부 검증됨.
