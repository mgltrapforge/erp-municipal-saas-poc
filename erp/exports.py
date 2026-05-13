import csv
import io
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def rows_to_csv(rows, headers):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(headers)
    for row in rows:
        writer.writerow([getattr(row, h, "") for h in headers])
    return out.getvalue()

def simple_pdf(title, lines):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    y = 800
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, title)
    y -= 30
    c.setFont("Helvetica", 10)
    for line in lines:
        c.drawString(40, y, str(line)[:110])
        y -= 16
        if y < 40:
            c.showPage()
            y = 800
    c.save()
    buffer.seek(0)
    return buffer
