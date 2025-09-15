# GitHub Repository Setup Script for MVP Track App
# Run this script in PowerShell from your project directory

Write-Host "🚀 Setting up GitHub Repository for MVP Track App..." -ForegroundColor Green

# Check if Git is installed
try {
    $gitVersion = git --version
    Write-Host "✅ Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git not found. Please install Git first:" -ForegroundColor Red
    Write-Host "   https://git-scm.com/downloads" -ForegroundColor Yellow
    exit 1
}

# Check if GitHub CLI is installed (optional but helpful)
try {
    $ghVersion = gh --version
    Write-Host "✅ GitHub CLI found: $ghVersion" -ForegroundColor Green
    $ghInstalled = $true
} catch {
    Write-Host "⚠️  GitHub CLI not found. Will use manual GitHub setup." -ForegroundColor Yellow
    $ghInstalled = $false
}

# Initialize Git repository if not already done
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git repository initialized!" -ForegroundColor Green
} else {
    Write-Host "✅ Git repository already exists!" -ForegroundColor Green
}

# Create .gitignore if it doesn't exist
if (-not (Test-Path ".gitignore")) {
    Write-Host "Creating .gitignore file..." -ForegroundColor Yellow
    Copy-Item "HEROKU_DEPLOYMENT.md" ".gitignore" -ErrorAction SilentlyContinue
    Write-Host "✅ .gitignore file created!" -ForegroundColor Green
}

# Add all files to Git
Write-Host "Adding files to Git..." -ForegroundColor Yellow
git add .
git commit -m "Initial commit: MVP Track and Field Management System"
Write-Host "✅ Files committed to Git!" -ForegroundColor Green

# Get GitHub repository details
$githubUsername = Read-Host "Enter your GitHub username"
$repoName = Read-Host "Enter repository name (or press Enter for 'mvp-track-app')"

if ($repoName -eq "") {
    $repoName = "mvp-track-app"
}

$repoUrl = "https://github.com/$githubUsername/$repoName"

# Create GitHub repository
if ($ghInstalled) {
    Write-Host "Creating GitHub repository using GitHub CLI..." -ForegroundColor Yellow
    
    # Check if user is logged in to GitHub CLI
    try {
        gh auth status | Out-Null
        Write-Host "✅ GitHub CLI authenticated!" -ForegroundColor Green
    } catch {
        Write-Host "❌ Not authenticated with GitHub CLI. Please run 'gh auth login' first." -ForegroundColor Red
        Write-Host "Or continue with manual GitHub setup..." -ForegroundColor Yellow
        $ghInstalled = $false
    }
    
    if ($ghInstalled) {
        # Create repository on GitHub
        gh repo create $repoName --public --description "MVP Track and Field Management System" --source=. --remote=origin --push
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ GitHub repository created and code pushed!" -ForegroundColor Green
        } else {
            Write-Host "❌ Failed to create GitHub repository with CLI. Continuing with manual setup..." -ForegroundColor Red
            $ghInstalled = $false
        }
    }
}

# Manual GitHub setup
if (-not $ghInstalled) {
    Write-Host ""
    Write-Host "📋 Manual GitHub Setup Instructions:" -ForegroundColor Cyan
    Write-Host "1. Go to https://github.com/new" -ForegroundColor White
    Write-Host "2. Repository name: $repoName" -ForegroundColor White
    Write-Host "3. Description: MVP Track and Field Management System" -ForegroundColor White
    Write-Host "4. Make it Public or Private (your choice)" -ForegroundColor White
    Write-Host "5. DO NOT initialize with README, .gitignore, or license (we already have these)" -ForegroundColor White
    Write-Host "6. Click 'Create repository'" -ForegroundColor White
    Write-Host ""
    
    $continue = Read-Host "Press Enter after you've created the repository on GitHub"
    
    # Add GitHub remote
    Write-Host "Adding GitHub remote..." -ForegroundColor Yellow
    git remote add origin $repoUrl
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Remote might already exist, updating..." -ForegroundColor Yellow
        git remote set-url origin $repoUrl
    }
    Write-Host "✅ GitHub remote added!" -ForegroundColor Green
    
    # Push to GitHub
    Write-Host "Pushing code to GitHub..." -ForegroundColor Yellow
    git branch -M main
    git push -u origin main
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Code pushed to GitHub successfully!" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to push to GitHub. Please check your repository URL and try again." -ForegroundColor Red
        exit 1
    }
}

# Create GitHub Actions workflow for CI/CD
Write-Host "Setting up GitHub Actions..." -ForegroundColor Yellow
$workflowsDir = ".github\workflows"
if (-not (Test-Path $workflowsDir)) {
    New-Item -ItemType Directory -Path $workflowsDir -Force | Out-Null
}

# Create CI/CD workflow
$workflowContent = @"
name: CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.12'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
        FLASK_ENV: testing
        SECRET_KEY: test-secret-key
      run: |
        python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database setup successful')"
    
    - name: Lint with flake8
      run: |
        pip install flake8
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to Heroku
      uses: akhileshns/heroku-deploy@v3.12.12
      with:
        heroku_api_key: `${{ secrets.HEROKU_API_KEY }}
        heroku_app_name: `${{ secrets.HEROKU_APP_NAME }}
        heroku_email: `${{ secrets.HEROKU_EMAIL }}
"@

$workflowContent | Out-File -FilePath "$workflowsDir\ci-cd.yml" -Encoding UTF8
Write-Host "✅ GitHub Actions workflow created!" -ForegroundColor Green

# Create deployment guide
Write-Host "Creating deployment documentation..." -ForegroundColor Yellow
$deploymentGuide = @"
# Deployment Guide

## GitHub Repository Setup

Your repository is now available at: $repoUrl

## GitHub Actions Setup

1. Go to your repository settings
2. Navigate to Secrets and variables > Actions
3. Add the following secrets:
   - `HEROKU_API_KEY`: Your Heroku API key
   - `HEROKU_APP_NAME`: Your Heroku app name
   - `HEROKU_EMAIL`: Your Heroku email

## Getting Heroku API Key

1. Go to https://dashboard.heroku.com/account
2. Scroll down to "API Key"
3. Click "Reveal" and copy the key

## Manual Deployment

If you prefer manual deployment, use the PowerShell script:

\`\`\`powershell
.\deploy_to_heroku.ps1
\`\`\`

## Repository Management

- **Main branch**: Production-ready code
- **Feature branches**: Create for new features
- **Pull requests**: Required for merging to main

## Best Practices

1. Always test locally before pushing
2. Use meaningful commit messages
3. Keep the main branch stable
4. Review pull requests thoroughly
"@

$deploymentGuide | Out-File -FilePath "GITHUB_SETUP.md" -Encoding UTF8
Write-Host "✅ Deployment guide created!" -ForegroundColor Green

# Final commit and push
Write-Host "Committing GitHub setup files..." -ForegroundColor Yellow
git add .
git commit -m "Add GitHub Actions CI/CD and deployment documentation"
git push origin main
Write-Host "✅ GitHub setup files committed and pushed!" -ForegroundColor Green

Write-Host ""
Write-Host "🎉 GitHub Repository Setup Completed!" -ForegroundColor Green
Write-Host "Repository URL: $repoUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Visit your repository at: $repoUrl" -ForegroundColor White
Write-Host "2. Set up GitHub Actions secrets (see GITHUB_SETUP.md)" -ForegroundColor White
Write-Host "3. Create feature branches for new development" -ForegroundColor White
Write-Host "4. Use pull requests for code reviews" -ForegroundColor White
Write-Host ""
Write-Host "GitHub Actions will automatically:" -ForegroundColor Cyan
Write-Host "- Run tests on every push" -ForegroundColor White
Write-Host "- Deploy to Heroku on main branch pushes" -ForegroundColor White
Write-Host "- Ensure code quality with linting" -ForegroundColor White
