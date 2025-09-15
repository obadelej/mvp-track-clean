import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from flask import current_app

def generate_filled_registration_pdf(form_data):
    """Generate a PDF that looks exactly like the HTML form"""
    # Create output PDF file path
    pdf_filename = f"{form_data['name']}_{form_data['surname']}_registration.pdf"
    pdf_path = os.path.join(current_app.static_folder, 'registrations', pdf_filename)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    try:
        print(f"DEBUG: Starting PDF generation for {pdf_filename}")
        print(f"DEBUG: Output PDF path: {pdf_path}")
        
        # Create the PDF document
        doc = SimpleDocTemplate(pdf_path, pagesize=A4)
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=20,
            alignment=1  # Center alignment
        )
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=10,
            spaceBefore=15
        )
        normal_style = styles['Normal']
        
        # Title
        story.append(Paragraph("473 MVP TRACK AND FIELD CLUB", title_style))
        story.append(Paragraph("MEMBERSHIP FORM", title_style))
        story.append(Spacer(1, 20))
        
        # Personal Information Section
        story.append(Paragraph("PERSONAL INFORMATION", section_style))
        
        personal_data = [
            [Paragraph('Name:', normal_style), Paragraph(form_data.get('name', ''), normal_style)],
            [Paragraph('Surname:', normal_style), Paragraph(form_data.get('surname', ''), normal_style)],
            [Paragraph('Gender:', normal_style), Paragraph(form_data.get('gender', ''), normal_style)],
            [Paragraph('Date of Birth:', normal_style), Paragraph(form_data.get('dob', ''), normal_style)],
            [Paragraph('Address:', normal_style), Paragraph(form_data.get('address', ''), normal_style)],
            [Paragraph('Phone:', normal_style), Paragraph(form_data.get('phone', ''), normal_style)],
            [Paragraph('Email:', normal_style), Paragraph(form_data.get('email', ''), normal_style)],
            [Paragraph('Age:', normal_style), Paragraph(form_data.get('age', ''), normal_style)],
            [Paragraph('Medical Conditions:', normal_style), Paragraph(form_data.get('medical', ''), normal_style)],
            [Paragraph('Height:', normal_style), Paragraph(form_data.get('height', ''), normal_style)],
            [Paragraph('Weight:', normal_style), Paragraph(form_data.get('weight', ''), normal_style)],
            [Paragraph('COVID-19 Vaccination:', normal_style), Paragraph(form_data.get('covid_vaccination', ''), normal_style)],
            [Paragraph('Doctor\'s Clearance:', normal_style), Paragraph(form_data.get('doctors_clearance', ''), normal_style)],
            [Paragraph('School:', normal_style), Paragraph(form_data.get('school', ''), normal_style)],
            [Paragraph('Grade:', normal_style), Paragraph(form_data.get('grade', ''), normal_style)]
        ]
        
        personal_table = Table(personal_data, colWidths=[2*inch, 4*inch])
        personal_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(personal_table)
        story.append(Spacer(1, 15))
        
        # Parent/Guardian Information Section
        story.append(Paragraph("PARENT/GUARDIAN INFORMATION", section_style))
        
        parent_data = [
            [Paragraph('Mother/Guardian:', normal_style), Paragraph(form_data.get('mother', ''), normal_style)],
            [Paragraph('Mother Address:', normal_style), Paragraph(form_data.get('mother_address', ''), normal_style)],
            [Paragraph('Mother Phone:', normal_style), Paragraph(form_data.get('mother_phone', ''), normal_style)],
            [Paragraph('Mother Email:', normal_style), Paragraph(form_data.get('mother_email', ''), normal_style)],
            [Paragraph('Father/Guardian:', normal_style), Paragraph(form_data.get('father', ''), normal_style)],
            [Paragraph('Father Address:', normal_style), Paragraph(form_data.get('father_address', ''), normal_style)],
            [Paragraph('Father Phone:', normal_style), Paragraph(form_data.get('father_phone', ''), normal_style)],
            [Paragraph('Father Email:', normal_style), Paragraph(form_data.get('father_email', ''), normal_style)]
        ]
        
        parent_table = Table(parent_data, colWidths=[2*inch, 4*inch])
        parent_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(parent_table)
        story.append(Spacer(1, 15))
        
        # Events Information Section
        story.append(Paragraph("EVENTS INFORMATION", section_style))
        
        events_data = [
            [Paragraph('Event', normal_style), Paragraph('Personal Best', normal_style), Paragraph('Date', normal_style), Paragraph('Meet', normal_style)],
            [Paragraph(form_data.get('event1', ''), normal_style), Paragraph(form_data.get('pb1', ''), normal_style), Paragraph(form_data.get('date1', ''), normal_style), Paragraph(form_data.get('meet1', ''), normal_style)],
            [Paragraph(form_data.get('event2', ''), normal_style), Paragraph(form_data.get('pb2', ''), normal_style), Paragraph(form_data.get('date2', ''), normal_style), Paragraph(form_data.get('meet2', ''), normal_style)],
            [Paragraph(form_data.get('event3', ''), normal_style), Paragraph(form_data.get('pb3', ''), normal_style), Paragraph(form_data.get('date3', ''), normal_style), Paragraph(form_data.get('meet3', ''), normal_style)],
            [Paragraph(form_data.get('event4', ''), normal_style), Paragraph(form_data.get('pb4', ''), normal_style), Paragraph(form_data.get('date4', ''), normal_style), Paragraph(form_data.get('meet4', ''), normal_style)],
            [Paragraph(form_data.get('event5', ''), normal_style), Paragraph(form_data.get('pb5', ''), normal_style), Paragraph(form_data.get('date5', ''), normal_style), Paragraph(form_data.get('meet5', ''), normal_style)]
        ]
        
        events_table = Table(events_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        events_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey)
        ]))
        story.append(events_table)
        story.append(Spacer(1, 15))
        
        # Signatures Section
        story.append(Paragraph("SIGNATURES OF APPROVAL", section_style))
        
        signatures_data = [
            [Paragraph('Parent/Guardian:', normal_style), Paragraph(form_data.get('parent_signature', ''), normal_style), Paragraph('Date:', normal_style), Paragraph(form_data.get('parent_date', ''), normal_style)]
        ]
        
        signatures_table = Table(signatures_data, colWidths=[2*inch, 2*inch, 1*inch, 1*inch])
        signatures_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTNAME', (3, 0), (3, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(signatures_table)
        
        # Build the PDF
        doc.build(story)
        
        print(f"DEBUG: Successfully created PDF: {pdf_path}")
        print(f"DEBUG: File size: {os.path.getsize(pdf_path)} bytes")
        
        return pdf_path
        
    except Exception as e:
        print(f"ERROR generating PDF: {e}")
        print(f"ERROR type: {type(e).__name__}")
        import traceback
        print(f"ERROR traceback: {traceback.format_exc()}")
        
        # Fallback to creating a simple text file if PDF generation fails
        fallback_path = os.path.join(current_app.static_folder, 'registrations', f"{form_data['name']}_{form_data['surname']}_registration.txt")
        print(f"DEBUG: Creating fallback text file: {fallback_path}")
        with open(fallback_path, 'w') as f:
            f.write("473 MVP Track and Field Club - Membership Form\n")
            f.write("=" * 50 + "\n\n")
            for key, value in form_data.items():
                f.write(f"{key}: {value}\n")
        return fallback_path
