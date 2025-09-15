#!/usr/bin/env python3
"""
Script to check for missing photos on the remote app
"""

import os
import sys
import json
import requests
import re
from urllib.parse import urljoin

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def get_local_photo_references():
    """Get all photo references from local data"""
    print("📸 Analyzing Local Photo References...")
    
    photo_references = {
        'athletes': set(),
        'management': set(),
        'news': set(),
        'coaches': set()
    }
    
    # Check athletes photos
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        for athlete in athletes:
            image_link = athlete.get('image_link')
            if image_link and image_link != 'null':
                photo_references['athletes'].add(image_link)
        
        print(f"  ✅ Found {len(photo_references['athletes'])} athlete photo references")
    except Exception as e:
        print(f"  ❌ Error reading athletes: {e}")
    
    # Check management photos
    try:
        with open('data_export/management.json', 'r', encoding='utf-8') as f:
            management = json.load(f)
        
        for member in management:
            image_link = member.get('image_link')
            if image_link and image_link != 'null':
                photo_references['management'].add(image_link)
        
        print(f"  ✅ Found {len(photo_references['management'])} management photo references")
    except Exception as e:
        print(f"  ❌ Error reading management: {e}")
    
    # Check news photos
    try:
        with open('data_export/news.json', 'r', encoding='utf-8') as f:
            news = json.load(f)
        
        for article in news:
            photo = article.get('photo')
            if photo and photo != 'null':
                photo_references['news'].add(photo)
        
        print(f"  ✅ Found {len(photo_references['news'])} news photo references")
    except Exception as e:
        print(f"  ❌ Error reading news: {e}")
    
    # Check coaches photos
    try:
        with open('data_export/coaches.json', 'r', encoding='utf-8') as f:
            coaches = json.load(f)
        
        for coach in coaches:
            image_link = coach.get('image_link')
            if image_link and image_link != 'null':
                photo_references['coaches'].add(image_link)
        
        print(f"  ✅ Found {len(photo_references['coaches'])} coach photo references")
    except Exception as e:
        print(f"  ❌ Error reading coaches: {e}")
    
    return photo_references

def get_local_photo_files():
    """Get all actual photo files in local directories"""
    print("\n📁 Analyzing Local Photo Files...")
    
    photo_directories = {
        'athletes': 'static/img/athletes',
        'management': 'static/management_photos',
        'news': 'static/news_photos',
        'coaches': 'static/img/coaches'  # Assuming coaches photos are here
    }
    
    local_files = {
        'athletes': set(),
        'management': set(),
        'news': set(),
        'coaches': set()
    }
    
    for category, directory in photo_directories.items():
        if os.path.exists(directory):
            files = os.listdir(directory)
            for file in files:
                if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                    local_files[category].add(file)
            print(f"  ✅ {category}: {len(local_files[category])} files in {directory}")
        else:
            print(f"  ⚠️ {category}: Directory {directory} not found")
    
    return local_files

def get_remote_photo_references():
    """Extract photo references from remote app HTML"""
    print("\n🌐 Analyzing Remote App Photo References...")
    
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    try:
        response = requests.get(remote_url, timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Extract image sources from HTML
            image_patterns = [
                r'src="/static/img/athletes/([^"]+)"',
                r'src="/static/management_photos/([^"]+)"',
                r'src="/static/news_photos/([^"]+)"',
                r'src="/static/img/coaches/([^"]+)"',
                r'<img[^>]*src="([^"]*athletes[^"]*)"',
                r'<img[^>]*src="([^"]*management[^"]*)"',
                r'<img[^>]*src="([^"]*news[^"]*)"',
                r'<img[^>]*src="([^"]*coaches[^"]*)"'
            ]
            
            remote_photos = set()
            for pattern in image_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    # Extract just the filename
                    filename = os.path.basename(match)
                    if filename:
                        remote_photos.add(filename)
            
            print(f"  ✅ Found {len(remote_photos)} photo references in remote HTML")
            return remote_photos
            
        else:
            print(f"  ❌ Remote app returned status code: {response.status_code}")
            return set()
            
    except Exception as e:
        print(f"  ❌ Error accessing remote app: {e}")
        return set()

def check_photo_accessibility(photo_references):
    """Check if photos are accessible on remote app"""
    print("\n🔍 Checking Photo Accessibility on Remote...")
    
    remote_base_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    accessible_photos = []
    missing_photos = []
    
    # Check athlete photos
    for photo_ref in photo_references.get('athletes', []):
        if photo_ref and photo_ref != 'null':
            # Convert relative path to full URL
            if photo_ref.startswith('img/athletes/'):
                photo_url = f"{remote_base_url}/static/{photo_ref}"
            elif photo_ref.startswith('/static/'):
                photo_url = f"{remote_base_url}{photo_ref}"
            else:
                photo_url = f"{remote_base_url}/static/img/athletes/{photo_ref}"
            
            try:
                response = requests.head(photo_url, timeout=5)
                if response.status_code == 200:
                    accessible_photos.append(photo_url)
                else:
                    missing_photos.append(photo_url)
            except:
                missing_photos.append(photo_url)
    
    print(f"  ✅ Accessible photos: {len(accessible_photos)}")
    print(f"  ❌ Missing photos: {len(missing_photos)}")
    
    return accessible_photos, missing_photos

def compare_local_vs_remote_photos(local_files, remote_photos):
    """Compare local files with remote photo references"""
    print("\n🔄 Comparing Local vs Remote Photos...")
    
    all_local_files = set()
    for category_files in local_files.values():
        all_local_files.update(category_files)
    
    # Find photos that exist locally but not referenced remotely
    local_only = all_local_files - remote_photos
    
    # Find photos referenced remotely but not found locally
    remote_only = remote_photos - all_local_files
    
    print(f"  📊 Local files: {len(all_local_files)}")
    print(f"  📊 Remote references: {len(remote_photos)}")
    print(f"  📈 Local only: {len(local_only)}")
    print(f"  📉 Remote only: {len(remote_only)}")
    
    if local_only:
        print(f"\n  📋 Photos in local but not referenced remotely:")
        for photo in sorted(local_only):
            print(f"    - {photo}")
    
    if remote_only:
        print(f"\n  📋 Photos referenced remotely but not found locally:")
        for photo in sorted(remote_only):
            print(f"    - {photo}")
    
    return local_only, remote_only

def generate_photo_report(local_files, photo_references, remote_photos, accessible_photos, missing_photos):
    """Generate comprehensive photo report"""
    print("\n" + "="*70)
    print("📸 COMPREHENSIVE PHOTO ANALYSIS REPORT")
    print("="*70)
    
    # Summary
    total_local_files = sum(len(files) for files in local_files.values())
    total_references = sum(len(refs) for refs in photo_references.values())
    
    print("📊 SUMMARY:")
    print(f"  Local photo files: {total_local_files}")
    print(f"  Local photo references: {total_references}")
    print(f"  Remote photo references: {len(remote_photos)}")
    print(f"  Accessible on remote: {len(accessible_photos)}")
    print(f"  Missing on remote: {len(missing_photos)}")
    print()
    
    # Detailed breakdown
    print("📋 DETAILED BREAKDOWN:")
    for category in ['athletes', 'management', 'news', 'coaches']:
        local_count = len(local_files.get(category, []))
        ref_count = len(photo_references.get(category, []))
        print(f"  {category.title()}:")
        print(f"    Local files: {local_count}")
        print(f"    References: {ref_count}")
    print()
    
    # Issues found
    if missing_photos:
        print("❌ MISSING PHOTOS ON REMOTE:")
        for photo in missing_photos:
            print(f"  - {photo}")
        print()
    
    # Recommendations
    print("📝 RECOMMENDATIONS:")
    
    if missing_photos:
        print("1. 📤 UPLOAD MISSING PHOTOS:")
        print("   Run: python upload_images_to_heroku.py")
        print("   Or manually upload missing photos to Heroku")
    
    if len(accessible_photos) > 0:
        print("2. ✅ PHOTOS WORKING:")
        print(f"   {len(accessible_photos)} photos are accessible on remote")
    
    print("3. 🔍 VERIFY PHOTO PATHS:")
    print("   Check that photo paths in database match actual file locations")
    
    print("4. 📊 MONITOR PHOTO USAGE:")
    print("   Regularly check for orphaned photos (files without references)")
    
    print("\n" + "="*70)

def main():
    """Main function"""
    print("📸 MVP Track App - Remote Photo Analysis")
    print("="*50)
    
    # Get local photo references
    photo_references = get_local_photo_references()
    
    # Get local photo files
    local_files = get_local_photo_files()
    
    # Get remote photo references
    remote_photos = get_remote_photo_references()
    
    # Check photo accessibility
    accessible_photos, missing_photos = check_photo_accessibility(photo_references)
    
    # Compare local vs remote
    local_only, remote_only = compare_local_vs_remote_photos(local_files, remote_photos)
    
    # Generate comprehensive report
    generate_photo_report(local_files, photo_references, remote_photos, accessible_photos, missing_photos)

if __name__ == "__main__":
    main()

