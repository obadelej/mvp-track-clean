"""
Photo backup service for Heroku deployments
This service helps manage photo persistence across Heroku restarts
"""

import os
import base64
import json
from datetime import datetime
from app import db
from app.models.athlete import Athlete
from app.models.management import Management
from app.models.club_settings import ClubSettings
from app.models.news import News

class PhotoBackupService:
    """Service to backup and restore photos for Heroku deployments"""
    
    def __init__(self):
        self.backup_dir = 'photo_backups'
        os.makedirs(self.backup_dir, exist_ok=True)
    
    def create_photo_manifest(self):
        """Create a manifest of all photos in the system"""
        manifest = {
            'created_at': datetime.now().isoformat(),
            'photos': []
        }
        
        # Get all athlete photos
        athletes = Athlete.query.filter(Athlete.image_link.isnot(None)).all()
        for athlete in athletes:
            if athlete.image_link and not athlete.image_link.startswith('http'):
                manifest['photos'].append({
                    'type': 'athlete',
                    'id': athlete.id,
                    'name': f"{athlete.first_name} {athlete.last_name}",
                    'path': athlete.image_link,
                    'table': 'athlete',
                    'field': 'image_link'
                })
        
        # Get all management photos
        management = Management.query.filter(Management.image_link.isnot(None)).all()
        for member in management:
            if member.image_link and not member.image_link.startswith('http'):
                manifest['photos'].append({
                    'type': 'management',
                    'id': member.id,
                    'name': f"{member.first_name} {member.last_name}",
                    'path': member.image_link,
                    'table': 'management',
                    'field': 'image_link'
                })
        
        # Get club logo
        logo_path = ClubSettings.get_setting('club_logo')
        if logo_path and not logo_path.startswith('http'):
            manifest['photos'].append({
                'type': 'logo',
                'id': 'club_logo',
                'name': 'Club Logo',
                'path': logo_path,
                'table': 'club_settings',
                'field': 'club_logo'
            })
        
        # Get news photos
        news_items = News.query.filter(News.photo.isnot(None)).all()
        for news in news_items:
            if news.photo and not news.photo.startswith('http'):
                manifest['photos'].append({
                    'type': 'news',
                    'id': news.id,
                    'name': news.title,
                    'path': news.photo,
                    'table': 'news',
                    'field': 'photo'
                })
        
        return manifest
    
    def backup_photos_to_files(self):
        """Backup all photos to individual files"""
        manifest = self.create_photo_manifest()
        backup_info = []
        
        for photo_info in manifest['photos']:
            photo_path = os.path.join('static', photo_info['path'])
            
            if os.path.exists(photo_path):
                # Create backup filename
                safe_name = photo_info['name'].replace(' ', '_').replace('/', '_')
                backup_filename = f"{photo_info['type']}_{photo_info['id']}_{safe_name}.jpg"
                backup_path = os.path.join(self.backup_dir, backup_filename)
                
                # Copy file
                import shutil
                shutil.copy2(photo_path, backup_path)
                
                backup_info.append({
                    'original_path': photo_info['path'],
                    'backup_path': backup_path,
                    'photo_info': photo_info
                })
                
                print(f"Backed up: {photo_info['name']} -> {backup_filename}")
        
        # Save manifest
        manifest_path = os.path.join(self.backup_dir, 'photo_manifest.json')
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"Backed up {len(backup_info)} photos to {self.backup_dir}/")
        return backup_info
    
    def restore_photos_from_backup(self):
        """Restore photos from backup files"""
        manifest_path = os.path.join(self.backup_dir, 'photo_manifest.json')
        
        if not os.path.exists(manifest_path):
            print("No backup manifest found")
            return False
        
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
        
        restored_count = 0
        
        for photo_info in manifest['photos']:
            # Find backup file
            safe_name = photo_info['name'].replace(' ', '_').replace('/', '_')
            backup_filename = f"{photo_info['type']}_{photo_info['id']}_{safe_name}.jpg"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            if os.path.exists(backup_path):
                # Create target directory
                target_path = os.path.join('static', photo_info['path'])
                target_dir = os.path.dirname(target_path)
                os.makedirs(target_dir, exist_ok=True)
                
                # Copy file back
                import shutil
                shutil.copy2(backup_path, target_path)
                
                restored_count += 1
                print(f"Restored: {photo_info['name']}")
        
        print(f"Restored {restored_count} photos")
        return True
    
    def get_photo_status(self):
        """Get status of all photos in the system"""
        manifest = self.create_photo_manifest()
        status = {
            'total_photos': len(manifest['photos']),
            'missing_photos': [],
            'existing_photos': []
        }
        
        for photo_info in manifest['photos']:
            photo_path = os.path.join('static', photo_info['path'])
            
            if os.path.exists(photo_path):
                status['existing_photos'].append(photo_info)
            else:
                status['missing_photos'].append(photo_info)
        
        return status

# Global instance
photo_backup = PhotoBackupService()

def backup_all_photos():
    """Backup all photos to local files"""
    return photo_backup.backup_photos_to_files()

def restore_all_photos():
    """Restore all photos from backup files"""
    return photo_backup.restore_photos_from_backup()

def get_photo_status():
    """Get photo status report"""
    return photo_backup.get_photo_status()
