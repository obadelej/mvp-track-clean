# Heroku Deployment Guide for MVP Track App

## Prerequisites

1. **Git** - Make sure you have Git installed and configured
2. **Heroku CLI** - Install from https://devcenter.heroku.com/articles/heroku-cli
3. **Heroku Account** - Sign up at https://signup.heroku.com/

## Step 1: Install Heroku CLI

### Windows:
1. Download the installer from https://devcenter.heroku.com/articles/heroku-cli
2. Run the installer and follow the prompts
3. Open PowerShell and verify installation: `heroku --version`

### Alternative (using npm):
```bash
npm install -g heroku
```

## Step 2: Login to Heroku

Open PowerShell in your project directory and run:
```bash
heroku login
```

This will open your browser to complete the login process.

## Step 3: Initialize Git Repository (if not already done)

```bash
git init
git add .
git commit -m "Initial commit for Heroku deployment"
```

## Step 4: Create Heroku App

```bash
heroku create your-app-name-here
```

Replace `your-app-name-here` with a unique name for your app. If you don't specify a name, Heroku will generate one for you.

## Step 5: Add PostgreSQL Database

```bash
heroku addons:create heroku-postgresql:basic
```

This creates a PostgreSQL database for your app. The `basic` plan costs $5/month and includes 1GB storage.

## Step 6: Set Environment Variables

```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=760c9dcf2032bccba857a5416c2c0427ec245e7a98522b2b0fc9d793cde9fcbc
```

Generate a strong secret key. You can use Python to generate one:
```python
import secrets
print(secrets.token_hex(32))
```

## Step 7: Deploy Your App

```bash
git add .
git commit -m "Prepare for Heroku deployment"
git push heroku main
```

If your default branch is `master` instead of `main`, use:
```bash
git push heroku master
```

## Step 8: Initialize Database

After deployment, you need to create the database tables:

```bash
heroku run python
```

In the Python console:
```python
from app import app, db
with app.app_context():
    db.create_all()
    exit()
```

## Step 9: Open Your App

```bash
heroku open
```

## Step 10: Create Admin User

You'll need to create an admin user to access the admin features. Use the provided script:

### Option 1: Using the automated script (Recommended)
```bash
heroku run python create_admin_heroku.py
```

This will create an admin user with:
- Username: `admin`
- Password: `admin123`

### Option 2: Manual creation via Python console
```bash
heroku run python
```

In the Python console:
```python
from app import app, db, User
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone

with app.app_context():
    # Check if user exists
    user = User.query.filter_by(username='admin').first()
    if user:
        user.role = 'admin'
        db.session.commit()
        print("User role updated to admin")
    else:
        # Create new admin user
        hashed_password = generate_password_hash('admin123')
        new_user = User(
            username='admin',
            password=hashed_password,
            role='admin',
            created_at=datetime.now(timezone.utc)
        )
        db.session.add(new_user)
        db.session.commit()
        print("Admin user created successfully")
    exit()
```

## Troubleshooting

### Check Logs
```bash
heroku logs --tail
```

### Restart App
```bash
heroku restart
```

### Check Config Variables
```bash
heroku config
```

### Database Issues
If you need to reset the database:
```bash
heroku pg:reset DATABASE_URL
heroku run python
```

Then in Python:
```python
from app import app, db
with app.app_context():
    db.create_all()
    exit()
```

## Important Notes

1. **Paid Plans**: Heroku no longer offers a free tier. You'll need a paid account.
2. **Database**: The `basic` plan has a 1GB storage limit and costs $5/month.
3. **File Storage**: Heroku's filesystem is ephemeral. Any files uploaded will be lost when the dyno restarts.
4. **Environment Variables**: Never commit sensitive information like database URLs or secret keys to your repository.

## Scaling (Optional)

If you need more resources:
```bash
heroku ps:scale web=1
```

## Custom Domain (Optional)

```bash
heroku domains:add www.yourdomain.com
```

## Monitoring

```bash
heroku ps
heroku logs --tail
```

## Backup Database

```bash
heroku pg:backups:capture
heroku pg:backups:download
```

## Cost Management

- Monitor your usage: `heroku billing:info`
- Check addon costs: `heroku addons`
- Scale down when not in use: `heroku ps:scale web=0`

## Security Best Practices

1. Use strong, unique secret keys
2. Enable HTTPS (automatic on Heroku)
3. Regularly update dependencies
4. Monitor logs for suspicious activity
5. Use environment variables for sensitive data

## Support

- Heroku Documentation: https://devcenter.heroku.com/
- Heroku Support: https://help.heroku.com/
- Flask Documentation: https://flask.palletsprojects.com/
