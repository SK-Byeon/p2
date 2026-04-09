from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class BlogDraft:
    title: str
    intro: str
    body_sections: list[tuple[str, str]]
    closing: str


@dataclass
class PressDraft:
    title: str
    department: str
    contact_name: str
    phone: str
    reg_date: str
    embargo: str
    summary_bullets: list[str]
    body: str
    attachment_note: str


def press_to_blog(source_text: str) -> BlogDraft:
    title = _extract_title(source_text, default="정책 소식 한눈에 보기")
    paragraphs = _extract_paragraphs(source_text)
    intro = paragraphs[0] if paragraphs else "핵심 내용을 이해하기 쉽게 정리했습니다."

    section1 = "\n".join(paragraphs[1:4]).strip() or "이번 발표의 주요 배경과 필요성을 먼저 살펴보겠습니다."
    section2 = "\n".join(paragraphs[4:8]).strip() or "이번 조치로 기대되는 변화와 현장 체감 포인트를 정리했습니다."
    section3 = "\n".join(paragraphs[8:12]).strip() or "신청 방법과 유의사항을 꼭 확인해 주세요."

    closing = (
        "정리한 내용이 도움이 되셨다면 주변에도 공유해 주세요. "
        "공식 안내문과 세부 자료를 함께 확인하면 더 정확하게 활용할 수 있습니다."
    )

    return BlogDraft(
        title=f"[정부 보도자료 요약] {title}",
        intro=intro,
        body_sections=[
            ("무엇이 달라졌나요?", section1),
            ("현장에서 어떤 도움이 되나요?", section2),
            ("신청 및 활용 방법", section3),
        ],
        closing=closing,
    )


def blog_to_press(source_text: str) -> PressDraft:
    title = _extract_title(source_text, default="정책·사업 추진 관련 안내")
    paragraphs = _extract_paragraphs(source_text)
    today = datetime.now().strftime("%Y.%m.%d.")

    summary = _build_summary(paragraphs)
    body = "\n\n".join(paragraphs[:12]).strip() or source_text.strip()

    return PressDraft(
        title=title,
        department="기획홍보과",
        contact_name="홍길동",
        phone="044-000-0000",
        reg_date=today,
        embargo=f"{today} 09:00부터 보도 가능",
        summary_bullets=summary,
        body=body,
        attachment_note="붙임: 관련 통계 및 세부 추진계획 1부.  끝.",
    )


def render_blog_txt(draft: BlogDraft) -> str:
    lines = [draft.title, "", draft.intro, ""]
    for heading, body in draft.body_sections:
        lines.append(f"## {heading}")
        lines.append(body)
        lines.append("")
    lines.append(draft.closing)
    lines.append("")
    lines.append("#정책 #정부지원 #보도자료요약")
    return "\n".join(lines).strip() + "\n"


def render_blog_html(draft: BlogDraft) -> str:
    sections = []
    for heading, body in draft.body_sections:
        escaped_body = _html_escape(body).replace("\n", "<br>")
        sections.append(f"<section><h2>{_html_escape(heading)}</h2><p>{escaped_body}</p></section>")

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{_html_escape(draft.title)}</title>
  <style>
    body {{ font-family: 'Noto Sans KR', sans-serif; line-height: 1.7; margin: 2rem auto; max-width: 840px; padding: 0 1rem; color: #1f2937; }}
    h1 {{ font-size: 2rem; margin-bottom: 0.75rem; }}
    h2 {{ margin-top: 2rem; font-size: 1.3rem; border-left: 4px solid #0f766e; padding-left: 0.6rem; }}
    .intro {{ font-size: 1.1rem; color: #374151; }}
    .closing {{ margin-top: 2rem; font-weight: 600; }}
    .tag {{ color: #0f766e; margin-top: 1rem; }}
  </style>
</head>
<body>
  <article>
    <h1>{_html_escape(draft.title)}</h1>
    <p class="intro">{_html_escape(draft.intro).replace("\n", "<br>")}</p>
    {''.join(sections)}
    <p class="closing">{_html_escape(draft.closing)}</p>
    <p class="tag">#정책 #정부지원 #보도자료요약</p>
  </article>
</body>
</html>
"""


def render_press_txt(draft: PressDraft) -> str:
    summary = "\n".join([f" - {item}" for item in draft.summary_bullets])
    return f"""보도자료

제목: {draft.title}
담당부서: {draft.department}
담당자: {draft.contact_name}
전화번호: {draft.phone}
등록일: {draft.reg_date}
보도일시: {draft.embargo}

주요 내용
{summary}

본문
{draft.body}

{draft.attachment_note}
"""


def _extract_title(text: str, default: str) -> str:
    for line in text.splitlines():
        candidate = line.strip()
        if len(candidate) >= 8:
            return candidate[:120]
    return default


def _extract_paragraphs(text: str) -> list[str]:
    parts = [p.strip() for p in text.split("\n\n")]
    parts = [p for p in parts if len(p.replace("\n", " ").strip()) >= 20]
    if parts:
        return parts

    lines = [ln.strip() for ln in text.splitlines() if len(ln.strip()) >= 20]
    merged = []
    bucket = []
    for ln in lines:
        bucket.append(ln)
        if len(" ".join(bucket)) > 220:
            merged.append(" ".join(bucket))
            bucket = []
    if bucket:
        merged.append(" ".join(bucket))
    return merged


def _build_summary(paragraphs: list[str]) -> list[str]:
    if not paragraphs:
        return [
            "사업 추진 배경과 목적을 중심으로 핵심 사항을 정리함",
            "대상자에게 필요한 절차와 일정 정보를 안내함",
            "현장 적용 시 유의사항 및 기대효과를 함께 제시함",
        ]
    result = []
    for p in paragraphs[:3]:
        sentence = p.replace("\n", " ").strip()
        result.append((sentence[:95] + "...") if len(sentence) > 98 else sentence)
    while len(result) < 3:
        result.append("세부 추진내용은 본문 및 붙임자료 참조")
    return result


def _html_escape(raw: str) -> str:
    return (
        raw.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )
