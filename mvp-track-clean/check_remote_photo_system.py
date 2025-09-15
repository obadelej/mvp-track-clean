#!/usr/bin/env python3
"""
Comprehensive script to check remote app's photo management system
"""

import os
import sys
import json
import subprocess
import re
from urllib.parse import urljoin

def get_remote_html_content():
    """Get remote app HTML content using curl"""
    print("🌐 Getting remote app content...")
    
    try:
        result = subprocess.run([
            'curl', '-s', 'https://mvp473-f34cf7f12d18.herokuapp.com'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("  ✅ Successfully retrieved remote app content")
            return result.stdout
        else:
            print(f"  ❌ Curl failed: {result.stderr}")
            return ""
            
    except Exception as e:
        print(f"  ❌ Error running curl: {e}")
        return ""

def extract_all_photo_references(html_content):
    """Extract all photo references from HTML content"""
    print("📸 Extracting all photo references from HTML...")
    
    photo_references = {
        'athletes': set(),
        'management': set(),
        'news': set(),
        'coaches': set(),
        'other': set()
    }
    
    # Look for image sources in various patterns
    image_patterns = [
        # Athlete photos
        (r'src="/static/img/athletes/([^"]+)"', 'athletes'),
        (r'src="/static/athlete_photos/([^"]+)"', 'athletes'),
        (r'<img[^>]*src="([^"]*athletes[^"]*)"', 'athletes'),
        
        # Management photos
        (r'src="/static/management_photos/([^"]+)"', 'management'),
        (r'<img[^>]*src="([^"]*management[^"]*)"', 'management'),
        
        # News photos
        (r'src="/static/news_photos/([^"]+)"', 'news'),
        (r'<img[^>]*src="([^"]*news[^"]*)"', 'news'),
        
        # Coach photos
        (r'src="/static/img/coaches/([^"]+)"', 'coaches'),
        (r'<img[^>]*src="([^"]*coaches[^"]*)"', 'coaches'),
        
        # Other images
        (r'src="/static/img/([^"]+)"', 'other'),
        (r'<img[^>]*src="([^"]*static[^"]*)"', 'other')
    ]
    
    for pattern, category in image_patterns:
        matches = re.findall(pattern, html_content)
        for match in matches:
            # Extract just the filename
            filename = os.path.basename(match)
            if filename and filename != 'null':
                photo_references[category].add(filename)
    
    total_refs = sum(len(refs) for refs in photo_references.values())
    print(f"  ✅ Found {total_refs} total photo references:")
    for category, refs in photo_references.items():
        if refs:
            print(f"    {category.title()}: {len(refs)} photos")
    
    return photo_references

def check_photo_accessibility(photo_references):
    """Check accessibility of all photo references"""
    print("🔍 Checking photo accessibility...")
    
    accessible_photos = {
        'athletes': [],
        'management': [],
        'news': [],
        'coaches': [],
        'other': []
    }
    
    broken_photos = {
        'athletes': [],
        'management': [],
        'news': [],
        'coaches': [],
        'other': []
    }
    
    base_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    for category, photos in photo_references.items():
        if not photos:
            continue
            
        print(f"  Checking {category} photos...")
        
        for photo in photos:
            if photo and photo != 'null':
                # Try different possible paths for each category
                possible_paths = {
                    'athletes': [
                        f"/static/img/athletes/{photo}",
                        f"/static/athlete_photos/{photo}"
                    ],
                    'management': [
                        f"/static/management_photos/{photo}"
                    ],
                    'news': [
                        f"/static/news_photos/{photo}"
                    ],
                    'coaches': [
                        f"/static/img/coaches/{photo}"
                    ],
                    'other': [
                        f"/static/img/{photo}",
                        f"/static/{photo}"
                    ]
                }
                
                found = False
                for path in possible_paths.get(category, [f"/static/{photo}"]):
                    try:
                        result = subprocess.run([
                            'curl', '-I', f'{base_url}{path}'
                        ], capture_output=True, text=True, timeout=10)
                        
                        if result.returncode == 0 and '200 OK' in result.stdout:
                            accessible_photos[category].append(f"{base_url}{path}")
                            found = True
                            break
                            
                    except Exception as e:
                        continue
                
                if not found:
                    broken_photos[category].append(photo)
    
    return accessible_photos, broken_photos

def get_local_photo_data():
    """Get local photo data for comparison"""
    print("📁 Analyzing local photo data...")
    
    local_photos = {
        'athletes': set(),
        'management': set(),
        'news': set(),
        'coaches': set()
    }
    
    # Check athletes
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        for athlete in athletes:
            image_link = athlete.get('image_link')
            if image_link and image_link != 'null':
                filename = os.path.basename(image_link)
                local_photos['athletes'].add(filename)
        
        print(f"  ✅ Local athlete photos: {len(local_photos['athletes'])}")
    except Exception as e:
        print(f"  ❌ Error reading athletes: {e}")
    
    # Check management
    try:
        with open('data_export/management.json', 'r', encoding='utf-8') as f:
            management = json.load(f)
        
        for member in management:
            image_link = member.get('image_link')
            if image_link and image_link != 'null':
                filename = os.path.basename(image_link)
                local_photos['management'].add(filename)
        
        print(f"  ✅ Local management photos: {len(local_photos['management'])}")
    except Exception as e:
        print(f"  ❌ Error reading management: {e}")
    
    # Check news
    try:
        with open('data_export/news.json', 'r', encoding='utf-8') as f:
            news = json.load(f)
        
        for article in news:
            photo = article.get('photo')
            if photo and photo != 'null':
                filename = os.path.basename(photo)
                local_photos['news'].add(filename)
        
        print(f"  ✅ Local news photos: {len(local_photos['news'])}")
    except Exception as e:
        print(f"  ❌ Error reading news: {e}")
    
    # Check coaches
    try:
        with open('data_export/coaches.json', 'r', encoding='utf-8') as f:
            coaches = json.load(f)
        
        for coach in coaches:
            image_link = coach.get('image_link')
            if image_link and image_link != 'null':
                filename = os.path.basename(image_link)
                local_photos['coaches'].add(filename)
        
        print(f"  ✅ Local coach photos: {len(local_photos['coaches'])}")
    except Exception as e:
        print(f"  ❌ Error reading coaches: {e}")
    
    return local_photos

def generate_comprehensive_report(photo_references, accessible_photos, broken_photos, local_photos):
    """Generate comprehensive photo system report"""
    print("\n" + "="*80)
    print("📸 REMOTE PHOTO MANAGEMENT SYSTEM ANALYSIS")
    print("="*80)
    
    print("🌐 REMOTE APP PHOTO STATUS:")
    total_remote_refs = sum(len(refs) for refs in photo_references.values())
    total_accessible = sum(len(photos) for photos in accessible_photos.values())
    total_broken = sum(len(photos) for photos in broken_photos.values())
    
    print(f"  📊 Total photo references: {total_remote_refs}")
    print(f"  ✅ Accessible photos: {total_accessible}")
    print(f"  ❌ Broken/missing photos: {total_broken}")
    print()
    
    print("📁 LOCAL VS REMOTE COMPARISON:")
    for category in ['athletes', 'management', 'news', 'coaches']:
        local_count = len(local_photos.get(category, set()))
        remote_refs = len(photo_references.get(category, set()))
        accessible = len(accessible_photos.get(category, []))
        broken = len(broken_photos.get(category, []))
        
        print(f"  {category.title()}:")
        print(f"    Local: {local_count} photos")
        print(f"    Remote refs: {remote_refs} photos")
        print(f"    Accessible: {accessible} photos")
        print(f"    Broken: {broken} photos")
        print()
    
    print("❌ BROKEN/MISSING PHOTOS BY CATEGORY:")
    for category, photos in broken_photos.items():
        if photos:
            print(f"  {category.title()}:")
            for photo in photos:
                print(f"    - {photo}")
            print()
    
    print("✅ ACCESSIBLE PHOTOS BY CATEGORY:")
    for category, photos in accessible_photos.items():
        if photos:
            print(f"  {category.title()}:")
            for photo in photos:
                print(f"    - {photo}")
            print()
    
    print("📝 RECOMMENDATIONS:")
    if total_broken > 0:
        print("1. 🔧 FIX BROKEN PHOTO LINKS:")
        print("   - Check file paths in database")
        print("   - Ensure photos are uploaded to correct directories")
        print("   - Verify file permissions on Heroku")
    
    if total_accessible < total_remote_refs:
        print("2. 📤 UPLOAD MISSING PHOTOS:")
        print("   - Deploy all local photos to Heroku")
        print("   - Use: git add static/ && git commit -m 'Add photos' && git push heroku main")
    
    print("3. 🔍 VERIFY PHOTO PATHS:")
    print("   - Check that database references match deployed file locations")
    print("   - Ensure consistent naming conventions")
    
    print("4. 🧹 CLEAN UP UNUSED PHOTOS:")
    print("   - Remove photos not referenced in database")
    print("   - Organize photos by category")
    
    print("\n" + "="*80)

def main():
    """Main function"""
    print("📸 MVP Track App - Remote Photo Management System Analysis")
    print("="*70)
    
    # Get remote HTML content
    html_content = get_remote_html_content()
    if not html_content:
        print("❌ Could not retrieve remote app content")
        return
    
    # Extract photo references
    photo_references = extract_all_photo_references(html_content)
    
    # Check photo accessibility
    accessible_photos, broken_photos = check_photo_accessibility(photo_references)
    
    # Get local photo data
    local_photos = get_local_photo_data()
    
    # Generate comprehensive report
    generate_comprehensive_report(photo_references, accessible_photos, broken_photos, local_photos)

if __name__ == "__main__":
    main()

