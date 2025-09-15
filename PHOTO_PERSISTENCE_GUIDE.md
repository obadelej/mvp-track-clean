# Photo Persistence Guide for 473 MVP

## Overview

This guide explains how the new photo persistence system works and how to maintain it across deployments to prevent broken photo links.

## What Was Fixed

### Before (The Problem)
- **Club Logo**: Logo selection was not properly persisted in the database
- **Management Photos**: Profile photos were stored with relative paths that could break during deployments
- **News Photos**: Similar issues with news article photos
- **Athlete Photos**: Athlete profile photos could lose their database references

### After (The Solution)
- **Enhanced Photo Service**: All photo operations now use a centralized service with database persistence
- **Database Storage**: Photo paths are stored in the database and persist across deployments
- **Fallback System**: If a photo file is missing, the system falls back to default images
- **Photo Integrity Verification**: Tools to check and maintain photo consistency

## How It Works Now

### 1. Club Logo Persistence
- Logo selection is stored in the `club_settings` table
- The `get_club_logo()` function retrieves the logo from the database
- If the logo file is missing, it automatically falls back to the default logo
- Logo changes are immediately saved to the database

### 2. Management Photo Persistence
- Management profile photos are stored with consistent naming: `firstname_lastname.extension`
- Photo paths are stored in the `management.image_link` field
- Photos are saved to `static/img/management/` directory
- Database references are maintained across deployments

### 3. News Photo Persistence
- News photos are stored with descriptive names: `title_date.extension`
- Photo paths are stored in the `news.photo` field
- Photos are saved to `static/news_photos/` directory
- Database references persist through deployments

### 4. Athlete Photo Persistence
- Athlete photos use the existing system but with enhanced error handling
- Photos are stored in `static/img/athletes/` directory
- Database references are maintained in the `athlete.image_link` field

## Maintenance Tools

### 1. Photo Integrity Verification
Run this after each deployment to check for missing photos:

```bash
python manage_photos.py
# Select option 1: Verify photo integrity
```

### 2. Photo Backup
Create a backup before major changes:

```bash
python manage_photos.py
# Select option 2: Backup all photos
```

### 3. Photo Restoration
Restore photos from backup if needed:

```bash
python manage_photos.py
# Select option 3: Restore photos from backup
```

### 4. Cleanup Orphaned Files
Remove unused photo files:

```bash
python manage_photos.py
# Select option 4: Clean up orphaned files
```

## Deployment Checklist

### Before Deployment
1. **Backup Photos**: Run `python manage_photos.py` and select option 2
2. **Verify Integrity**: Run `python manage_photos.py` and select option 1
3. **Commit Changes**: Ensure all photo-related changes are committed

### After Deployment
1. **Verify Photos**: Check that the club logo displays correctly
2. **Check Management**: Verify management profile photos are visible
3. **Check News**: Ensure news article photos are displaying
4. **Run Verification**: Execute `python manage_photos.py` option 1

## Troubleshooting

### Broken Logo
If the club logo is broken after deployment:

1. Check the database setting:
   ```python
   from app.models.club_settings import ClubSettings
   logo = ClubSettings.get_setting('club_logo')
   print(f"Current logo: {logo}")
   ```

2. Reset to default if needed:
   ```python
   ClubSettings.set_setting('club_logo', 'img/logos/mvp_logo2.png')
   ```

### Missing Management Photos
If management photos are missing:

1. Check the database:
   ```python
   from app.models.management import Management
   members = Management.query.all()
   for member in members:
       print(f"{member.first_name} {member.last_name}: {member.image_link}")
   ```

2. Restore from backup if available

### Missing News Photos
If news photos are missing:

1. Check the database:
   ```python
   from app.models.news import News
   articles = News.query.all()
   for article in articles:
       print(f"{article.title}: {article.photo}")
   ```

2. Restore from backup if available

## Best Practices

### 1. Regular Backups
- Create photo backups before major deployments
- Store backups in a safe location
- Consider automated backup scheduling

### 2. Photo Naming
- Use consistent naming conventions
- Avoid special characters in filenames
- Use descriptive names for easy identification

### 3. File Management
- Keep photo directories organized
- Remove unused photos regularly
- Monitor file sizes and optimize when needed

### 4. Database Maintenance
- Regularly check photo references
- Clean up orphaned database entries
- Verify photo integrity after deployments

## Emergency Recovery

### Complete Photo Loss
If all photos are lost:

1. **Restore from Backup**: Use the photo backup if available
2. **Reset to Defaults**: Use default images for logos and placeholders
3. **Re-upload Critical Photos**: Upload essential photos first
4. **Verify Database**: Ensure all photo references are correct

### Database Corruption
If photo database references are corrupted:

1. **Backup Current State**: Save current database state
2. **Reset Photo Settings**: Clear and recreate photo settings
3. **Re-establish References**: Re-link photos to database records
4. **Verify Integrity**: Run photo integrity checks

## Support

If you encounter issues with photo persistence:

1. **Check Logs**: Review application logs for errors
2. **Verify Files**: Ensure photo files exist in the correct directories
3. **Check Database**: Verify database references are correct
4. **Use Tools**: Run the photo management tools for diagnosis
5. **Contact Support**: Reach out for technical assistance

## Summary

The new photo persistence system ensures that:
- ✅ Club logo selections persist across deployments
- ✅ Management profile photos remain linked
- ✅ News article photos stay connected
- ✅ Athlete photos maintain their references
- ✅ Photo integrity is automatically verified
- ✅ Backup and recovery tools are available

By following this guide and using the provided tools, you can maintain consistent photo display across all deployments and prevent the broken link issues that were occurring before.
