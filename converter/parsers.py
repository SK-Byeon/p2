from __future__ import annotations

import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Optional

from bs4 import BeautifulSoup
from pypdf import PdfReader


class ParseError(RuntimeError):
    """Raised when the input file cannot be parsed into text."""


def extract_text(file_path: str) -> str:
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        text = _extract_pdf(path)
    elif ext == ".txt":
        text = path.read_text(encoding="utf-8", errors="ignore")
    elif ext == ".hwpx":
        text = _extract_hwpx(path)
    elif ext == ".hwp":
        text = _extract_hwp_with_soffice(path)
    else:
        raise ParseError(f"지원하지 않는 파일 형식입니다: {ext}")

    cleaned = _normalize_text(text)
    if not cleaned:
        raise ParseError("파일에서 텍스트를 추출하지 못했습니다.")
    return cleaned


def _extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    chunks = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks)


def _extract_hwpx(path: Path) -> str:
    texts: list[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        candidates = [n for n in zf.namelist() if n.endswith(".xml")]
        for name in sorted(candidates):
            xml_content = zf.read(name).decode("utf-8", errors="ignore")
            soup = BeautifulSoup(xml_content, "xml")
            for node in soup.find_all(["hp:t", "t", "text"]):
                value = node.get_text(strip=False)
                if value:
                    texts.append(value)
    return "\n".join(texts)


def _extract_hwp_with_soffice(path: Path) -> str:
    soffice = shutil.which("soffice")
    if not soffice:
        raise ParseError("`.hwp` 파싱에는 LibreOffice(soffice) 설치가 필요합니다.")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        cmd = [
            soffice,
            "--headless",
            "--convert-to",
            "txt:Text",
            "--outdir",
            str(tmp_path),
            str(path),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise ParseError(f".hwp 변환 실패: {result.stderr.strip() or result.stdout.strip()}")

        output_txt = tmp_path / f"{path.stem}.txt"
        if not output_txt.exists():
            generated = list(tmp_path.glob("*.txt"))
            if not generated:
                raise ParseError(".hwp 변환 결과를 찾을 수 없습니다.")
            output_txt = generated[0]
        return output_txt.read_text(encoding="utf-8", errors="ignore")


def _normalize_text(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    compact: list[str] = []
    prev_blank = False
    for line in lines:
        blank = not line.strip()
        if blank and prev_blank:
            continue
        compact.append(line)
        prev_blank = blank
    return "\n".join(compact).strip()
