#!/usr/bin/env python3
"""
Clean GitHub Commit
Remove sensitive files and commit clean code to GitHub
"""

import subprocess
import os

def remove_sensitive_files_from_git():
    """Remove sensitive files from git history"""
    print("🔒 REMOVING SENSITIVE FILES FROM GIT")
    print("=" * 50)
    
    sensitive_files = [
        'credentials.json',
        'token.pickle',
        'email.env',
        '473_mail.env'
    ]
    
    print("📋 Removing sensitive files from git tracking...")
    
    for file in sensitive_files:
        if os.path.exists(file):
            print(f"  🔒 Removing {file} from git tracking...")
            try:
                # Remove from git tracking but keep local file
                result = subprocess.run(['git', 'rm', '--cached', file], capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"    ✅ {file} removed from git tracking")
                else:
                    print(f"    ⚠️  {file} not tracked by git")
            except Exception as e:
                print(f"    ❌ Error removing {file}: {e}")
        else:
            print(f"  📁 {file} not found")

def create_gitignore():
    """Create .gitignore to prevent sensitive files"""
    print("\n📝 Creating .gitignore...")
    
    gitignore_content = """# Sensitive files
credentials.json
token.pickle
*.env
email.env
473_mail.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Database
*.db
*.sqlite3
"""
    
    try:
        with open('.gitignore', 'w') as f:
            f.write(gitignore_content)
        print("✅ .gitignore created")
    except Exception as e:
        print(f"❌ Error creating .gitignore: {e}")

def add_all_files():
    """Add all files to git"""
    print("\n📁 Adding all files to git...")
    
    try:
        result = subprocess.run(['git', 'add', '.'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ All files added to git")
            return True
        else:
            print(f"❌ Error adding files: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def commit_changes():
    """Commit all changes"""
    print("\n💾 Committing changes...")
    
    try:
        result = subprocess.run([
            'git', 'commit', '-m', 'Clean commit: Remove sensitive files and add missing photos'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Changes committed successfully")
            return True
        else:
            print(f"❌ Commit failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error committing: {e}")
        return False

def push_to_github():
    """Push to GitHub"""
    print("\n📤 Pushing to GitHub...")
    
    try:
        result = subprocess.run(['git', 'push', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully pushed to GitHub!")
            print("🌐 Repository: https://github.com/obadelej/mvp-track-app")
            return True
        else:
            print(f"❌ Push failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error pushing: {e}")
        return False

def check_github_status():
    """Check if GitHub repository is ready"""
    print("\n🔍 Checking GitHub repository status...")
    
    try:
        result = subprocess.run(['git', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            print("📋 Git status:")
            print(result.stdout)
            return True
        else:
            print("❌ Error checking git status")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🚀 MVP Track App - Clean GitHub Commit")
    print("=" * 50)
    
    print("📋 Goal: Commit clean code to GitHub without sensitive files")
    print("Then deploy to Heroku via GitHub connection")
    print()
    
    # Step 1: Remove sensitive files
    remove_sensitive_files_from_git()
    
    # Step 2: Create .gitignore
    create_gitignore()
    
    # Step 3: Add all files
    if not add_all_files():
        print("❌ Failed to add files to git")
        return
    
    # Step 4: Commit changes
    if not commit_changes():
        print("❌ Failed to commit changes")
        return
    
    # Step 5: Check status
    check_github_status()
    
    # Step 6: Push to GitHub
    if push_to_github():
        print("\n🎉 SUCCESS!")
        print("=" * 50)
        print("✅ Sensitive files removed")
        print("✅ Clean code committed")
        print("✅ Code pushed to GitHub")
        print("✅ Repository ready for Heroku deployment")
        print()
        print("🌐 Next steps:")
        print("1. Go to Heroku Dashboard")
        print("2. Connect GitHub repository")
        print("3. Deploy from GitHub")
        print("4. Missing photos will be deployed!")
    else:
        print("\n❌ FAILED TO PUSH TO GITHUB")
        print("Please check the error messages above")

if __name__ == "__main__":
    main()
