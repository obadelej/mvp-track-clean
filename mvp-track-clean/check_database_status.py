#!/usr/bin/env python3
"""
Script to check database status and help with setup
"""

import os
import sys
import psycopg2
from psycopg2 import sql

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_postgres_connection():
    """Test different PostgreSQL connection methods"""
    print("🔍 Testing PostgreSQL Connection Methods")
    print("=" * 50)
    
    # Test different connection methods
    connection_methods = [
        {"host": "localhost", "user": "postgres", "password": "AnuAnunaki"},
        {"host": "localhost", "user": "postgres", "password": "postgres"},
        {"host": "localhost", "user": "postgres", "password": ""},
        {"host": "localhost", "user": "postgres"},
        {"host": "127.0.0.1", "user": "postgres", "password": "AnuAnunaki"},
        {"host": "127.0.0.1", "user": "postgres", "password": "postgres"},
    ]
    
    successful_connection = None
    
    for i, method in enumerate(connection_methods, 1):
        try:
            print(f"Method {i}: {method}")
            conn = psycopg2.connect(**method)
            print(f"  ✅ SUCCESS!")
            successful_connection = method
            conn.close()
            break
        except psycopg2.OperationalError as e:
            print(f"  ❌ Failed: {e}")
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    return successful_connection

def check_database_exists(connection_params):
    """Check if the mvp_track_db database exists"""
    print(f"\n🗄️ Checking if 'mvp_track_db' database exists...")
    
    try:
        # Connect to PostgreSQL server (not specific database)
        conn = psycopg2.connect(**connection_params)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'mvp_track_db'")
        exists = cursor.fetchone()
        
        if exists:
            print("  ✅ Database 'mvp_track_db' exists!")
            return True
        else:
            print("  ❌ Database 'mvp_track_db' does not exist!")
            return False
            
    except Exception as e:
        print(f"  ❌ Error checking database: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def create_database(connection_params):
    """Create the mvp_track_db database"""
    print(f"\n🏗️ Creating 'mvp_track_db' database...")
    
    try:
        # Connect to PostgreSQL server (not specific database)
        conn = psycopg2.connect(**connection_params)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE mvp_track_db")
        print("  ✅ Database 'mvp_track_db' created successfully!")
        return True
        
    except psycopg2.errors.DuplicateDatabase:
        print("  ⚠️ Database 'mvp_track_db' already exists!")
        return True
    except Exception as e:
        print(f"  ❌ Error creating database: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def test_database_connection(connection_params):
    """Test connection to the specific database"""
    print(f"\n🔗 Testing connection to 'mvp_track_db' database...")
    
    try:
        # Add database name to connection params
        db_params = connection_params.copy()
        db_params['database'] = 'mvp_track_db'
        
        conn = psycopg2.connect(**db_params)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT version()")
        version = cursor.fetchone()[0]
        print(f"  ✅ Connected to database successfully!")
        print(f"  📊 PostgreSQL version: {version}")
        
        # Check if tables exist
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"  📋 Found {len(tables)} tables:")
            for table in tables:
                print(f"    - {table[0]}")
        else:
            print("  ⚠️ No tables found in database")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error connecting to database: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def create_env_file(connection_params):
    """Create .env file with correct database URL"""
    print(f"\n📝 Creating .env file...")
    
    # Create database URL
    password = connection_params.get('password', '')
    if password:
        database_url = f"postgresql://postgres:{password}@localhost:5432/mvp_track_db"
    else:
        database_url = f"postgresql://postgres@localhost:5432/mvp_track_db"
    
    env_content = f"""# Environment variables for MVP Track App
SECRET_KEY=760c9dcf2032bccba857a5416c2c0427ec245e7a98522b2b0fc9d793cde9fcbc
DATABASE_URL={database_url}
FLASK_ENV=development
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print(f"  ✅ .env file created successfully!")
        print(f"  📊 DATABASE_URL: {database_url}")
        return True
    except Exception as e:
        print(f"  ❌ Error creating .env file: {e}")
        return False

def main():
    """Main function"""
    print("🔍 MVP Track App - Database Status Check")
    print("=" * 50)
    
    # Test PostgreSQL connection
    connection_params = test_postgres_connection()
    
    if not connection_params:
        print("\n❌ Could not establish PostgreSQL connection!")
        print("\n📝 TROUBLESHOOTING STEPS:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check if the postgres user password is correct")
        print("3. Try connecting with pgAdmin or psql command line")
        print("4. Check PostgreSQL configuration files")
        return
    
    print(f"\n✅ Found working connection: {connection_params}")
    
    # Check if database exists
    db_exists = check_database_exists(connection_params)
    
    if not db_exists:
        # Create database
        if create_database(connection_params):
            db_exists = True
    
    if db_exists:
        # Test database connection
        if test_database_connection(connection_params):
            # Create .env file
            create_env_file(connection_params)
            
            print(f"\n🎉 DATABASE SETUP COMPLETE!")
            print("You can now run the application with:")
            print("python run.py")
        else:
            print(f"\n⚠️ Database exists but connection failed")
    else:
        print(f"\n❌ Could not create database")

if __name__ == "__main__":
    main()

