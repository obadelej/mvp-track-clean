# Club History Management System

This document explains how to set up and use the new Club History management system for the 473 MVP Track and Field Club application.

## Overview

The Club History system allows administrators to:
- Create, edit, and delete history sections
- Reorder sections using drag-and-drop
- Preview changes before publishing
- Manage content dynamically without editing code

## Setup Instructions

### 1. Run the Setup Script

First, run the setup script to create the database table and populate it with initial content:

```bash
python setup_club_history.py
```

This will:
- Create the `club_history` table in your database
- Populate it with 7 initial sections (overview + years 2020-2025)
- Use the existing content from the static MVP history page

### 2. Access the Management Interface

Once set up, administrators can access the Club History management at:
- **URL**: `/club_history`
- **Access**: Admin users only (admin, director, executive roles)

You can also access it from the Dashboard → Admin Actions → Club History button.

## Features

### Management Interface (`/club_history`)

- **View all sections** in a sortable table
- **Add new sections** with custom content
- **Edit existing sections** (title, content, order)
- **Delete sections** (soft delete - can be restored)
- **Drag and drop reordering** of sections
- **Preview changes** before publishing

### Section Types

- **Overview** (order 0): General club introduction
- **Year sections** (2020, 2021, etc.): Timeline milestones
- **Custom sections**: Any additional content you want to add

### Content Support

- **HTML formatting**: Use HTML tags in content for rich formatting
- **Bullet points**: Create lists and structured content
- **Links**: Include internal or external links
- **Images**: Reference images from your static folder

## Usage Examples

### Adding a New Year Section

1. Go to Club History Management
2. Click "Add New Section"
3. Fill in:
   - **Section**: `2026`
   - **Title**: `2026 - Olympic Year`
   - **Content**: Your content here...
   - **Order**: `7`
4. Click "Save Section"

### Editing Content

1. Find the section in the management table
2. Click the edit button (pencil icon)
3. Modify the content as needed
4. Click "Update Section"

### Reordering Sections

1. In the management table, drag the grip handle (⋮⋮) 
2. Drop sections in the desired order
3. Order updates automatically

### Previewing Changes

1. Click "Preview" button in management
2. See exactly how the public page will look
3. Make adjustments if needed

## Public Display

The public MVP History page (`/mvp_history`) automatically displays:
- Content from the database (if available)
- Fallback to static content (if no database content)
- Responsive timeline layout
- Dynamic colors and icons for visual appeal

## Database Schema

The `club_history` table contains:

```sql
CREATE TABLE club_history (
    id INTEGER PRIMARY KEY,
    section VARCHAR(100) NOT NULL UNIQUE,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    order_index INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Security

- **Access Control**: Admin roles only (admin, director, executive)
- **Input Validation**: All user inputs are validated
- **SQL Injection Protection**: Uses SQLAlchemy ORM
- **XSS Protection**: Content is properly escaped in templates

## Troubleshooting

### Common Issues

1. **"No History Sections Found"**
   - Run the setup script: `python setup_club_history.py`
   - Check database connection

2. **Sections not displaying**
   - Verify `is_active = TRUE` in database
   - Check `order_index` values
   - Ensure content is not empty

3. **Permission denied errors**
   - Verify user has admin role
   - Check login status

### Database Maintenance

- **Backup**: Regularly backup the `club_history` table
- **Cleanup**: Soft-deleted sections can be restored if needed
- **Performance**: Table is small and optimized for fast queries

## Future Enhancements

Potential improvements:
- **Rich text editor** for content creation
- **Image uploads** for history photos
- **Version history** for content changes
- **Bulk import/export** of history data
- **Scheduled publishing** of content updates

## Support

For issues or questions:
1. Check this documentation
2. Review the application logs
3. Contact the development team

---

**Note**: This system replaces the static MVP history content with dynamic, manageable content while maintaining backward compatibility.
