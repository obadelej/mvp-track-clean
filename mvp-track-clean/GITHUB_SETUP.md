# GitHub Repository Setup Guide

## Quick Setup

### Option 1: Automated Setup (Recommended)
Run the PowerShell script:
```powershell
.\setup_github.ps1
```

### Option 2: Manual Setup

1. **Create GitHub Repository**
   - Go to https://github.com/new
   - Repository name: `mvp-track-app`
   - Description: `MVP Track and Field Management System`
   - Make it Public or Private
   - **DO NOT** initialize with README, .gitignore, or license

2. **Initialize Git and Push**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: MVP Track and Field Management System"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/mvp-track-app.git
   git push -u origin main
   ```

## GitHub Actions CI/CD

The setup script creates a GitHub Actions workflow that:
- Runs tests on every push
- Deploys to Heroku on main branch pushes
- Ensures code quality with linting

### Setting up GitHub Actions Secrets

1. Go to your repository settings
2. Navigate to Secrets and variables > Actions
3. Add these secrets:
   - `HEROKU_API_KEY`: Your Heroku API key
   - `HEROKU_APP_NAME`: Your Heroku app name
   - `HEROKU_EMAIL`: Your Heroku email

### Getting Heroku API Key

1. Go to https://dashboard.heroku.com/account
2. Scroll down to "API Key"
3. Click "Reveal" and copy the key

## Repository Management

- **Main branch**: Production-ready code
- **Feature branches**: Create for new features
- **Pull requests**: Required for merging to main

## Best Practices

1. Always test locally before pushing
2. Use meaningful commit messages
3. Keep the main branch stable
4. Review pull requests thoroughly

## Next Steps

After setting up GitHub:
1. Continue with Heroku deployment
2. Set up GitHub Actions secrets
3. Start developing new features
4. Use pull requests for code reviews
