#!/usr/bin/env python3
"""
Create a fillable PDF membership form for 473 MVP Track Club with interactive form fields
"""

import os

def create_html_form():
    """Create an HTML version of the form that can be converted to PDF with fillable fields"""
    
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>473 MVP Track Club - Membership Form</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
            border: 2px solid #000;
            padding: 20px;
            background-color: #f9f9f9;
        }
        .main-title {
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .form-title {
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 20px;
        }
        .section {
            margin-bottom: 25px;
            border: 1px solid #000;
        }
        .section-header {
            background-color: #f0f0f0;
            padding: 8px;
            font-weight: bold;
            border-bottom: 1px solid #000;
            margin-bottom: 15px;
        }
        .form-row {
            display: flex;
            margin-bottom: 10px;
            align-items: center;
            flex-wrap: wrap;
        }
        .form-group {
            flex: 1;
            margin-right: 15px;
            min-width: 200px;
        }
        .form-group:last-child {
            margin-right: 0;
        }
        label {
            display: block;
            font-weight: bold;
            margin-bottom: 5px;
        }
        input[type="text"], input[type="email"], input[type="tel"], input[type="date"] {
            width: 100%;
            padding: 8px;
            border: 1px solid #ccc;
            border-radius: 4px;
            box-sizing: border-box;
        }
        .checkbox-group {
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }
        .checkbox-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
        }
        th, td {
            border: 1px solid #ccc;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #f0f0f0;
            font-weight: bold;
        }
        .signature-line {
            border-bottom: 1px solid #000;
            min-height: 30px;
            margin: 5px 0;
        }
        .full-width {
            width: 100%;
        }
        .half-width {
            width: 48%;
        }
        .small-width {
            width: 80px;
        }
        .medium-width {
            width: 150px;
        }
        .print-button {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            margin: 20px 0;
        }
        .print-button:hover {
            background-color: #0056b3;
        }
        @media print {
            .print-button {
                display: none;
            }
            body {
                margin: 0;
                padding: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="main-title">473 MVP Track Club</div>
        <div class="form-title">473 MVP MEMBERSHIP FORM</div>
    </div>

    <button class="print-button" onclick="window.print()">Print/Save as PDF</button>

    <div class="section">
        <div class="section-header">MEMBER INFORMATION</div>
        
        <div class="form-row">
            <div class="form-group">
                <label>Membership Type:</label>
                <div class="checkbox-group">
                    <div class="checkbox-item">
                        <input type="checkbox" id="athlete" name="membership_type" value="athlete">
                        <label for="athlete">Athlete</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="checkbox" id="parent" name="membership_type" value="parent">
                        <label for="parent">Parent</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="checkbox" id="sponsor" name="membership_type" value="sponsor">
                        <label for="sponsor">Sponsor</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="checkbox" id="supporter" name="membership_type" value="supporter">
                        <label for="supporter">Supporter</label>
                    </div>
                </div>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group half-width">
                <label for="name">NAME:</label>
                <input type="text" id="name" name="name" required>
            </div>
            <div class="form-group half-width">
                <label for="surname">SURNAME:</label>
                <input type="text" id="surname" name="surname" required>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label>GENDER:</label>
                <div class="checkbox-group">
                    <div class="checkbox-item">
                        <input type="radio" id="male" name="gender" value="male">
                        <label for="male">Male</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="radio" id="female" name="gender" value="female">
                        <label for="female">Female</label>
                    </div>
                </div>
            </div>
            <div class="form-group">
                <label for="dob">DATE OF BIRTH:</label>
                <input type="date" id="dob" name="dob" required>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group full-width">
                <label for="address">ADDRESS:</label>
                <input type="text" id="address" name="address" required>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group half-width">
                <label for="phone">PHONE:</label>
                <input type="tel" id="phone" name="phone" required>
            </div>
            <div class="form-group half-width">
                <label for="email">EMAIL:</label>
                <input type="email" id="email" name="email" required>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label for="age">AGE:</label>
                <input type="text" id="age" name="age" class="small-width">
            </div>
            <div class="form-group">
                <label for="medical">MEDICAL CONDITIONS:</label>
                <input type="text" id="medical" name="medical">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label for="height">HEIGHT:</label>
                <input type="text" id="height" name="height" class="small-width">
            </div>
            <div class="form-group">
                <label>COVID VACCINATION:</label>
                <div class="checkbox-group">
                    <div class="checkbox-item">
                        <input type="radio" id="covid_yes" name="covid_vaccination" value="yes">
                        <label for="covid_yes">Yes</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="radio" id="covid_no" name="covid_vaccination" value="no">
                        <label for="covid_no">No</label>
                    </div>
                </div>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label for="weight">WEIGHT:</label>
                <input type="text" id="weight" name="weight" class="small-width">
            </div>
            <div class="form-group">
                <label>DOCTOR'S CLEARANCE TO TRAIN:</label>
                <div class="checkbox-group">
                    <div class="checkbox-item">
                        <input type="radio" id="clearance_yes" name="doctors_clearance" value="yes">
                        <label for="clearance_yes">Yes</label>
                    </div>
                    <div class="checkbox-item">
                        <input type="radio" id="clearance_no" name="doctors_clearance" value="no">
                        <label for="clearance_no">No</label>
                    </div>
                </div>
            </div>
        </div>

        <div class="form-row">
            <div class="form-group half-width">
                <label for="school">SCHOOL:</label>
                <input type="text" id="school" name="school">
            </div>
            <div class="form-group half-width">
                <label for="grade">GRADE/FORM:</label>
                <input type="text" id="grade" name="grade">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group full-width">
                <label>EVENTS TABLE:</label>
                <table>
                    <thead>
                        <tr>
                            <th>EVENTS</th>
                            <th>PERSONAL BEST</th>
                            <th>DATE</th>
                            <th>MEET & LOCATION</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><input type="text" name="event1" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="pb1" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="date1" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="meet1" style="border: none; width: 100%;"></td>
                        </tr>
                        <tr>
                            <td><input type="text" name="event2" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="pb2" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="date2" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="meet2" style="border: none; width: 100%;"></td>
                        </tr>
                        <tr>
                            <td><input type="text" name="event3" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="pb3" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="date3" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="meet3" style="border: none; width: 100%;"></td>
                        </tr>
                        <tr>
                            <td><input type="text" name="event4" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="pb4" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="date4" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="meet4" style="border: none; width: 100%;"></td>
                        </tr>
                        <tr>
                            <td><input type="text" name="event5" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="pb5" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="date5" style="border: none; width: 100%;"></td>
                            <td><input type="text" name="meet5" style="border: none; width: 100%;"></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">PARENT/GUARDIAN INFORMATION</div>
        
        <div class="form-row">
            <div class="form-group full-width">
                <label for="mother">MOTHER/GUARDIAN:</label>
                <input type="text" id="mother" name="mother">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group full-width">
                <label for="mother_address">ADDRESS:</label>
                <input type="text" id="mother_address" name="mother_address">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group half-width">
                <label for="mother_phone">PHONE:</label>
                <input type="tel" id="mother_phone" name="mother_phone">
            </div>
            <div class="form-group half-width">
                <label for="mother_email">EMAIL:</label>
                <input type="email" id="mother_email" name="mother_email">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group full-width">
                <label for="father">FATHER/GUARDIAN:</label>
                <input type="text" id="father" name="father">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group full-width">
                <label for="father_address">ADDRESS:</label>
                <input type="text" id="father_address" name="father_address">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group half-width">
                <label for="father_phone">PHONE:</label>
                <input type="tel" id="father_phone" name="father_phone">
            </div>
            <div class="form-group half-width">
                <label for="father_email">EMAIL:</label>
                <input type="email" id="father_email" name="father_email">
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">SIGNATURES OF APPROVAL</div>
        
        <div class="form-row">
            <div class="form-group">
                <label>PARENT/GUARDIAN:</label>
                <div class="signature-line"></div>
            </div>
            <div class="form-group">
                <label for="parent_date">DATE:</label>
                <input type="date" id="parent_date" name="parent_date">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label>ATHLETE:</label>
                <div class="signature-line"></div>
            </div>
            <div class="form-group">
                <label for="athlete_date">DATE:</label>
                <input type="date" id="athlete_date" name="athlete_date">
            </div>
        </div>

        <div class="form-row">
            <div class="form-group">
                <label>473 MVP REP.:</label>
                <div class="signature-line"></div>
            </div>
            <div class="form-group">
                <label for="mvp_date">DATE:</label>
                <input type="date" id="mvp_date" name="mvp_date">
            </div>
        </div>
    </div>

    <script>
        // Add some basic form validation
        document.addEventListener('DOMContentLoaded', function() {
            const form = document.querySelector('body');
            
            // Auto-calculate age from date of birth
            const dobInput = document.getElementById('dob');
            const ageInput = document.getElementById('age');
            
            dobInput.addEventListener('change', function() {
                if (this.value) {
                    const birthDate = new Date(this.value);
                    const today = new Date();
                    let age = today.getFullYear() - birthDate.getFullYear();
                    const monthDiff = today.getMonth() - birthDate.getMonth();
                    
                    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
                        age--;
                    }
                    
                    ageInput.value = age;
                }
            });
        });
    </script>
</body>
</html>
    """
    
    # Save the HTML file
    html_path = "static/registrations/473_mvp_membership_form.html"
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"HTML form created successfully: {html_path}")
    return html_path

if __name__ == "__main__":
    # Ensure the registrations directory exists
    os.makedirs("static/registrations", exist_ok=True)
    
    # Create the HTML form
    html_path = create_html_form()
    
    print(f"Form created successfully!")
    print(f"HTML form: {html_path}")
    print("\nThe HTML form can be opened in a web browser and filled out interactively.")
    print("Click the 'Print/Save as PDF' button to save as PDF.")
    print("The form includes auto-calculation of age from date of birth.")
