"""Generate PDF versions of the Markdown docs with ReportLab (no new deps).

Usage:
    uv run python scripts/generate_docs_pdf.py

Writes one PDF per Markdown file under docs/ into docs/pdf/ (flattened names).
"""

from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "pdf"
SOURCES: list[Path] = sorted(DOCS.rglob("*.md")) + [ROOT / "README.md"]


def _inline(text: str) -> str:
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontSize=18, spaceAfter=8, textColor=colors.HexColor("#2b6cb0")
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontSize=14, spaceBefore=10, spaceAfter=6,
            textColor=colors.HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontSize=12, spaceBefore=8, spaceAfter=4
        ),
        "body": ParagraphStyle(
            "body", parent=base["BodyText"], fontSize=9.5, leading=13, spaceAfter=4
        ),
        "code": ParagraphStyle(
            "code", parent=base["Code"], fontSize=8, leading=10, backColor=colors.HexColor("#f5f5f5")
        ),
        "cell": ParagraphStyle(
            "cell", parent=base["BodyText"], fontSize=8, leading=10
        ),
        "quote": ParagraphStyle(
            "quote", parent=base["BodyText"], fontSize=9, leftIndent=12, textColor=colors.HexColor("#555555")
        ),
    }


def _convert(md_text: str, styles: dict[str, ParagraphStyle]) -> list:
    lines = md_text.splitlines()
    story: list = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("### "):
            story.append(Paragraph(_inline(stripped[4:]), styles["h3"]))
            i += 1
        elif stripped.startswith("## "):
            story.append(Paragraph(_inline(stripped[3:]), styles["h2"]))
            i += 1
        elif stripped.startswith("# "):
            story.append(Paragraph(_inline(stripped[2:]), styles["h1"]))
            i += 1
        elif stripped.startswith("```"):
            buf: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # closing fence
            story.append(Preformatted("\n".join(buf), styles["code"]))
            story.append(Spacer(1, 0.2 * cm))
        elif stripped.startswith("|"):
            rows: list[list[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            data = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            if data:
                table = Table([[Paragraph(_inline(c), styles["cell"]) for c in row] for row in data])
                table.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f0f0f0")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]))
                story.append(table)
                story.append(Spacer(1, 0.3 * cm))
        elif re.match(r"^\s*[-*]\s+", stripped):
            while i < n and re.match(r"^\s*[-*]\s+", lines[i].strip()):
                item = re.sub(r"^\s*[-*]\s+", "", lines[i].strip())
                story.append(Paragraph(_inline("• " + item), styles["body"]))
                i += 1
            story.append(Spacer(1, 0.1 * cm))
        elif re.match(r"^\s*\d+\.\s+", stripped):
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i].strip()):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i].strip())
                story.append(Paragraph(_inline(item), styles["body"]))
                i += 1
            story.append(Spacer(1, 0.1 * cm))
        elif stripped.startswith(">"):
            story.append(Paragraph(_inline(stripped.lstrip(">").strip()), styles["quote"]))
            i += 1
        else:
            story.append(Paragraph(_inline(stripped), styles["body"]))
            i += 1
    return story


def _slug(source: Path) -> str:
    rel = source.relative_to(ROOT) if source.is_relative_to(ROOT) else Path(source.name)
    return rel.as_posix().replace("/", "_").replace("\\", "_").removesuffix(".md") + ".pdf"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    styles = _build_styles()
    for source in SOURCES:
        try:
            md = source.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"SKIP {source}: {exc}")
            continue
        target = OUT / _slug(source)
        doc = SimpleDocTemplate(
            str(target),
            pagesize=A4,
            leftMargin=1.6 * cm,
            rightMargin=1.6 * cm,
            topMargin=1.6 * cm,
            bottomMargin=1.6 * cm,
            title=source.stem,
        )
        doc.build(_convert(md, styles))
        print(f"OK {source} -> {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
