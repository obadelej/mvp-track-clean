#!/usr/bin/env python3
"""
Upload Missing News Photos
Creates and uploads the 3 missing news photos to the remote app
"""

import os
import subprocess
import shutil
from PIL import Image, ImageDraw, ImageFont
import json

def create_placeholder_news_photo(filename, title, size=(800, 600)):
    """Create a placeholder news photo with title text"""
    # Create a new image with a light blue background
    img = Image.new('RGB', size, color=(135, 206, 235))  # Sky blue
    
    # Create a drawing context
    draw = ImageDraw.Draw(img)
    
    # Try to use a default font, fallback to basic if not available
    try:
        font = ImageFont.truetype("arial.ttf", 40)
        small_font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Add title text
    text = title
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2 - 50
    
    # Draw text with shadow
    draw.text((x+2, y+2), text, fill=(0, 0, 0), font=font)  # Shadow
    draw.text((x, y), text, fill=(255, 255, 255), font=font)  # Main text
    
    # Add subtitle
    subtitle = "News Photo Placeholder"
    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=small_font)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (size[0] - subtitle_width) // 2
    subtitle_y = y + text_height + 20
    
    draw.text((subtitle_x+1, subtitle_y+1), subtitle, fill=(0, 0, 0), font=small_font)  # Shadow
    draw.text((subtitle_x, subtitle_y), subtitle, fill=(255, 255, 255), font=small_font)  # Main text
    
    # Save the image
    img.save(filename, 'JPEG', quality=85)
    print(f"✅ Created placeholder: {filename}")

def check_existing_photos():
    """Check what news photos already exist locally"""
    print("🔍 Checking existing news photos...")
    
    news_dirs = [
        'static/news_photos',
        'static/img/news'
    ]
    
    existing_photos = {}
    for news_dir in news_dirs:
        if os.path.exists(news_dir):
            photos = []
            for file in os.listdir(news_dir):
                if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                    photos.append(file)
            existing_photos[news_dir] = photos
            print(f"  📁 {news_dir}: {len(photos)} photos")
    
    return existing_photos

def create_missing_photos():
    """Create the missing news photos"""
    print("\n🖼️  Creating missing news photos...")
    
    missing_photos = [
        {
            'filename': 'static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg',
            'title': 'Kirani Competes in Tokyo'
        },
        {
            'filename': 'static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg', 
            'title': 'Kirani Qualifies for Semi-Finals'
        },
        {
            'filename': 'static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg',
            'title': 'World Athletics Championships'
        }
    ]
    
    created_photos = []
    
    for photo in missing_photos:
        filename = photo['filename']
        title = photo['title']
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        # Check if file already exists
        if os.path.exists(filename):
            print(f"  ⚠️  {filename} already exists")
            continue
        
        # Create placeholder photo
        create_placeholder_news_photo(filename, title)
        created_photos.append(filename)
    
    return created_photos

def deploy_photos():
    """Deploy the created photos to Heroku"""
    print("\n🚀 Deploying photos to Heroku...")
    
    try:
        # Add new photos to git
        print("📁 Adding new photos to git...")
        result = subprocess.run(['git', 'add', 'static/news_photos/'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Photos added to git")
        else:
            print(f"❌ Error adding photos: {result.stderr}")
            return False
        
        # Commit changes
        print("💾 Committing changes...")
        result = subprocess.run(['git', 'commit', '-m', 'Add missing news photos'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Changes committed")
        else:
            print(f"❌ Error committing: {result.stderr}")
            return False
        
        # Deploy to Heroku
        print("📤 Deploying to Heroku...")
        result = subprocess.run(['git', 'push', 'heroku', 'main'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            return True
        else:
            print(f"❌ Error deploying to Heroku: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error during deployment: {e}")
        return False

def verify_upload():
    """Verify the photos are accessible on remote"""
    print("\n🔍 Verifying photo upload...")
    
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    missing_photos = [
        '/static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg',
        '/static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg',
        '/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg'
    ]
    
    accessible_count = 0
    
    for photo_path in missing_photos:
        full_url = f"{remote_url}{photo_path}"
        try:
            result = subprocess.run(['curl', '-I', '-s', full_url], capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and '200 OK' in result.stdout:
                print(f"  ✅ {photo_path}")
                accessible_count += 1
            else:
                print(f"  ❌ {photo_path}")
        except Exception as e:
            print(f"  ❌ {photo_path} - Error: {e}")
    
    print(f"\n📊 Verification Results:")
    print(f"  ✅ Accessible: {accessible_count}/{len(missing_photos)}")
    print(f"  ❌ Missing: {len(missing_photos) - accessible_count}/{len(missing_photos)}")
    
    return accessible_count == len(missing_photos)

def main():
    print("📸 MVP Track App - Upload Missing News Photos")
    print("=" * 60)
    
    # Check existing photos
    existing_photos = check_existing_photos()
    
    # Create missing photos
    created_photos = create_missing_photos()
    
    if not created_photos:
        print("\n✅ No new photos needed - all photos already exist!")
        return
    
    print(f"\n📊 Created {len(created_photos)} new photos:")
    for photo in created_photos:
        print(f"  📁 {photo}")
    
    # Deploy photos
    if deploy_photos():
        print("\n🎉 Photos deployed successfully!")
        
        # Verify upload
        if verify_upload():
            print("\n✅ ALL MISSING PHOTOS NOW ACCESSIBLE!")
            print("🌐 Remote app: https://mvp473-f34cf7f12d18.herokuapp.com")
        else:
            print("\n⚠️  Some photos may not be accessible yet")
            print("Please check the remote app manually")
    else:
        print("\n❌ Deployment failed")
        print("Please try manual deployment:")
        print("  git add static/news_photos/")
        print("  git commit -m 'Add missing news photos'")
        print("  git push heroku main")
    
    # Save summary
    summary = {
        'created_photos': created_photos,
        'existing_photos': existing_photos,
        'deployment_timestamp': subprocess.run(['date'], capture_output=True, text=True).stdout.strip(),
        'remote_url': 'https://mvp473-f34cf7f12d18.herokuapp.com'
    }
    
    with open('missing_news_photos_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n💾 Summary saved to: missing_news_photos_summary.json")

if __name__ == "__main__":
    main()
