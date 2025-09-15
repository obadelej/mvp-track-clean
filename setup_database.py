import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timezone
import os
from werkzeug.security import generate_password_hash

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'mvp_track_db',
    'user': 'postgres',
    'password': 'AnuAnunaki'
}

def create_database():
    """Create the database and tables"""
    # Connect to PostgreSQL server
    
    conn = psycopg2.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password']
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Create database if it doesn't exist
    cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'mvp_track_db'")
    exists = cursor.fetchone()
    if not exists:
        cursor.execute('CREATE DATABASE mvp_track_db')
        print("Database 'mvp_track_db' created successfully")
    
    cursor.close()
    conn.close()

def create_tables():
    """Create all tables in the database"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Drop existing tables if they exist (in reverse order of dependencies)
    drop_commands = [
        "DROP TABLE IF EXISTS athlete_pbs CASCADE",
        "DROP TABLE IF EXISTS athlete_bio CASCADE", 
        "DROP TABLE IF EXISTS athlete_events CASCADE",
        "DROP TABLE IF EXISTS performances CASCADE",
        "DROP TABLE IF EXISTS meets CASCADE",
        "DROP TABLE IF EXISTS teams CASCADE",
        "DROP TABLE IF EXISTS events CASCADE",
        "DROP TABLE IF EXISTS users CASCADE",
        "DROP TABLE IF EXISTS athletes CASCADE",
        "DROP TABLE IF EXISTS categories CASCADE"
    ]
    
    for command in drop_commands:
        cursor.execute(command)
    
    # Read SQL file
    with open('c:/mvp_data/mvp_data.sql', 'r') as file:
        sql_commands = file.read()
    
    # Execute SQL commands
    cursor.execute(sql_commands)
    conn.commit()
    print("Tables created successfully")
    
    cursor.close()
    conn.close()

def populate_athletes():
    """Populate athletes table from Excel file"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read Excel file
    df = pd.read_excel('c:/mvp_data/database_data/athletes.xlsx')
    
    for _, row in df.iterrows():
        # Convert date format
        birth_date = None
        if pd.notna(row['birth_date']):
            try:
                birth_date = pd.to_datetime(row['birth_date']).strftime('%Y-%m-%d')
            except:
                pass
        
        cursor.execute("""
            INSERT INTO athletes (first_name, last_name, birth_date, phone, email, "Address", gender)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            row['first_name'],
            row['last_name'],
            birth_date,
            None,  # phone
            None,  # email
            None,  # address
            row.get('gender', None)  # gender
        ))
    
    conn.commit()
    print(f"Inserted {len(df)} athletes")
    
    cursor.close()
    conn.close()

def populate_teams():
    """Populate teams table from Excel file"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read Excel file
    df = pd.read_excel('c:/mvp_data/database_data/teams.xlsx')
    
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO teams (team_name, team_code, team_base)
            VALUES (%s, %s, %s)
        """, (
            row['team_name'],
            row['team_code'],
            None  # team_base
        ))
    
    conn.commit()
    print(f"Inserted {len(df)} teams")
    
    cursor.close()
    conn.close()

def populate_events():
    """Populate events table from Excel file"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read Excel file
    df = pd.read_excel('c:/mvp_data/database_data/events.xlsx')
    
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO events (event_name, event_code, event_group)
            VALUES (%s, %s, %s)
        """, (
            None,  # event_name
            row['event_code'],
            None   # event_group
        ))
    
    conn.commit()
    print(f"Inserted {len(df)} events")
    
    cursor.close()
    conn.close()

def populate_meets():
    """Populate meets table from Excel file"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read Excel file
    df = pd.read_excel('c:/mvp_data/database_data/meets.xlsx')
    
    for _, row in df.iterrows():
        # Convert date format
        start_date = None
        end_date = None
        if pd.notna(row['start_date']):
            try:
                start_date = pd.to_datetime(row['start_date']).strftime('%Y-%m-%d')
            except:
                pass
        if pd.notna(row['end_date']):
            try:
                end_date = pd.to_datetime(row['end_date']).strftime('%Y-%m-%d')
            except:
                pass
        
        cursor.execute("""
            INSERT INTO meets (meet_name, meet_code, start_date, end_date, facility, location)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            row['meet_name'],
            None,  # meet_code
            start_date,
            end_date,
            None,  # facility
            None   # location
        ))
    
    conn.commit()
    print(f"Inserted {len(df)} meets")
    
    cursor.close()
    conn.close()

def populate_performances():
    """Populate performances table from Excel file"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Read Excel file
    df = pd.read_excel('c:/mvp_data/database_data/performances.xlsx')
    
    for _, row in df.iterrows():
        # Get athlete ID
        cursor.execute("SELECT id FROM athletes WHERE first_name = %s AND last_name = %s", 
                      (row['first_name'], row['last_name']))
        athlete_result = cursor.fetchone()
        athlete_id = athlete_result[0] if athlete_result else None
        
        # Get event ID
        cursor.execute("SELECT id FROM events WHERE event_code = %s", (row['event_code'],))
        event_result = cursor.fetchone()
        event_id = event_result[0] if event_result else None
        
        # Get team ID
        cursor.execute("SELECT id FROM teams WHERE team_name = %s", (row['team_name'],))
        team_result = cursor.fetchone()
        team_id = team_result[0] if team_result else None
        
        # Get meet ID
        cursor.execute("SELECT id FROM meets WHERE meet_name = %s", (row['meet_name'],))
        meet_result = cursor.fetchone()
        meet_id = meet_result[0] if meet_result else None
        
        # Convert date format
        date_done = None
        if pd.notna(row['date_done']):
            try:
                date_done = pd.to_datetime(row['date_done']).strftime('%Y-%m-%d')
            except:
                pass
        
        # Convert mark to float
        mark = None
        if pd.notna(row['mark']):
            try:
                mark_str = str(row['mark']).replace('m', '')  # Remove 'm' suffix
                mark = float(mark_str)
            except:
                pass
        
        # Convert wind to float, handle non-numeric values
        wind = None
        if pd.notna(row['wind']):
            try:
                wind_str = str(row['wind'])
                if wind_str.upper() not in ['NWI', 'NW', 'N/A', '']:  # Skip non-numeric wind values
                    wind = float(wind_str)
            except:
                pass
        
        cursor.execute("""
            INSERT INTO performances (athlete_id, event_id, meet_id, team_id, mark, wind, date_done)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            athlete_id,
            event_id,
            meet_id,
            team_id,
            mark,
            wind,
            date_done
        ))
    
    conn.commit()
    print(f"Inserted {len(df)} performances")
    
    cursor.close()
    conn.close()

def create_default_users():
    """Create default users for testing"""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # Create admin user
    admin_password = generate_password_hash('admin123')
    cursor.execute("""
        INSERT INTO users (username, password, role, created_at)
        VALUES (%s, %s, %s, %s)
    """, ('admin', admin_password, 'admin', datetime.now(timezone.utc)))
    
    # Create athlete user
    athlete_password = generate_password_hash('athlete123')
    cursor.execute("""
        INSERT INTO users (username, password, role, created_at)
        VALUES (%s, %s, %s, %s)
    """, ('athlete', athlete_password, 'athlete', datetime.now(timezone.utc)))
    
    # Create guest user
    guest_password = generate_password_hash('guest123')
    cursor.execute("""
        INSERT INTO users (username, password, role, created_at)
        VALUES (%s, %s, %s, %s)
    """, ('guest', guest_password, 'guest', datetime.now(timezone.utc)))
    
    conn.commit()
    print("Default users created:")
    print("- admin/admin123")
    print("- athlete/athlete123")
    print("- guest/guest123")
    
    cursor.close()
    conn.close()

def main():
    """Main function to set up the database"""
    print("Setting up 473 MVP Track and Field Club database...")
    
    try:
        # Create database
        create_database()
        
        # Create tables
        create_tables()
        
        # Populate tables with data
        populate_athletes()
        populate_teams()
        populate_events()
        populate_meets()
        populate_performances()
        
        # Create default users
        create_default_users()
        
        print("\nDatabase setup completed successfully!")
        print("\nYou can now run the Flask application with:")
        print("python app.py")
        
    except Exception as e:
        print(f"Error setting up database: {e}")

if __name__ == "__main__":
    main()
