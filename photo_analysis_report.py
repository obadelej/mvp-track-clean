#!/usr/bin/env python3
"""
Comprehensive photo analysis report for MVP Track App
"""

import os
import sys
import json
from pathlib import Path

def analyze_local_photos():
    """Analyze local photo files and references"""
    print("📸 MVP Track App - Photo Analysis Report")
    print("=" * 60)
    
    # Photo directories
    photo_dirs = {
        'athletes': 'static/img/athletes',
        'management': 'static/management_photos', 
        'news': 'static/news_photos',
        'athlete_photos': 'static/athlete_photos'  # Alternative location
    }
    
    # Count files in each directory
    photo_counts = {}
    total_files = 0
    
    print("📁 LOCAL PHOTO FILES:")
    print("-" * 30)
    
    for category, directory in photo_dirs.items():
        if os.path.exists(directory):
            files = []
            for ext in ['*.jpg', '*.jpeg', '*.png', '*.gif']:
                files.extend(Path(directory).glob(ext))
            
            photo_counts[category] = len(files)
            total_files += len(files)
            print(f"  {category.title()}: {len(files)} files in {directory}")
            
            # Show some examples
            if files:
                examples = [f.name for f in files[:3]]
                print(f"    Examples: {', '.join(examples)}")
        else:
            photo_counts[category] = 0
            print(f"  {category.title()}: 0 files (directory {directory} not found)")
    
    print(f"\n📊 Total local photo files: {total_files}")
    
    return photo_counts

def analyze_photo_references():
    """Analyze photo references in data files"""
    print("\n📋 PHOTO REFERENCES IN DATA:")
    print("-" * 30)
    
    references = {
        'athletes': 0,
        'management': 0,
        'news': 0,
        'coaches': 0
    }
    
    # Check athletes
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        athlete_photos = [a for a in athletes if a.get('image_link') and a['image_link'] != 'null']
        references['athletes'] = len(athlete_photos)
        print(f"  Athletes: {len(athlete_photos)} with photos out of {len(athletes)} total")
        
        # Show some examples
        if athlete_photos:
            examples = [f"{a['first_name']} {a['last_name']}" for a in athlete_photos[:3]]
            print(f"    Examples: {', '.join(examples)}")
            
    except Exception as e:
        print(f"  Athletes: Error reading file - {e}")
    
    # Check management
    try:
        with open('data_export/management.json', 'r', encoding='utf-8') as f:
            management = json.load(f)
        
        mgmt_photos = [m for m in management if m.get('image_link') and m['image_link'] != 'null']
        references['management'] = len(mgmt_photos)
        print(f"  Management: {len(mgmt_photos)} with photos out of {len(management)} total")
        
    except Exception as e:
        print(f"  Management: Error reading file - {e}")
    
    # Check news
    try:
        with open('data_export/news.json', 'r', encoding='utf-8') as f:
            news = json.load(f)
        
        news_photos = [n for n in news if n.get('photo') and n['photo'] != 'null']
        references['news'] = len(news_photos)
        print(f"  News: {len(news_photos)} with photos out of {len(news)} total")
        
    except Exception as e:
        print(f"  News: Error reading file - {e}")
    
    # Check coaches
    try:
        with open('data_export/coaches.json', 'r', encoding='utf-8') as f:
            coaches = json.load(f)
        
        coach_photos = [c for c in coaches if c.get('image_link') and c['image_link'] != 'null']
        references['coaches'] = len(coach_photos)
        print(f"  Coaches: {len(coach_photos)} with photos out of {len(coaches)} total")
        
    except Exception as e:
        print(f"  Coaches: Error reading file - {e}")
    
    total_references = sum(references.values())
    print(f"\n📊 Total photo references: {total_references}")
    
    return references

def identify_missing_photos(photo_counts, references):
    """Identify potential missing photos"""
    print("\n🔍 MISSING PHOTO ANALYSIS:")
    print("-" * 30)
    
    issues = []
    
    # Check athletes
    athlete_files = photo_counts.get('athletes', 0) + photo_counts.get('athlete_photos', 0)
    athlete_refs = references.get('athletes', 0)
    
    if athlete_files < athlete_refs:
        missing = athlete_refs - athlete_files
        issues.append(f"Athletes: {missing} photos referenced but files missing")
        print(f"  ⚠️ Athletes: {missing} photos referenced but files missing")
    elif athlete_files > athlete_refs:
        unused = athlete_files - athlete_refs
        print(f"  ℹ️ Athletes: {unused} photo files not referenced in data")
    
    # Check management
    mgmt_files = photo_counts.get('management', 0)
    mgmt_refs = references.get('management', 0)
    
    if mgmt_files < mgmt_refs:
        missing = mgmt_refs - mgmt_files
        issues.append(f"Management: {missing} photos referenced but files missing")
        print(f"  ⚠️ Management: {missing} photos referenced but files missing")
    
    # Check news
    news_files = photo_counts.get('news', 0)
    news_refs = references.get('news', 0)
    
    if news_files < news_refs:
        missing = news_refs - news_files
        issues.append(f"News: {missing} photos referenced but files missing")
        print(f"  ⚠️ News: {missing} photos referenced but files missing")
    
    if not issues:
        print("  ✅ No missing photo issues detected")
    
    return issues

def generate_recommendations(photo_counts, references, issues):
    """Generate recommendations for photo management"""
    print("\n📝 RECOMMENDATIONS:")
    print("-" * 30)
    
    total_files = sum(photo_counts.values())
    total_refs = sum(references.values())
    
    print("1. 📤 UPLOAD PHOTOS TO REMOTE:")
    print("   - All photos need to be uploaded to Heroku")
    print("   - Run: git add static/ && git commit -m 'Add photos' && git push heroku main")
    print("   - Or use: python upload_images_to_heroku.py")
    
    print("\n2. 🔍 VERIFY PHOTO PATHS:")
    print("   - Check that image_link paths in database match actual file locations")
    print("   - Ensure consistent naming conventions")
    
    if issues:
        print("\n3. 🛠️ FIX MISSING PHOTOS:")
        for issue in issues:
            print(f"   - {issue}")
    
    print("\n4. 📊 PHOTO ORGANIZATION:")
    print("   - Consider consolidating photo directories")
    print("   - Use consistent file naming (lowercase, underscores)")
    print("   - Add placeholder images for missing photos")
    
    print("\n5. ☁️ CLOUD STORAGE (RECOMMENDED):")
    print("   - Heroku filesystem is ephemeral (photos lost on restart)")
    print("   - Consider AWS S3, Cloudinary, or similar for production")
    print("   - Update image_link paths to use cloud URLs")

def main():
    """Main function"""
    # Analyze local photos
    photo_counts = analyze_local_photos()
    
    # Analyze photo references
    references = analyze_photo_references()
    
    # Identify missing photos
    issues = identify_missing_photos(photo_counts, references)
    
    # Generate recommendations
    generate_recommendations(photo_counts, references, issues)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 SUMMARY:")
    print(f"  Local photo files: {sum(photo_counts.values())}")
    print(f"  Photo references: {sum(references.values())}")
    print(f"  Issues found: {len(issues)}")
    print("=" * 60)

if __name__ == "__main__":
    main()

