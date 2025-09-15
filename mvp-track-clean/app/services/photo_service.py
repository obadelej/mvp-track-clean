import os
from werkzeug.utils import secure_filename
from app.models.club_settings import ClubSettings
from app.models.management import Management
from app.models.news import News
from app import db
from app.models.athlete import Athlete
# Local photo storage functions

def get_athlete_photo_path(athlete):
    """Get the photo path for an athlete"""
    # First check if athlete has an uploaded image
    if athlete.image_link:
        return athlete.image_link
    
    # Create a mapping for specific athlete names to their actual image files
    athlete_photo_mapping = {
        'gabrielle_hobson': 'gabrielle_hobson.jpg',
        'jaden_emmons': 'jaden_emmons.png',
        'keyon_andrew': 'keyon_andrew.jpg',
        'nelson_wilson-louison': 'nelson_wilson-louison.png',
        'esme_wilson-louison': 'esme_wilson-louison.png',
        'tayvia_modeste': 'tayvia_modeste.png',
        'deniah_modeste': 'deniah_modeste.png',
        'zaiden_james': 'zaiden_james.jpg',
        'krisley_thompson': 'krisley_thompson.jpg',
        'aaron_alexander': 'aaron_alexander.jpg',
        'safiyah_ross': 'safiyah_ross.jpg',
        'shermaurie_thomas': 'shermaurie_thomas.jpg',
        'tayonna_mathlin': 'tayonna_mathlin.jpg',
        'christojen_henry': 'christojen_henry.jpg',
        'dayna_noel': 'dayna_noel.jpg',
        'caylan_st. louis': 'caylan_st. louis.jpg',
        'jaelyne_antoine': 'Jaelyne_antoine.jpg',
        'sapphire_thomas': 'sapphire_thomas.jpg',
        'damarion_gabriel': 'damarion_gabriel.jpg',
        'ghamari_johnson': 'ghamari_johnson.jpg',
        'derrel_lambert': 'derrel_lambert.jpg',
        'shana': 'shana.png',
        'tanteen': 'Tanteen.jpg',
        'albert': 'albert1.png',
        # New athletes with photos
        'arielle_alexander': 'arielle_alexander.jpg',
        'jahdine_noel': 'jahdine_noel.jpg',
        'nareon_jeremiiah': 'nareon_jeremiiah.jpg',
        'zayla_jeremiah': 'zayla_jeremiah.jpg',
        'tashana_thomas': 'tashana_thomas.jpg'
    }
    
    # Create the key for lookup
    athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
    
    # Try to find the athlete's photo
    if athlete_key in athlete_photo_mapping:
        return f"img/athletes/{athlete_photo_mapping[athlete_key]}"
    
    # Return fallback photo
    return get_athlete_fallback_photo(athlete)

def get_athlete_fallback_photo(athlete):
    """Get fallback photo for athlete based on gender"""
    if athlete.gender and athlete.gender.upper() == 'M':
        return "img/athletes/male_placeholder.png"
    else:
        return "img/athletes/female_placeholder.png"

def save_athlete_photo(file, athlete, app):
    """Save uploaded photo for an athlete using local storage"""
    if file and file.filename != '':
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Create filename based on athlete name
            filename = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
            filename = secure_filename(filename)
            
            try:
                # Delete old photo if it exists
                if athlete.image_link and not athlete.image_link.startswith('http'):
                    old_path = os.path.join(app.static_folder, athlete.image_link)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                # Create directory if it doesn't exist
                upload_dir = os.path.join(app.static_folder, 'img', 'athletes')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save file locally
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                
                # Return the photo path (database update is handled by the route)
                photo_path = f"img/athletes/{filename}"
                print(f"Photo saved successfully: {photo_path}")
                return photo_path
                    
            except Exception as e:
                print(f"Error saving athlete photo: {e}")
                return None
        else:
            print(f"Invalid file type: {file.filename}")
            return None
    else:
        print("No file provided or empty filename")
        return None

# Enhanced photo management functions
def get_club_logo_path():
    """Get the current club logo path with fallback"""
    try:
        logo_path = ClubSettings.get_setting('club_logo')
        if logo_path and os.path.exists(os.path.join('static', logo_path)):
            return logo_path
        else:
            # Fallback to default logo
            default_logo = 'img/logos/mvp_logo2.png'
            ClubSettings.set_setting('club_logo', default_logo)
            return default_logo
    except Exception as e:
        print(f"Error getting club logo: {e}")
        return 'img/logos/mvp_logo2.png'

def save_club_logo(file, app):
    """Save uploaded club logo with local storage"""
    if file and file.filename != '':
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Create filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"club_logo_{timestamp}.{file.filename.rsplit('.', 1)[1].lower()}"
            filename = secure_filename(filename)
            
            try:
                # Delete old logo if it exists
                current_logo = ClubSettings.get_setting('club_logo')
                if current_logo and not current_logo.startswith('http'):
                    old_path = os.path.join(app.static_folder, current_logo)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                # Create directory if it doesn't exist
                upload_dir = os.path.join(app.static_folder, 'img', 'logos')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save file locally
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                
                # Verify file was saved
                if not os.path.exists(file_path):
                    return None
                
                # Return the logo path (database update is handled by the route)
                logo_path = f"img/logos/{filename}"
                print(f"Club logo saved successfully: {logo_path}")
                return logo_path
                    
            except Exception as e:
                print(f"Error saving club logo: {e}")
                return None
        else:
            print(f"Invalid file type: {file.filename}")
            return None
    else:
        print("No file provided or empty filename")
        return None

def change_club_logo(logo_path):
    """Change club logo to an existing logo file"""
    try:
        # Validate the logo path exists
        if os.path.exists(os.path.join('static', logo_path)):
            ClubSettings.set_setting('club_logo', logo_path)
            print(f"Club logo changed to: {logo_path}")
            return True
        else:
            print(f"Logo file not found: {logo_path}")
            return False
    except Exception as e:
        print(f"Error changing club logo: {e}")
        return False

def save_management_photo(file, management_member, app):
    """Save uploaded management photo with local storage"""
    if file and file.filename != '':
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Create filename based on management member name
            filename = f"{management_member.first_name.lower()}_{management_member.last_name.lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
            filename = secure_filename(filename)
            
            try:
                # Delete old photo if it exists
                if management_member.image_link and not management_member.image_link.startswith('http'):
                    old_path = os.path.join(app.static_folder, management_member.image_link)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                # Create directory if it doesn't exist
                upload_dir = os.path.join(app.static_folder, 'img', 'management')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save file locally
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                
                # Return the photo path (database update is handled by the route)
                photo_path = f"img/management/{filename}"
                print(f"Management photo saved successfully: {photo_path}")
                return photo_path
                    
            except Exception as e:
                print(f"Error saving management photo: {e}")
                return None
        else:
            print(f"Invalid file type: {file.filename}")
            return None
    else:
        print("No file provided or empty filename")
        return None

def save_news_photo(file, news_title, news_date, app):
    """Save uploaded news photo with local storage"""
    if file and file.filename != '':
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Create filename based on title and date
            safe_title = secure_filename(news_title.replace(' ', '_').lower())
            filename = f"{safe_title}_{news_date}.{file.filename.rsplit('.', 1)[1].lower()}"
            
            try:
                # Create directory if it doesn't exist
                upload_dir = os.path.join(app.static_folder, 'news_photos')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save file locally
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                
                # Return the local path
                photo_path = f"news_photos/{filename}"
                print(f"News photo saved successfully: {photo_path}")
                return photo_path
                    
            except Exception as e:
                print(f"Error saving news photo: {e}")
                return None
        else:
            print(f"Invalid file type: {file.filename}")
            return None
    else:
        print("No file provided or empty filename")
        return None

def get_photo_path_with_fallback(photo_path, fallback_path, app):
    """Get photo path with fallback if file doesn't exist"""
    if photo_path:
        # Check if the local photo file exists
        full_path = os.path.join(app.static_folder, photo_path)
        if os.path.exists(full_path):
            return photo_path
        else:
            print(f"Photo file not found: {full_path}, using fallback")
            return fallback_path
    return fallback_path

def cleanup_orphaned_photos():
    """Clean up orphaned photo files that are no longer referenced in the database"""
    try:
        # Get all photo files from static directories
        static_dirs = ['img/athletes', 'img/management', 'img/logos', 'news_photos']
        orphaned_files = []
        
        for static_dir in static_dirs:
            if os.path.exists(os.path.join('static', static_dir)):
                for filename in os.listdir(os.path.join('static', static_dir)):
                    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                        file_path = f"{static_dir}/{filename}"
                        
                        # Check if this file is referenced in any database table
                        referenced = False
                        
                        # Check athletes table
                        athletes = Athlete.query.filter_by(image_link=file_path).all()
                        if athletes:
                            referenced = True
                        
                        # Check management table
                        management = Management.query.filter_by(image_link=file_path).all()
                        if management:
                            referenced = True
                        
                        # Check club settings
                        logo_setting = ClubSettings.query.filter_by(setting_key='club_logo', setting_value=file_path).first()
                        if logo_setting:
                            referenced = True
                        
                        # Check news table
                        news = News.query.filter_by(photo=file_path).all()
                        if news:
                            referenced = True
                        
                        if not referenced:
                            orphaned_files.append(file_path)
        
        return orphaned_files
    except Exception as e:
        print(f"Error checking for orphaned photos: {e}")
        return []
