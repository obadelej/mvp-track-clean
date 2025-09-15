#!/usr/bin/env python3
"""
Script to download remote data files from Heroku
"""

import subprocess
import os
import json

def download_remote_file(table_name):
    """Download a specific table's data from Heroku"""
    print(f"📥 Downloading {table_name} data from Heroku...")
    
    try:
        # Run the get_remote_data.py script on Heroku
        cmd = f'heroku run "python get_remote_data.py {table_name}" --app mvp473'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            # Parse the JSON output
            data = json.loads(result.stdout.strip())
            
            # Create data_export directory if it doesn't exist
            os.makedirs('data_export', exist_ok=True)
            
            # Save to local file
            filename = f'data_export/{table_name}.json'
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            print(f"✅ Downloaded {len(data)} records to {filename}")
            return len(data)
        else:
            print(f"❌ Error downloading {table_name}: {result.stderr}")
            return 0
            
    except Exception as e:
        print(f"❌ Error downloading {table_name}: {e}")
        return 0

def main():
    print("📥 MVP Track App - Remote Data Download")
    print("=" * 50)
    
    # List of tables to download
    tables = [
        'users',
        'categories', 
        'events',
        'teams',
        'athletes',
        'meets',
        'calendar',
        'performances',
        'athlete_events',
        'athlete_bios',
        'athlete_pbs',
        'coaches',
        'management',
        'news'
    ]
    
    total_downloaded = 0
    
    for table in tables:
        downloaded = download_remote_file(table)
        total_downloaded += downloaded
    
    print(f"\n🎉 Download completed!")
    print(f"Total records downloaded: {total_downloaded}")
    print(f"Data saved to 'data_export' directory")

if __name__ == "__main__":
    main()
