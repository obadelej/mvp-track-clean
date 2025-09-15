#!/usr/bin/env python3
"""
Detailed analysis of remote photo system structure
"""

import os
import sys
import json
import subprocess
import re

def check_specific_photo_paths():
    """Check specific photo paths that we know exist"""
    print("🔍 Checking specific photo paths...")
    
    base_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    # Test specific photos we know exist
    test_photos = [
        "/static/img/athletes/amiyah_chandler.png",
        "/static/img/athletes/roniah_lord.jpg", 
        "/static/img/athletes/male_placeholder.png",
        "/static/img/athletes/nareon_jeremiiah.jpg",
        "/static/img/athletes/keyon_andrew.jpg",
        "/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg",
        "/static/news_photos/5k-running-race.jpg",
        "/static/news_photos/kirani_runs_competes_on_sunday_in_tokyo_2025-09-13.jpg"
    ]
    
    accessible = []
    broken = []
    
    for photo_path in test_photos:
        try:
            result = subprocess.run([
                'curl', '-I', f'{base_url}{photo_path}'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and '200 OK' in result.stdout:
                accessible.append(photo_path)
                print(f"  ✅ {photo_path}")
            else:
                broken.append(photo_path)
                print(f"  ❌ {photo_path}")
                
        except Exception as e:
            broken.append(photo_path)
            print(f"  ❌ {photo_path} - Error: {e}")
    
    return accessible, broken

def analyze_photo_directory_structure():
    """Analyze what photo directories exist on remote"""
    print("📁 Analyzing remote photo directory structure...")
    
    base_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    # Test different directory structures
    directories_to_test = [
        "/static/img/athletes/",
        "/static/athlete_photos/",
        "/static/management_photos/",
        "/static/news_photos/",
        "/static/img/coaches/",
        "/static/img/",
        "/static/"
    ]
    
    existing_dirs = []
    missing_dirs = []
    
    for directory in directories_to_test:
        try:
            result = subprocess.run([
                'curl', '-I', f'{base_url}{directory}'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and '200 OK' in result.stdout:
                existing_dirs.append(directory)
                print(f"  ✅ {directory}")
            else:
                missing_dirs.append(directory)
                print(f"  ❌ {directory}")
                
        except Exception as e:
            missing_dirs.append(directory)
            print(f"  ❌ {directory} - Error: {e}")
    
    return existing_dirs, missing_dirs

def get_local_photo_files():
    """Get actual photo files from local static directories"""
    print("📁 Analyzing local photo files...")
    
    local_photos = {
        'athletes': [],
        'management': [],
        'news': [],
        'coaches': []
    }
    
    # Check static directories
    static_dirs = {
        'athletes': ['static/img/athletes/', 'static/athlete_photos/'],
        'management': ['static/management_photos/'],
        'news': ['static/news_photos/'],
        'coaches': ['static/img/coaches/']
    }
    
    for category, dirs in static_dirs.items():
        for dir_path in dirs:
            if os.path.exists(dir_path):
                try:
                    files = os.listdir(dir_path)
                    image_files = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp'))]
                    local_photos[category].extend(image_files)
                    print(f"  ✅ {dir_path}: {len(image_files)} photos")
                except Exception as e:
                    print(f"  ❌ Error reading {dir_path}: {e}")
    
    # Remove duplicates
    for category in local_photos:
        local_photos[category] = list(set(local_photos[category]))
    
    return local_photos

def compare_local_vs_remote_photos(local_photos, accessible_photos):
    """Compare local photos with what's accessible on remote"""
    print("🔄 Comparing local vs remote photos...")
    
    # Extract filenames from accessible URLs
    remote_filenames = set()
    for url in accessible_photos:
        filename = os.path.basename(url)
        remote_filenames.add(filename)
    
    print(f"  📊 Remote accessible photos: {len(remote_filenames)}")
    print(f"  📊 Local photos by category:")
    
    for category, photos in local_photos.items():
        print(f"    {category.title()}: {len(photos)} photos")
    
    # Find missing photos
    missing_on_remote = {}
    for category, photos in local_photos.items():
        missing = []
        for photo in photos:
            if photo not in remote_filenames:
                missing.append(photo)
        if missing:
            missing_on_remote[category] = missing
    
    return missing_on_remote, remote_filenames

def generate_detailed_report(accessible_photos, broken_photos, existing_dirs, missing_dirs, local_photos, missing_on_remote):
    """Generate detailed photo system report"""
    print("\n" + "="*80)
    print("📸 DETAILED REMOTE PHOTO SYSTEM ANALYSIS")
    print("="*80)
    
    print("🌐 REMOTE PHOTO ACCESSIBILITY:")
    print(f"  ✅ Accessible photos: {len(accessible_photos)}")
    print(f"  ❌ Broken photos: {len(broken_photos)}")
    print()
    
    print("📁 REMOTE DIRECTORY STRUCTURE:")
    print(f"  ✅ Existing directories: {len(existing_dirs)}")
    for dir_path in existing_dirs:
        print(f"    - {dir_path}")
    print()
    
    print(f"  ❌ Missing directories: {len(missing_dirs)}")
    for dir_path in missing_dirs:
        print(f"    - {dir_path}")
    print()
    
    print("📁 LOCAL PHOTO FILES:")
    total_local = sum(len(photos) for photos in local_photos.values())
    print(f"  📊 Total local photos: {total_local}")
    for category, photos in local_photos.items():
        if photos:
            print(f"    {category.title()}: {len(photos)} photos")
    print()
    
    print("❌ PHOTOS MISSING ON REMOTE:")
    if missing_on_remote:
        for category, photos in missing_on_remote.items():
            print(f"  {category.title()}:")
            for photo in photos:
                print(f"    - {photo}")
        print()
    else:
        print("  ✅ All local photos are accessible on remote!")
        print()
    
    print("✅ ACCESSIBLE PHOTOS ON REMOTE:")
    for photo_url in accessible_photos:
        print(f"  - {photo_url}")
    print()
    
    print("📝 CRITICAL FINDINGS:")
    if missing_dirs:
        print("1. 🚨 MISSING PHOTO DIRECTORIES:")
        print("   The following photo directories don't exist on remote:")
        for dir_path in missing_dirs:
            print(f"   - {dir_path}")
        print()
    
    if missing_on_remote:
        print("2. 📤 PHOTOS NOT DEPLOYED:")
        total_missing = sum(len(photos) for photos in missing_on_remote.values())
        print(f"   {total_missing} local photos are not accessible on remote")
        print()
    
    print("3. 🔧 RECOMMENDED ACTIONS:")
    print("   a) Deploy all static files to Heroku:")
    print("      git add static/ && git commit -m 'Add all photos' && git push heroku main")
    print()
    print("   b) Verify photo paths in database match deployed locations")
    print()
    print("   c) Check Heroku file system limitations (ephemeral filesystem)")
    print()
    
    print("="*80)

def main():
    """Main function"""
    print("📸 MVP Track App - Detailed Photo System Analysis")
    print("="*60)
    
    # Check specific photo paths
    accessible_photos, broken_photos = check_specific_photo_paths()
    
    # Analyze directory structure
    existing_dirs, missing_dirs = analyze_photo_directory_structure()
    
    # Get local photo files
    local_photos = get_local_photo_files()
    
    # Compare local vs remote
    missing_on_remote, remote_filenames = compare_local_vs_remote_photos(local_photos, accessible_photos)
    
    # Generate detailed report
    generate_detailed_report(accessible_photos, broken_photos, existing_dirs, missing_dirs, local_photos, missing_on_remote)

if __name__ == "__main__":
    main()

