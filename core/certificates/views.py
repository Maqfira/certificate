# from django.shortcuts import render
# from django.http import HttpResponse
# import qrcode, base64, os
# from io import BytesIO
# from reportlab.pdfgen import canvas
# from reportlab.lib.utils import ImageReader
# from django.conf import settings
# import gspread
# from google.oauth2.service_account import Credentials
# from .utils import get_certificate_from_sheets


# def home(request):
#     return render(request, "certificates/home.html")


# def verify_certificate(request):
#     """
#     Verify certificate ID and show details with Confirm button.
#     """
#     certificate_id = request.GET.get("certificate_id")

#     if not certificate_id:
#         return HttpResponse("❌ Certificate ID not provided")

#     certificate = get_certificate_from_sheets(certificate_id)

#     if certificate:
#         return render(request, "certificates/verify.html", {
#             "certificate": certificate
#         })
#     else:
#         return HttpResponse("❌ Certificate not found")


# def preview_certificate(request, cert_id):
#     """
#     Preview certificate before downloading.
#     """
#     certificate = get_certificate_from_sheets(cert_id)
#     if not certificate:
#         return render(request, "certificates/verify.html", {
#             "error_message": "Your ID doesn’t exist. Please enter a valid ID."
#         })

#     # Generate QR code for preview
#     qr_data = f"""
#     ID: {certificate['CertificateID']}
#     Name: {certificate['Name']}
#     Program: {certificate['Program']}
#     Course: {certificate['Course']}
#     Duration: {certificate['Duration']}
#     Date: {certificate['CompletionDate']}
#     """
#     qr = qrcode.make(qr_data)
#     buffer = BytesIO()
#     qr.save(buffer, format="PNG")
#     qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

#     return render(request, "certificates/preview.html", {
#         "certificate": certificate,
#         "qr_code": qr_base64
#     })


# def download_certificate(request, cert_id):
#     """
#     Generate PDF certificate, save file, and update Google Sheet.
#     """
#     certificate = get_certificate_from_sheets(cert_id)

#     if not certificate:
#         return HttpResponse("❌ Invalid Certificate ID", status=404)

#     # Company details
#     company_name = "Secuzity Pvt Ltd"
#     company_address = "Bengaluru, India"
#     company_website = "https://secuzity.com"
#     ceo_name = "CEO, Secuzity Pvt Ltd"

#     # ✅ QR Code with all info
#     qr_data = f"""
#     ID: {certificate['CertificateID']}
#     Name: {certificate['Name']}
#     Program: {certificate['Program']}
#     Course: {certificate['Course']}
#     Duration: {certificate['Duration']}
#     Date: {certificate['CompletionDate']}
#     Company: {company_name}, {company_address}, {company_website}
#     """
#     qr = qrcode.make(qr_data)
#     qr_buffer = BytesIO()
#     qr.save(qr_buffer, format="PNG")
#     qr_buffer.seek(0)

#     # Generate PDF
#     buffer = BytesIO()
#     p = canvas.Canvas(buffer, pagesize=(800, 600))  # certificate layout

#     # Title
#     p.setFont("Helvetica-Bold", 26)
#     p.drawCentredString(400, 550, "Certificate of Completion")

#     # Body
#     p.setFont("Helvetica", 14)
#     p.drawCentredString(400, 500, f"This is to certify that")
#     p.setFont("Helvetica-Bold", 20)
#     p.drawCentredString(400, 470, f"{certificate['Name']}")
#     p.setFont("Helvetica", 14)
#     p.drawCentredString(400, 440,
#         f"has successfully completed {certificate['Course']} ({certificate['Program']})")
#     p.drawCentredString(400, 420,
#         f"Duration: {certificate['Duration']} | Completion Date: {certificate['CompletionDate']}")

#     # Company info
#     p.setFont("Helvetica-Oblique", 12)
#     p.drawCentredString(400, 380, f"{company_name} | {company_website}")

#     # CEO Signature (bottom right)
#     p.setFont("Helvetica-Bold", 12)
#     p.drawString(600, 80, ceo_name)
#     p.line(600, 100, 750, 100)  # signature line

#     # QR Code (bottom left)
#     qr_img = ImageReader(qr_buffer)
#     p.drawImage(qr_img, 50, 50, 100, 100)

#     p.showPage()
#     p.save()

#     # Save file locally
#     cert_filename = f"certificate_{cert_id}.pdf"
#     save_path = os.path.join(settings.BASE_DIR, "certificates", "generated")
#     os.makedirs(save_path, exist_ok=True)
#     cert_filepath = os.path.join(save_path, cert_filename)

#     with open(cert_filepath, "wb") as f:
#         f.write(buffer.getvalue())

#     # ✅ Update Google Sheet column "Certificate"
#     scopes = [
#         "https://www.googleapis.com/auth/spreadsheets",
#         "https://www.googleapis.com/auth/drive"
#     ]
#     creds_path = os.path.join(settings.BASE_DIR, "credentials", "cert-service-account.json")
#     creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
#     client = gspread.authorize(creds)

#     sheet = client.open_by_key("1hmcNK1ccVis7MqUBiBpKnHE-uFxLuQZwTNCNt-S-3s8").sheet1
#     records = sheet.get_all_records()

#     for idx, row in enumerate(records, start=2):  # skip header row
#         if str(row.get("ID")) == str(cert_id):
#             sheet.update_cell(idx, 10, cert_filename)  # column 10 = "Certificate"
#             break

#     # Return PDF response
#     buffer.seek(0)
#     response = HttpResponse(buffer, content_type="application/pdf")
#     response['Content-Disposition'] = f'attachment; filename={cert_filename}'
#     return response

from django.shortcuts import render, redirect
from django.http import HttpResponse
import qrcode, base64, os, uuid, math
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.units import inch
from django.conf import settings
import gspread
from google.oauth2.service_account import Credentials
from .utils import get_certificate_from_sheets
from datetime import datetime

def draw_geometric_background(p, width, height):
    """Draw modern geometric background with angular shapes"""
    # Base background - light blue
    p.setFillColor(HexColor('#f8fbff'))
    p.rect(0, 0, width, height, fill=1, stroke=0)
    
    # Main diagonal shape - darker blue
    p.setFillColor(HexColor('#2c5aa0'))
    path = p.beginPath()
    path.moveTo(0, 0)
    path.lineTo(250, 0)
    path.lineTo(400, height)
    path.lineTo(0, height)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    
    # Secondary angular shape - medium blue
    p.setFillColor(HexColor('#4a7bc8'))
    path = p.beginPath()
    path.moveTo(200, 0)
    path.lineTo(350, 0)
    path.lineTo(500, height)
    path.lineTo(250, height)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    
    # Light accent shape
    p.setFillColor(HexColor('#87ceeb'))
    p.setFillAlpha(0.6)
    path = p.beginPath()
    path.moveTo(300, 0)
    path.lineTo(450, 0)
    path.lineTo(600, height)
    path.lineTo(400, height)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    p.setFillAlpha(1.0)  # Reset alpha

def draw_enhanced_background(p, width, height):
    """Draw premium geometric background with subtle gradients"""
    # Base background - clean white
    p.setFillColor(HexColor('#ffffff'))
    p.rect(0, 0, width, height, fill=1, stroke=0)
    
    # Subtle geometric shapes
    p.setFillColor(HexColor('#f7fafc'))
    path = p.beginPath()
    path.moveTo(0, 0)
    path.lineTo(200, 0)
    path.lineTo(350, height)
    path.lineTo(0, height)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    
    # Accent shape in company colors
    p.setFillColor(HexColor('#fff5f5'))
    path = p.beginPath()
    path.moveTo(width - 300, 0)
    path.lineTo(width, 0)
    path.lineTo(width, 200)
    path.lineTo(width - 150, height)
    path.lineTo(width - 300, height - 100)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    
    # Subtle orange accent (matching logo)
    p.setFillColor(HexColor('#fed7d7'))
    p.setFillAlpha(0.3)
    path = p.beginPath()
    path.moveTo(width - 200, 0)
    path.lineTo(width, 0)
    path.lineTo(width, 150)
    path.close()
    p.drawPath(path, fill=1, stroke=0)
    p.setFillAlpha(1.0)

def draw_company_logo_placeholder(p, x, y, size):
    """Draw company logo placeholder matching the actual logo design"""
    # Outer orange gear-like circle
    p.setFillColor(HexColor('#e53e3e'))
    p.circle(x, y, size, fill=1, stroke=0)
    
    # Add gear teeth
    p.setFillColor(HexColor('#e53e3e'))
    for i in range(8):
        angle = (2 * math.pi * i) / 8
        tooth_x = x + (size + 8) * math.cos(angle)
        tooth_y = y + (size + 8) * math.sin(angle)
        p.circle(tooth_x, tooth_y, 4, fill=1, stroke=0)
    
    # Inner white circle
    p.setFillColor(HexColor('#ffffff'))
    p.circle(x, y, size * 0.8, fill=1, stroke=0)
    
    # Blue inner circle for "STEM" text area
    p.setFillColor(HexColor('#3182ce'))
    p.circle(x, y, size * 0.6, fill=1, stroke=0)

def draw_enhanced_seal(p, x, y, size):
    """Draw an elegant verification seal"""
    # Outer circle - deep blue
    p.setFillColor(HexColor('#2d3748'))
    p.circle(x, y, size, fill=1, stroke=0)
    
    # Middle circle - lighter blue
    p.setFillColor(HexColor('#4299e1'))
    p.circle(x, y, size * 0.85, fill=1, stroke=0)
    
    # Inner circle - white
    p.setFillColor(HexColor('#ffffff'))
    p.circle(x, y, size * 0.65, fill=1, stroke=0)
    
    # Center text "VERIFIED"
    p.setFont("Times-Bold", 8)
    p.setFillColor(HexColor('#2d3748'))
    verified_width = p.stringWidth("VERIFIED", "Times-Bold", 8)
    p.drawString(x - verified_width/2, y - 3, "VERIFIED")
    
    # Decorative stars around the seal
    p.setFillColor(HexColor('#ffd700'))
    star_positions = [
        (x - size * 1.3, y + size * 0.3),
        (x + size * 1.3, y + size * 0.3),
        (x - size * 1.3, y - size * 0.3),
        (x + size * 1.3, y - size * 0.3),
    ]
    
    for star_x, star_y in star_positions:
        draw_star(p, star_x, star_y, 4)

def draw_star(p, x, y, size):
    """Draw a small decorative star"""
    p.setFillColor(HexColor('#ffd700'))
    # Simple diamond shape for star
    path = p.beginPath()
    path.moveTo(x, y + size)
    path.lineTo(x + size*0.6, y)
    path.lineTo(x, y - size)
    path.lineTo(x - size*0.6, y)
    path.close()
    p.drawPath(path, fill=1, stroke=0)

def draw_corner_decorations(p, width, height):
    """Add elegant corner decorative elements"""
    # Top right corner decoration
    p.setStrokeColor(HexColor('#e2e8f0'))
    p.setLineWidth(2)
    
    # Decorative lines in top right
    for i in range(3):
        p.line(width - 150 + i*15, height - 20, width - 20, height - 150 + i*15)
    
    # Bottom left corner decoration  
    for i in range(3):
        p.line(20, 150 - i*15, 150 - i*15, 20)
    
    # Subtle border
    p.setStrokeColor(HexColor('#e2e8f0'))
    p.setLineWidth(1)
    p.rect(15, 15, width - 30, height - 30, fill=0, stroke=1)

def home(request):
    return render(request, "certificates/home.html")

def verify_certificate(request):
    """
    Verify certificate ID and show details with Confirm button.
    """
    certificate_id = request.GET.get("certificate_id")

    if not certificate_id:
        return HttpResponse("⚠ Certificate ID not provided")

    certificate = get_certificate_from_sheets(certificate_id)

    if certificate:
        return render(request, "certificates/verify.html", {
            "certificate": certificate
        })
    else:
        return HttpResponse("❌ Certificate not found")

def preview_certificate(request, cert_id):
    """
    Preview certificate before downloading.
    """
    certificate = get_certificate_from_sheets(cert_id)
    if not certificate:
        return render(request, "certificates/verify.html", {
            "error_message": "Your ID doesn't exist. Please enter a valid ID."
        })

    # Generate QR code for preview
    qr_data = f"""
    ID: {certificate['CertificateID']}
    Name: {certificate['Name']}
    Program: {certificate['Program']}
    Course: {certificate['Course']}
    Duration: {certificate['Duration']}
    Date: {certificate['CompletionDate']}
    """
    qr = qrcode.make(qr_data)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return render(request, "certificates/preview.html", {
        "certificate": certificate,
        "qr_code": qr_base64
    })

def submit_form(request):
    """
    Handle Google Form submission, store data in Google Sheets, and redirect to certificate download.
    """
    if request.method == "POST":
        # Extract form data
        name = request.POST.get("name", "Sahana")
        email = request.POST.get("email")
        program = request.POST.get("program", "Course")
        course = request.POST.get("course", "Python")
        duration = request.POST.get("duration", "2 months")
        completion_date = request.POST.get("completion_date", datetime.now().strftime('%d/%m/%Y %I:%M %p IST'))

        if not all([name, email, program, course, duration, completion_date]):
            return HttpResponse("⚠ Missing required form fields", status=400)

        # Generate unique certificate ID
        certificate_id = str(uuid.uuid4())

        # Store data in Google Sheets
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds_path = os.path.join(settings.BASE_DIR, "credentials", "cert-service-account.json")
        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        client = gspread.authorize(creds)

        sheet = client.open_by_key("1hmcNK1ccVis7MqUBiBpKnHE-uFxLuQZwTNCNt-S-3s8").sheet1
        sheet.append_row([
            certificate_id,
            name,
            email,
            program,
            course,
            duration,
            completion_date,
            "", "", ""  # Assuming empty values for other columns like Certificate
        ])

        # Redirect to download_certificate view
        return redirect("download_certificate", cert_id=certificate_id)

    return HttpResponse("⚠ Invalid request method", status=405)

def download_certificate(request, cert_id):
    """
    Generate premium PDF certificate with STEM Avishkar branding.
    """
    certificate = get_certificate_from_sheets(cert_id)
    if not certificate:
        return HttpResponse("❌ Invalid Certificate ID", status=404)

    # Company details
    company_name = "STEM AVISHKAR PVT LTD"
    tagline = "Empowering Future Innovators"
    ceo_name = ""

    # Determine certificate type
    certificate_type = "INTERNSHIP CERTIFICATE" if "internship" in certificate['Program'].lower() else "COURSE CERTIFICATE"
    completion_date = datetime.now().strftime("%B %d, %Y")

    # QR Code
    qr_data = f"""
    Certificate ID: {certificate['CertificateID']}
    Name: {certificate['Name']}
    Program: {certificate['Program']}
    Course: {certificate['Course']}
    Duration: {certificate['Duration']}
    Completion Date: {completion_date}
    Company: {company_name}
    """
    qr = qrcode.make(qr_data)
    qr_buffer = BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    # Create PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=(11*inch, 8.5*inch))
    width, height = 11*inch, 8.5*inch

    # Background
    draw_enhanced_background(p, width, height)

   # Insert company logo (centered at top)
    logo_path = os.path.join(settings.BASE_DIR,  "Logo.jpg")
    if os.path.exists(logo_path):
        try:
            logo_width = 220
            logo_height = 100
            logo_x = (width - logo_width) / 2  # center horizontally
            logo_y = height - 160              # a bit lower than before
            p.drawImage(ImageReader(logo_path), logo_x, logo_y, 
                        width=logo_width, height=logo_height, mask='auto')
        except Exception as e:
            print("⚠️ Logo not loaded:", e)

    # Company Name & Tagline
    p.setFont("Times-Bold", 24)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 200, company_name)

    p.setFont("Times-Italic", 14)
    p.setFillColor(HexColor("#666666"))
    p.drawCentredString(width / 2, height - 220, tagline)

    # Certificate Title
    p.setFont("Times-Bold", 28)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 270, certificate_type)
    p.setStrokeColor(HexColor("#e53e3e"))
    p.setLineWidth(2)
    p.line(width/2 - 150, height - 280, width/2 + 150, height - 280)

    # Certificate Body
    p.setFont("Times-Roman", 16)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width / 2, height - 320, "This is to certify that")

    p.setFont("Times-Bold", 40)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 380, certificate['Name'])
    p.setStrokeColor(HexColor("#3182ce"))
    p.setLineWidth(1.5)
    p.line(width/2 - 200, height - 390, width/2 + 200, height - 390)

    p.setFont("Times-Roman", 14)
    p.drawCentredString(width / 2, height - 430, f"has successfully completed an {certificate['Program'].lower()} in")
    p.drawCentredString(width / 2, height - 450, f"{certificate['Course']} ({certificate['Duration']})")
    p.drawCentredString(width / 2, height - 470, f"with {company_name}, on {completion_date}.")

    # Signature Area
    sig_y = 55
    p.setFont("Times-Bold", 12)
    p.setFillColor(HexColor("#000000"))
    p.drawCentredString(width - 150, sig_y + 40, ceo_name)
    p.setStrokeColor(HexColor("#666666"))
    p.line(width - 250, sig_y + 30, width - 50, sig_y + 30)
    p.setFont("Times-Italic", 10)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width - 150, sig_y + 20, "CEO & Co-Founder")

    # QR Code (bottom-left)
    qr_img = ImageReader(qr_buffer)
    p.drawImage(qr_img, 70, 70, 90, 90)
    p.setFont("Times-Italic", 10)
    p.drawCentredString(115, 60, "Scan to Verify")

    # Decorations
    draw_corner_decorations(p, width, height)

    # Finish
    p.showPage()
    p.save()

    # Save file
    cert_filename = f"certificate_{cert_id}.pdf"
    save_path = os.path.join(settings.BASE_DIR, "certificates", "generated")
    os.makedirs(save_path, exist_ok=True)
    cert_filepath = os.path.join(save_path, cert_filename)
    with open(cert_filepath, "wb") as f:
        f.write(buffer.getvalue())

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename={cert_filename}'
    return response

    """
    Generate premium PDF certificate with STEM Avishkar branding.
    """
    certificate = get_certificate_from_sheets(cert_id)
    if not certificate:
        return HttpResponse("❌ Invalid Certificate ID", status=404)

    # Company details
    company_name = "STEM AVISHKAR PVT LTD"
    tagline = "Empowering Future Innovators"
    ceo_name = ""

    # Determine certificate type
    certificate_type = "INTERNSHIP CERTIFICATE" if "internship" in certificate['Program'].lower() else "COURSE CERTIFICATE"
    completion_date = datetime.now().strftime("%B %d, %Y")

    # QR Code
    qr_data = f"""
    Certificate ID: {certificate['CertificateID']}
    Name: {certificate['Name']}
    Program: {certificate['Program']}
    Course: {certificate['Course']}
    Duration: {certificate['Duration']}
    Completion Date: {completion_date}
    Company: {company_name}
    """
    qr = qrcode.make(qr_data)
    qr_buffer = BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    # Create PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=(11*inch, 8.5*inch))
    width, height = 11*inch, 8.5*inch

    # Background
    draw_enhanced_background(p, width, height)

    # Insert actual company logo
    logo_path = os.path.join(settings.BASE_DIR, "core", "static", "certificates", "images", "Logo.jpg")
    if os.path.exists(logo_path):
        p.drawImage(logo_path, 40, height - 120, width=120, height=80, mask='auto')

    # Company Name & Tagline
    p.setFont("Times-Bold", 24)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 60, company_name)

    p.setFont("Times-Italic", 14)
    p.setFillColor(HexColor("#666666"))
    p.drawCentredString(width / 2, height - 80, tagline)

    # Certificate Title
    p.setFont("Times-Bold", 28)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 140, certificate_type)
    p.setStrokeColor(HexColor("#e53e3e"))
    p.setLineWidth(2)
    p.line(width/2 - 150, height - 150, width/2 + 150, height - 150)

    # Certificate Body
    p.setFont("Times-Roman", 16)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width / 2, height - 190, "This is to certify that")

    p.setFont("Times-Bold", 40)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 250, certificate['Name'])
    p.setStrokeColor(HexColor("#3182ce"))
    p.setLineWidth(1.5)
    p.line(width/2 - 200, height - 260, width/2 + 200, height - 260)

    p.setFont("Times-Roman", 14)
    p.drawCentredString(width / 2, height - 300, f"has successfully completed an {certificate['Program'].lower()} in")
    p.drawCentredString(width / 2, height - 320, f"{certificate['Course']} ({certificate['Duration']})")
    p.drawCentredString(width / 2, height - 340, f"with {company_name}, on {completion_date}.")

    # Signature Area
    sig_y = 120
    p.setFont("Times-Bold", 12)
    p.setFillColor(HexColor("#000000"))
    p.drawCentredString(width - 150, sig_y + 40, ceo_name)
    p.setStrokeColor(HexColor("#666666"))
    p.line(width - 250, sig_y + 30, width - 50, sig_y + 30)
    p.setFont("Times-Italic", 10)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width - 150, sig_y + 20, "CEO & Co-Founder")

    # QR Code (bottom-left)
    qr_img = ImageReader(qr_buffer)
    p.drawImage(qr_img, 70, 70, 90, 90)
    p.setFont("Times-Italic", 10)
    p.drawCentredString(115, 60, "Scan to Verify")

    # Decorations
    draw_corner_decorations(p, width, height)

    # Finish
    p.showPage()
    p.save()

    # Save file
    cert_filename = f"certificate_{cert_id}.pdf"
    save_path = os.path.join(settings.BASE_DIR, "certificates", "generated")
    os.makedirs(save_path, exist_ok=True)
    cert_filepath = os.path.join(save_path, cert_filename)
    with open(cert_filepath, "wb") as f:
        f.write(buffer.getvalue())

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename={cert_filename}'
    return response

    """
    Generate premium PDF certificate with elegant design and branding.
    """
    certificate = get_certificate_from_sheets(cert_id)
    if not certificate:
        return HttpResponse("❌ Invalid Certificate ID", status=404)

    # Company details
    company_name = "STEM AVISHKAR PVT LTD"
    tagline = "Empowering Future Innovators"
    ceo_name = ""
    ceo_title = "CEO & Co-Founder"

    # Determine certificate type
    certificate_type = "INTERNSHIP CERTIFICATE" if "internship" in certificate['Program'].lower() else "COURSE CERTIFICATE"

    # Completion date
    completion_date = datetime.now().strftime("%B %d, %Y")

    # Generate QR code
    qr_data = f"""
    Certificate ID: {certificate['CertificateID']}
    Name: {certificate['Name']}
    Program: {certificate['Program']}
    Course: {certificate['Course']}
    Duration: {certificate['Duration']}
    Completion Date: {completion_date}
    Company: {company_name}
    """
    qr = qrcode.make(qr_data)
    qr_buffer = BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    # Create PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=(11*inch, 8.5*inch))
    width, height = 11*inch, 8.5*inch

    # Premium background
    draw_enhanced_background(p, width, height)

    # Logo top-left
    draw_company_logo_placeholder(p, 80, height - 80, 40)

    # Company Name & Tagline
    p.setFont("Times-Bold", 24)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 60, company_name)

    p.setFont("Times-Italic", 14)
    p.setFillColor(HexColor("#666666"))
    p.drawCentredString(width / 2, height - 80, tagline)

    # Certificate Title
    p.setFont("Times-Bold", 28)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 140, certificate_type)

    # Decorative underline under title
    p.setStrokeColor(HexColor("#e53e3e"))
    p.setLineWidth(2)
    p.line(width/2 - 150, height - 150, width/2 + 150, height - 150)

    # "This is to certify that"
    p.setFont("Times-Roman", 16)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width / 2, height - 190, "This is to certify that")

    # Student Name
    p.setFont("Times-Bold", 40)
    p.setFillColor(HexColor("#2c5aa0"))
    p.drawCentredString(width / 2, height - 250, certificate['Name'])

    # Decorative underline under name
    p.setStrokeColor(HexColor("#3182ce"))
    p.setLineWidth(1.5)
    p.line(width/2 - 200, height - 260, width/2 + 200, height - 260)

    # Achievement Description (multi-line)
    p.setFont("Times-Roman", 14)
    description = f"has successfully completed an {certificate['Program'].lower()} in"
    p.drawCentredString(width / 2, height - 300, description)

    course_line = f"{certificate['Course']} ({certificate['Duration']})"
    p.drawCentredString(width / 2, height - 320, course_line)

    company_line = f"with {company_name}, on {completion_date}."
    p.drawCentredString(width / 2, height - 340, company_line)

    # Verification Seal (left side)
    # draw_enhanced_seal(p, 120, height - 220, 45)

    # Signature Area (bottom-right)
    sig_y = 120
    p.setFont("Times-Bold", 12)
    p.setFillColor(HexColor("#000000"))
    p.drawCentredString(width - 150, sig_y + 40, ceo_name)

    p.setStrokeColor(HexColor("#666666"))
    p.line(width - 250, sig_y + 30, width - 50, sig_y + 30)

    p.setFont("Times-Italic", 10)
    p.setFillColor(HexColor("#444444"))
    p.drawCentredString(width - 150, sig_y + 20, ceo_title)

    # QR Code (bottom-left with label)
    qr_img = ImageReader(qr_buffer)
    p.drawImage(qr_img, 70, 70, 90, 90)
    p.setFont("Times-Italic", 10)
    p.drawCentredString(115, 60, "Scan to Verify")

    # Corner decorations
    draw_corner_decorations(p, width, height)

    # Finish
    p.showPage()
    p.save()

    # Save and return response
    cert_filename = f"certificate_{cert_id}.pdf"
    save_path = os.path.join(settings.BASE_DIR, "certificates", "generated")
    os.makedirs(save_path, exist_ok=True)
    cert_filepath = os.path.join(save_path, cert_filename)

    with open(cert_filepath, "wb") as f:
        f.write(buffer.getvalue())

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename={cert_filename}'
    return response

    """
    Generate modern PDF certificate with geometric design, save file, and update Google Sheet.
    """
    certificate = get_certificate_from_sheets(cert_id)

    if not certificate:
        return HttpResponse("❌ Invalid Certificate ID", status=404)

    # Company details
    company_name = "Stem Avishkar"
    ceo_name = "Jonathan Cruz"
    ceo_title = "Internship Supervisor"

    # Determine certificate type based on program
    certificate_type = "INTERNSHIP CERTIFICATE" if "internship" in certificate['Program'].lower() else "COURSE CERTIFICATE"

    # Format dates
    current_date = datetime.now().strftime("%B %d, %Y")
    duration_text = f"from January 8, 2050 to April 4, 2050"

    # Generate QR code
    qr_data = f"""
    ID: {certificate['CertificateID']}
    Name: {certificate['Name']}
    Program: {certificate['Program']}
    Course: {certificate['Course']}
    Duration: {certificate['Duration']}
    Date: {current_date}
    Company: {company_name}
    """
    qr = qrcode.make(qr_data)
    qr_buffer = BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    # Generate PDF with landscape orientation for modern look
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=(11*inch, 8.5*inch))  # Landscape orientation
    width, height = 11*inch, 8.5*inch

    # Draw modern geometric background
    draw_geometric_background(p, width, height)

    # Company name (top right)
    p.setFont("Helvetica", 14)
    p.setFillColor(HexColor('#2c5aa0'))
    p.drawRightString(width - 50, height - 50, company_name)

    # Main certificate title (right side)
    p.setFont("Helvetica-Bold", 28)
    p.setFillColor(HexColor('#2c5aa0'))
    p.drawRightString(width - 50, height - 120, certificate_type)

    # "This is to certify that" text
    p.setFont("Helvetica", 16)
    p.setFillColor(HexColor('#666666'))
    p.drawRightString(width - 50, height - 160, "This is to certify that")

    # Name (large, prominent)
    p.setFont("Helvetica-Bold", 48)
    p.setFillColor(HexColor('#2c5aa0'))
    p.drawRightString(width - 50, height - 220, certificate['Name'])

    # Description text
    p.setFont("Helvetica", 14)
    p.setFillColor(HexColor('#666666'))
    description = f"has successfully completed an {certificate['Program'].lower()}"
    p.drawRightString(width - 50, height - 260, description)
    
    company_text = f"at {company_name} {duration_text}."
    p.drawRightString(width - 50, height - 280, company_text)

    # Presentation date
    p.setFont("Helvetica", 12)
    p.drawRightString(width - 50, height - 320, f"Presented on {current_date}.")

    # Draw decorative seal on the left side
    seal_x = 120
    seal_y = height - 200
    draw_enhanced_seal(p, seal_x, seal_y, 40)


    # Signature area (bottom right)
    sig_y = 100
    p.setFont("Helvetica-Bold", 12)
    p.setFillColor(HexColor('#000000'))
    p.drawRightString(width - 50, sig_y + 20, ceo_name)
    
    # Signature line
    p.setLineWidth(1)
    p.setStrokeColor(HexColor('#666666'))
    p.line(width - 200, sig_y + 15, width - 50, sig_y + 15)
    
    p.setFont("Helvetica", 10)
    p.setFillColor(HexColor('#666666'))
    p.drawRightString(width - 50, sig_y, ceo_title)

    # QR Code (bottom left corner)
    qr_img = ImageReader(qr_buffer)
    p.drawImage(qr_img, 50, 50, 80, 80)

    # Optional: Add subtle decorative elements
    p.setStrokeColor(HexColor('#87ceeb'))
    p.setLineWidth(2)
    # Decorative line near the name
    p.line(width - 300, height - 240, width - 50, height - 240)

    p.showPage()
    p.save()

    # Save file locally
    cert_filename = f"certificate_{cert_id}.pdf"
    save_path = os.path.join(settings.BASE_DIR, "certificates", "generated")
    os.makedirs(save_path, exist_ok=True)
    cert_filepath = os.path.join(save_path, cert_filename)

    with open(cert_filepath, "wb") as f:
        f.write(buffer.getvalue())

    # Update Google Sheet column "Certificate"
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds_path = os.path.join(settings.BASE_DIR, "credentials", "cert-service-account.json")
    creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
    client = gspread.authorize(creds)

    sheet = client.open_by_key("1hmcNK1ccVis7MqUBiBpKnHE-uFxLuQZwTNCNt-S-3s8").sheet1
    records = sheet.get_all_records()

    for idx, row in enumerate(records, start=2):  # skip header row
        if str(row.get("ID")) == str(cert_id):
            sheet.update_cell(idx, 10, cert_filename)  # column 10 = "Certificate"
            break

    # Return PDF response
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response['Content-Disposition'] = f'attachment; filename={cert_filename}'
    return response