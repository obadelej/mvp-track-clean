#!/usr/bin/env python3
"""
Troubleshooting script for MVP Track App
Run this to identify common issues preventing the app from starting
"""

import os
import sys
import importlib

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    else:
        print("✅ Python version is compatible")
        return True

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        'flask',
        'flask_sqlalchemy', 
        'flask_login',
        'psycopg2',
        'pandas',
        'openpyxl',
        'werkzeug',
        'jinja2',
        'gunicorn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies are installed")
        return True

def check_database_connection():
    """Check if database connection works"""
    print("\n🗄️ Checking database connection...")
    
    try:
        import psycopg2
        
        # Try to connect to database
        conn = psycopg2.connect(
            host='localhost',
            database='mvp_track_db',
            user='postgres',
            password='AnuAnunaki'
        )
        conn.close()
        print("✅ Database connection successful")
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Database connection failed: {e}")
        print("Make sure PostgreSQL is running and database exists")
        return False
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_environment():
    """Check environment variables and configuration"""
    print("\n⚙️ Checking environment...")
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment is active")
    else:
        print("⚠️ Virtual environment not detected")
    
    # Check for .env file
    if os.path.exists('.env'):
        print("✅ .env file exists")
    else:
        print("⚠️ .env file not found (optional)")
    
    # Check if we're in the right directory
    if os.path.exists('app.py'):
        print("✅ app.py found in current directory")
    else:
        print("❌ app.py not found - make sure you're in the project directory")
        return False
    
    return True

def check_file_permissions():
    """Check if files are accessible"""
    print("\n📁 Checking file permissions...")
    
    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        'templates/base.html',
        'static/css/custom.css'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - NOT FOUND")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    else:
        print("✅ All required files found")
        return True

def test_app_import():
    """Test if the app can be imported"""
    print("\n🚀 Testing app import...")
    
    try:
        # Add current directory to Python path
        sys.path.insert(0, os.getcwd())
        
        # Try to import app
        from app import app, db
        
        print("✅ App imported successfully")
        
        # Test database models
        with app.app_context():
            db.create_all()
            print("✅ Database models created successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ App error: {e}")
        return False

def main():
    """Run all checks"""
    print("🔍 MVP Track App Troubleshooting")
    print("=" * 40)
    
    checks = [
        check_python_version,
        check_dependencies,
        check_environment,
        check_file_permissions,
        check_database_connection,
        test_app_import
    ]
    
    results = []
    for check in checks:
        try:
            result = check()
            results.append(result)
        except Exception as e:
            print(f"❌ Check failed with error: {e}")
            results.append(False)
    
    print("\n" + "=" * 40)
    print("📊 SUMMARY")
    print("=" * 40)
    
    if all(results):
        print("🎉 All checks passed! Your app should start successfully.")
        print("\nTo start the app, run:")
        print("python app.py")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("1. Install missing packages: pip install -r requirements.txt")
        print("2. Start PostgreSQL service")
        print("3. Run database setup: python setup_database.py")
        print("4. Activate virtual environment: venv\\Scripts\\activate")

if __name__ == "__main__":
    main()
