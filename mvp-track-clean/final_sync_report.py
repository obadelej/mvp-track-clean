#!/usr/bin/env python3
"""
Final comprehensive sync comparison report for local vs remote MVP Track App
"""

import os
import sys
import json
import requests
from datetime import datetime
import re

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def get_local_data_counts():
    """Get record counts from local data export files"""
    print("📊 Analyzing Local Data...")
    
    local_counts = {}
    data_export_dir = 'data_export'
    
    if not os.path.exists(data_export_dir):
        print("❌ No local data export directory found")
        return local_counts
    
    # List of expected data files
    data_files = [
        'users.json', 'athletes.json', 'events.json', 'teams.json', 
        'meets.json', 'calendar.json', 'performances.json', 
        'athlete_events.json', 'athlete_bios.json', 'athlete_pbs.json',
        'coaches.json', 'management.json', 'news.json', 'categories.json'
    ]
    
    for filename in data_files:
        filepath = os.path.join(data_export_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    table_name = filename.replace('.json', '')
                    local_counts[table_name] = len(data)
                    print(f"  ✅ {table_name}: {len(data)} records")
            except Exception as e:
                print(f"  ❌ Error reading {filename}: {e}")
                local_counts[filename.replace('.json', '')] = 0
        else:
            print(f"  ⚠️  {filename}: File not found")
            local_counts[filename.replace('.json', '')] = 0
    
    return local_counts

def get_remote_data_from_html():
    """Extract data counts from remote app HTML"""
    print("\n🌐 Analyzing Remote Data from HTML...")
    
    remote_counts = {}
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    try:
        response = requests.get(remote_url, timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Extract stats from HTML using regex
            # Look for the stats section pattern
            stats_pattern = r'<div class="stats-number">(\d+)</div>\s*<div class="stats-label">([^<]+)</div>'
            matches = re.findall(stats_pattern, content)
            
            for number, label in matches:
                number = int(number)
                if 'Athletes' in label:
                    remote_counts['athletes'] = number
                elif 'Events' in label:
                    remote_counts['events'] = number
                elif 'Meets' in label:
                    remote_counts['meets'] = number
                elif 'Performances' in label:
                    remote_counts['performances'] = number
            
            print(f"  ✅ Remote app accessible at {remote_url}")
            print(f"  📊 Extracted stats from HTML:")
            for key, value in remote_counts.items():
                print(f"    - {key}: {value}")
            
        else:
            print(f"  ❌ Remote app returned status code: {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Error accessing remote app: {e}")
    
    return remote_counts

def check_git_sync():
    """Check git synchronization status"""
    print("\n💻 Checking Git Synchronization...")
    
    try:
        import subprocess
        
        # Check if we're on the same commit as remote
        result = subprocess.run(['git', 'rev-parse', 'HEAD'], 
                              capture_output=True, text=True, cwd='.')
        local_commit = result.stdout.strip() if result.returncode == 0 else None
        
        result = subprocess.run(['git', 'rev-parse', 'heroku/main'], 
                              capture_output=True, text=True, cwd='.')
        remote_commit = result.stdout.strip() if result.returncode == 0 else None
        
        if local_commit and remote_commit:
            if local_commit == remote_commit:
                print("  ✅ Code is synchronized (same commit as heroku/main)")
                return True
            else:
                print("  ⚠️  Code is not synchronized")
                print(f"    Local commit:  {local_commit[:8]}")
                print(f"    Remote commit: {remote_commit[:8]}")
                return False
        else:
            print("  ❌ Could not determine git sync status")
            return False
            
    except Exception as e:
        print(f"  ❌ Error checking git sync: {e}")
        return False

def compare_data_sync(local_counts, remote_counts):
    """Compare local and remote data counts"""
    print("\n🔄 Comparing Data Synchronization...")
    
    comparison_results = {
        'synced': [],
        'local_ahead': [],
        'remote_ahead': [],
        'missing_local': [],
        'missing_remote': []
    }
    
    # Only compare tables that we have data for
    comparable_tables = ['athletes', 'events', 'meets', 'performances']
    
    for table in comparable_tables:
        local_count = local_counts.get(table, 0)
        remote_count = remote_counts.get(table, 0)
        
        if local_count == remote_count:
            comparison_results['synced'].append((table, local_count))
            print(f"  ✅ {table}: SYNCED ({local_count} records)")
        elif local_count > remote_count:
            comparison_results['local_ahead'].append((table, local_count, remote_count))
            print(f"  📈 {table}: LOCAL AHEAD (Local: {local_count}, Remote: {remote_count})")
        elif remote_count > local_count:
            comparison_results['remote_ahead'].append((table, local_count, remote_count))
            print(f"  📉 {table}: REMOTE AHEAD (Local: {local_count}, Remote: {remote_count})")
    
    return comparison_results

def generate_final_report(local_counts, remote_counts, data_comparison, code_synced):
    """Generate final comprehensive sync report"""
    print("\n" + "="*70)
    print("📋 FINAL COMPREHENSIVE SYNC STATUS REPORT")
    print("="*70)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Local App: PostgreSQL Database")
    print(f"Remote App: https://mvp473-f34cf7f12d18.herokuapp.com")
    print()
    
    # Code Sync Status
    print("💻 CODE SYNCHRONIZATION STATUS:")
    if code_synced:
        print("  ✅ LOCAL CODE IS FULLY SYNCHRONIZED WITH REMOTE")
        print("  📝 Both local and remote are on the same git commit")
    else:
        print("  ⚠️  LOCAL CODE IS NOT SYNCHRONIZED WITH REMOTE")
        print("  📝 Local and remote are on different git commits")
    print()
    
    # Data Summary
    print("📊 DATA SUMMARY:")
    local_total = sum(local_counts.values())
    remote_total = sum(remote_counts.values())
    print(f"  Local Database: {local_total} total records across {len(local_counts)} tables")
    print(f"  Remote Database: {remote_total} total records across {len(remote_counts)} tables")
    print()
    
    # Detailed Data Comparison
    print("🔄 DETAILED DATA COMPARISON:")
    
    if data_comparison['synced']:
        print("  ✅ SYNCHRONIZED TABLES:")
        for table, count in data_comparison['synced']:
            print(f"    - {table}: {count} records")
        print()
    
    if data_comparison['local_ahead']:
        print("  📈 LOCAL AHEAD (Local has more data):")
        for table, local_count, remote_count in data_comparison['local_ahead']:
            print(f"    - {table}: Local {local_count} vs Remote {remote_count}")
        print()
    
    if data_comparison['remote_ahead']:
        print("  📉 REMOTE AHEAD (Remote has more data):")
        for table, local_count, remote_count in data_comparison['remote_ahead']:
            print(f"    - {table}: Local {local_count} vs Remote {remote_count}")
        print()
    
    # Local-only tables
    local_only_tables = set(local_counts.keys()) - set(remote_counts.keys())
    if local_only_tables:
        print("  📋 LOCAL-ONLY TABLES (not visible on remote homepage):")
        for table in local_only_tables:
            print(f"    - {table}: {local_counts[table]} records")
        print()
    
    # Overall Status
    print("🎯 OVERALL SYNC STATUS:")
    
    if code_synced and len(data_comparison['synced']) == len(remote_counts):
        print("  🎉 FULLY SYNCHRONIZED!")
        print("  ✅ Code is synchronized")
        print("  ✅ All visible data is synchronized")
    elif code_synced:
        print("  📊 CODE SYNCHRONIZED, DATA PARTIALLY SYNCED")
        print("  ✅ Code is synchronized")
        print("  ⚠️  Some data differences detected")
    elif len(data_comparison['synced']) == len(remote_counts):
        print("  📊 DATA SYNCHRONIZED, CODE NEEDS ATTENTION")
        print("  ⚠️  Code synchronization needed")
        print("  ✅ All visible data is synchronized")
    else:
        print("  ⚠️  PARTIAL SYNC - Both code and data need attention")
        print("  ⚠️  Code synchronization needed")
        print("  ⚠️  Data synchronization needed")
    
    print()
    print("📝 RECOMMENDATIONS:")
    
    if not code_synced:
        print("  1. 🔄 SYNC CODE: Commit and push local changes to remote")
        print("     git add . && git commit -m 'Sync local changes' && git push heroku main")
    
    if data_comparison['local_ahead']:
        print("  2. 📤 SYNC DATA: Push local data to remote")
        print("     Consider running: python export_local_data.py")
        print("     Then: heroku run python import_to_heroku.py")
    
    if data_comparison['remote_ahead']:
        print("  3. 📥 SYNC DATA: Pull remote data to local")
        print("     Consider running: python download_remote_data.py")
    
    if local_only_tables:
        print("  4. 🔍 INVESTIGATE: Some tables only exist locally")
        print("     These may be new features not yet deployed to remote")
    
    print()
    print("🔗 USEFUL COMMANDS:")
    print("  • Check remote app: https://mvp473-f34cf7f12d18.herokuapp.com")
    print("  • View git status: git status")
    print("  • Check remote logs: heroku logs --tail --app mvp473")
    print("  • Deploy to remote: git push heroku main")
    
    print("\n" + "="*70)

def main():
    """Main function to run the final sync comparison"""
    print("🔍 MVP Track App - Final Sync Comparison Report")
    print("="*50)
    
    # Get local data counts
    local_counts = get_local_data_counts()
    
    # Get remote data counts from HTML
    remote_counts = get_remote_data_from_html()
    
    # Check git synchronization
    code_synced = check_git_sync()
    
    # Compare data synchronization
    data_comparison = compare_data_sync(local_counts, remote_counts)
    
    # Generate final comprehensive report
    generate_final_report(local_counts, remote_counts, data_comparison, code_synced)

if __name__ == "__main__":
    main()
