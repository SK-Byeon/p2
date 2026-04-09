# 보도자료 블로그 양방향 변환기

정부 보도자료를 블로그 스타일로 바꾸거나, 블로그/홍보자료를 정부 보도자료 형식으로 재구성하는 웹 앱입니다.

## 지원 기능

1) 보도자료 -> 블로그
- 입력: `.pdf`, `.hwp`, `.hwpx`
- 출력: `.txt`, `.html`

2) 블로그/홍보자료 -> 보도자료
- 입력: `.pdf`, `.txt`
- 출력: `.pdf`, `.hwpx`, `.hwp`

## 실행 방법

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

브라우저에서 `http://localhost:7860` 접속

## 형식 기준

- 보도자료 템플릿은 고용노동부 보도자료 게시판의 일반적인 구성 요소(제목, 담당부서, 담당자, 등록일, 보도일시, 본문, 붙임)를 반영한 기본형입니다.
- 참고 URL: https://www.moel.go.kr/news/enews/report/enewsList.do

## 의존성 및 제한 사항

- `.hwp` 입력/출력과 `.hwpx` 출력은 환경에 따라 `LibreOffice (soffice)`가 필요합니다.
- 설치되지 않은 경우 해당 포맷은 오류 메시지를 반환합니다.
- 기본 변환 로직은 규칙 기반 템플릿 방식이며, 필요하면 추후 LLM API 연동으로 품질을 개선할 수 있습니다.
