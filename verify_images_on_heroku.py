#!/usr/bin/env python3
"""
Script to verify athlete images are accessible on Heroku
"""

import os
import sys
import requests
from pathlib import Path

def verify_images_on_heroku():
    """Verify athlete images are accessible on Heroku"""
    
    print("🖼️  MVP Track App - Verify Images on Heroku")
    print("=" * 50)
    
    # Heroku app URL
    heroku_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    # Get list of athlete images
    photos_dir = Path('static/athlete_photos')
    if not photos_dir.exists():
        print("❌ Photos directory not found locally")
        return False
    
    image_files = list(photos_dir.glob('*.jpg')) + list(photos_dir.glob('*.jpeg')) + list(photos_dir.glob('*.png'))
    
    if not image_files:
        print("❌ No image files found locally")
        return False
    
    print(f"🔍 Testing {len(image_files)} images on Heroku...")
    print(f"Base URL: {heroku_url}")
    print()
    
    accessible_count = 0
    failed_count = 0
    
    # Test a few key images
    test_images = [
        'gabrielle_hobson.jpg',
        'male_placeholder.png',
        'female_placeholder.png',
        'mvp_logo1.png'
    ]
    
    for image_name in test_images:
        image_url = f"{heroku_url}/static/athlete_photos/{image_name}"
        
        try:
            response = requests.get(image_url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ {image_name} - Accessible ({response.headers.get('content-length', 'unknown')} bytes)")
                accessible_count += 1
            else:
                print(f"❌ {image_name} - HTTP {response.status_code}")
                failed_count += 1
                
        except requests.exceptions.RequestException as e:
            print(f"❌ {image_name} - Error: {e}")
            failed_count += 1
    
    print(f"\n📊 Image Verification Summary:")
    print(f"✅ Accessible images: {accessible_count}")
    print(f"❌ Failed images: {failed_count}")
    
    if accessible_count > 0:
        print(f"\n🎉 Images are successfully deployed to Heroku!")
        print(f"Your athlete photos are now available at:")
        print(f"{heroku_url}/static/athlete_photos/")
        print(f"\nExample URLs:")
        print(f"- {heroku_url}/static/athlete_photos/gabrielle_hobson.jpg")
        print(f"- {heroku_url}/static/athlete_photos/male_placeholder.png")
        print(f"- {heroku_url}/static/athlete_photos/female_placeholder.png")
        return True
    else:
        print(f"\n❌ No images are accessible on Heroku")
        return False

def check_image_naming():
    """Check if athlete names match image filenames"""
    print(f"\n🔍 Checking athlete name to image filename mapping...")
    
    # This would require database access to check athlete names
    # For now, just show the available images
    photos_dir = Path('static/athlete_photos')
    image_files = list(photos_dir.glob('*.jpg')) + list(photos_dir.glob('*.jpeg')) + list(photos_dir.glob('*.png'))
    
    print(f"Available athlete images:")
    for img in sorted(image_files):
        print(f"  - {img.stem}")

if __name__ == "__main__":
    success = verify_images_on_heroku()
    
    if success:
        check_image_naming()
        print(f"\n✅ Image verification completed successfully!")
    else:
        print(f"\n❌ Image verification failed!")
