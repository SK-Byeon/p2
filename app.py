from __future__ import annotations

import gradio as gr

from converter.exporters import ExportError, write_hwp_family, write_pdf_file, write_text_file
from converter.parsers import ParseError, extract_text
from converter.templates import (
    blog_to_press,
    press_to_blog,
    render_blog_html,
    render_blog_txt,
    render_press_txt,
)


def convert_press_to_blog(file_obj, output_format: str):
    if file_obj is None:
        raise gr.Error("입력 파일을 업로드해 주세요.")

    try:
        raw_text = extract_text(file_obj.name)
        draft = press_to_blog(raw_text)
        blog_txt = render_blog_txt(draft)

        if output_format == "txt":
            output_path = write_text_file(blog_txt, ".txt")
        elif output_format == "html":
            blog_html = render_blog_html(draft)
            output_path = write_text_file(blog_html, ".html")
        else:
            raise gr.Error(f"지원하지 않는 출력 형식입니다: {output_format}")

        preview = blog_txt[:3000]
        return output_path, preview
    except (ParseError, ExportError) as exc:
        raise gr.Error(str(exc)) from exc


def convert_blog_to_press(file_obj, output_format: str):
    if file_obj is None:
        raise gr.Error("입력 파일을 업로드해 주세요.")

    try:
        raw_text = extract_text(file_obj.name)
        draft = blog_to_press(raw_text)
        press_txt = render_press_txt(draft)

        if output_format == "pdf":
            output_path = write_pdf_file(press_txt)
        elif output_format in {"hwp", "hwpx"}:
            output_path = write_hwp_family(press_txt, f".{output_format}")
        else:
            raise gr.Error(f"지원하지 않는 출력 형식입니다: {output_format}")

        preview = press_txt[:3000]
        return output_path, preview
    except (ParseError, ExportError) as exc:
        raise gr.Error(str(exc)) from exc


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="보도자료 블로그 양방향 변환기") as demo:
        gr.Markdown(
            """
# 보도자료 블로그 양방향 변환기
정부 보도자료를 블로그 스타일로 바꾸거나, 블로그/홍보자료를 보도자료 포맷으로 변환합니다.
"""
        )

        with gr.Tab("보도자료 -> 블로그"):
            in_file_1 = gr.File(
                label="입력 파일 업로드 (pdf, hwp, hwpx)",
                file_types=[".pdf", ".hwp", ".hwpx"],
            )
            out_format_1 = gr.Radio(
                label="출력 형식",
                choices=["txt", "html"],
                value="txt",
            )
            convert_btn_1 = gr.Button("변환 실행")
            out_file_1 = gr.File(label="다운로드 파일")
            preview_1 = gr.Textbox(label="미리보기", lines=18, max_lines=24)
            convert_btn_1.click(
                fn=convert_press_to_blog,
                inputs=[in_file_1, out_format_1],
                outputs=[out_file_1, preview_1],
            )

        with gr.Tab("블로그/홍보자료 -> 보도자료"):
            in_file_2 = gr.File(
                label="입력 파일 업로드 (pdf, txt)",
                file_types=[".pdf", ".txt"],
            )
            out_format_2 = gr.Radio(
                label="출력 형식",
                choices=["pdf", "hwpx", "hwp"],
                value="pdf",
            )
            convert_btn_2 = gr.Button("변환 실행")
            out_file_2 = gr.File(label="다운로드 파일")
            preview_2 = gr.Textbox(label="미리보기", lines=18, max_lines=24)
            convert_btn_2.click(
                fn=convert_blog_to_press,
                inputs=[in_file_2, out_format_2],
                outputs=[out_file_2, preview_2],
            )

        gr.Markdown(
            """
주의:
- `.hwp` 입력/출력과 `.hwpx` 출력은 `LibreOffice (soffice)` 설치가 필요합니다.
- 현재 변환 템플릿은 고용노동부 보도자료 게시판의 일반적인 메타 구성(제목/담당부서/등록일/본문)에 맞춘 기본형입니다.
"""
        )
    return demo


if __name__ == "__main__":
    app = build_ui()
    app.launch(server_name="0.0.0.0", server_port=7860)
