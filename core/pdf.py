"""Conversation report generation with ReportLab.

Layout and editorial structure are core; colours and copy come from the
profile's theme and content.
"""

from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from core.profile import Profile
from core.session import Turn


def build_report(profile: Profile, session_id: str, turns: list[Turn], *, outcome: str) -> bytes:
    """Render a single-session conversation report and return the PDF bytes."""
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor(profile.theme.primary),
        fontSize=18,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle", parent=styles["Heading2"], textColor=colors.HexColor(profile.theme.accent)
    )
    body_style = ParagraphStyle("ReportBody", parent=styles["BodyText"], fontSize=10)

    story: list[Any] = [
        Paragraph(escape(profile.content.product_name), title_style),
        Spacer(1, 0.4 * cm),
        Paragraph(escape(f"Informe de conversación — {session_id}"), subtitle_style),
        Paragraph(escape(f"Resultado: {outcome}"), body_style),
        Spacer(1, 0.6 * cm),
    ]
    for turn in turns:
        story.append(Paragraph(f"<b>{escape(turn.role)}</b>: {escape(turn.content)}", body_style))
        story.append(Spacer(1, 0.25 * cm))

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"Informe {session_id}",
    )
    document.build(story)
    return buffer.getvalue()
