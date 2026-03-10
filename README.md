# Django Attendance Management System

A comprehensive Django-based attendance management system that allows teachers to manage multiple sections/classes, add students, and track daily attendance with detailed analytics and reporting.

## 📋 Features

### Core Features
- ✅ **Multi-Section Management**: Create and manage multiple classes/sections
- ✅ **Student Management**: Add students to sections with unique roll numbers
- ✅ **Daily Attendance Tracking**: Mark attendance as Present/Absent for each student
- ✅ **Duplicate Prevention**: System prevents duplicate attendance entries for the same student on the same date
- ✅ **Admin Customization**: Fully customized Django admin interface with color-coded statistics
- ✅ **Attendance Reports**: Filter and view attendance by section and date range

### Bonus Features
- 🎯 **Attendance Percentage**: Automatic calculation of attendance percentage for students and sections
- 📊 **Dashboard**: Interactive dashboard with real-time statistics
- 📈 **Analytics**: Visual progress bars and color-coded attendance indicators
- 💾 **CSV Export**: Export attendance reports to CSV for offline analysis
- 🎨 **Modern UI**: Clean, responsive Bootstrap 5 interface with gradient designs
- 🔍 **Search & Filter**: Advanced filtering options for students and attendance records
- 📱 **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices
- 👥 **Bulk Operations**: Mark attendance for entire sections at once

## 🏗️ Project Structure

```
attendance_management/
├── manage.py                          # Django management script
├── attendance_project/                # Main project directory
│   ├── __init__.py
│   ├── settings.py                    # Project settings
│   └── urls.py                        # Main URL configuration
└── attendance_system/                 # Attendance app
    ├── __init__.py
    ├── models.py                      # Database models
    ├── admin.py                       # Admin customization
    ├── views.py                       # View functions
    ├── urls.py                        # App URL patterns
    ├── forms.py                       # Django forms
    └── templates/                     # HTML templates
        ├── base.html                  # Base template
        ├── admin/
        │   └── bulk_attendance.html   # Bulk attendance marking
        └── attendance/
            ├── home.html              # Homepage
            ├── dashboard.html         # Statistics dashboard
            ├── section_list.html      # List all sections
            ├── section_detail.html    # Section details
            ├── student_list.html      # List all students
            ├── student_detail.html    # Student details
            ├── mark_attendance.html   # Mark attendance
            └── attendance_report.html # Attendance reports
```

## 📊 Database Models

### Section Model
- name (CharField) - Section name (unique)
- teacher (ForeignKey to User)
- description (TextField, optional)
- created_at (DateTimeField)

### Student Model
- roll_number (CharField) - Unique roll number
- first_name, last_name (CharField)
- email (EmailField, unique)
- section (ForeignKey to Section)
- date_joined (DateField)

**Constraint**: Each student belongs to exactly one section

### Attendance Model
- student (ForeignKey to Student)
- date (DateField)
- status (CharField) - 'P' for Present, 'A' for Absent
- remarks (TextField, optional)
- marked_by (ForeignKey to User)
- created_at, updated_at (DateTimeField)

**Constraint**: Unique together (student, date) - Prevents duplicate entries

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation Steps

1. **Navigate to the project directory**
   ```bash
   cd /path/to/attendance_management
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Django**
   ```bash
   pip install django
   ```

4. **Run migrations to create database tables**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser account**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create your admin account.

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main website: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 📖 Usage Guide

### Initial Setup

1. **Login to Admin Panel**
   - Go to http://127.0.0.1:8000/admin/
   - Login with your superuser credentials

2. **Create Sections**
   - Navigate to "Sections" in the admin panel
   - Click "Add Section"
   - Fill in section name, select teacher (yourself), and add optional description
   - Click "Save"

3. **Add Students**
   - Navigate to "Students" in the admin panel
   - Click "Add Student"
   - Fill in student details:
     - Roll number (must be unique)
     - First name and last name
     - Email address (must be unique)
     - Select the section
   - Click "Save"

### Marking Attendance

#### Method 1: Through Main Interface
1. Go to http://127.0.0.1:8000/
2. Click "Mark Attendance" in the navigation
3. Select section and date
4. Mark each student as Present or Absent
5. Use "Mark All Present" or "Mark All Absent" for quick marking
6. Click "Save Attendance"

#### Method 2: Through Admin Panel
1. Go to admin panel → Attendance
2. Click "Bulk Mark Attendance"
3. Select section, date, and default status
4. System will mark attendance for all students in the section

### Viewing Reports

1. **Dashboard**: 
   - View overall statistics
   - See today's attendance
   - Check section-wise performance

2. **Section Details**:
   - Click on any section to view all students
   - See individual attendance percentages
   - View color-coded performance indicators

3. **Student Details**:
   - Click on any student to view:
     - Complete attendance history
     - Last 7 days visualization
     - Overall statistics

4. **Attendance Reports**:
   - Filter by section and date range
   - View all attendance records
   - Export to CSV for further analysis

### Exporting Data

- From the Attendance Report page, click "Export to CSV"
- CSV file includes: Roll number, name, section, date, status
- Can be opened in Excel or Google Sheets

## 🎨 Admin Panel Features

### Customized Admin Interface

1. **Color-Coded Statistics**:
   - Green (≥75%): Good attendance
   - Yellow (50-74%): Average attendance
   - Red (<50%): Poor attendance

2. **Enhanced List Views**:
   - Student count for sections
   - Attendance percentage for students
   - Status badges (Present/Absent)

3. **Advanced Filtering**:
   - Filter by section, date, status
   - Search students by roll number or name
   - Date hierarchy for attendance records

4. **Bulk Actions**:
   - Mark attendance for entire sections
   - Export filtered records to CSV

## 🔐 Security Features

- CSRF protection enabled
- Password validation for user accounts
- Duplicate attendance prevention at model level
- Marked by tracking for audit trail
- Admin-only access to sensitive operations

## 📈 Performance Features

- Optimized database queries with select_related
- Efficient pagination (100 records per page)
- Indexed database fields for faster searches
- Cached statistics calculations

## 🎯 Assignment Requirements Checklist

✅ **Django Models & Relationships**
- Section model with teacher relationship
- Student model with section relationship (one-to-one constraint)
- Attendance model with proper constraints

✅ **Attendance Marking**
- Daily marking capability
- Present/Absent status
- Date-wise storage
- Duplicate prevention (unique_together constraint)

✅ **Admin Interface**
- Customized admin panels
- Easy attendance marking interface
- Bulk operations support

✅ **View Pages**
- Sections list and detail pages
- Students list and detail pages
- Attendance reports with filtering

✅ **Django ORM**
- All database operations use Django ORM
- No raw SQL queries
- Proper use of relationships and annotations

✅ **Clean Database Design**
- Normalized database structure
- Proper foreign keys
- Appropriate field types and constraints

✅ **Bonus Features**
- ✨ Attendance percentage calculation
- ✨ CSV export functionality
- ✨ Modern, clean UI with Bootstrap 5
- ✨ Dashboard with statistics
- ✨ Search and filter capabilities
- ✨ Responsive design

## 🛠️ Technology Stack

- **Backend**: Django 4.x
- **Database**: SQLite (default, can be changed to PostgreSQL/MySQL)
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Icons**: Bootstrap Icons
- **Charts**: Progress bars and visual indicators

## 📝 Notes for Submission

1. **Database**: 
   - The project uses SQLite by default (db.sqlite3)
   - For production, switch to PostgreSQL or MySQL

2. **Secret Key**: 
   - Current secret key is for development only
   - Generate new secret key for production

3. **Debug Mode**: 
   - DEBUG is set to True for development
   - Set to False in production

4. **Static Files**: 
   - Run `python manage.py collectstatic` before deployment

## 🐛 Troubleshooting

### Common Issues

1. **"No module named django"**
   - Solution: Install Django with `pip install django`

2. **"Table doesn't exist"**
   - Solution: Run migrations with `python manage.py migrate`

3. **"Duplicate entry" error**
   - Solution: The system already has attendance for that student on that date

4. **Admin panel not styled**
   - Solution: Run `python manage.py collectstatic`

## 📞 Support

For issues or questions:
- Check Django documentation: https://docs.djangoproject.com/
- Review error messages in the console
- Check database migrations with `python manage.py showmigrations`

## 📜 License

This project is created for educational purposes as part of a Django assignment.

---

**Created with ❤️ using Django**
