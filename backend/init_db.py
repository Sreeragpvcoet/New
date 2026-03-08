"""
Database Initialization Script
Populates the database with sample student data
"""

import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Change to your MySQL username
    'password': 'root',  # Change to your MySQL password
}

# Sample student data
SAMPLE_STUDENTS = [
    {
        "registerNumber": "21CS001",
        "name": "Arun Kumar",
        "block": "Block A",
        "floor": "Ground Floor",
        "room": "A101",
        "seat": "15",
        "exam": "Data Structures",
        "directions": "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A101 on the left corridor"
    },
    {
        "registerNumber": "21CS002",
        "name": "Priya Sharma",
        "block": "Block A",
        "floor": "Ground Floor",
        "room": "A102",
        "seat": "23",
        "exam": "Data Structures",
        "directions": "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A102 on the right corridor"
    },
    {
        "registerNumber": "21CS003",
        "name": "Rahul Verma",
        "block": "Block B",
        "floor": "First Floor",
        "room": "B201",
        "seat": "8",
        "exam": "Algorithms",
        "directions": "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B201 is straight ahead"
    },
    {
        "registerNumber": "21CS004",
        "name": "Sneha Patel",
        "block": "Block B",
        "floor": "First Floor",
        "room": "B202",
        "seat": "12",
        "exam": "Algorithms",
        "directions": "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B202 is on the right"
    },
    {
        "registerNumber": "21CS005",
        "name": "Vikram Singh",
        "block": "Block C",
        "floor": "Second Floor",
        "room": "C301",
        "seat": "5",
        "exam": "DBMS",
        "directions": "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C301 is the first room"
    },
    {
        "registerNumber": "21EC001",
        "name": "Kavya Reddy",
        "block": "Block A",
        "floor": "Ground Floor",
        "room": "A103",
        "seat": "30",
        "exam": "Networks",
        "directions": "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A103 on the left corridor"
    },
    {
        "registerNumber": "21EC002",
        "name": "Arjun Nair",
        "block": "Block A",
        "floor": "Ground Floor",
        "room": "A104",
        "seat": "45",
        "exam": "Networks",
        "directions": "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A104 on the right corridor"
    },
    {
        "registerNumber": "21ME001",
        "name": "Deepak Joshi",
        "block": "Block B",
        "floor": "First Floor",
        "room": "B203",
        "seat": "18",
        "exam": "Operating Systems",
        "directions": "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B203 is on the left"
    },
    {
        "registerNumber": "21ME002",
        "name": "Ananya Das",
        "block": "Block B",
        "floor": "First Floor",
        "room": "B204",
        "seat": "27",
        "exam": "Operating Systems",
        "directions": "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B204 is at the end"
    },
    {
        "registerNumber": "21IT001",
        "name": "Rohan Gupta",
        "block": "Block C",
        "floor": "Second Floor",
        "room": "C302",
        "seat": "9",
        "exam": "Machine Learning",
        "directions": "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C302 is next to C301"
    },
    {
        "registerNumber": "21IT002",
        "name": "Meera Iyer",
        "block": "Block C",
        "floor": "Second Floor",
        "room": "C303",
        "seat": "14",
        "exam": "Machine Learning",
        "directions": "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C303 in the middle corridor"
    },
    {
        "registerNumber": "21CS006",
        "name": "Karthik Menon",
        "block": "Block C",
        "floor": "Second Floor",
        "room": "C304",
        "seat": "55",
        "exam": "Data Structures",
        "directions": "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C304 (Large Hall) at the end"
    },
    {
        "registerNumber": "21CS007",
        "name": "Divya Krishnan",
        "block": "Block A",
        "floor": "Ground Floor",
        "room": "A101",
        "seat": "8",
        "exam": "DBMS",
        "directions": "Enter main gate → Turn right → Block A is the first building → Enter ground floor → Room A101 on the left corridor"
    },
    {
        "registerNumber": "21EC003",
        "name": "Sanjay Pillai",
        "block": "Block B",
        "floor": "First Floor",
        "room": "B201",
        "seat": "22",
        "exam": "Networks",
        "directions": "Enter main gate → Walk straight → Block B is on the left → Take stairs/lift to first floor → Room B201 is straight ahead"
    },
    {
        "registerNumber": "21ME003",
        "name": "Pooja Desai",
        "block": "Block C",
        "floor": "Second Floor",
        "room": "C301",
        "seat": "31",
        "exam": "Algorithms",
        "directions": "Enter main gate → Turn left → Block C (Library Block) → Take stairs to second floor → Room C301 is the first room"
    }
]

def create_database():
    """Create the exam_hall_db database"""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS exam_hall_db")
            print("✓ Database 'exam_hall_db' created successfully!")
            cursor.close()
            connection.close()
            
    except Error as e:
        print(f"✗ Error creating database: {e}")

def populate_students():
    """Populate the students table with sample data"""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database='exam_hall_db'
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Insert sample students
            insert_query = """
                INSERT INTO students (register_number, name, block, floor, room, seat, exam, directions, department)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            success_count = 0
            for student in SAMPLE_STUDENTS:
                try:
                    cursor.execute(insert_query, (
                        student['registerNumber'],
                        student['name'],
                        student['block'],
                        student['floor'],
                        student['room'],
                        student['seat'],
                        student['exam'],
                        student['directions'],
                        'Unknown' # Default department for sample data
                    ))
                    success_count += 1
                except Error as e:
                    print(f"  - Skipping {student['registerNumber']}: {e}")
            
            connection.commit()
            print(f"✓ Inserted {success_count} students successfully!")
            
            cursor.close()
            connection.close()
            
    except Error as e:
        print(f"✗ Error populating students: {e}")

def create_admin_user():
    """Create a default admin user"""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database='exam_hall_db'
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create admin user
            # NOTE: In production, use proper password hashing (bcrypt, argon2, etc.)
            cursor.execute("""
                INSERT INTO admin_users (username, password_hash, email)
                VALUES (%s, %s, %s)
            """, ('admin', 'admin123', 'admin@example.com'))  # Change password in production!
            
            connection.commit()
            print("✓ Admin user created!")
            print("  Username: admin")
            print("  Password: admin123")
            print("  ⚠️  CHANGE THIS PASSWORD IN PRODUCTION!")
            
            cursor.close()
            connection.close()
            
    except Error as e:
        if "Duplicate entry" in str(e):
            print("  - Admin user already exists")
        else:
            print(f"✗ Error creating admin user: {e}")

def main():
    """Main initialization function"""
    print("=" * 50)
    print("Exam Hall Database Initialization")
    print("=" * 50)
    print()
    
    print("Step 1: Creating database...")
    create_database()
    print()
    
    print("Step 2: Populating students...")
    populate_students()
    print()
    
    print("Step 3: Creating admin user...")
    create_admin_user()
    print()
    
    print("=" * 50)
    print("Initialization complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Update DB_CONFIG in app.py with your MySQL credentials")
    print("2. Run: python app.py")
    print("3. Access the application at http://localhost:5000")
    print()

if __name__ == "__main__":
    main()
