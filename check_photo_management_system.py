#!/usr/bin/env python3
"""
Check Photo Management System
Analyzes the remote app's photo management system to identify missing photos
"""

import subprocess
import re
import json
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

def check_photo_management_page(base_url):
    """Check the photo management page specifically"""
    photo_management_urls = [
        f"{base_url}/admin/photo-management",
        f"{base_url}/photo-management", 
        f"{base_url}/admin/photos",
        f"{base_url}/photos",
        f"{base_url}/manage-photos"
    ]
    
    for url in photo_management_urls:
        print(f"🔍 Checking: {url}")
        html = get_remote_html(url)
        if html and "photo" in html.lower() and "missing" in html.lower():
            print(f"✅ Found photo management page: {url}")
            return html, url
    
    return None, None

def extract_missing_photos_info(html):
    """Extract information about missing photos from HTML"""
    missing_photos = []
    
    # Look for patterns that indicate missing photos
    patterns = [
        r'missing.*?(\d+).*?photos?',
        r'(\d+).*?missing.*?photos?',
        r'photos?.*?missing.*?(\d+)',
        r'(\d+).*?photos?.*?not.*?found',
        r'broken.*?(\d+).*?photos?',
        r'(\d+).*?broken.*?photos?'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            try:
                count = int(match)
                missing_photos.append(count)
            except ValueError:
                continue
    
    # Look for specific missing photo references
    missing_photo_patterns = [
        r'<li[^>]*>([^<]*\.(?:jpg|jpeg|png|gif|webp))[^<]*missing[^<]*</li>',
        r'<td[^>]*>([^<]*\.(?:jpg|jpeg|png|gif|webp))[^<]*missing[^<]*</td>',
        r'<span[^>]*>([^<]*\.(?:jpg|jpeg|png|gif|webp))[^<]*missing[^<]*</span>'
    ]
    
    specific_missing = []
    for pattern in missing_photo_patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        specific_missing.extend(matches)
    
    return missing_photos, specific_missing

def check_photo_accessibility(photo_path, base_url):
    """Check if a specific photo is accessible"""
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

def find_all_photo_references(html):
    """Find all photo references in HTML"""
    photo_patterns = [
        r'src=["\']([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']',
        r'href=["\']([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']',
        r'url\(["\']?([^"\']*\.(?:jpg|jpeg|png|gif|webp))["\']?\)'
    ]
    
    photo_refs = set()
    for pattern in photo_patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            clean_path = match.strip()
            if clean_path.startswith('/'):
                photo_refs.add(clean_path)
            elif clean_path.startswith('static/'):
                photo_refs.add('/' + clean_path)
            elif not clean_path.startswith('http'):
                photo_refs.add('/static/' + clean_path)
    
    return list(photo_refs)

def main():
    print("📸 MVP Track App - Photo Management System Check")
    print("=" * 60)
    
    # Try different possible URLs
    possible_urls = [
        "https://mvp473-f34cf7f12d18.herokuapp.com",
        "https://mvp473.herokuapp.com",
        "https://mvp-track-app-473.herokuapp.com",
        "https://mvp-track-473.herokuapp.com",
        "https://mvp473-track.herokuapp.com"
    ]
    
    working_url = None
    
    for url in possible_urls:
        print(f"🔍 Testing: {url}")
        result = subprocess.run(['curl', '-I', '-s', url], capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and '200 OK' in result.stdout:
            print(f"✅ App is accessible at: {url}")
            working_url = url
            break
        else:
            print(f"❌ Not accessible: {url}")
    
    if not working_url:
        print("\n❌ No accessible Heroku app found")
        print("🔧 Possible solutions:")
        print("1. Check if the app is deployed")
        print("2. Verify the correct app name")
        print("3. Deploy the app first")
        return
    
    print(f"\n🌐 Working with: {working_url}")
    
    # Check photo management page
    print("\n🔍 Checking photo management system...")
    html, photo_mgmt_url = check_photo_management_page(working_url)
    
    if not html:
        print("❌ Photo management page not found")
        print("🔍 Checking main page for photo references...")
        html = get_remote_html(working_url)
        if not html:
            print("❌ Cannot access main page")
            return
    
    # Extract missing photos information
    print("\n📊 Analyzing photo management system...")
    missing_counts, specific_missing = extract_missing_photos_info(html)
    
    if missing_counts:
        print(f"📸 Missing photos detected: {missing_counts}")
        most_common_count = max(set(missing_counts), key=missing_counts.count)
        print(f"🎯 Most likely missing count: {most_common_count}")
    else:
        print("❓ No clear missing photo count found in HTML")
    
    if specific_missing:
        print(f"📋 Specific missing photos mentioned:")
        for photo in specific_missing:
            print(f"  - {photo}")
    
    # Find all photo references
    print("\n🔍 Finding all photo references...")
    all_photos = find_all_photo_references(html)
    print(f"📊 Total photo references found: {len(all_photos)}")
    
    # Check accessibility of referenced photos
    print("\n🔍 Checking photo accessibility...")
    accessible_photos = []
    missing_photos = []
    
    for i, photo_path in enumerate(all_photos, 1):
        print(f"  [{i}/{len(all_photos)}] Checking: {photo_path}")
        is_accessible, status = check_photo_accessibility(photo_path, working_url)
        
        if is_accessible:
            accessible_photos.append(photo_path)
            print(f"    ✅ Accessible")
        else:
            missing_photos.append((photo_path, status))
            print(f"    ❌ Missing: {status}")
    
    # Summary
    print("\n📊 PHOTO MANAGEMENT SYSTEM ANALYSIS")
    print("=" * 60)
    print(f"🌐 Remote app: {working_url}")
    print(f"📸 Total photo references: {len(all_photos)}")
    print(f"✅ Accessible photos: {len(accessible_photos)}")
    print(f"❌ Missing photos: {len(missing_photos)}")
    
    if missing_photos:
        print(f"\n❌ MISSING PHOTOS TO UPLOAD:")
        print("-" * 40)
        for photo_path, status in missing_photos:
            print(f"  📁 {photo_path} ({status})")
        
        print(f"\n📋 UPLOAD INSTRUCTIONS:")
        print("-" * 40)
        print("1. Ensure these photos exist locally in static/ directory")
        print("2. Add and commit to git:")
        print("   git add static/")
        print("   git commit -m 'Add missing photos'")
        print("3. Deploy to Heroku:")
        print("   git push heroku main")
    else:
        print("\n🎉 ALL PHOTOS ARE ACCESSIBLE!")
        print("No missing photos found.")
    
    # Save results
    results = {
        'remote_url': working_url,
        'photo_management_url': photo_mgmt_url,
        'total_references': len(all_photos),
        'accessible_photos': accessible_photos,
        'missing_photos': [{'path': path, 'status': status} for path, status in missing_photos],
        'missing_counts_detected': missing_counts,
        'specific_missing_mentioned': specific_missing
    }
    
    with open('photo_management_analysis.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Analysis saved to: photo_management_analysis.json")

if __name__ == "__main__":
    main()
