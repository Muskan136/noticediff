import io
import pytest
from app.main import extract_pdf

canvas = pytest.importorskip("reportlab.pdfgen.canvas")


def test_reads_pdf_text():
    out = io.BytesIO()
    c = canvas.Canvas(out)
    c.drawString(72, 720, "Last date 9 Jan")
    c.save()
    assert extract_pdf(out.getvalue()) == "Last date 9 Jan"
