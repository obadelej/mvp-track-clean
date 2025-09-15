#!/usr/bin/env python3
"""
Script to sync athletes data between local and remote
Since we can't directly access remote database, we'll work with existing data
and help identify discrepancies
"""

import os
import sys
import json
import requests
from datetime import datetime

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def get_local_athletes():
    """Get local athletes data"""
    print("📊 Loading local athletes data...")
    
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        print(f"  ✅ Loaded {len(athletes)} athletes from local data")
        return athletes
    except Exception as e:
        print(f"  ❌ Error loading local athletes: {e}")
        return []

def get_remote_athletes_from_html():
    """Try to extract athlete information from remote app HTML"""
    print("🌐 Attempting to extract athlete info from remote app...")
    
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    try:
        response = requests.get(remote_url, timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Look for athlete names in the HTML
            import re
            
            # Find athlete names in the recent athletes section
            athlete_pattern = r'<h6 class="mb-0">([^<]+)</h6>'
            athlete_matches = re.findall(athlete_pattern, content)
            
            # Find athlete images
            image_pattern = r'src="/static/img/athletes/([^"]+)"'
            image_matches = re.findall(image_pattern, content)
            
            print(f"  ✅ Found {len(athlete_matches)} athlete names in HTML")
            print(f"  ✅ Found {len(image_matches)} athlete images in HTML")
            
            # Extract unique athlete names
            unique_athletes = list(set(athlete_matches))
            print(f"  📋 Unique athletes found: {unique_athletes}")
            
            return unique_athletes, image_matches
            
        else:
            print(f"  ❌ Remote app returned status code: {response.status_code}")
            return [], []
            
    except Exception as e:
        print(f"  ❌ Error accessing remote app: {e}")
        return [], []

def compare_athletes(local_athletes, remote_athlete_names):
    """Compare local and remote athlete data"""
    print("\n🔄 Comparing athlete data...")
    
    # Create a set of local athlete names
    local_names = set()
    for athlete in local_athletes:
        full_name = f"{athlete.get('first_name', '')} {athlete.get('last_name', '')}".strip()
        local_names.add(full_name)
    
    # Create a set of remote athlete names
    remote_names = set(remote_athlete_names)
    
    print(f"  📊 Local athletes: {len(local_names)}")
    print(f"  📊 Remote athletes: {len(remote_names)}")
    
    # Find differences
    missing_in_local = remote_names - local_names
    missing_in_remote = local_names - remote_names
    
    if missing_in_local:
        print(f"  📈 Athletes in remote but not in local ({len(missing_in_local)}):")
        for name in missing_in_local:
            print(f"    - {name}")
    
    if missing_in_remote:
        print(f"  📉 Athletes in local but not in remote ({len(missing_in_remote)}):")
        for name in missing_in_remote:
            print(f"    - {name}")
    
    if not missing_in_local and not missing_in_remote:
        print("  ✅ All athlete names match between local and remote")
    
    return missing_in_local, missing_in_remote

def create_athlete_sync_report(local_athletes, remote_names, missing_in_local, missing_in_remote):
    """Create a detailed sync report"""
    print("\n" + "="*60)
    print("📋 ATHLETES DATA SYNC REPORT")
    print("="*60)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    print("📊 SUMMARY:")
    print(f"  Local athletes: {len(local_athletes)}")
    print(f"  Remote athletes (from HTML): {len(remote_names)}")
    print(f"  Missing in local: {len(missing_in_local)}")
    print(f"  Missing in remote: {len(missing_in_remote)}")
    print()
    
    if missing_in_local:
        print("🔍 ATHLETES TO ADD TO LOCAL:")
        for name in missing_in_local:
            print(f"  - {name}")
        print()
    
    if missing_in_remote:
        print("🔍 ATHLETES TO ADD TO REMOTE:")
        for name in missing_in_remote:
            print(f"  - {name}")
        print()
    
    print("📝 RECOMMENDATIONS:")
    
    if missing_in_local:
        print("  1. 📥 ADD MISSING ATHLETES TO LOCAL:")
        print("     These athletes exist on remote but not locally")
        print("     You may need to manually add them or pull from remote database")
    
    if missing_in_remote:
        print("  2. 📤 ADD MISSING ATHLETES TO REMOTE:")
        print("     These athletes exist locally but not on remote")
        print("     Consider pushing local data to remote")
    
    if not missing_in_local and not missing_in_remote:
        print("  ✅ Athletes data appears to be synchronized!")
        print("  The count difference might be due to:")
        print("    - Display logic differences")
        print("    - Hidden or inactive athletes")
        print("    - Data counting methodology differences")
    
    print()
    print("🔗 NEXT STEPS:")
    print("  1. If you have Heroku CLI access, run:")
    print("     heroku run python get_remote_data.py athletes --app mvp473")
    print("  2. Compare the full remote data with local data")
    print("  3. Update local database with any missing athletes")
    print("  4. Re-export local data: python export_local_data.py")
    
    print("\n" + "="*60)

def main():
    """Main function to sync athletes data"""
    print("🏃 MVP Track App - Athletes Data Sync")
    print("="*50)
    
    # Get local athletes data
    local_athletes = get_local_athletes()
    
    if not local_athletes:
        print("❌ No local athletes data found. Please run export_local_data.py first.")
        return
    
    # Get remote athlete names from HTML
    remote_names, remote_images = get_remote_athletes_from_html()
    
    if not remote_names:
        print("⚠️  Could not extract remote athlete names from HTML")
        print("   This might be due to network issues or page structure changes")
        return
    
    # Compare athletes
    missing_in_local, missing_in_remote = compare_athletes(local_athletes, remote_names)
    
    # Create sync report
    create_athlete_sync_report(local_athletes, remote_names, missing_in_local, missing_in_remote)

if __name__ == "__main__":
    main()
