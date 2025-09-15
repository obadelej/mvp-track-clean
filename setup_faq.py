#!/usr/bin/env python3
"""
Setup script for FAQ functionality
Creates the faq table and populates it with initial content
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.faq import FAQ

def setup_faq():
    """Create faq table and populate with initial content"""
    app = create_app()
    
    with app.app_context():
        # Create the table
        print("Creating faq table...")
        db.create_all()
        
        # Check if data already exists
        existing_faqs = FAQ.query.count()
        if existing_faqs > 0:
            print(f"Found {existing_faqs} existing FAQ items. Skipping population.")
            return
        
        # Populate with initial content
        print("Populating with initial FAQ content...")
        
        initial_faqs = [
            {
                'question': 'How can I join the club?',
                'answer': 'Contact us through the form above or call us directly. We\'ll provide you with all the information you need to get started.',
                'order_index': 0
            },
            {
                'question': 'What are the training schedules?',
                'answer': '473 MVP trains at Tanteen playing field from Monday to Friday starting at 3:00 PM. Training normally ends between 5:00 PM and 5:30 PM each day.',
                'order_index': 1
            },
            {
                'question': 'Do you offer scholarships?',
                'answer': 'No, we can assist with acquiring scholarships by referring you to coaches in the U.S.A. and other countries.',
                'order_index': 2
            },
            {
                'question': 'How can I volunteer?',
                'answer': 'We welcome volunteers! Please reach out to us with your areas of interest and availability.',
                'order_index': 3
            }
        ]
        
        for faq_data in initial_faqs:
            faq = FAQ(**faq_data)
            db.session.add(faq)
            print(f"Added FAQ: {faq_data['question']}")
        
        db.session.commit()
        print(f"Successfully created {len(initial_faqs)} FAQ items!")
        
        # Display the created FAQs
        print("\nCreated FAQ items:")
        for faq in FAQ.query.order_by(FAQ.order_index).all():
            print(f"  {faq.order_index}: {faq.question}")

if __name__ == '__main__':
    try:
        setup_faq()
        print("\nFAQ setup completed successfully!")
    except Exception as e:
        print(f"Error setting up FAQ: {e}")
        sys.exit(1)
