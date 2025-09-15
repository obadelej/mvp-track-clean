from app import app, db, Management

def create_management_table():
    with app.app_context():
        try:
            # Create all tables (this will create the Management table if it doesn't exist)
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Check if Management table exists and has data
            management_count = Management.query.count()
            print(f"📊 Management table has {management_count} records")
            
            if management_count == 0:
                print("ℹ️  Management table is empty. You can populate it using the populate_management_table.py script.")
            else:
                print("✅ Management table already has data!")
                
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    create_management_table()
