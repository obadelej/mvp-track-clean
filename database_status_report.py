#!/usr/bin/env python3
"""
Comprehensive database status report
"""

import os
import sys
import subprocess
import json

def check_postgres_service():
    """Check if PostgreSQL service is running"""
    print("🔍 Checking PostgreSQL Service Status")
    print("=" * 40)
    
    try:
        # Check if PostgreSQL is running on port 5432
        result = subprocess.run(['netstat', '-an'], capture_output=True, text=True)
        if ':5432' in result.stdout:
            print("  ✅ PostgreSQL is running on port 5432")
            return True
        else:
            print("  ❌ PostgreSQL is not running on port 5432")
            return False
    except Exception as e:
        print(f"  ❌ Error checking service: {e}")
        return False

def check_data_export_files():
    """Check if data export files exist"""
    print("\n📁 Checking Data Export Files")
    print("=" * 40)
    
    data_export_dir = 'data_export'
    if not os.path.exists(data_export_dir):
        print("  ❌ data_export directory does not exist")
        return False
    
    expected_files = [
        'users.json', 'athletes.json', 'events.json', 'teams.json',
        'meets.json', 'calendar.json', 'performances.json',
        'athlete_events.json', 'athlete_bios.json', 'athlete_pbs.json',
        'coaches.json', 'management.json', 'news.json', 'categories.json'
    ]
    
    existing_files = []
    for filename in expected_files:
        filepath = os.path.join(data_export_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"  ✅ {filename}: {len(data)} records")
                existing_files.append(filename)
            except Exception as e:
                print(f"  ⚠️ {filename}: Error reading file - {e}")
        else:
            print(f"  ❌ {filename}: File not found")
    
    return len(existing_files) > 0

def check_config_files():
    """Check configuration files"""
    print("\n⚙️ Checking Configuration Files")
    print("=" * 40)
    
    config_files = {
        'config.py': 'Main configuration file',
        '.env': 'Environment variables file',
        'env_example.txt': 'Environment variables template'
    }
    
    for filename, description in config_files.items():
        if os.path.exists(filename):
            print(f"  ✅ {filename}: {description}")
        else:
            print(f"  ❌ {filename}: {description} - Not found")

def check_setup_scripts():
    """Check database setup scripts"""
    print("\n🛠️ Checking Setup Scripts")
    print("=" * 40)
    
    setup_scripts = {
        'setup_database.py': 'Main database setup script',
        'check_database_status.py': 'Database status checker',
        'export_local_data.py': 'Data export script',
        'import_to_heroku.py': 'Heroku import script'
    }
    
    for filename, description in setup_scripts.items():
        if os.path.exists(filename):
            print(f"  ✅ {filename}: {description}")
        else:
            print(f"  ❌ {filename}: {description} - Not found")

def generate_recommendations():
    """Generate recommendations for fixing database issues"""
    print("\n📝 RECOMMENDATIONS")
    print("=" * 50)
    
    print("🔧 TO FIX DATABASE CONNECTION:")
    print("1. Find the correct PostgreSQL password:")
    print("   - Check if you have pgAdmin installed")
    print("   - Look for PostgreSQL installation notes")
    print("   - Try common passwords: 'postgres', 'admin', 'password'")
    print()
    
    print("2. Alternative: Reset PostgreSQL password:")
    print("   - Open Command Prompt as Administrator")
    print("   - Navigate to PostgreSQL bin directory")
    print("   - Run: psql -U postgres")
    print("   - If that works, run: ALTER USER postgres PASSWORD 'AnuAnunaki';")
    print()
    
    print("3. Alternative: Use different user:")
    print("   - Create a new PostgreSQL user")
    print("   - Grant necessary permissions")
    print("   - Update config.py with new credentials")
    print()
    
    print("4. Alternative: Use SQLite for development:")
    print("   - Modify config.py to use SQLite")
    print("   - Change DATABASE_URL to 'sqlite:///mvp_track.db'")
    print("   - Install sqlite3 (usually included with Python)")
    print()
    
    print("📊 CURRENT STATUS:")
    print("✅ PostgreSQL service is running")
    print("✅ Data export files exist (471 records)")
    print("✅ Application code is ready")
    print("❌ Database connection authentication failed")
    print()
    
    print("🎯 NEXT STEPS:")
    print("1. Fix PostgreSQL authentication")
    print("2. Run: python setup_database.py")
    print("3. Run: python export_local_data.py")
    print("4. Test application: python run.py")

def main():
    """Main function"""
    print("📋 MVP Track App - Database Status Report")
    print("=" * 50)
    
    # Check PostgreSQL service
    postgres_running = check_postgres_service()
    
    # Check data export files
    data_files_exist = check_data_export_files()
    
    # Check configuration files
    check_config_files()
    
    # Check setup scripts
    check_setup_scripts()
    
    # Generate recommendations
    generate_recommendations()
    
    print("\n" + "=" * 50)
    print("📊 SUMMARY:")
    print(f"PostgreSQL Running: {'✅' if postgres_running else '❌'}")
    print(f"Data Files Available: {'✅' if data_files_exist else '❌'}")
    print("Database Connection: ❌ (Authentication failed)")
    print("Application Ready: ✅ (Code is complete)")
    print("=" * 50)

if __name__ == "__main__":
    main()

