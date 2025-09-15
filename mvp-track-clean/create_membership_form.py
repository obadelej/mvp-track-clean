#!/usr/bin/env python3
"""
Create a fillable PDF membership form for 473 MVP Track Club
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.flowables import KeepTogether
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def create_membership_form():
    """Create the 473 MVP Track Club membership form PDF"""
    
    # Create the PDF file
    output_path = "static/registrations/473_mvp_membership_form.pdf"
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=0.5*inch, leftMargin=0.5*inch)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=20,
        alignment=1,  # Center alignment
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=18,
        spaceAfter=15,
        alignment=1,  # Center alignment
        fontName='Helvetica-Bold'
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold',
        backColor=colors.lightgrey,
        borderPadding=5
    )
    
    # Build the story (content)
    story = []
    
    # Main title
    story.append(Paragraph("473 MVP Track Club", title_style))
    
    # Form title
    story.append(Paragraph("473 MVP MEMBERSHIP FORM", subtitle_style))
    story.append(Spacer(1, 20))
    
    # MEMBER INFORMATION Section
    story.append(Paragraph("MEMBER INFORMATION", section_style))
    
    # Membership Type
    membership_data = [
        ['Membership Type:', '☐ Athlete', '☐ Parent', '☐ Sponsor', '☐ Supporter']
    ]
    membership_table = Table(membership_data, colWidths=[2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    membership_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(membership_table)
    story.append(Spacer(1, 15))
    
    # Personal Details
    personal_data = [
        ['NAME:', '_________________________________', 'SURNAME:', '_________________________________'],
        ['GENDER:', '☐ Male', '☐ Female', 'DATE OF BIRTH:', '________________'],
        ['ADDRESS:', '_________________________________________________________________'],
        ['', '_________________________________________________________________'],
        ['PHONE:', '_________________', 'EMAIL:', '_________________________________'],
        ['AGE:', '____', 'MEDICAL CONDITIONS:', '_________________________________'],
        ['HEIGHT:', '____', 'COVID VACCINATION:', '☐ Yes', '☐ No'],
        ['WEIGHT:', '____', "DOCTOR'S CLEARANCE TO TRAIN:", '☐ Yes', '☐ No'],
        ['SCHOOL:', '_________________________________'],
        ['GRADE/FORM:', '_________________________________']
    ]
    
    personal_table = Table(personal_data, colWidths=[1.2*inch, 2.5*inch, 1.5*inch, 2.5*inch])
    personal_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(personal_table)
    story.append(Spacer(1, 15))
    
    # Events Table
    events_data = [
        ['EVENTS', 'PERSONAL BEST', 'DATE', 'MEET & LOCATION'],
        ['', '', '', ''],
        ['', '', '', ''],
        ['', '', '', ''],
        ['', '', '', '']
    ]
    
    events_table = Table(events_data, colWidths=[2*inch, 2*inch, 1.5*inch, 2.5*inch])
    events_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ]))
    story.append(events_table)
    story.append(Spacer(1, 20))
    
    # PARENT/GUARDIAN INFORMATION Section
    story.append(Paragraph("PARENT/GUARDIAN INFORMATION", section_style))
    
    # Mother/Guardian
    mother_data = [
        ['MOTHER/GUARDIAN:', '_________________________________'],
        ['ADDRESS:', '_________________________________________________________________'],
        ['', '_________________________________________________________________'],
        ['PHONE:', '_________________', 'EMAIL:', '_________________________________']
    ]
    
    mother_table = Table(mother_data, colWidths=[1.5*inch, 6.5*inch])
    mother_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(mother_table)
    story.append(Spacer(1, 15))
    
    # Father/Guardian
    father_data = [
        ['FATHER/GUARDIAN:', '_________________________________'],
        ['ADDRESS:', '_________________________________________________________________'],
        ['', '_________________________________________________________________'],
        ['PHONE:', '_________________', 'EMAIL:', '_________________________________']
    ]
    
    father_table = Table(father_data, colWidths=[1.5*inch, 6.5*inch])
    father_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(father_table)
    story.append(Spacer(1, 20))
    
    # SIGNATURES OF APPROVAL Section
    story.append(Paragraph("SIGNATURES OF APPROVAL", section_style))
    
    signatures_data = [
        ['PARENT/GUARDIAN:', '_________________________________', 'DATE:', '________________'],
        ['ATHLETE:', '_________________________________', 'DATE:', '________________'],
        ['473 MVP REP.:', '_________________________________', 'DATE:', '________________']
    ]
    
    signatures_table = Table(signatures_data, colWidths=[2*inch, 3*inch, 1*inch, 2*inch])
    signatures_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    story.append(signatures_table)
    
    # Build the PDF
    doc.build(story)
    
    print(f"Membership form created successfully: {output_path}")
    return output_path

def add_form_fields(pdf_path):
    """Add fillable form fields to the PDF"""
    # This would require additional libraries like PyPDF2 or pdfrw
    # For now, we'll create a basic form structure
    # In a real implementation, you would add form fields here
    pass

if __name__ == "__main__":
    # Ensure the registrations directory exists
    os.makedirs("static/registrations", exist_ok=True)
    
    # Create the membership form
    form_path = create_membership_form()
    print(f"Form saved to: {form_path}")
