#!/usr/bin/env python3
"""
Working script to check remote photos using curl instead of requests
"""

import os
import sys
import json
import subprocess
import re

def get_remote_stats_via_curl():
    """Get remote app stats using curl"""
    print("🌐 Getting remote app stats via curl...")
    
    try:
        # Use curl to get the HTML content
        result = subprocess.run([
            'curl', '-s', 'https://mvp473-f34cf7f12d18.herokuapp.com'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            html_content = result.stdout
            
            # Extract stats
            stats_pattern = r'<div class="stats-number">(\d+)</div>\s*<div class="stats-label">([^<]+)</div>'
            matches = re.findall(stats_pattern, html_content)
            
            stats = {}
            for number, label in matches:
                number = int(number)
                if 'Athletes' in label:
                    stats['athletes'] = number
                elif 'Events' in label:
                    stats['events'] = number
                elif 'Meets' in label:
                    stats['meets'] = number
                elif 'Performances' in label:
                    stats['performances'] = number
            
            print(f"  ✅ Remote stats extracted: {stats}")
            return stats, html_content
            
        else:
            print(f"  ❌ Curl failed: {result.stderr}")
            return {}, ""
            
    except Exception as e:
        print(f"  ❌ Error running curl: {e}")
        return {}, ""

def extract_photo_references_from_html(html_content):
    """Extract photo references from HTML content"""
    print("📸 Extracting photo references from HTML...")
    
    photo_references = set()
    
    # Look for image sources
    image_patterns = [
        r'src="/static/img/athletes/([^"]+)"',
        r'src="/static/management_photos/([^"]+)"',
        r'src="/static/news_photos/([^"]+)"',
        r'src="/static/img/coaches/([^"]+)"',
        r'<img[^>]*src="([^"]*athletes[^"]*)"',
        r'<img[^>]*src="([^"]*management[^"]*)"',
        r'<img[^>]*src="([^"]*news[^"]*)"'
    ]
    
    for pattern in image_patterns:
        matches = re.findall(pattern, html_content)
        for match in matches:
            # Extract just the filename
            filename = os.path.basename(match)
            if filename:
                photo_references.add(filename)
    
    print(f"  ✅ Found {len(photo_references)} photo references in HTML")
    return photo_references

def check_photo_accessibility_via_curl(photo_references):
    """Check photo accessibility using curl"""
    print("🔍 Checking photo accessibility via curl...")
    
    accessible_photos = []
    missing_photos = []
    
    # Test a few key photos
    test_photos = list(photo_references)[:5]  # Test first 5 photos
    
    for photo_ref in test_photos:
        if photo_ref and photo_ref != 'null':
            # Try different possible paths
            possible_paths = [
                f"/static/img/athletes/{photo_ref}",
                f"/static/athlete_photos/{photo_ref}",
                f"/static/management_photos/{photo_ref}",
                f"/static/news_photos/{photo_ref}"
            ]
            
            found = False
            for path in possible_paths:
                try:
                    result = subprocess.run([
                        'curl', '-I', f'https://mvp473-f34cf7f12d18.herokuapp.com{path}'
                    ], capture_output=True, text=True, timeout=10)
                    
                    if result.returncode == 0 and '200 OK' in result.stdout:
                        accessible_photos.append(f"https://mvp473-f34cf7f12d18.herokuapp.com{path}")
                        found = True
                        break
                        
                except Exception as e:
                    continue
            
            if not found:
                missing_photos.append(photo_ref)
    
    print(f"  ✅ Accessible photos: {len(accessible_photos)}")
    print(f"  ❌ Missing photos: {len(missing_photos)}")
    
    return accessible_photos, missing_photos

def get_local_photo_data():
    """Get local photo data for comparison"""
    print("📁 Analyzing local photo data...")
    
    local_photos = {
        'athletes': set(),
        'management': set(),
        'news': set()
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
    
    return local_photos

def generate_photo_report(stats, remote_photos, accessible_photos, missing_photos, local_photos):
    """Generate comprehensive photo report"""
    print("\n" + "="*70)
    print("📸 REMOTE PHOTO ANALYSIS REPORT (WORKING VERSION)")
    print("="*70)
    
    print("🌐 REMOTE APP STATUS:")
    print(f"  ✅ App is accessible at: https://mvp473-f34cf7f12d18.herokuapp.com")
    print(f"  📊 Remote stats: {stats}")
    print(f"  📸 Photo references in HTML: {len(remote_photos)}")
    print(f"  ✅ Accessible photos: {len(accessible_photos)}")
    print(f"  ❌ Missing photos: {len(missing_photos)}")
    print()
    
    print("📁 LOCAL PHOTO DATA:")
    total_local = sum(len(photos) for photos in local_photos.values())
    print(f"  📊 Total local photo references: {total_local}")
    for category, photos in local_photos.items():
        print(f"  {category.title()}: {len(photos)} photos")
    print()
    
    if missing_photos:
        print("❌ MISSING PHOTOS ON REMOTE:")
        for photo in missing_photos:
            print(f"  - {photo}")
        print()
    
    if accessible_photos:
        print("✅ ACCESSIBLE PHOTOS ON REMOTE:")
        for photo in accessible_photos:
            print(f"  - {photo}")
        print()
    
    print("📝 RECOMMENDATIONS:")
    if missing_photos:
        print("1. 📤 UPLOAD MISSING PHOTOS:")
        print("   git add static/ && git commit -m 'Add photos' && git push heroku main")
    
    if len(accessible_photos) > 0:
        print("2. ✅ SOME PHOTOS ARE WORKING:")
        print(f"   {len(accessible_photos)} photos are accessible on remote")
    
    print("3. 🔍 VERIFY ALL PHOTO PATHS:")
    print("   Check that all photo references in database match deployed locations")
    
    print("\n" + "="*70)

def main():
    """Main function"""
    print("📸 MVP Track App - Remote Photo Analysis (Working Version)")
    print("="*60)
    
    # Get remote stats and HTML
    stats, html_content = get_remote_stats_via_curl()
    
    if not html_content:
        print("❌ Could not retrieve remote app content")
        return
    
    # Extract photo references
    remote_photos = extract_photo_references_from_html(html_content)
    
    # Check photo accessibility
    accessible_photos, missing_photos = check_photo_accessibility_via_curl(remote_photos)
    
    # Get local photo data
    local_photos = get_local_photo_data()
    
    # Generate report
    generate_photo_report(stats, remote_photos, accessible_photos, missing_photos, local_photos)

if __name__ == "__main__":
    main()

