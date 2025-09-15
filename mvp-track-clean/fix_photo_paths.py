"""
Fix Photo Path Mismatches
Updates database paths to match actual file locations
"""

from app import create_app, db
from app.models.news import News
from app.models.athlete import Athlete
from app.models.management import Management
from app.models.club_settings import ClubSettings
import os
import shutil

def find_photo_file(filename, search_dirs):
    """Find a photo file in various directories"""
    for search_dir in search_dirs:
        full_path = os.path.join('static', search_dir, filename)
        if os.path.exists(full_path):
            return f"{search_dir}/{filename}"
    return None

def fix_photo_paths():
    """Fix all photo path mismatches"""
    app = create_app()
    with app.app_context():
        print('🔧 Fixing Photo Path Mismatches')
        print('=' * 50)
        
        # Define search directories for different photo types
        news_search_dirs = ['news_photos', 'img/news', 'img', '']
        athlete_search_dirs = ['img/athletes', 'athlete_photos', 'img', '']
        management_search_dirs = ['img/management', 'management_photos', 'img', '']
        logo_search_dirs = ['img/logos', 'club_logos', 'img', '']
        
        fixed_count = 0
        
        # Fix News Photos
        print('📰 Fixing News Photos...')
        news_with_photos = News.query.filter(News.photo.isnot(None)).all()
        for news in news_with_photos:
            if news.photo:
                current_path = os.path.join('static', news.photo)
                if not os.path.exists(current_path):
                    filename = os.path.basename(news.photo)
                    correct_path = find_photo_file(filename, news_search_dirs)
                    if correct_path:
                        print(f'  {news.title}: {news.photo} → {correct_path}')
                        news.photo = correct_path
                        fixed_count += 1
                    else:
                        print(f'  {news.title}: {news.photo} (FILE NOT FOUND)')
                else:
                    print(f'  {news.title}: {news.photo} (OK)')
        
        # Fix Athlete Photos
        print('\n🏃 Fixing Athlete Photos...')
        athletes_with_photos = Athlete.query.filter(Athlete.image_link.isnot(None)).all()
        for athlete in athletes_with_photos:
            if athlete.image_link:
                current_path = os.path.join('static', athlete.image_link)
                if not os.path.exists(current_path):
                    filename = os.path.basename(athlete.image_link)
                    correct_path = find_photo_file(filename, athlete_search_dirs)
                    if correct_path:
                        print(f'  {athlete.first_name} {athlete.last_name}: {athlete.image_link} → {correct_path}')
                        athlete.image_link = correct_path
                        fixed_count += 1
                    else:
                        print(f'  {athlete.first_name} {athlete.last_name}: {athlete.image_link} (FILE NOT FOUND)')
                else:
                    print(f'  {athlete.first_name} {athlete.last_name}: {athlete.image_link} (OK)')
        
        # Fix Management Photos
        print('\n👥 Fixing Management Photos...')
        management_with_photos = Management.query.filter(Management.image_link.isnot(None)).all()
        for member in management_with_photos:
            if member.image_link:
                current_path = os.path.join('static', member.image_link)
                if not os.path.exists(current_path):
                    filename = os.path.basename(member.image_link)
                    correct_path = find_photo_file(filename, management_search_dirs)
                    if correct_path:
                        print(f'  {member.first_name} {member.last_name}: {member.image_link} → {correct_path}')
                        member.image_link = correct_path
                        fixed_count += 1
                    else:
                        print(f'  {member.first_name} {member.last_name}: {member.image_link} (FILE NOT FOUND)')
                else:
                    print(f'  {member.first_name} {member.last_name}: {member.image_link} (OK)')
        
        # Fix Club Logo
        print('\n🏆 Fixing Club Logo...')
        club_logo = ClubSettings.get_setting('club_logo')
        if club_logo:
            current_path = os.path.join('static', club_logo)
            if not os.path.exists(current_path):
                filename = os.path.basename(club_logo)
                correct_path = find_photo_file(filename, logo_search_dirs)
                if correct_path:
                    print(f'  Club Logo: {club_logo} → {correct_path}')
                    ClubSettings.set_setting('club_logo', correct_path)
                    fixed_count += 1
                else:
                    print(f'  Club Logo: {club_logo} (FILE NOT FOUND)')
            else:
                print(f'  Club Logo: {club_logo} (OK)')
        
        # Commit changes
        if fixed_count > 0:
            db.session.commit()
            print(f'\n✅ Fixed {fixed_count} photo path mismatches!')
        else:
            print('\n✅ No photo path mismatches found!')
        
        print('\n📊 Final Status:')
        print_photo_status()

def print_photo_status():
    """Print current photo status"""
    app = create_app()
    with app.app_context():
        # Count photos by type
        news_with_photos = News.query.filter(News.photo.isnot(None)).all()
        athletes_with_photos = Athlete.query.filter(Athlete.image_link.isnot(None)).all()
        management_with_photos = Management.query.filter(Management.image_link.isnot(None)).all()
        
        print(f'  News articles with photos: {len(news_with_photos)}')
        print(f'  Athletes with photos: {len(athletes_with_photos)}')
        print(f'  Management with photos: {len(management_with_photos)}')
        
        # Check for any remaining broken links
        broken_links = 0
        for news in news_with_photos:
            if news.photo and not os.path.exists(os.path.join('static', news.photo)):
                broken_links += 1
        
        for athlete in athletes_with_photos:
            if athlete.image_link and not os.path.exists(os.path.join('static', athlete.image_link)):
                broken_links += 1
        
        for member in management_with_photos:
            if member.image_link and not os.path.exists(os.path.join('static', member.image_link)):
                broken_links += 1
        
        club_logo = ClubSettings.get_setting('club_logo')
        if club_logo and not os.path.exists(os.path.join('static', club_logo)):
            broken_links += 1
        
        print(f'  Broken photo links: {broken_links}')

if __name__ == '__main__':
    fix_photo_paths()

