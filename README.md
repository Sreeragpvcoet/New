# Exam Navigator - Project Setup

This project is a campus navigation system designed for students to find their exam halls based on registration numbers. It features a Flask-based backend and a front-end for both student results and an administrator dashboard.

## Prerequisites

- **Python 3.x**
- **MySQL Server**

## Detailed Setup Instructions

The setup is summarized below. For more context, see the [Implementation Plan](file:///C:/Users/LENOVO/.gemini/antigravity/brain/a4f44cbb-60d8-4f10-b7cc-5fe297b0a9fe/implementation_plan.md).

### 1. Database Configuration

Ensure that MySQL is installed and running. Update your database configuration in the following files:

- `backend/app.py`
- `backend/init_db.py`

Update `DB_CONFIG` with your local MySQL credentials:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',     # Your MySQL username
    'password': 'root', # Your MySQL password
    'database': 'exam_hall_db'
}
```

### 2. Install Dependencies

In your terminal (from the project root or `backend/` directory), install the required Python packages:

```powershell
pip install flask flask-cors mysql-connector-python beautifulsoup4 PyPDF2 openpyxl xlrd pandas
```

### 3. Initialize the Database

The project includes an initialization script that creates the necessary database and tables, and populates them with sample data:

```powershell
python backend/init_db.py
```

### 4. Run the Application

Start the Flask development server:

```powershell
python backend/app.py
```

Once running, you can access the application through the following URLs:

- **Main Landing Page**: [http://localhost:5000](http://localhost:5000)
- **Student Search**: [http://localhost:5000/student](http://localhost:5000/student)
- **Campus Map**: [http://localhost:5000/navigation](http://localhost:5000/navigation)
- **Admin Dashboard**: [http://localhost:5000/admin_login](http://localhost:5000/admin_login)
  - **Username**: `admin`
  - **Password**: `admin123`

## Directory Structure

- `backend/`: Python Flask application, database initialization, and logic.
- `frontend/`: Templates for the user interface and static assets for CSS and JS.

---
*Created by Antigravity.*
