import os
from app import create_app, db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Use environment variables for host and port (Heroku will set PORT)
    port = int(os.environ.get('PORT', 5000))
    # Enable debug mode for development (auto-reload on file changes)
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
