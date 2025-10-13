from pathlib import Path
from typing import List

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generate_invoice_pdf(invoice_path: str, order_id: int, user_email: str, items: List[dict], total_amount: float, currency: str) -> str:
    output_path = Path(invoice_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "Cosmetics Store - Invoice")
    y -= 30

    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Order ID: {order_id}")
    y -= 20
    c.drawString(50, y, f"Customer: {user_email}")
    y -= 30

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Item")
    c.drawString(350, y, "Qty")
    c.drawString(420, y, "Price")
    y -= 20
    c.setFont("Helvetica", 12)

    for item in items:
        c.drawString(50, y, item.get("name", "Item"))
        c.drawRightString(390, y, str(item.get("quantity", 1)))
        c.drawRightString(500, y, f"{currency} {float(item.get('unit_price', 0)):.2f}")
        y -= 18
        if y < 100:
            c.showPage()
            y = height - 50

    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(500, y, f"Total: {currency} {float(total_amount):.2f}")

    c.showPage()
    c.save()
    return str(output_path)
