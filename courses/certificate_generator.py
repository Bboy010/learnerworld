"""
Générateur de certificats PDF pour LearnerWorld
Utilise ReportLab pour créer des certificats professionnels
Fallback HTML si ReportLab n'est pas installé
"""
import io
import os
from datetime import datetime
from django.conf import settings

try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import cm, mm
    from reportlab.lib.colors import HexColor
    from reportlab.pdfgen import canvas
    from reportlab.lib.enums import TA_CENTER
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


def generate_certificate_pdf(certificate):
    """
    Génère un certificat PDF professionnel
    Retourne un buffer BytesIO contenant le PDF
    """
    if HAS_REPORTLAB:
        return _generate_with_reportlab(certificate)
    else:
        return _generate_simple_pdf(certificate)


def _generate_with_reportlab(certificate):
    """Génération avec ReportLab — certificat professionnel"""
    buffer = io.BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buffer, pagesize=landscape(A4))

    # Couleurs de la marque
    green = HexColor('#2D8C4E')
    orange = HexColor('#F28C28')
    dark = HexColor('#1a1a2e')
    gray = HexColor('#6b7280')
    light_green = HexColor('#f0fdf4')

    # ═══ FOND ═══
    c.setFillColor(HexColor('#ffffff'))
    c.rect(0, 0, width, height, fill=1)

    # Bordure décorative verte
    c.setStrokeColor(green)
    c.setLineWidth(3)
    c.rect(1.5 * cm, 1.5 * cm, width - 3 * cm, height - 3 * cm, fill=0)

    # Ligne intérieure fine
    c.setStrokeColor(HexColor('#e5e7eb'))
    c.setLineWidth(0.5)
    c.rect(2 * cm, 2 * cm, width - 4 * cm, height - 4 * cm, fill=0)

    # ═══ COINS DÉCORATIFS ═══
    # Coin supérieur gauche — accent vert
    c.setFillColor(green)
    c.rect(1.5 * cm, height - 3.5 * cm, 2 * cm, 2 * cm, fill=1)

    # Coin inférieur droit — accent orange
    c.setFillColor(orange)
    c.rect(width - 3.5 * cm, 1.5 * cm, 2 * cm, 2 * cm, fill=1)

    # ═══ EN-TÊTE ═══
    y = height - 4 * cm

    # Logo texte
    c.setFont('Helvetica-Bold', 14)
    c.setFillColor(green)
    c.drawCentredString(width / 2, y, 'LEARNERWORLD')

    y -= 1.2 * cm
    c.setFont('Helvetica', 9)
    c.setFillColor(gray)
    c.drawCentredString(width / 2, y, "Plateforme d'apprentissage en ligne")

    # ═══ TITRE ═══
    y -= 2 * cm
    c.setFont('Helvetica-Bold', 32)
    c.setFillColor(dark)
    c.drawCentredString(width / 2, y, 'CERTIFICAT')

    y -= 1 * cm
    c.setFont('Helvetica', 14)
    c.setFillColor(gray)
    c.drawCentredString(width / 2, y, 'DE COMPLÉTION')

    # ═══ LIGNE DÉCORATIVE ═══
    y -= 0.8 * cm
    c.setStrokeColor(orange)
    c.setLineWidth(2)
    c.line(width / 2 - 4 * cm, y, width / 2 + 4 * cm, y)

    # ═══ TEXTE PRINCIPAL ═══
    y -= 1.2 * cm
    c.setFont('Helvetica', 11)
    c.setFillColor(gray)
    c.drawCentredString(width / 2, y, 'Ce certificat est décerné à')

    # Nom de l'apprenant
    y -= 1.2 * cm
    full_name = certificate.user.get_full_name() or certificate.user.username
    c.setFont('Helvetica-Bold', 26)
    c.setFillColor(dark)
    name_width = c.stringWidth(full_name, 'Helvetica-Bold', 26)
    c.drawCentredString(width / 2, y, full_name)

    # Soulignement du nom
    y -= 0.4 * cm
    c.setStrokeColor(green)
    c.setLineWidth(1)
    c.line(width / 2 - name_width / 2 - 0.5 * cm, y,
           width / 2 + name_width / 2 + 0.5 * cm, y)

    # Texte "pour avoir complété"
    y -= 1 * cm
    c.setFont('Helvetica', 11)
    c.setFillColor(gray)
    c.drawCentredString(width / 2, y, 'pour avoir complété avec succès le cours')

    # Titre du cours
    y -= 1 * cm
    c.setFont('Helvetica-Bold', 18)
    c.setFillColor(green)
    # Tronquer si trop long
    course_title = certificate.course.title
    if len(course_title) > 50:
        course_title = course_title[:47] + '...'
    c.drawCentredString(width / 2, y, f'« {course_title} »')

    # ═══ PIED DE PAGE ═══
    y = 3.5 * cm

    # Date
    date_str = certificate.issued_at.strftime('%d/%m/%Y')
    c.setFont('Helvetica', 10)
    c.setFillColor(gray)
    c.drawString(3.5 * cm, y, f'Date : {date_str}')

    # N° certificat
    c.drawRightString(width - 3.5 * cm, y, f'N° {certificate.certificate_id}')

    # Signature
    y -= 0.8 * cm
    c.setFont('Helvetica', 9)
    c.drawCentredString(width / 2, y, f'Formateur : {certificate.course.instructor.get_full_name()}')

    # Mention de vérification
    y -= 0.6 * cm
    c.setFont('Helvetica', 7)
    c.setFillColor(HexColor('#9ca3af'))
    c.drawCentredString(width / 2, y, f'Vérifiez ce certificat sur learnerworld.ci/certificat/{certificate.certificate_id}')

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer


def _generate_simple_pdf(certificate):
    """
    Fallback simple si ReportLab n'est pas installé
    Génère un PDF basique avec les infos essentielles
    """
    # PDF minimal valide
    full_name = certificate.user.get_full_name() or certificate.user.username
    course_title = certificate.course.title
    date_str = certificate.issued_at.strftime('%d/%m/%Y')
    cert_id = certificate.certificate_id
    instructor = certificate.course.instructor.get_full_name()

    # Construction d'un PDF simple (spec PDF 1.4)
    content = f"""CERTIFICAT DE COMPLÉTION

LearnerWorld - Plateforme d'apprentissage en ligne

Ce certificat est décerné à :
{full_name}

Pour avoir complété avec succès le cours :
« {course_title} »

Date : {date_str}
N° Certificat : {cert_id}
Formateur : {instructor}

Vérifiez sur learnerworld.ci/certificat/{cert_id}"""

    # Utiliser un PDF minimal
    buffer = io.BytesIO()

    # Construire un PDF valide manuellement
    objects = []

    # Objet 1: Catalogue
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")

    # Objet 2: Pages
    objects.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")

    # Objet 4: Font
    objects.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    # Contenu de la page
    lines = content.split('\n')
    stream_lines = []
    stream_lines.append("BT")
    stream_lines.append("/F1 12 Tf")
    y = 750
    for line in lines:
        # Échapper les caractères spéciaux PDF
        safe_line = line.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        stream_lines.append(f"1 0 0 1 50 {y} Tm")
        stream_lines.append(f"({safe_line}) Tj")
        y -= 20
    stream_lines.append("ET")
    stream_content = "\n".join(stream_lines)
    stream_bytes = stream_content.encode('latin-1', errors='replace')

    # Objet 5: Stream
    obj5 = f"5 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode()
    obj5 += stream_bytes
    obj5 += b"\nendstream\nendobj\n"
    objects.append(obj5)

    # Objet 3: Page (doit référencer le stream)
    objects.append(b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] /Contents 5 0 R /Resources << /Font << /F1 4 0 R >> >> >>\nendobj\n")

    # Assembler le PDF
    buffer.write(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects):
        offsets.append(buffer.tell())
        buffer.write(obj)

    # xref table
    xref_pos = buffer.tell()
    buffer.write(b"xref\n")
    buffer.write(f"0 {len(objects) + 1}\n".encode())
    buffer.write(b"0000000000 65535 f \n")

    # L'ordre des objets: 1, 2, 4, 5, 3
    obj_order = [1, 2, 4, 5, 3]
    offset_map = {obj_order[i]: offsets[i] for i in range(len(objects))}

    for i in range(1, len(objects) + 1):
        buffer.write(f"{offset_map[i]:010d} 00000 n \n".encode())

    buffer.write(b"trailer\n")
    buffer.write(f"<< /Size {len(objects) + 1} /Root 1 0 R >>\n".encode())
    buffer.write(b"startxref\n")
    buffer.write(f"{xref_pos}\n".encode())
    buffer.write(b"%%EOF\n")

    buffer.seek(0)
    return buffer
