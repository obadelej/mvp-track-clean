#!/usr/bin/env python3
"""
Check Remote App for Missing Photos
Analyzes the remote app HTML to find all photo references and identifies truly missing photos
"""

import subprocess
import re
import json
import os
from urllib.parse import urljoin

def get_remote_html(url):
    """Get HTML content from remote app"""
    try:
        result = subprocess.run(['curl', '-s', url], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return result.stdout
        else:
            print(f"❌ Error getting HTML: {result.stderr}")
            return None
    except Exception as e:
        print(f"❌ Exception getting HTML: {e}")
        return None

def extract_photo_references(html):
    """Extract all photo references from HTML"""
    photo_patterns = [
        r'src=["\']([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']',
        r'href=["\']([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']',
        r'url\(["\']?([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']?\)',
        r'background-image:\s*url\(["\']?([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']?\)'
    ]
    
    photo_refs = set()
    for pattern in photo_patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            # Clean up the path
            clean_path = match.strip()
            if clean_path.startswith('/'):
                photo_refs.add(clean_path)
            elif clean_path.startswith('static/'):
                photo_refs.add('/' + clean_path)
            elif not clean_path.startswith('http'):
                photo_refs.add('/static/' + clean_path)
    
    return list(photo_refs)

def check_photo_accessibility(photo_path, base_url):
    """Check if a photo is accessible on remote"""
    full_url = urljoin(base_url, photo_path)
    try:
        result = subprocess.run(['curl', '-I', '-s', full_url], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            if '200 OK' in result.stdout:
                return True, 'OK'
            elif '404' in result.stdout:
                return False, '404 Not Found'
            else:
                return False, result.stdout.split('\n')[0]
        else:
            return False, f"curl error: {result.stderr}"
    except Exception as e:
        return False, f"Exception: {e}"

def get_local_photos():
    """Get list of local photos"""
    local_photos = {}
    photo_dirs = ['static/img/athletes', 'static/athlete_photos', 'static/management_photos', 'static/news_photos', 'static/img/coaches']
    
    for photo_dir in photo_dirs:
        if os.path.exists(photo_dir):
            photos = []
            for file in os.listdir(photo_dir):
                if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                    photos.append(file)
            local_photos[photo_dir] = photos
    
    return local_photos

def main():
    print("🔍 MVP Track App - Missing Photos Analysis")
    print("=" * 60)
    
    # Remote app URL
    remote_url = "https://mvp-track-app-473.herokuapp.com"
    
    print("📡 Getting remote app HTML...")
    html = get_remote_html(remote_url)
    if not html:
        print("❌ Failed to get remote HTML")
        return
    
    print("🔍 Extracting photo references from HTML...")
    photo_refs = extract_photo_references(html)
    print(f"📊 Found {len(photo_refs)} photo references in HTML")
    
    print("\n🔍 Checking accessibility of referenced photos...")
    accessible_photos = []
    missing_photos = []
    
    for i, photo_path in enumerate(photo_refs, 1):
        print(f"  [{i}/{len(photo_refs)}] Checking: {photo_path}")
        is_accessible, status = check_photo_accessibility(photo_path, remote_url)
        
        if is_accessible:
            accessible_photos.append(photo_path)
            print(f"    ✅ Accessible")
        else:
            missing_photos.append((photo_path, status))
            print(f"    ❌ Missing: {status}")
    
    print("\n📊 ANALYSIS RESULTS:")
    print("=" * 60)
    print(f"📸 Total photo references in HTML: {len(photo_refs)}")
    print(f"✅ Accessible photos: {len(accessible_photos)}")
    print(f"❌ Missing photos: {len(missing_photos)}")
    
    if missing_photos:
        print(f"\n❌ MISSING PHOTOS TO UPLOAD:")
        print("-" * 40)
        for photo_path, status in missing_photos:
            print(f"  📁 {photo_path} ({status})")
        
        print(f"\n📋 UPLOAD COMMANDS:")
        print("-" * 40)
        print("To upload missing photos to Heroku:")
        print("1. Ensure photos exist locally in static/ directory")
        print("2. Add and commit to git:")
        print("   git add static/")
        print("   git commit -m 'Add missing photos'")
        print("3. Deploy to Heroku:")
        print("   git push heroku main")
        
        # Check if missing photos exist locally
        print(f"\n🔍 CHECKING LOCAL AVAILABILITY:")
        print("-" * 40)
        local_photos = get_local_photos()
        
        for photo_path, status in missing_photos:
            # Convert remote path to local path
            local_path = photo_path.lstrip('/')
            if os.path.exists(local_path):
                print(f"  ✅ {photo_path} - EXISTS locally")
            else:
                print(f"  ❌ {photo_path} - NOT FOUND locally")
    else:
        print("\n🎉 ALL PHOTOS ARE ACCESSIBLE!")
        print("No missing photos found on the remote app.")
    
    # Save results to file
    results = {
        'total_references': len(photo_refs),
        'accessible_photos': accessible_photos,
        'missing_photos': [{'path': path, 'status': status} for path, status in missing_photos],
        'analysis_timestamp': subprocess.run(['date'], capture_output=True, text=True).stdout.strip()
    }
    
    with open('missing_photos_analysis.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: missing_photos_analysis.json")

if __name__ == "__main__":
    main()
