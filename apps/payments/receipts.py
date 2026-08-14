"""
Generacion de recibo PDF (spec 3.2 punto 3: 'Se genera un recibo_pdf
descargable'). Usa ReportLab (sin dependencias nativas del sistema, a
diferencia de WeasyPrint) para simplificar el deploy. El archivo se
guarda en MEDIA_ROOT/recibos/ y la URL se guarda en pago.recibo_pdf_url.
"""
import os

from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


def generar_recibo_pdf(pago, request=None):
    recibos_dir = os.path.join(settings.MEDIA_ROOT, "recibos")
    os.makedirs(recibos_dir, exist_ok=True)

    filename = f"recibo_{pago.pk}.pdf"
    filepath = os.path.join(recibos_dir, filename)

    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter

    c.setFillColor(colors.HexColor("#111111"))
    c.rect(0, height - 3 * cm, width, 3 * cm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(2 * cm, height - 2 * cm, "SCORPION COMBAT")
    c.setFont("Helvetica", 11)
    c.drawString(2 * cm, height - 2.6 * cm, "Recibo de pago")

    c.setFillColor(colors.black)
    y = height - 4.5 * cm
    lineas = [
        f"Recibo #: {pago.pk}",
        f"Fecha de pago: {pago.fecha_pago.strftime('%d/%m/%Y %H:%M')}",
        f"Alumno: {pago.usuario.get_full_name() or pago.usuario.username}",
        f"Plan: {pago.plan.nombre}",
        f"Metodo: {pago.get_metodo_display()}",
        f"Monto: ${pago.monto:.2f} MXN",
        f"Estado: {pago.get_estado_display()}",
        f"Referencia: {pago.referencia_pasarela or '-'}",
    ]
    c.setFont("Helvetica", 12)
    for linea in lineas:
        c.drawString(2 * cm, y, linea)
        y -= 0.8 * cm

    c.setFont("Helvetica-Oblique", 9)
    c.drawString(2 * cm, 2 * cm, "Documento generado automaticamente por Scorpion Combat App.")

    c.showPage()
    c.save()

    media_relative = f"{settings.MEDIA_URL}recibos/{filename}"
    pago.recibo_pdf_url = media_relative
    pago.save(update_fields=["recibo_pdf_url"])
    return media_relative
