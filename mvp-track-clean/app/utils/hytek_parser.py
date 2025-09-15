#!/usr/bin/env python3
"""
Hytek Meet Manager CSV Parser
Parses CSV files exported from Hytek Meet Manager and imports data into the database
"""

from datetime import datetime
from app import db
from app.models.meet import Meet
from app.models.athlete import Athlete
from app.models.team import Team
from app.models.event import Event
from app.models.performance import Performance

class HytekCSVParser:
    """Parser for Hytek Meet Manager CSV files"""
    
    def __init__(self):
        self.meet_data = {}
        self.athletes_data = {}
        self.teams_data = {}
        self.events_data = {}
        self.performances_data = []
    
    def parse_csv(self, csv_content):
        """
        Parse CSV content according to user specifications
        
        Args:
            csv_content (str): Raw CSV content from uploaded file
            
        Returns:
            dict: Parsed data ready for import
        """
        # Read file line by line and save in lines list
        lines = csv_content.strip().split('\n')
        
        print(f"=== CSV PARSING STARTED ===")
        print(f"Total lines in file: {len(lines)}")
        
        # Process header record (first line)
        if not lines:
            raise ValueError("CSV file is empty")
        
        header_line = lines[0]
        header = header_line.split(';')
        
        # Extract meet data from header
        if len(header) >= 4:
            meet_name = header[1].strip()
            start_date = self._parse_date(header[2].strip())
            end_date = self._parse_date(header[3].strip())
            
            self.meet_data = {
                'name': meet_name,
                'start_date': start_date,
                'end_date': end_date
            }
            
            print(f"Meet: {meet_name}")
            print(f"Start Date: {start_date}")
            print(f"End Date: {end_date}")
        else:
            raise ValueError("Header record does not contain required fields")
        
        # Process remaining lines (from line 2 to end)
        processed_count = 0
        mvp_records = 0
        
        for i, line in enumerate(lines[1:], start=2):
            result = line.split(';')
            
            # Check if result[0] = "E"
            if len(result) > 0 and result[0] == "E":
                # Check if result[1] = "T" or "F"
                if len(result) > 1 and result[1] in ["T", "F"]:
                    # Check if result[27] = "MVP"
                    if len(result) > 27 and result[27].strip() == "MVP":
                        mvp_records += 1
                        self._process_mvp_record(result, i)
            
            processed_count += 1
            
            # Progress indicator for large files
            if processed_count % 100 == 0:
                print(f"Processed {processed_count} lines...")
        
        print(f"=== CSV PARSING COMPLETED ===")
        print(f"Total lines processed: {processed_count}")
        print(f"MVP records found: {mvp_records}")
        print(f"Athletes found: {len(self.athletes_data)}")
        print(f"Teams found: {len(self.teams_data)}")
        print(f"Events found: {len(self.events_data)}")
        print(f"Performances found: {len(self.performances_data)}")
        
        return {
            'meet': self.meet_data,
            'athletes': self.athletes_data,
            'teams': self.teams_data,
            'events': self.events_data,
            'performances': self.performances_data
        }
    
    def _process_mvp_record(self, result, line_number):
        """
        Process a record that matches MVP team code
        
        Args:
            result (list): Split CSV record
            line_number (int): Line number for debugging
        """
        try:
            # Extract performance data first to check if we should process
            mark = result[10].strip() if len(result) > 10 else ''
            
            # Skip records with non-numeric marks (DNS, FOUL, etc.)
            if mark in ["DNS", "FS", "SCR", "DQ", "DNF", "NT", "FOUL", ""]:
                print(f"  Line {line_number}: Skipping record with mark '{mark}'")
                return
            
            # Extract athlete data
            first_name = result[23].strip() if len(result) > 23 else ''
            last_name = result[22].strip() if len(result) > 22 else ''
            gender = result[25].strip() if len(result) > 25 else ''
            birth_date = self._parse_date(result[26].strip()) if len(result) > 26 else None
            
            # Extract team data
            team_code = result[27].strip() if len(result) > 27 else ''
            team_name = result[28].strip() if len(result) > 28 else ''
            
            # Extract event data
            event_code = result[4].strip() if len(result) > 4 else ''
            
            # Extract wind data
            wind = result[12].strip() if len(result) > 12 else ''
            date_done = self.meet_data['start_date']  # Use start_date from meet
            
            # Create athlete key for deduplication
            athlete_key = f"{first_name}_{last_name}_{birth_date}"
            
            # Store athlete data
            if athlete_key not in self.athletes_data:
                self.athletes_data[athlete_key] = {
                    'first_name': first_name,
                    'last_name': last_name,
                    'gender': gender,
                    'birth_date': birth_date
                }
            
            # Store team data
            if team_code not in self.teams_data:
                self.teams_data[team_code] = {
                    'code': team_code,
                    'name': team_name
                }
            
            # Store event data
            if event_code not in self.events_data:
                self.events_data[event_code] = {
                    'code': event_code
                }
            
            # Parse mark as numeric value
            numeric_mark = self._parse_mark(mark)
            if numeric_mark is None:
                print(f"  Line {line_number}: Skipping record with invalid mark '{mark}'")
                return
            
            # Store performance data
            performance = {
                'athlete_key': athlete_key,
                'team_code': team_code,
                'event_code': event_code,
                'mark': numeric_mark,
                'wind': self._parse_wind(wind),
                'date_done': date_done
            }
            
            self.performances_data.append(performance)
            
            # Debug output for first few records
            if len(self.performances_data) <= 5:
                print(f"  Line {line_number}: {first_name} {last_name} - {event_code} - {mark}")
                
        except Exception as e:
            print(f"Error processing line {line_number}: {str(e)}")
    
    def _parse_date(self, date_str):
        """
        Parse date string in various formats
        
        Args:
            date_str (str): Date string to parse
            
        Returns:
            datetime.date: Parsed date or None if invalid
        """
        if not date_str or date_str.strip() == '':
            return None
        
        date_str = date_str.strip()
        
        # Try different date formats
        date_formats = [
            '%m/%d/%Y',    # MM/DD/YYYY
            '%d/%m/%Y',    # DD/MM/YYYY
            '%Y-%m-%d',    # YYYY-MM-DD
            '%m-%d-%Y',    # MM-DD-YYYY
            '%d-%m-%Y',    # DD-MM-YYYY
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        print(f"Warning: Could not parse date '{date_str}'")
        return None
    
    def _parse_mark(self, mark_str):
        """
        Parse performance mark string to numeric value
        
        Args:
            mark_str (str): Performance mark string (time, distance, etc.)
            
        Returns:
            float: Numeric mark or None if invalid
        """
        if not mark_str or mark_str.strip() == '':
            return None
        
        mark_str = mark_str.strip()
        
        # Skip non-numeric marks
        if mark_str in ["DNS", "FS", "SCR", "DQ", "DNF", "NT", "FOUL"]:
            return None
        
        try:
            # Handle time formats (MM:SS.ss or HH:MM:SS.ss)
            if ':' in mark_str:
                parts = mark_str.split(':')
                if len(parts) == 2:  # MM:SS.ss
                    minutes = float(parts[0])
                    seconds = float(parts[1])
                    return minutes * 60 + seconds
                elif len(parts) == 3:  # HH:MM:SS.ss
                    hours = float(parts[0])
                    minutes = float(parts[1])
                    seconds = float(parts[2])
                    return hours * 3600 + minutes * 60 + seconds
            
            # Handle distance/height formats (meters)
            # Remove any non-numeric characters except decimal point
            clean_mark = ''.join(c for c in mark_str if c.isdigit() or c == '.')
            if clean_mark:
                return float(clean_mark)
                
        except ValueError:
            pass
        
        return None
    
    def _parse_wind(self, wind_str):
        """
        Parse wind reading string
        
        Args:
            wind_str (str): Wind reading string
            
        Returns:
            float: Wind reading or None if invalid
        """
        if not wind_str or wind_str.strip() == '':
            return None
        
        try:
            # Remove any non-numeric characters except decimal point and minus sign
            clean_wind = ''.join(c for c in wind_str.strip() if c.isdigit() or c in '.-')
            if clean_wind:
                return float(clean_wind)
        except ValueError:
            pass
        
        return None


class HytekDataImporter:
    """Imports parsed Hytek data into the database"""
    
    def __init__(self):
        self.stats = {
            'meets_created': 0,
            'athletes_created': 0,
            'teams_created': 0,
            'events_created': 0,
            'performances_created': 0,
            'errors': []
        }
    
    def import_data(self, parsed_data):
        """
        Import parsed data into database with duplicate checking
        
        Args:
            parsed_data (dict): Parsed data from HytekCSVParser
            
        Returns:
            dict: Import statistics
        """
        try:
            # Store meet data for use in performance import
            self.meet_data = parsed_data['meet']
            
            # Import meet data first
            self._import_meet(parsed_data['meet'])
            
            # Import teams data
            self._import_teams(parsed_data['teams'])
            
            # Import events data
            self._import_events(parsed_data['events'])
            
            # Import athletes data
            self._import_athletes(parsed_data['athletes'])
            
            # Commit before importing performances to ensure all foreign keys exist
            db.session.commit()
            
            # Import performances data (uses existing IDs)
            self._import_performances(parsed_data['performances'])
            
            db.session.commit()
            
        except Exception as e:
            db.session.rollback()
            self.stats['errors'].append(f"Database error: {str(e)}")
            raise
        
        return self.stats
    
    def _import_meet(self, meet_data):
        """Import meet data with duplicate checking"""
        try:
            # Check for existing meet with same name and dates
            existing_meet = Meet.query.filter_by(
                meet_name=meet_data['name'],
                start_date=meet_data['start_date'],
                end_date=meet_data['end_date']
            ).first()
            
            if not existing_meet:
                meet = Meet(
                    meet_name=meet_data['name'],
                    start_date=meet_data['start_date'],
                    end_date=meet_data['end_date']
                )
                db.session.add(meet)
                self.stats['meets_created'] += 1
                print(f"Created meet: {meet_data['name']}")
            else:
                print(f"Meet already exists: {meet_data['name']}")
                
        except Exception as e:
            self.stats['errors'].append(f"Meet import error: {str(e)}")
    
    def _import_teams(self, teams_data):
        """Import teams data with duplicate checking"""
        for team_code, team_data in teams_data.items():
            try:
                # Check for existing team with same code
                existing_team = Team.query.filter_by(team_code=team_code).first()
                
                if not existing_team:
                    team = Team(
                        team_code=team_code,
                        team_name=team_data['name']
                    )
                    db.session.add(team)
                    self.stats['teams_created'] += 1
                    print(f"Created team: {team_code} - {team_data['name']}")
                else:
                    print(f"Team already exists: {team_code}")
                    
            except Exception as e:
                self.stats['errors'].append(f"Team import error: {str(e)}")
    
    def _import_events(self, events_data):
        """Import events data with duplicate checking"""
        for event_code, event_data in events_data.items():
            try:
                # Check for existing event with same code
                existing_event = Event.query.filter_by(event_code=event_code).first()
                
                if not existing_event:
                    event = Event(event_code=event_code)
                    db.session.add(event)
                    self.stats['events_created'] += 1
                    print(f"Created event: {event_code}")
                else:
                    print(f"Event already exists: {event_code}")
                    
            except Exception as e:
                self.stats['errors'].append(f"Event import error: {str(e)}")
    
    def _import_athletes(self, athletes_data):
        """Import athletes data with duplicate checking"""
        for athlete_key, athlete_data in athletes_data.items():
            try:
                # Check for existing athlete with same name and birth date
                existing_athlete = Athlete.query.filter_by(
                    first_name=athlete_data['first_name'],
                    last_name=athlete_data['last_name'],
                    birth_date=athlete_data['birth_date']
                ).first()
                
                if not existing_athlete:
                    athlete = Athlete(
                        first_name=athlete_data['first_name'],
                        last_name=athlete_data['last_name'],
                        gender=athlete_data['gender'],
                        birth_date=athlete_data['birth_date']
                    )
                    db.session.add(athlete)
                    self.stats['athletes_created'] += 1
                    print(f"Created athlete: {athlete_data['first_name']} {athlete_data['last_name']}")
                else:
                    print(f"Athlete already exists: {athlete_data['first_name']} {athlete_data['last_name']}")
                    
            except Exception as e:
                self.stats['errors'].append(f"Athlete import error: {str(e)}")
    
    def _import_performances(self, performances_data):
        """Import performances data with relationships"""
        for performance_data in performances_data:
            try:
                # Find the athlete (use existing or create new)
                athlete = Athlete.query.filter_by(
                    first_name=self._get_athlete_first_name(performance_data['athlete_key']),
                    last_name=self._get_athlete_last_name(performance_data['athlete_key']),
                    birth_date=self._get_athlete_birth_date(performance_data['athlete_key'])
                ).first()
                
                # Find the team (use existing or create new)
                team = Team.query.filter_by(team_code=performance_data['team_code']).first()
                
                # Find the event (use existing or create new)
                event = Event.query.filter_by(event_code=performance_data['event_code']).first()
                
                # Find the meet (use existing or create new)
                meet = Meet.query.filter_by(
                    meet_name=self.meet_data['name'],
                    start_date=performance_data['date_done']
                ).first()
                
                if athlete and team and event and meet:
                    # Check for existing performance
                    existing_performance = Performance.query.filter_by(
                        athlete_id=athlete.id,
                        event_id=event.id,
                        meet_id=meet.id,
                        mark=performance_data['mark']
                    ).first()
                    
                    if not existing_performance:
                        performance = Performance(
                            athlete_id=athlete.id,
                            team_id=team.id,
                            event_id=event.id,
                            meet_id=meet.id,
                            mark=performance_data['mark'],
                            wind=performance_data['wind'],
                            date_done=performance_data['date_done']
                        )
                        db.session.add(performance)
                        self.stats['performances_created'] += 1
                        print(f"Created performance: {athlete.first_name} {athlete.last_name} - {event.event_code} - {performance_data['mark']}")
                    else:
                        print(f"Performance already exists: {athlete.first_name} {athlete.last_name} - {event.event_code}")
                else:
                    missing = []
                    if not athlete: missing.append("athlete")
                    if not team: missing.append("team")
                    if not event: missing.append("event")
                    if not meet: missing.append("meet")
                    print(f"Skipping performance - missing: {', '.join(missing)}")
                    
            except Exception as e:
                # Log error but continue processing other records
                error_msg = f"Performance import error: {str(e)}"
                self.stats['errors'].append(error_msg)
                print(f"Error importing performance: {error_msg}")
                # Rollback this specific transaction and continue
                db.session.rollback()
    
    def _get_athlete_first_name(self, athlete_key):
        """Extract first name from athlete key"""
        parts = athlete_key.split('_')
        return parts[0] if len(parts) > 0 else ''
    
    def _get_athlete_last_name(self, athlete_key):
        """Extract last name from athlete key"""
        parts = athlete_key.split('_')
        return parts[1] if len(parts) > 1 else ''
    
    def _get_athlete_birth_date(self, athlete_key):
        """Extract birth date from athlete key"""
        parts = athlete_key.split('_')
        if len(parts) > 2 and parts[2]:
            try:
                return datetime.strptime(parts[2], '%Y-%m-%d').date()
            except ValueError:
                pass
        return None