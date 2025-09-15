from app import app, db, Management
from datetime import date

def populate_management_table():
    with app.app_context():
        # Create sample directors
        directors_data = [
            {
                'first_name': 'John',
                'last_name': 'Smith',
                'role': 'director',
                'position': 'Club President',
                'bio': 'John Smith has been a dedicated member of MVP Athletics for over 15 years. As Club President, he oversees all strategic initiatives and ensures the club maintains its high standards of excellence. John brings extensive experience in sports management and has been instrumental in expanding our club\'s reach and impact in the community.',
                'email': 'john.smith@mvpathletics.com',
                'phone': '(555) 123-4567',
                'joined_date': date(2020, 1, 15)
            },
            {
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'role': 'director',
                'position': 'Vice President',
                'bio': 'Sarah Johnson serves as Vice President and brings a wealth of experience in youth athletics development. She has been with MVP Athletics for 12 years and specializes in program development and community outreach. Sarah is passionate about creating opportunities for young athletes to excel both on and off the track.',
                'email': 'sarah.johnson@mvpathletics.com',
                'phone': '(555) 234-5678',
                'joined_date': date(2021, 3, 20)
            }
        ]

        # Create sample executives
        executives_data = [
            {
                'first_name': 'Michael',
                'last_name': 'Wilson',
                'role': 'executive',
                'position': 'Operations Manager',
                'bio': 'Michael Wilson manages day-to-day operations and coordinates with coaches, athletes, and parents. With 8 years of experience in sports administration, he ensures smooth execution of all club activities and maintains our high standards of service.',
                'email': 'michael.wilson@mvpathletics.com',
                'phone': '(555) 345-6789',
                'joined_date': date(2022, 2, 10)
            },
            {
                'first_name': 'Lisa',
                'last_name': 'Brown',
                'role': 'executive',
                'position': 'Events Coordinator',
                'bio': 'Lisa Brown coordinates all club events, meets, and special programs. Her attention to detail and organizational skills have been crucial in the success of our major events. Lisa has been with MVP Athletics for 6 years and continues to innovate our event planning processes.',
                'email': 'lisa.brown@mvpathletics.com',
                'phone': '(555) 456-7890',
                'joined_date': date(2022, 4, 5)
            },
            {
                'first_name': 'David',
                'last_name': 'Clark',
                'role': 'executive',
                'position': 'Membership Director',
                'bio': 'David Clark oversees membership development and retention strategies. He works closely with new members to ensure they feel welcome and supported. David\'s background in community relations has helped grow our membership base significantly over the past 4 years.',
                'email': 'david.clark@mvpathletics.com',
                'phone': '(555) 567-8901',
                'joined_date': date(2023, 5, 12)
            }
        ]

        # Add directors
        for director_data in directors_data:
            # Check if member already exists
            existing_member = Management.query.filter_by(
                first_name=director_data['first_name'],
                last_name=director_data['last_name']
            ).first()
            
            if not existing_member:
                director = Management(**director_data)
                db.session.add(director)
                print(f"Created director: {director_data['first_name']} {director_data['last_name']}")
            else:
                print(f"Director {director_data['first_name']} {director_data['last_name']} already exists")

        # Add executives
        for executive_data in executives_data:
            # Check if member already exists
            existing_member = Management.query.filter_by(
                first_name=executive_data['first_name'],
                last_name=executive_data['last_name']
            ).first()
            
            if not existing_member:
                executive = Management(**executive_data)
                db.session.add(executive)
                print(f"Created executive: {executive_data['first_name']} {executive_data['last_name']}")
            else:
                print(f"Executive {executive_data['first_name']} {executive_data['last_name']} already exists")

        # Commit all changes
        db.session.commit()
        print("\nManagement table population completed!")
        print("\nSample management members created:")
        print("Directors:")
        for director in directors_data:
            print(f"  - {director['first_name']} {director['last_name']} ({director['position']})")
        print("Executives:")
        for executive in executives_data:
            print(f"  - {executive['first_name']} {executive['last_name']} ({executive['position']})")

if __name__ == '__main__':
    populate_management_table()
