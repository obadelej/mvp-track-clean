#!/usr/bin/env python3
"""
Script to test athlete photo mapping and display
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db, Athlete
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def test_athlete_photo_mapping():
    """Test the athlete photo mapping logic"""
    
    print("🖼️  MVP Track App - Test Athlete Photo Mapping")
    print("=" * 50)
    
    # Create a mapping for specific athlete names to their actual image files
    athlete_photo_mapping = {
        'gabrielle_hobson': 'gabrielle_hobson.jpg',
        'jaden_emmons': 'jaden_emmons.png',
        'keyon_andrew': 'keyon_andrew.jpg',
        'nelson_wilson-louison': 'nelson_wilson-louison.png',
        'esme_wilson-louison': 'esme_wilson-louison.png',
        'tayvia_modeste': 'tayvia_modeste.png',
        'deniah_modeste': 'deniah_modeste.png',
        'zaiden_james': 'zaiden_james.jpg',
        'krisley_thompson': 'krisley_thompson.jpg',
        'aaron_alexander': 'aaron_alexander.jpg',
        'safiyah_ross': 'safiyah_ross.jpg',
        'shermaurie_thomas': 'shermaurie_thomas.jpg',
        'tayonna_mathlin': 'tayonna_mathlin.jpg',
        'christojen_henry': 'christojen_henry.jpg',
        'dayna_noel': 'dayna_noel.jpg',
        'caylan_st. louis': 'caylan_st. louis.jpg',
        'jaelyne_antoine': 'Jaelyne_antoine.jpg',
        'sapphire_thomas': 'sapphire_thomas.jpg',
        'damarion_gabriel': 'damarion_gabriel.jpg',
        'ghamari_johnson': 'ghamari_johnson.jpg',
        'derrel_lambert': 'derrel_lambert.jpg',
        'shana': 'shana.png',
        'tanteen': 'Tanteen.jpg',
        'albert': 'albert1.png'
    }
    
    with app.app_context():
        athletes = Athlete.query.all()
        
        print(f"📊 Testing {len(athletes)} athletes...")
        print()
        
        matched_count = 0
        placeholder_count = 0
        
        for athlete in athletes:
            # Create the key for lookup
            athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
            
            # Try to find the athlete's photo
            if athlete_key in athlete_photo_mapping:
                photo_path = f"athlete_photos/{athlete_photo_mapping[athlete_key]}"
                print(f"✅ {athlete.first_name} {athlete.last_name}: {photo_path}")
                matched_count += 1
            else:
                # Use gender-based placeholder
                if athlete.gender == 'M':
                    photo_path = "athlete_photos/male_placeholder.png"
                else:
                    photo_path = "athlete_photos/female_placeholder.png"
                print(f"⚠️  {athlete.first_name} {athlete.last_name}: {photo_path} (placeholder)")
                placeholder_count += 1
        
        print(f"\n📊 Photo Mapping Summary:")
        print(f"✅ Athletes with photos: {matched_count}")
        print(f"⚠️  Athletes with placeholders: {placeholder_count}")
        print(f"📁 Total athletes: {len(athletes)}")
        
        # Check if image files exist
        photos_dir = Path('static/athlete_photos')
        if photos_dir.exists():
            print(f"\n🔍 Checking image files...")
            for filename in athlete_photo_mapping.values():
                file_path = photos_dir / filename
                if file_path.exists():
                    print(f"✅ {filename} - Found")
                else:
                    print(f"❌ {filename} - Missing")
        else:
            print(f"❌ Photos directory not found: {photos_dir}")

def test_photo_urls():
    """Test photo URLs on Heroku"""
    
    print(f"\n🌐 Testing Photo URLs on Heroku:")
    print("=" * 50)
    
    heroku_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    # Test a few key images
    test_images = [
        'gabrielle_hobson.jpg',
        'male_placeholder.png',
        'female_placeholder.png',
        'mvp_logo1.png'
    ]
    
    for image_name in test_images:
        image_url = f"{heroku_url}/static/athlete_photos/{image_name}"
        print(f"🔗 {image_name}: {image_url}")

if __name__ == "__main__":
    test_athlete_photo_mapping()
    test_photo_urls()
    
    print(f"\n🎉 Photo mapping test completed!")
    print("Check your Heroku app to see if athlete photos are now displaying correctly.")
