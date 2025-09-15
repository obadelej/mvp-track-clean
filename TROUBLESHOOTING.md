# Troubleshooting Guide for MVP Track App

## Common Issues and Solutions

### 1. Admin User Creation Issues

#### Problem: "User not found" error
**Solution:** The user doesn't exist in the database yet. Use the automated script:
```bash
# For Heroku
heroku run python create_admin_heroku.py

# For local development
python create_admin_heroku.py
```

#### Problem: Database connection errors
**Solution:** Check your database configuration:
```bash
# Check Heroku config
heroku config

# Check database URL format
heroku config:get DATABASE_URL
```

#### Problem: Import errors when running scripts
**Solution:** Make sure you're in the correct directory:
```bash
# Navigate to project root
cd /path/to/your/project

# Run the script
python create_admin_heroku.py
```

### 2. Heroku Deployment Issues

#### Problem: App crashes on startup
**Solution:** Check the logs:
```bash
heroku logs --tail
```

Common causes:
- Missing environment variables
- Database connection issues
- Import errors

#### Problem: Database not initialized
**Solution:** Initialize the database:
```bash
heroku run python
```

In Python console:
```python
from app import app, db
with app.app_context():
    db.create_all()
    exit()
```

#### Problem: Secret key not set
**Solution:** Set the secret key:
```bash
heroku config:set SECRET_KEY=your-generated-secret-key
```

### 3. Local Development Issues

#### Problem: Database connection fails locally
**Solution:** Check your local database:
1. Ensure PostgreSQL is running
2. Verify database exists: `createdb mvp_track_db`
3. Check connection string in `config.py`

#### Problem: Environment variables not loading
**Solution:** Create a `.env` file:
```
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://postgres:password@localhost:5432/mvp_track_db
FLASK_ENV=development
```

### 4. User Authentication Issues

#### Problem: Can't log in with admin credentials
**Solution:** 
1. Verify admin user exists:
```bash
python create_admin_heroku.py
```

2. Check user in database:
```python
from app import app, db, User
with app.app_context():
    users = User.query.all()
    for user in users:
        print(f"Username: {user.username}, Role: {user.role}")
```

#### Problem: Password not working
**Solution:** Reset the admin password:
```python
from app import app, db, User
from werkzeug.security import generate_password_hash

with app.app_context():
    user = User.query.filter_by(username='admin').first()
    user.password = generate_password_hash('newpassword123')
    db.session.commit()
```

### 5. File Upload Issues

#### Problem: Athlete photos not displaying
**Solution:** 
1. Check file paths in `static/athlete_photos/`
2. Verify file naming convention: `firstname_lastname.jpg`
3. Check file permissions

#### Problem: Files not persisting on Heroku
**Solution:** Heroku's filesystem is ephemeral. Consider:
- Using cloud storage (AWS S3, Google Cloud Storage)
- Storing files in the database as BLOB
- Using Heroku's temporary storage for session data only

### 6. Performance Issues

#### Problem: Slow page loads
**Solution:**
1. Check database queries for optimization
2. Add database indexes
3. Implement caching
4. Check Heroku dyno size

#### Problem: Database connection timeouts
**Solution:**
1. Check connection pooling settings
2. Monitor database performance
3. Consider upgrading Heroku plan

### 7. Security Issues

#### Problem: Secret key exposed
**Solution:**
1. Never commit `.env` files
2. Use environment variables
3. Rotate secret keys regularly

#### Problem: Weak passwords
**Solution:**
1. Implement password strength requirements
2. Use secure password hashing
3. Enable password reset functionality

## Getting Help

### Check Logs
```bash
# Heroku logs
heroku logs --tail

# Local Flask logs
flask run --debug
```

### Database Debugging
```bash
# Connect to Heroku database
heroku pg:psql

# Check tables
\dt

# Check user table
SELECT * FROM users;
```

### Environment Debugging
```bash
# Check all environment variables
heroku config

# Check specific variable
heroku config:get SECRET_KEY
```

## Emergency Recovery

### Reset Database
```bash
# Heroku
heroku pg:reset DATABASE_URL

# Local
dropdb mvp_track_db
createdb mvp_track_db
```

### Recreate Admin User
```bash
# After database reset
heroku run python create_admin_heroku.py
```

### Restart Application
```bash
heroku restart
```

## Contact Information

For additional help:
1. Check the Flask documentation
2. Review Heroku deployment guides
3. Check the application logs for specific error messages
