from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


class ExportError(RuntimeError):
    """Raised when requested output format cannot be produced."""


def write_text_file(text: str, suffix: str) -> str:
    out_dir = Path(tempfile.mkdtemp(prefix="press_blog_"))
    output = out_dir / f"output{suffix}"
    output.write_text(text, encoding="utf-8")
    return str(output)


def write_pdf_file(text: str) -> str:
    out_dir = Path(tempfile.mkdtemp(prefix="press_blog_"))
    output = out_dir / "output.pdf"
    _render_pdf(text, output)
    return str(output)


def write_hwp_family(text: str, ext: str) -> str:
    if ext not in {".hwp", ".hwpx"}:
        raise ExportError(f"지원하지 않는 출력 형식입니다: {ext}")

    soffice = shutil.which("soffice")
    if not soffice:
        raise ExportError("`.hwp/.hwpx` 출력에는 LibreOffice(soffice) 설치가 필요합니다.")

    with tempfile.TemporaryDirectory(prefix="press_blog_") as tmpdir:
        tmp = Path(tmpdir)
        source = tmp / "source.txt"
        source.write_text(text, encoding="utf-8")

        convert_target = "hwp" if ext == ".hwp" else "hwpx"
        cmd = [
            soffice,
            "--headless",
            "--convert-to",
            convert_target,
            "--outdir",
            str(tmp),
            str(source),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise ExportError(
                f"{ext} 변환 실패: {result.stderr.strip() or result.stdout.strip() or 'unknown error'}"
            )

        generated = list(tmp.glob(f"*.{convert_target}"))
        if not generated:
            raise ExportError(f"{ext} 변환 결과를 찾을 수 없습니다.")

        out_dir = Path(tempfile.mkdtemp(prefix="press_blog_"))
        output = out_dir / f"output{ext}"
        output.write_bytes(generated[0].read_bytes())
        return str(output)


def _render_pdf(text: str, output: Path) -> None:
    c = canvas.Canvas(str(output), pagesize=A4)
    width, height = A4
    margin = 40
    y = height - margin

    font_name = _register_korean_font() or "Helvetica"
    c.setFont(font_name, 11)

    for line in text.splitlines():
        if y < margin:
            c.showPage()
            c.setFont(font_name, 11)
            y = height - margin
        c.drawString(margin, y, line[:110])
        y -= 16
    c.save()


def _register_korean_font() -> str | None:
    candidates = [
        Path("C:/Windows/Fonts/malgun.ttf"),
        Path("C:/Windows/Fonts/NanumGothic.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            try:
                pdfmetrics.registerFont(TTFont("KoreanFont", str(font_path)))
                return "KoreanFont"
            except Exception:
                continue
    return None
