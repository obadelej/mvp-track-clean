#!/usr/bin/env python3
"""
Club Logo Management Script
Allows you to easily set the club logo from available logo files
"""

import os
from app import create_app, db
from app.models.club_settings import ClubSettings

def list_available_logos():
    """List all available logo files"""
    logos_dir = os.path.join('static', 'img', 'logos')
    if not os.path.exists(logos_dir):
        print("❌ No logos directory found")
        return []
    
    logo_files = []
    for file in os.listdir(logos_dir):
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
            logo_files.append(file)
    
    return sorted(logo_files)

def set_club_logo(logo_filename):
    """Set the club logo to the specified filename"""
    app = create_app()
    with app.app_context():
        logo_path = f'img/logos/{logo_filename}'
        full_path = os.path.join('static', logo_path)
        
        if not os.path.exists(full_path):
            print(f"❌ Logo file not found: {full_path}")
            return False
        
        # Set as club logo
        ClubSettings.set_setting('club_logo', logo_path)
        
        # Verify it was set
        current_logo = ClubSettings.get_setting('club_logo')
        if current_logo == logo_path:
            print(f"✅ Club logo successfully set to: {logo_filename}")
            return True
        else:
            print(f"❌ Failed to set club logo to: {logo_filename}")
            return False

def main():
    """Main function to manage club logos"""
    print("🏆 Club Logo Management")
    print("=" * 40)
    
    # List available logos
    logos = list_available_logos()
    if not logos:
        print("No logo files found in static/img/logos/")
        return
    
    print("Available logo files:")
    for i, logo in enumerate(logos, 1):
        print(f"  {i}. {logo}")
    
    # Get current logo
    app = create_app()
    with app.app_context():
        current_logo = ClubSettings.get_setting('club_logo')
        if current_logo:
            current_filename = os.path.basename(current_logo)
            print(f"\nCurrent club logo: {current_filename}")
        else:
            print("\nNo club logo currently set")
    
    # Ask user to select a logo
    try:
        choice = input(f"\nEnter the number of the logo to set (1-{len(logos)}): ")
        choice_idx = int(choice) - 1
        
        if 0 <= choice_idx < len(logos):
            selected_logo = logos[choice_idx]
            set_club_logo(selected_logo)
        else:
            print("❌ Invalid choice")
    except ValueError:
        print("❌ Please enter a valid number")
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")

if __name__ == "__main__":
    main()
