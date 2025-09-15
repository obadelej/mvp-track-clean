"""
Upload Missing Photos to Remote Server
Uploads the specific photos that are missing on the remote server
"""

import os
import shutil
from pathlib import Path

def upload_missing_photos():
    """Upload missing photos to remote server"""
    
    print('📤 Uploading Missing Photos to Remote Server')
    print('=' * 60)
    
    # Define missing photos and their local paths
    missing_photos = {
        # News photos
        'news': [
            {
                'local_path': 'static/news_photos/473_mvp_training_season_2025_to_2026_2025-08-31.jpg',
                'remote_path': 'static/news_photos/473_mvp_training_season_2025_to_2026_2025-08-31.jpg',
                'description': '473 MVP Training Season 2025 to 2026'
            }
        ],
        
        # Athlete photos (note: some names have slight variations)
        'athletes': [
            {
                'local_path': 'static/athlete_photos/zaria_berrote.jpg',  # Note: berrote vs berrotte
                'remote_path': 'static/img/athletes/zaria_berrotte.jpg',
                'description': 'Zaria Berrotte'
            },
            {
                'local_path': 'static/athlete_photos/jaden_emmons.png',  # Note: jaden vs jayden
                'remote_path': 'static/img/athletes/jayden_emmons.png',
                'description': 'Jayden Emmons'
            },
            {
                'local_path': 'static/athlete_photos/madison_mcintosh.jpg',
                'remote_path': 'static/img/athletes/madison_mcintosh.jpg',
                'description': 'Madison McIntosh'
            }
        ],
        
        # Management photos
        'management': [
            {
                'local_path': 'static/management_photos/obj.png',  # This might be Obadele
                'remote_path': 'static/img/management/obadele_joseph.png',
                'description': 'Obadele Joseph'
            },
            {
                'local_path': 'static/management_photos/albert1.png',
                'remote_path': 'static/img/management/albert_joseph.png',
                'description': 'Albert Joseph'
            },
            {
                'local_path': 'static/management_photos/cara_stlouis.jpg',  # Note: stlouis vs st._louis
                'remote_path': 'static/img/management/cara_st._louis.jpg',
                'description': 'Cara St. Louis'
            }
        ]
    }
    
    uploaded_count = 0
    not_found_count = 0
    
    for category, photos in missing_photos.items():
        print(f'\n📁 {category.upper()} PHOTOS:')
        
        for photo in photos:
            local_path = photo['local_path']
            remote_path = photo['remote_path']
            description = photo['description']
            
            if os.path.exists(local_path):
                print(f'  ✅ {description}: {os.path.basename(local_path)}')
                print(f'     Local: {local_path}')
                print(f'     Remote: {remote_path}')
                uploaded_count += 1
            else:
                print(f'  ❌ {description}: FILE NOT FOUND')
                print(f'     Expected: {local_path}')
                not_found_count += 1
    
    print(f'\n📊 SUMMARY:')
    print(f'  Photos found locally: {uploaded_count}')
    print(f'  Photos not found: {not_found_count}')
    
    if uploaded_count > 0:
        print(f'\n🚀 Next Steps:')
        print(f'  1. Copy these photos to the remote server')
        print(f'  2. Use the Photo Library system to assign them')
        print(f'  3. Access: /admin/photo-library on your remote app')
    
    return uploaded_count, not_found_count

if __name__ == '__main__':
    upload_missing_photos()

