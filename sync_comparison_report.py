#!/usr/bin/env python3
"""
Comprehensive sync comparison report for local vs remote MVP Track App
"""

import os
import sys
import json
import requests
from datetime import datetime
from collections import defaultdict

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

def get_remote_data_counts():
    """Get record counts from remote app by scraping the homepage"""
    print("\n🌐 Analyzing Remote Data...")
    
    remote_counts = {}
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    
    try:
        # Get the homepage to extract stats
        response = requests.get(remote_url, timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Extract stats from the homepage HTML
            # Look for stats in the HTML content
            import re
            
            # Find stats section
            stats_pattern = r'<div class="stats-number">(\d+)</div>\s*<div class="stats-label">([^<]+)</div>'
            matches = re.findall(stats_pattern, content)
            
            for number, label in matches:
                if 'Athletes' in label:
                    remote_counts['athletes'] = int(number)
                elif 'Events' in label:
                    remote_counts['events'] = int(number)
                elif 'Meets' in label:
                    remote_counts['meets'] = int(number)
                elif 'Performances' in label:
                    remote_counts['performances'] = int(number)
            
            print(f"  ✅ Remote app accessible at {remote_url}")
            print(f"  📊 Found stats: {remote_counts}")
            
        else:
            print(f"  ❌ Remote app returned status code: {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Error accessing remote app: {e}")
    
    return remote_counts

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
    
    all_tables = set(local_counts.keys()) | set(remote_counts.keys())
    
    for table in all_tables:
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
        
        if local_count == 0 and remote_count > 0:
            comparison_results['missing_local'].append((table, remote_count))
        if remote_count == 0 and local_count > 0:
            comparison_results['missing_remote'].append((table, local_count))
    
    return comparison_results

def check_code_sync():
    """Check if local code is synced with remote"""
    print("\n💻 Checking Code Synchronization...")
    
    # Check git status
    try:
        import subprocess
        result = subprocess.run(['git', 'status', '--porcelain'], 
                              capture_output=True, text=True, cwd='.')
        
        if result.returncode == 0:
            changes = result.stdout.strip().split('\n') if result.stdout.strip() else []
            
            if not changes or all(change.startswith('??') for change in changes):
                print("  ✅ Code appears to be synced (no uncommitted changes)")
                return True
            else:
                print("  ⚠️  Local code has uncommitted changes:")
                for change in changes:
                    if not change.startswith('??'):  # Ignore untracked files
                        print(f"    - {change}")
                return False
        else:
            print("  ❌ Could not check git status")
            return False
            
    except Exception as e:
        print(f"  ❌ Error checking git status: {e}")
        return False

def generate_report(local_counts, remote_counts, data_comparison, code_synced):
    """Generate comprehensive sync report"""
    print("\n" + "="*60)
    print("📋 COMPREHENSIVE SYNC STATUS REPORT")
    print("="*60)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Code Sync Status
    print("💻 CODE SYNCHRONIZATION STATUS:")
    if code_synced:
        print("  ✅ LOCAL CODE IS SYNCED WITH REMOTE")
    else:
        print("  ⚠️  LOCAL CODE HAS UNCOMMITTED CHANGES")
    print()
    
    # Data Summary
    print("📊 DATA SUMMARY:")
    print(f"  Local Database: {sum(local_counts.values())} total records")
    print(f"  Remote Database: {sum(remote_counts.values())} total records")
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
    
    if data_comparison['missing_local']:
        print("  ❌ MISSING IN LOCAL:")
        for table, remote_count in data_comparison['missing_local']:
            print(f"    - {table}: {remote_count} records in remote only")
        print()
    
    if data_comparison['missing_remote']:
        print("  ❌ MISSING IN REMOTE:")
        for table, local_count in data_comparison['missing_remote']:
            print(f"    - {table}: {local_count} records in local only")
        print()
    
    # Overall Status
    print("🎯 OVERALL SYNC STATUS:")
    total_synced = len(data_comparison['synced'])
    total_tables = len(set(local_counts.keys()) | set(remote_counts.keys()))
    
    if total_synced == total_tables and code_synced:
        print("  🎉 FULLY SYNCHRONIZED - Both code and data are in sync!")
    elif total_synced == total_tables:
        print("  📊 DATA SYNCHRONIZED - Code needs attention")
    elif code_synced:
        print("  💻 CODE SYNCHRONIZED - Data needs attention")
    else:
        print("  ⚠️  PARTIAL SYNC - Both code and data need attention")
    
    print()
    print("📝 RECOMMENDATIONS:")
    
    if not code_synced:
        print("  1. Commit and push local code changes to sync with remote")
    
    if data_comparison['local_ahead']:
        print("  2. Consider pushing local data changes to remote")
    
    if data_comparison['remote_ahead']:
        print("  3. Consider pulling remote data changes to local")
    
    if data_comparison['missing_local'] or data_comparison['missing_remote']:
        print("  4. Investigate missing data in either environment")
    
    print("\n" + "="*60)

def main():
    """Main function to run the sync comparison"""
    print("🔍 MVP Track App - Sync Comparison Report")
    print("="*50)
    
    # Get local data counts
    local_counts = get_local_data_counts()
    
    # Get remote data counts
    remote_counts = get_remote_data_counts()
    
    # Compare data synchronization
    data_comparison = compare_data_sync(local_counts, remote_counts)
    
    # Check code synchronization
    code_synced = check_code_sync()
    
    # Generate comprehensive report
    generate_report(local_counts, remote_counts, data_comparison, code_synced)

if __name__ == "__main__":
    main()
