# Photo Management System for Heroku

This system helps you manage photos across Heroku deployments and restarts, since Heroku's filesystem is ephemeral and files are lost when the app restarts.

## How It Works

### The Problem
- Heroku uses an ephemeral filesystem
- Files uploaded to Heroku are **temporary** and lost on restart
- Photos need to be backed up and restored after deployments

### The Solution
This system provides:
1. **Backup**: Save all photos to local backup files
2. **Restore**: Restore photos from backup files after deployment
3. **Status Check**: Monitor which photos exist or are missing
4. **Web Interface**: Manage photos through the admin dashboard

## Usage

### Web Interface (Recommended)
1. Go to **Dashboard** → **Photo Management** (admin only)
2. Click **"Backup Photos"** before deploying
3. Deploy your app to Heroku
4. Click **"Restore Photos"** after deployment
5. Check status to verify all photos are restored

### Command Line
```bash
# Backup all photos
python manage_photos.py backup

# Restore all photos
python manage_photos.py restore

# Check photo status
python manage_photos.py status

# Upload to Heroku (backup + git push)
python manage_photos.py upload
```

## Workflow for Heroku Deployments

### Before Deployment
1. **Backup Photos**: Use the web interface or command line to backup all photos
2. **Commit Changes**: The backup files will be included in your git commit
3. **Deploy**: Push to Heroku as usual

### After Deployment
1. **Restore Photos**: Use the web interface or command line to restore photos
2. **Verify**: Check that all photos are accessible
3. **Test**: Upload a new photo to ensure the system works

## File Structure

```
photo_backups/           # Backup directory
├── photo_manifest.json  # List of all photos in the system
├── athlete_1_john_doe.jpg
├── management_1_jane_smith.jpg
├── logo_club_logo_20241201_143022.jpg
└── news_1_meet_results.jpg

static/                  # Live photo directory
├── img/
│   ├── athletes/        # Athlete photos
│   ├── management/      # Management photos
│   └── logos/          # Club logos
└── news_photos/        # News photos
```

## Features

### Automatic Detection
- Scans all database tables for photo references
- Identifies missing photos
- Creates comprehensive backup manifest

### Smart Backup
- Only backs up photos that exist locally
- Preserves original file structure
- Creates timestamped backup files

### Easy Restoration
- One-click restore from web interface
- Command-line tools for automation
- Verifies file integrity after restore

### Status Monitoring
- Real-time photo status dashboard
- Missing photo alerts
- Backup/restore progress tracking

## Troubleshooting

### Photos Not Restoring
1. Check that backup files exist in `photo_backups/`
2. Verify the manifest file is present
3. Ensure file permissions are correct
4. Check Heroku logs for errors

### Missing Photos After Deployment
1. Run "Check Status" to see what's missing
2. Restore from backup if available
3. Re-upload missing photos manually
4. Update database references if needed

### Backup Files Not Found
1. Ensure you ran backup before deployment
2. Check that backup files were committed to git
3. Verify the backup directory exists on Heroku

## Best Practices

1. **Always backup before deploying** to Heroku
2. **Test photo uploads** after each deployment
3. **Monitor photo status** regularly
4. **Keep backup files** in version control
5. **Document any manual photo uploads**

## Future Enhancements

- Automatic backup before deployments
- Cloud storage integration (AWS S3, etc.)
- Photo compression and optimization
- Bulk photo upload tools
- Photo migration utilities

## Support

If you encounter issues:
1. Check the photo status dashboard
2. Review Heroku application logs
3. Verify backup files are present
4. Test with a single photo upload
