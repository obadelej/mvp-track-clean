#!/usr/bin/env python3
"""
Script to populate the news table with dummy data for testing
"""

import os
import sys
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import after adding to path
from app import create_app, db
from app.models.news import News

def populate_news():
    """Add dummy news articles to the database"""
    
    # Sample news data
    news_data = [
        {
            'title': 'Grenada Athletes Shine at Regional Championships',
            'author': 'Sports Reporter',
            'date': datetime.now().date() - timedelta(days=2),
            'info': '''Grenada's track and field athletes delivered outstanding performances at the recent Regional Championships held in St. George's. Our club members demonstrated exceptional skill and determination, with several athletes achieving personal bests in their respective events.

The competition featured athletes from across the Caribbean, and our local talent proved they can compete at the highest level. Special congratulations to our sprinters who dominated the 100m and 200m events, and our long-distance runners who showed remarkable endurance in the 1500m and 3000m races.

This success reflects the dedication of our coaches and the hard work of our athletes during training sessions. The club is proud of everyone who participated and looks forward to building on this momentum for future competitions.'''
        },
        {
            'title': 'New Training Facility Opening Soon',
            'author': 'Club Director',
            'date': datetime.now().date() - timedelta(days=5),
            'info': '''Exciting news for all club members! We are pleased to announce that our new state-of-the-art training facility will be opening next month. This facility includes a modern track surface, specialized equipment for field events, and dedicated spaces for strength training and recovery.

The new facility will provide our athletes with the resources they need to reach their full potential. Features include:
- Professional-grade running track
- High jump and pole vault areas
- Shot put and discus circles
- Weight training room
- Recovery and physiotherapy space
- Meeting rooms for team discussions

We extend our gratitude to all the sponsors and community members who made this project possible. This facility represents a significant investment in the future of track and field in Grenada.'''
        },
        {
            'title': 'Youth Development Program Launched',
            'author': 'Head Coach',
            'date': datetime.now().date() - timedelta(days=8),
            'info': '''The 473 MVP Track and Field Club is proud to announce the launch of our comprehensive Youth Development Program. This initiative is designed to identify and nurture young talent from across Grenada, providing them with the foundation they need to excel in track and field.

The program includes:
- Age-appropriate training sessions
- Nutrition and wellness education
- Academic support and mentoring
- Competition opportunities
- Character development workshops

We believe that investing in our youth is investing in the future of athletics in Grenada. The program is open to children aged 8-16 and will run throughout the year. Registration is now open, and we encourage all interested families to contact the club for more information.

This program aligns with our mission to develop not just great athletes, but great individuals who will contribute positively to our community.'''
        },
        {
            'title': 'International Competition Success',
            'author': 'Team Manager',
            'date': datetime.now().date() - timedelta(days=12),
            'info': '''Our club athletes have returned from the International Youth Championships with outstanding results! The team represented Grenada with pride and achieved several podium finishes against competitors from around the world.

Highlights from the competition:
- Gold medal in the 4x100m relay
- Silver medal in the 200m sprint
- Bronze medal in the long jump
- Multiple personal best performances
- Team spirit award recognition

The success of our athletes on the international stage demonstrates the quality of our training programs and the dedication of our coaching staff. We are particularly proud of how our athletes conducted themselves both on and off the track, representing the values of sportsmanship and excellence that our club promotes.

Special thanks to all the families, sponsors, and supporters who made this international trip possible. Your support enables our athletes to compete at the highest levels and gain valuable experience.'''
        },
        {
            'title': 'Community Outreach Initiative',
            'author': 'Club President',
            'date': datetime.now().date() - timedelta(days=15),
            'info': '''The 473 MVP Track and Field Club is excited to announce our new Community Outreach Initiative, aimed at making track and field accessible to all children in Grenada, regardless of their background or circumstances.

This initiative includes:
- Free introductory track and field clinics
- Equipment donation program
- School partnership programs
- Scholarship opportunities for talented athletes
- Community fitness events

We believe that every child deserves the opportunity to discover their athletic potential and develop a love for sports. Through this initiative, we hope to identify and support the next generation of Grenadian track and field stars while promoting health and fitness throughout our community.

The program will be launched in partnership with local schools and community organizations. We invite all interested parties to join us in this important mission to develop the future of athletics in Grenada.'''
        },
        {
            'title': 'Coaching Certification Program',
            'author': 'Technical Director',
            'date': datetime.now().date() - timedelta(days=18),
            'info': '''In our commitment to excellence, the 473 MVP Track and Field Club has established a comprehensive Coaching Certification Program. This program ensures that all our coaches meet international standards and are equipped with the latest training methodologies and techniques.

The certification program covers:
- Advanced coaching techniques
- Sports psychology and athlete development
- Injury prevention and management
- Performance analysis and technology
- Ethics and sportsmanship
- International competition rules and regulations

Our coaches will receive training from certified international instructors and will have the opportunity to attend workshops and seminars throughout the year. This investment in our coaching staff directly benefits our athletes by ensuring they receive world-class instruction and guidance.

We are proud to be setting the standard for coaching excellence in Grenada and the wider Caribbean region.'''
        }
    ]
    
    try:
        app = create_app()
        with app.app_context():
            # Check if news already exists
            existing_news = News.query.count()
            if existing_news > 0:
                print(f"Found {existing_news} existing news articles. Skipping population.")
                return
            
            # Add news articles
            for news_item in news_data:
                news = News(**news_item)
                db.session.add(news)
            
            db.session.commit()
            print(f"Successfully added {len(news_data)} news articles to the database.")
            
    except Exception as e:
        print(f"Error populating news: {e}")
        db.session.rollback()

if __name__ == '__main__':
    populate_news()
