# Heroku Deployment Script for MVP Track App
# Run this script in PowerShell from your project directory

Write-Host "🚀 Starting Heroku Deployment for MVP Track App..." -ForegroundColor Green

# Check if Heroku CLI is installed
try {
    $herokuVersion = heroku --version
    Write-Host "✅ Heroku CLI found: $herokuVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Heroku CLI not found. Please install it first:" -ForegroundColor Red
    Write-Host "   https://devcenter.heroku.com/articles/heroku-cli" -ForegroundColor Yellow
    exit 1
}

# Check if user is logged in
try {
    $herokuUser = heroku auth:whoami
    Write-Host "✅ Logged in as: $herokuUser" -ForegroundColor Green
} catch {
    Write-Host "❌ Not logged in to Heroku. Please run 'heroku login' first." -ForegroundColor Red
    exit 1
}

# Get app name from user
$appName = Read-Host "Enter your Heroku app name (or press Enter to let Heroku generate one)"

if ($appName -eq "") {
    Write-Host "Creating Heroku app with auto-generated name..." -ForegroundColor Yellow
    $createOutput = heroku create
    $appName = ($createOutput | Select-String "https://(.+)\.herokuapp\.com").Matches[0].Groups[1].Value
    Write-Host "✅ App created: $appName" -ForegroundColor Green
} else {
    Write-Host "Creating Heroku app: $appName" -ForegroundColor Yellow
    heroku create $appName
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ App name '$appName' is already taken." -ForegroundColor Red
        Write-Host "Options:" -ForegroundColor Yellow
        Write-Host "1. Use the existing app '$appName'" -ForegroundColor White
        Write-Host "2. Create a new app with a different name" -ForegroundColor White
        Write-Host "3. Let Heroku generate a random name" -ForegroundColor White
        
        $choice = Read-Host "Enter your choice (1, 2, or 3)"
        
        switch ($choice) {
            "1" {
                Write-Host "Using existing app: $appName" -ForegroundColor Green
                # Check if app exists and we have access
                try {
                    heroku apps:info --app $appName | Out-Null
                    Write-Host "✅ Access confirmed to existing app!" -ForegroundColor Green
                } catch {
                    Write-Host "❌ Cannot access app '$appName'. It might belong to another account." -ForegroundColor Red
                    exit 1
                }
            }
            "2" {
                $newAppName = Read-Host "Enter a new app name"
                Write-Host "Creating new app: $newAppName" -ForegroundColor Yellow
                heroku create $newAppName
                if ($LASTEXITCODE -ne 0) {
                    Write-Host "❌ Failed to create app with name '$newAppName'. Please try a different name." -ForegroundColor Red
                    exit 1
                }
                $appName = $newAppName
                Write-Host "✅ App created successfully: $appName" -ForegroundColor Green
            }
            "3" {
                Write-Host "Creating Heroku app with auto-generated name..." -ForegroundColor Yellow
                $createOutput = heroku create
                $appName = ($createOutput | Select-String "https://(.+)\.herokuapp\.com").Matches[0].Groups[1].Value
                Write-Host "✅ App created: $appName" -ForegroundColor Green
            }
            default {
                Write-Host "❌ Invalid choice. Exiting." -ForegroundColor Red
                exit 1
            }
        }
    } else {
        Write-Host "✅ App created successfully!" -ForegroundColor Green
    }
}

# Check if PostgreSQL database already exists
Write-Host "Checking for existing PostgreSQL database..." -ForegroundColor Yellow
$dbExists = heroku addons --app $appName | Select-String "heroku-postgresql"
if ($dbExists) {
    Write-Host "✅ PostgreSQL database already exists!" -ForegroundColor Green
} else {
    Write-Host "Adding PostgreSQL database..." -ForegroundColor Yellow
    Write-Host "Note: Using 'basic' plan as 'mini' has reached end-of-life" -ForegroundColor Cyan
    
    # Try basic plan first (cheapest available)
    heroku addons:create heroku-postgresql:basic --app $appName
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Basic plan failed, trying hobby plan..." -ForegroundColor Yellow
        heroku addons:create heroku-postgresql:hobby-dev --app $appName
        if ($LASTEXITCODE -ne 0) {
            Write-Host "❌ Failed to add PostgreSQL database. Available plans:" -ForegroundColor Red
            heroku addons:plans heroku-postgresql --app $appName
            Write-Host ""
            Write-Host "Please choose a plan manually or check Heroku pricing:" -ForegroundColor Yellow
            Write-Host "https://elements.heroku.com/addons/heroku-postgresql" -ForegroundColor Cyan
            exit 1
        }
    }
    Write-Host "✅ PostgreSQL database added!" -ForegroundColor Green
}

# Set environment variables
Write-Host "Setting environment variables..." -ForegroundColor Yellow

# Generate a secure secret key
$secretKey = python -c "import secrets; print(secrets.token_hex(32))"
heroku config:set FLASK_ENV=production --app $appName
heroku config:set SECRET_KEY=$secretKey --app $appName

Write-Host "✅ Environment variables set!" -ForegroundColor Green

# Initialize Git if not already done
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    git add .
    git commit -m "Initial commit for Heroku deployment"
    Write-Host "✅ Git repository initialized!" -ForegroundColor Green
} else {
    Write-Host "Git repository already exists. Adding changes..." -ForegroundColor Yellow
    git add .
    git commit -m "Update for Heroku deployment"
    Write-Host "✅ Changes committed!" -ForegroundColor Green
}

# Add Heroku remote
Write-Host "Adding Heroku remote..." -ForegroundColor Yellow
git remote add heroku https://git.heroku.com/$appName.git
if ($LASTEXITCODE -ne 0) {
    Write-Host "Heroku remote might already exist, continuing..." -ForegroundColor Yellow
}
Write-Host "✅ Heroku remote configured!" -ForegroundColor Green

# Deploy to Heroku
Write-Host "Deploying to Heroku..." -ForegroundColor Yellow
git push heroku main
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Deployment failed. Trying with 'master' branch..." -ForegroundColor Yellow
    git push heroku master
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Deployment failed. Check the logs with 'heroku logs --tail --app $appName'" -ForegroundColor Red
        exit 1
    }
}
Write-Host "✅ Deployment successful!" -ForegroundColor Green

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Yellow
heroku run python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized successfully!')" --app $appName
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Database initialization failed." -ForegroundColor Red
    exit 1
}
Write-Host "✅ Database initialized!" -ForegroundColor Green

# Open the app
Write-Host "Opening your app..." -ForegroundColor Yellow
heroku open --app $appName

Write-Host "🎉 Deployment completed successfully!" -ForegroundColor Green
Write-Host "Your app is now live at: https://$appName.herokuapp.com" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Visit your app and register a new user" -ForegroundColor White
Write-Host "2. Make that user an admin by running:" -ForegroundColor White
Write-Host "   heroku run python" -ForegroundColor Cyan
Write-Host "   Then in Python:" -ForegroundColor White
Write-Host "   from app import app, db, User" -ForegroundColor Cyan
Write-Host "   with app.app_context():" -ForegroundColor Cyan
Write-Host "       user = User.query.filter_by(username='your-username').first()" -ForegroundColor Cyan
Write-Host "       user.role = 'admin'" -ForegroundColor Cyan
Write-Host "       db.session.commit()" -ForegroundColor Cyan
Write-Host "       exit()" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Monitor your app with: heroku logs --tail --app $appName" -ForegroundColor White
Write-Host "4. Check app status with: heroku ps --app $appName" -ForegroundColor White
