from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from functools import wraps
import os
from bs4 import BeautifulSoup
import re
import PyPDF2
import openpyxl
import xlrd
try:
    import pandas as pd
except ImportError:
    pd = None
    print("Warning: pandas module not found. Excel/CSV features will be disabled.")
from io import BytesIO
import json
from datetime import datetime

app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.secret_key = 'examnav_secret_key'
CORS(app)

# ============================================
# DATABASE CONFIGURATION
# ============================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'exam_hall_db'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_database():
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            # Create students table (DIRECTIONS REMOVED)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    register_number VARCHAR(20) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    block VARCHAR(50) NOT NULL,
                    floor VARCHAR(20) NOT NULL,
                    room VARCHAR(20) NOT NULL,
                    seat VARCHAR(20) NOT NULL,
                    exam VARCHAR(100) NOT NULL,
                    directions TEXT,
                    department VARCHAR(100),
                    hall_name VARCHAR(100),
                    reg_range_start VARCHAR(50),
                    reg_range_end VARCHAR(50),
                    exam_date DATE,
                    exam_time VARCHAR(50),
                    course_name VARCHAR(200),
                    scheme VARCHAR(100),
                    semester VARCHAR(50),
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create admin users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS admin_users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    email VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Create hall_allocations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hall_allocations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    register_number VARCHAR(20) UNIQUE NOT NULL,
                    hall_name VARCHAR(100) NOT NULL,
                    exam_date DATE,
                    exam_time VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Initialize default admin user if none exists
            cursor.execute("SELECT COUNT(*) FROM admin_users")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO admin_users (username, password_hash, email)
                    VALUES (%s, %s, %s)
                """, ('admin', 'admin123', 'admin@example.com'))
                print("Default admin user created!")

            connection.commit()
            print("Database initialized successfully!")
        finally:
            cursor.close()
            connection.close()

init_database()

# ============================================
# AUTH DECORATOR
# ============================================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================
# MAIN ROUTES (FOR THE BROWSER)
# ============================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/student')
def student_page():
    return render_template('student.html')

@app.route('/navigation')
def navigation():
    return render_template('navigation.html')

def derive_dept_from_hall(hall_name):
    hall = hall_name.upper()
    if any(p in hall for p in ['CS', 'IT']): return 'Computer Science Dept'
    if 'EC' in hall: return 'Electronics & Communication'
    if 'EE' in hall: return 'Electrical & Electronics Dept'
    if 'CE' in hall: return 'Civil Engineering Dept'
    if any(p in hall for p in ['ME', 'MT']): return 'Mechanical Engineering Dept'
    return 'General'

@app.route('/search', methods=['POST'])
def search():
    # Gets reg_no from the HTML form in student.html
    reg_no = request.form.get('reg_no', '').strip().upper()
    print(f"Searching for: '{reg_no}'")
    
    connection = get_db_connection()
    if not connection:
        return render_template('student.html', error="Database connection failed. Please try again later.")
    
    cursor = connection.cursor(dictionary=True)
    
    # Query hall_allocations table directly
    query = """
        SELECT 
            register_number,
            hall_name,
            exam_date,
            exam_time
        FROM hall_allocations
        WHERE register_number = %s
    """
    
    cursor.execute(query, (reg_no,))
    allocation = cursor.fetchone()
    
    connection.close()

    if allocation:
        hall = allocation['hall_name']
        dept = derive_dept_from_hall(hall)
        
        # Prepare data for result template
        student_data = {
            'register_number': allocation['register_number'],
            'hall_name': hall,
            'exam_date': allocation['exam_date'],
            'exam_time': allocation['exam_time'],
            'room': hall,  # For template compatibility
            'department': dept,
            'block': 'Main Block',  # Default
            'floor': 'TBD',  # Will be derived by map JS
            'seat': 'Allocated',  # Default
            'name': 'Student',  # Default
            'exam': f"Exam at {hall}",
            'directions': f"Proceed to {hall}"
        }
        return render_template('result.html', student=student_data)
    else:
        # No allocation found
        return render_template('student.html', error="No hall allocation found for this register number")



@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin_users WHERE username = %s AND password_hash = %s", (user, pw))
        admin = cursor.fetchone()
        connection.close()

        if admin:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        return render_template('admin_login.html', error="Invalid Credentials")
    
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM hall_allocations ORDER BY register_number")
    students = cursor.fetchall()  # Keep variable name for template compatibility
    connection.close()
    return render_template('admin_dashboard.html', students=students)


def generate_reg_numbers_in_range(start, end):
    """
    Generate all registration numbers between start and end.
    Example: LTLY22CE048 to LTLY22CE066 generates all numbers from 048 to 066
    """
    import re
    
    # Extract numeric suffix and prefix
    start_match = re.search(r'(\d+)$', start)
    end_match = re.search(r'(\d+)$', end)
    
    if not start_match or not end_match:
        # If can't parse range, return just the start
        return [start]
    
    start_num = int(start_match.group(1))
    end_num = int(end_match.group(1))
    prefix = start[:start_match.start()]
    
    # Determine padding (number of digits)
    padding = len(start_match.group(1))
    
    # Generate all numbers in range
    reg_numbers = []
    for num in range(start_num, end_num + 1):
        reg_number = f"{prefix}{str(num).zfill(padding)}"
        reg_numbers.append(reg_number)
    
    return reg_numbers

def is_in_range(reg_no, start, end):
    """
    Check if a registration number falls within a range.
    Handles various formats like LTLY22CE048, 21CS101, etc.
    """
    # Extract numeric parts for comparison
    import re
    
    # Try to extract the numeric suffix
    reg_match = re.search(r'(\d+)$', reg_no)
    start_match = re.search(r'(\d+)$', start)
    end_match = re.search(r'(\d+)$', end)
    
    if reg_match and start_match and end_match:
        reg_num = int(reg_match.group(1))
        start_num = int(start_match.group(1))
        end_num = int(end_match.group(1))
        
        # Extract prefix (everything before the number)
        reg_prefix = reg_no[:reg_match.start()]
        start_prefix = start[:start_match.start()]
        
        # Check if prefixes match and number is in range
        if reg_prefix == start_prefix:
            return start_num <= reg_num <= end_num
    
    return False

def derive_department(reg_no):
    """Derive department from register number"""
    if "CS" in reg_no:
        return "Computer Science Engineering"
    elif "EC" in reg_no:
        return "Electronics & Communication Engineering"
    elif "EE" in reg_no:
        return "Electrical & Electronics Engineering"
    elif "IT" in reg_no:
        return "Information Technology"
    elif "ME" in reg_no:
        return "Mechanical Engineering"
    return "Unknown"

@app.route('/admin/upload_html', methods=['POST'])
@admin_required
def upload_html():
    if 'file' not in request.files:
        return render_template('admin_dashboard.html', error="No file part")
    
    file = request.files['file']
    if file.filename == '':
        return render_template('admin_dashboard.html', error="No selected file")
    
    if file and file.filename.endswith('.html'):
        try:
            content = file.read().decode('utf-8', errors='ignore')
            soup = BeautifulSoup(content, 'html.parser')
            
            students_to_add = []
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    text_cols = [col.get_text(strip=True) for col in cols]
                    
                    # Look for Register Number pattern (e.g., 21CS001)
                    reg_no = None
                    room = None
                    
                    for text in text_cols:
                        if re.match(r'\d{2}[A-Z]{2}\d{3}', text):
                            reg_no = text
                            break
                    
                    if reg_no:
                        # Assumption: Room/Class is in one of the other columns
                        # We'll take the column that looks most like a room (not the reg no)
                        for text in text_cols:
                            if text != reg_no and len(text) < 20 and len(text) > 1:
                                room = text # Simple heuristic
                                # If we find a keyword like "Hall" or "Room", prefer that
                                if "Hall" in text or "Room" in text:
                                    break
                        
                        if room:
                             # Default values for other fields since they are not in the HTML
                            students_to_add.append({
                                'register_number': reg_no,
                                'name': 'Student', # Placeholder
                                'block': 'Main Block', # Default
                                'floor': 'Ground', # Default
                                'room': room,
                                'seat': 'Allocated',
                                'exam': 'Exam',
                                'directions': 'Check notice board',
                                'department': derive_department(reg_no)
                            })
            
            if not students_to_add:
                return render_template('admin_dashboard.html', error="No valid student data found in HTML file")

            # Database insertion
            connection = get_db_connection()
            cursor = connection.cursor()
            
            # Option: Clear existing data? User said "instead of predetermined data"
            # so likely wants to replace.
            cursor.execute("TRUNCATE TABLE students")
            
            insert_query = """
                INSERT INTO students (register_number, name, block, floor, room, seat, exam, directions, department)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            count = 0
            for s in students_to_add:
                try:
                    cursor.execute(insert_query, (
                        s['register_number'],
                        s['name'],
                        s['block'],
                        s['floor'],
                        s['room'],
                        s['seat'],
                        s['exam'],
                        s['directions'],
                        s['department']
                    ))
                    count += 1
                except Error as e:
                    print(f"Skipping {s['register_number']}: {e}")
            
            connection.commit()
            cursor.close()
            connection.close()
            
            return redirect(url_for('admin_dashboard'))
            
        except Exception as e:
            print(f"Error parsing HTML: {e}")
            return render_template('admin_dashboard.html', error=f"Error parsing file: {e}")

    return render_template('admin_dashboard.html', error="Invalid file type. Please upload HTML.")

# ============================================
# MULTI-FORMAT FILE PARSING UTILITIES
# ============================================

def extract_registration_ranges(text):
    """
    Extract registration number ranges from text.
    Handles formats like:
    - LTLY22CE048-LTLY22CE066
    - TLY19CE005-TLY19CE017
    - 21CS101 to 21CS150
    """
    ranges = []
    
    # Normalize delimiters
    text = text.replace(' to ', '-').replace(' TO ', '-')
    
    # Pattern for range with hyphen: [PREFIX][YEAR][DEPT][NUM]-[PREFIX][YEAR][DEPT][NUM]
    # Handles both LTLY and TLY
    range_pattern = r'([A-Z]{1,4}\d{2}[A-Z]{2,3}\d{1,4})\s*-\s*([A-Z]{1,4}\d{2}[A-Z]{2,3}\d{1,4})'
    range_matches = re.findall(range_pattern, text.upper())
    
    for start, end in range_matches:
        ranges.append({'start': start, 'end': end, 'type': 'range'})
    
    # If no ranges found, look for individual numbers
    if not ranges:
        reg_pattern = r'\b([A-Z]{1,4}\d{2}[A-Z]{2,3}\d{1,4}|\d{2}[A-Z]{2}\d{3})\b'
        individual_matches = re.findall(reg_pattern, text.upper())
        
        if individual_matches:
            for reg in individual_matches:
                ranges.append({'start': reg, 'end': reg, 'type': 'individual'})
    
    return ranges

def detect_hall_names(text):
    """
    Detect hall/classroom names from text.
    Looks for patterns like: CS1, Hall A, Room 101, LH-101, SEMINAR HALL, etc.
    """
    norm_text = text.replace('_', ' ')
    
    hall_patterns = [
        r'\b(Hall\s+[A-Z0-9]+)\b',
        r'\b(Room\s+[A-Z0-9]+)\b',
        r'\b(LH\s*-?\s*\d{1,3})\b',
        r'\b(Class\s*[A-Z])\b', 
        r'\b([A-Z]{2,4}\s*-?\s*\d{1,3})\b', # CS1, LH-101, ME4, CE101
        r'\b(SEMINAR\s*HALL(?:\\s*\\d+)?)\b', 
        r'\b(DRAWING\s*HALL(?:\\s*\\d+)?)\b',
        r'\b(LAB\s*[A-Z]?)\b',
        r'\b(STAFF\s*ROOM)\b',
        r'\b(WORKSHOP)\b'
    ]
    
    halls = []
    for pattern in hall_patterns:
        matches = re.findall(pattern, norm_text, re.IGNORECASE)
        for m in matches:
            halls.append(re.sub(r'\s+', ' ', m.strip().upper()))
    
    return list(set(halls))

def extract_exam_metadata(text):
    """
    Extract exam metadata like date, time, course, scheme, semester
    """
    metadata = {
        'date': None,
        'time': None,
        'course': None,
        'scheme': None,
        'semester': None
    }
    
    # Date patterns
    date_patterns = [
        r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
        r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})'
    ]
    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            metadata['date'] = match.group(1)
            break
    
    # Time pattern
    time_match = re.search(r'(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?)', text)
    if time_match:
        metadata['time'] = time_match.group(1)
    
    # Semester pattern
    sem_match = re.search(r'(Semester\s+[IVX0-9]+|Sem\s+[IVX0-9]+|[IVX0-9]+\s+Sem)', text, re.IGNORECASE)
    if sem_match:
        metadata['semester'] = sem_match.group(1)
    
    # Scheme pattern
    scheme_match = re.search(r'(Scheme\s*:?\s*[A-Z0-9-]+)', text, re.IGNORECASE)
    if scheme_match:
        metadata['scheme'] = scheme_match.group(1)
    
    return metadata

def parse_html_file(file_content):
    """Parse HTML file and extract hall assignments"""
    soup = BeautifulSoup(file_content, 'html.parser')
    assignments = []
    
    # Get all text for metadata extraction
    all_text = soup.get_text()
    metadata = extract_exam_metadata(all_text)
    
    current_hall = None
    
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            cols = row.find_all(['td', 'th'])
            text_cols = [col.get_text(strip=True) for col in cols]
            row_text = ' '.join(text_cols)
            
            # Extract hall names and registration ranges
            halls = detect_hall_names(row_text)
            ranges = extract_registration_ranges(row_text)
            
            if halls:
                current_hall = halls[0]  # Take the first detected hall as primary
            
            if current_hall and ranges:
                for reg_range in ranges:
                    assignments.append({
                        'hall_name': current_hall,
                        'reg_range_start': reg_range['start'],
                        'reg_range_end': reg_range['end'],
                        **metadata
                    })
    
    return assignments

def parse_pdf_file(file_stream):
    """Parse PDF file and extract hall assignments"""
    assignments = []
    
    try:
        pdf_reader = PyPDF2.PdfReader(file_stream)
        all_text = ""
        
        for page in pdf_reader.pages:
            all_text += page.extract_text() + "\n"
        
        metadata = extract_exam_metadata(all_text)
        
        current_hall = None
        
        # Split into lines and process
        lines = all_text.split('\n')
        for line in lines:
            halls = detect_hall_names(line)
            ranges = extract_registration_ranges(line)
            
            if halls:
                current_hall = halls[0]
            
            if current_hall and ranges:
                for reg_range in ranges:
                    assignments.append({
                        'hall_name': current_hall,
                        'reg_range_start': reg_range['start'],
                        'reg_range_end': reg_range['end'],
                        **metadata
                    })
    except Exception as e:
        print(f"Error parsing PDF: {e}")
    
    return assignments

def parse_excel_file(file_stream, filename):
    """Parse Excel file (.xlsx or .xls) and extract hall assignments"""
    assignments = []
    
    try:
        if filename.endswith('.xlsx'):
            wb = openpyxl.load_workbook(file_stream)
            sheet = wb.active
            
            # Convert to list of lists
            data = []
            for row in sheet.iter_rows(values_only=True):
                data.append([str(cell) if cell is not None else '' for cell in row])
        else:  # .xls
            wb = xlrd.open_workbook(file_contents=file_stream.read())
            sheet = wb.sheet_by_index(0)
            
            data = []
            for row_idx in range(sheet.nrows):
                data.append([str(sheet.cell_value(row_idx, col_idx)) for col_idx in range(sheet.ncols)])
        
        # Extract metadata from all cells
        all_text = ' '.join([' '.join(row) for row in data])
        metadata = extract_exam_metadata(all_text)
        
        current_hall = None
        
        # Process each row
        for row in data:
            row_text = ' '.join(row)
            halls = detect_hall_names(row_text)
            ranges = extract_registration_ranges(row_text)
            
            if halls:
                current_hall = halls[0]
            
            if current_hall and ranges:
                for reg_range in ranges:
                    assignments.append({
                        'hall_name': current_hall,
                        'reg_range_start': reg_range['start'],
                        'reg_range_end': reg_range['end'],
                        **metadata
                    })
    except Exception as e:
        print(f"Error parsing Excel: {e}")
    
    return assignments

def parse_csv_file(file_stream):
    """Parse CSV file and extract hall assignments"""
    if pd is None:
        return []
    assignments = []
    
    try:
        df = pd.read_csv(file_stream)
        
        # Get all text for metadata
        all_text = df.to_string()
        metadata = extract_exam_metadata(all_text)
        
        current_hall = None
        
        # Process each row
        for _, row in df.iterrows():
            row_text = ' '.join([str(val) for val in row.values])
            halls = detect_hall_names(row_text)
            ranges = extract_registration_ranges(row_text)
            
            if halls:
                current_hall = halls[0]
            
            if current_hall and ranges:
                for reg_range in ranges:
                    assignments.append({
                        'hall_name': current_hall,
                        'reg_range_start': reg_range['start'],
                        'reg_range_end': reg_range['end'],
                        **metadata
                    })
    except Exception as e:
        print(f"Error parsing CSV: {e}")
    
    return assignments

def parse_text_file(file_content):
    """Parse plain text file and extract hall assignments"""
    assignments = []
    
    metadata = extract_exam_metadata(file_content)
    lines = file_content.split('\n')
    
    current_hall = None
    
    for line in lines:
        halls = detect_hall_names(line)
        ranges = extract_registration_ranges(line)
        
        if halls:
            current_hall = halls[0]
            
        if current_hall and ranges:
            for reg_range in ranges:
                assignments.append({
                    'hall_name': current_hall,
                    'reg_range_start': reg_range['start'],
                    'reg_range_end': reg_range['end'],
                    **metadata
                })
    
    return assignments

# ============================================
# MULTI-FORMAT UPLOAD ROUTE
# ============================================

@app.route('/admin/upload_file', methods=['POST'])
@admin_required
def upload_file():
    """Handle multi-format file uploads"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    filename = file.filename.lower()
    assignments = []
    
    try:
        # Detect file type and parse accordingly
        if filename.endswith('.html'):
            content = file.read().decode('utf-8', errors='ignore')
            assignments = parse_html_file(content)
        
        elif filename.endswith('.pdf'):
            file_stream = BytesIO(file.read())
            assignments = parse_pdf_file(file_stream)
        
        elif filename.endswith(('.xlsx', '.xls')):
            file_stream = BytesIO(file.read())
            assignments = parse_excel_file(file_stream, filename)
        
        elif filename.endswith('.csv'):
            file_stream = BytesIO(file.read())
            assignments = parse_csv_file(file_stream)
        
        elif filename.endswith('.txt'):
            content = file.read().decode('utf-8', errors='ignore')
            assignments = parse_text_file(content)
        
        else:
            return jsonify({'error': 'Unsupported file format. Please upload HTML, PDF, Excel, CSV, or TXT files.'}), 400
        
        if not assignments:
            return jsonify({'error': 'No valid hall assignments found in the file'}), 400
        
        # Return parsed data for preview
        return jsonify({
            'success': True,
            'data': assignments,
            'count': len(assignments)
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/admin/save_assignments', methods=['POST'])
@admin_required
def save_assignments():
    """Save previewed assignments to database"""
    try:
        data = request.get_json()
        assignments = data.get('assignments', [])
        
        if not assignments:
            return jsonify({'error': 'No assignments to save'}), 400
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Clear existing data
        cursor.execute("TRUNCATE TABLE students")
        
        # Insert new assignments
        insert_query = """
            INSERT INTO students (
                register_number, name, block, floor, room, seat, exam, 
                directions, department, hall_name, reg_range_start, reg_range_end,
                exam_date, exam_time, course_name, scheme, semester, notes
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        count = 0
        for assignment in assignments:
            try:
                # Generate individual entries for each registration in the range
                reg_start = assignment.get('reg_range_start', '')
                reg_end = assignment.get('reg_range_end', '')
                hall_name = assignment.get('hall_name', 'Unknown Hall')
                
                # Generate all registration numbers in the range
                reg_numbers = generate_reg_numbers_in_range(reg_start, reg_end)
                
                # Insert a record for each registration number
                for reg_number in reg_numbers:
                    cursor.execute(insert_query, (
                        reg_number,  # Individual registration number
                        'Student',  # Placeholder name
                        'Main Block',  # Default block
                        'Ground',  # Default floor
                        hall_name,  # Room is the hall name
                        'Allocated',  # Seat
                        assignment.get('course', 'Exam'),  # Exam
                        f"Proceed to {hall_name}",  # Directions
                        derive_department(reg_number),  # Department
                        hall_name,  # Hall name
                        reg_start,  # Range start (for reference)
                        reg_end,  # Range end (for reference)
                        assignment.get('date'),  # Exam date
                        assignment.get('time'),  # Exam time
                        assignment.get('course'),  # Course name
                        assignment.get('scheme'),  # Scheme
                        assignment.get('semester'),  # Semester
                        ''  # Notes
                    ))
                    count += 1
            except Error as e:
                print(f"Error inserting assignment: {e}")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': f'Successfully saved {count} student records',
            'count': count
        })
    
    except Exception as e:
        return jsonify({'error': f'Error saving assignments: {str(e)}'}), 500

# ============================================
# SINGLE HTML UPLOAD WITH UPSERT LOGIC
# ============================================

@app.route('/admin/upload_hall_plan', methods=['POST'])
@admin_required
def upload_hall_plan():
    """Single HTML upload - parse and store with upsert logic"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if not file.filename.lower().endswith('.html'):
        return jsonify({'error': 'Please upload an HTML file'}), 400
    
    try:
        # Parse HTML file
        content = file.read().decode('utf-8', errors='ignore')
        assignments = parse_html_file(content)
        
        if not assignments:
            return jsonify({'error': 'No hall assignments found in HTML'}), 400
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Upsert query - insert or update if duplicate
        upsert_query = """
            INSERT INTO hall_allocations (
                register_number, hall_name, exam_date, exam_time
            ) VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                hall_name = VALUES(hall_name),
                exam_date = VALUES(exam_date),
                exam_time = VALUES(exam_time)
        """
        
        inserted_count = 0
        updated_count = 0
        
        for assignment in assignments:
            reg_start = assignment.get('reg_range_start')
            reg_end = assignment.get('reg_range_end')
            hall_name = assignment.get('hall_name')
            exam_date = assignment.get('date')
            exam_time = assignment.get('time')
            
            # Expand range to individual registration numbers
            reg_numbers = generate_reg_numbers_in_range(reg_start, reg_end)
            
            for reg in reg_numbers:
                # Check if exists before insert
                cursor.execute("SELECT id FROM hall_allocations WHERE register_number = %s", (reg,))
                exists = cursor.fetchone()
                
                cursor.execute(upsert_query, (reg, hall_name, exam_date, exam_time))
                
                if exists:
                    updated_count += 1
                else:
                    inserted_count += 1
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': f'Processing complete: {inserted_count} new allocations, {updated_count} updated.',
            'inserted': inserted_count,
            'updated': updated_count,
            'total': inserted_count + updated_count
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing hall plan: {str(e)}'}), 500

@app.route('/admin/clear_allocations', methods=['POST'])
@admin_required
def clear_allocations():
    """Clear all hall allocations from database"""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("TRUNCATE TABLE hall_allocations")
        connection.commit()
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': 'All hall allocations have been cleared successfully.'
        })
    except Exception as e:
        return jsonify({'error': f'Error clearing allocations: {str(e)}'}), 500

@app.route('/api/export/csv', methods=['GET'])
@admin_required
def export_csv():
    """Export hall assignments as CSV"""
    if pd is None:
        return jsonify({'error': 'Pandas library not installed on server'}), 500
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students ORDER BY hall_name, reg_range_start")
        students = cursor.fetchall()
        connection.close()
        
        # Create CSV
        df = pd.DataFrame(students)
        output = BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name='hall_assignments.csv'
        )
    except Exception as e:
        return jsonify({'error': f'Error exporting CSV: {str(e)}'}), 500

@app.route('/admin/export/json', methods=['GET'])
@admin_required
def export_json():
    """Export hall assignments as JSON"""
    if pd is None:
        return jsonify({'error': 'Pandas library not installed on server'}), 500
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students ORDER BY hall_name, reg_range_start")
        students = cursor.fetchall()
        connection.close()
        
        # Convert datetime objects to strings
        for student in students:
            if student.get('exam_date'):
                student['exam_date'] = str(student['exam_date'])
            if student.get('created_at'):
                student['created_at'] = str(student['created_at'])
        
        output = BytesIO()
        output.write(json.dumps(students, indent=2).encode('utf-8'))
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/json',
            as_attachment=True,
            download_name='hall_assignments.json'
        )
    except Exception as e:
        return jsonify({'error': f'Error exporting JSON: {str(e)}'}), 500



def extract_registers(text):
    """
    Extracts register numbers from text, handling ranges like 'TLY23CS115-TLY23CS128'.
    """
    registers = []
    text = re.sub(r'\s+', ' ', text)  # Normalize whitespace

    # 1. Find and expand ranges: PREFIX123 - PREFIX129
    # Pattern looks for: (Prefix)(StartNum) - (Prefix)(EndNum) or (Prefix)(StartNum)-(EndNum)
    
    # Case A: Full range TLY23CS115 - TLY23CS128
    range_pattern_full = r'\b([A-Z0-9]+?)(\d+)\s*-\s*([A-Z0-9]+?)(\d+)\b'
    matches_full = list(re.finditer(range_pattern_full, text))
    
    for match in matches_full:
        full_str = match.group(0)
        p1, n1, p2, n2 = match.groups()
        
        if p1 == p2: # Prefixes must match
            try:
                s = int(n1)
                e = int(n2)
                width = len(n1)
                if s <= e:
                    for i in range(s, e + 1):
                        registers.append(f"{p1}{str(i).zfill(width)}")
                    # Remove from text to avoid re-matching
                    text = text.replace(full_str, " ")
            except ValueError:
                pass

    # Case B: Short range TLY23CS115 - 128 (if valid)
    # Implicitly handled if regex was adjusted, but let's stick to explicit first as safer.
    
    # 2. Find individual registers from remaining text
    # Assuming valid register: Alphanumeric, at least 4 chars, contains digits
    words = re.split(r'[,\s]+', text)
    for w in words:
        w = w.strip('.,()[]{}:;')
        if not w: continue
        # Filter heuristics
        if len(w) > 4 and any(c.isdigit() for c in w) and any(c.isalpha() for c in w):
             # basic check to avoid "Room101" if possible, but "TLY..." is fine
            registers.append(w)
            
    return list(set(registers)) # cleanup duplicates

@app.route('/admin/upload_pdf', methods=['POST'])
@admin_required
def upload_pdf():
    if 'file' not in request.files:
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
        
    if file:
        try:
            reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page in reader.pages:
                full_text += page.extract_text() + "\n"
                
            # Parse text for Room -> Students mapping
            # Simple State Machine Parser
            lines = full_text.split('\n')
            allocations = []
            
            # Heuristic: User might define room in a line like "Room: 101"
            # Or just "Room 101"
            # Or "Class A"
            
            current_room = "Unassigned"
            current_block = "Main Block" # Default
            
            # Regex for Room header
            room_header_pattern = r'(?:Room|Hall|Class|Block)\s*[:\-\s]\s*([A-Za-z0-9\-\s]+)'
            
            connection = get_db_connection()
            cursor = connection.cursor()
            
            count_inserted = 0
            
            for line in lines:
                line = line.strip()
                if not line: continue
                
                # Check for Room Header
                room_match = re.search(room_header_pattern, line, re.IGNORECASE)
                if room_match:
                    # Update current room context, but check if it's not just a student reg
                    # e.g. "Class A" is header.
                    candidate_room = room_match.group(1).strip()
                    if len(candidate_room) < 20: # Sanity check length
                        current_room = candidate_room
                        # Also check for Block info logic if needed, but lets simplify
                        if "Block" in line:
                             current_block = candidate_room # simple fallback
                        continue
                
                # Extract registers from line
                regs = extract_registers(line)
                for reg in regs:
                    # Upsert student
                    # We don't have Name/Exam/Seat from PDF often.
                    # Use defaults.
                    
                    # Check if exists
                    cursor.execute("SELECT id FROM students WHERE register_number = %s", (reg,))
                    existing = cursor.fetchone()
                    
                    if existing:
                        cursor.execute("""
                            UPDATE students 
                            SET room = %s, block = %s 
                            WHERE register_number = %s
                        """, (current_room, current_block, reg))
                    else:
                        cursor.execute("""
                            INSERT INTO students (register_number, name, block, floor, room, seat, exam, directions)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """, (reg, "Student " + reg, current_block, "Unknown", current_room, "Any", "Exam", "Check Board"))
                    
                    count_inserted += 1
            
            connection.commit()
            connection.close()
            
            return render_template('admin_dashboard.html', 
                                   success=f"Successfully processed PDF. Updated/Added {count_inserted} students.",
                                   students=get_all_students()) # Helper to refresh list
                                   
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            return render_template('admin_dashboard.html', error=f"Error processing PDF: {str(e)}", students=get_all_students())

    return redirect(url_for('admin_dashboard'))

def get_all_students():
    conn = get_db_connection()
    c = conn.cursor(dictionary=True)
    c.execute("SELECT * FROM students ORDER BY register_number")
    res = c.fetchall()
    conn.close()
    return res

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)