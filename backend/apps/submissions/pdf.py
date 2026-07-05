import io
import os

import qrcode
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS_DIR = os.path.join(os.path.dirname(__file__), "fonts")
FONT_REGULAR = "DejaVuSans"
FONT_BOLD = "DejaVuSans-Bold"

pdfmetrics.registerFont(TTFont(FONT_REGULAR, os.path.join(FONTS_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont(FONT_BOLD, os.path.join(FONTS_DIR, "DejaVuSans-Bold.ttf")))


def _qr_image(data: str) -> ImageReader:
    qr = qrcode.QRCode(box_size=10, border=1)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return ImageReader(buffer)


def _code_url(code: str) -> str:
    return f"{settings.FRONTEND_ORIGIN}/take?code={code}"


def build_codes_pdf(groups) -> bytes:
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    page_width, page_height = A4

    margin = 12 * mm
    cell = 34 * mm
    qr_size = 28 * mm
    label_height = 6 * mm

    usable_width = page_width - 2 * margin
    columns = max(1, int(usable_width // cell))

    for group in groups:
        codes = group["codes"]
        pdf.setFont(FONT_BOLD, 14)
        pdf.drawString(margin, page_height - margin, group["class_name"])
        pdf.setFont(FONT_REGULAR, 10)
        pdf.drawString(margin, page_height - margin - 5 * mm, group["test_title"])

        top = page_height - margin - 14 * mm
        column = 0
        row_top = top

        for code in codes:
            if row_top - cell < margin:
                pdf.showPage()
                pdf.setFont(FONT_BOLD, 14)
                pdf.drawString(margin, page_height - margin, group["class_name"])
                pdf.setFont(FONT_REGULAR, 10)
                pdf.drawString(margin, page_height - margin - 5 * mm, group["test_title"])
                row_top = page_height - margin - 14 * mm
                column = 0

            x = margin + column * cell
            y = row_top - qr_size
            pdf.drawImage(
                _qr_image(_code_url(code)),
                x,
                y,
                width=qr_size,
                height=qr_size,
                preserveAspectRatio=True,
            )
            pdf.setFont(FONT_REGULAR, 8)
            pdf.drawCentredString(x + qr_size / 2, y - label_height + 1 * mm, code)

            column += 1
            if column >= columns:
                column = 0
                row_top -= cell

        pdf.showPage()

    pdf.save()
    buffer.seek(0)
    return buffer.read()
