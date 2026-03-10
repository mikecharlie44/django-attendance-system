from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Avg
from django.http import HttpResponse
from .models import Section, Student, Attendance
from .forms import AttendanceFilterForm, MarkAttendanceForm
from datetime import datetime, timedelta
import csv


def home(request):
    """Home page with overview statistics"""
    context = {
        'total_sections': Section.objects.count(),
        'total_students': Student.objects.count(),
        'total_attendance_records': Attendance.objects.count(),
        'sections': Section.objects.all()[:5]
    }
    return render(request, 'attendance/home.html', context)


def section_list(request):
    """List all sections"""
    sections = Section.objects.annotate(
        student_count=Count('students')
    ).order_by('name')
    
    context = {
        'sections': sections
    }
    return render(request, 'attendance/section_list.html', context)


def section_detail(request, section_id):
    """View details of a specific section"""
    section = get_object_or_404(Section, id=section_id)
    students = section.students.all().order_by('roll_number')
    
    # Calculate attendance statistics for each student
    student_stats = []
    for student in students:
        percentage = student.get_attendance_percentage()
        student_stats.append({
            'student': student,
            'percentage': percentage if percentage is not None else 0,
            'total_days': student.attendances.count(),
            'present_days': student.attendances.filter(status='P').count(),
            'absent_days': student.attendances.filter(status='A').count(),
        })
    
    context = {
        'section': section,
        'student_stats': student_stats,
    }
    return render(request, 'attendance/section_detail.html', context)


def student_list(request):
    """List all students with filtering"""
    students = Student.objects.select_related('section').all()
    
    # Filter by section if provided
    section_id = request.GET.get('section')
    if section_id:
        students = students.filter(section_id=section_id)
    
    # Search functionality
    search_query = request.GET.get('search')
    if search_query:
        students = students.filter(
            Q(roll_number__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    sections = Section.objects.all()
    
    context = {
        'students': students.order_by('roll_number'),
        'sections': sections,
        'selected_section': section_id,
        'search_query': search_query
    }
    return render(request, 'attendance/student_list.html', context)


def student_detail(request, student_id):
    """View details of a specific student"""
    student = get_object_or_404(Student, id=student_id)
    attendances = student.attendances.all().order_by('-date')[:30]  # Last 30 records
    
    # Calculate statistics
    total_days = student.attendances.count()
    present_days = student.attendances.filter(status='P').count()
    absent_days = student.attendances.filter(status='A').count()
    percentage = student.get_attendance_percentage()
    
    # Last 7 days attendance
    seven_days_ago = datetime.now().date() - timedelta(days=7)
    recent_attendance = student.attendances.filter(date__gte=seven_days_ago).order_by('date')
    
    context = {
        'student': student,
        'attendances': attendances,
        'total_days': total_days,
        'present_days': present_days,
        'absent_days': absent_days,
        'percentage': percentage if percentage is not None else 0,
        'recent_attendance': recent_attendance
    }
    return render(request, 'attendance/student_detail.html', context)


@login_required
def mark_attendance(request):
    """Mark attendance for students in a section"""
    if request.method == 'POST':
        section_id = request.POST.get('section')
        date_str = request.POST.get('date')
        
        if not section_id or not date_str:
            messages.error(request, 'Please select section and date.')
            return redirect('mark_attendance')
        
        section = get_object_or_404(Section, id=section_id)
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Get all students in the section
        students = section.students.all()
        
        created_count = 0
        updated_count = 0
        error_count = 0
        
        for student in students:
            status = request.POST.get(f'student_{student.id}')
            if status:
                # Check if attendance already exists
                attendance, created = Attendance.objects.get_or_create(
                    student=student,
                    date=date,
                    defaults={'status': status, 'marked_by': request.user}
                )
                
                if created:
                    created_count += 1
                else:
                    # Update existing attendance
                    attendance.status = status
                    attendance.marked_by = request.user
                    attendance.save()
                    updated_count += 1
        
        if created_count > 0:
            messages.success(request, f'Attendance marked for {created_count} students.')
        if updated_count > 0:
            messages.info(request, f'Updated attendance for {updated_count} students.')
        
        return redirect('attendance_report')
    
    # GET request
    sections = Section.objects.all()
    selected_section = None
    students = []
    selected_date = datetime.now().date()
    
    # If section is selected, get students
    section_id = request.GET.get('section')
    date_str = request.GET.get('date')
    
    if date_str:
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
    
    if section_id:
        selected_section = get_object_or_404(Section, id=section_id)
        students = selected_section.students.all().order_by('roll_number')
        
        # Get existing attendance for the date
        existing_attendance = {}
        attendances = Attendance.objects.filter(
            student__in=students,
            date=selected_date
        )
        for attendance in attendances:
            existing_attendance[attendance.student.id] = attendance.status
        
        # Add existing status to students
        student_list = []
        for student in students:
            student_list.append({
                'student': student,
                'existing_status': existing_attendance.get(student.id, 'P')
            })
        students = student_list
    
    context = {
        'sections': sections,
        'selected_section': selected_section,
        'students': students,
        'selected_date': selected_date,
    }
    return render(request, 'attendance/mark_attendance.html', context)


def attendance_report(request):
    """View attendance reports with filtering"""
    form = AttendanceFilterForm(request.GET or None)
    
    attendances = Attendance.objects.select_related(
        'student', 'student__section'
    ).all().order_by('-date', 'student__roll_number')
    
    # Apply filters
    if form.is_valid():
        section = form.cleaned_data.get('section')
        start_date = form.cleaned_data.get('start_date')
        end_date = form.cleaned_data.get('end_date')
        
        if section:
            attendances = attendances.filter(student__section=section)
        if start_date:
            attendances = attendances.filter(date__gte=start_date)
        if end_date:
            attendances = attendances.filter(date__lte=end_date)
    
    # Pagination - limit to 100 records
    attendances = attendances[:100]
    
    # Calculate summary statistics
    total_records = attendances.count()
    present_count = attendances.filter(status='P').count()
    absent_count = attendances.filter(status='A').count()
    
    context = {
        'form': form,
        'attendances': attendances,
        'total_records': total_records,
        'present_count': present_count,
        'absent_count': absent_count,
    }
    return render(request, 'attendance/attendance_report.html', context)


def export_attendance_csv(request):
    """Export filtered attendance to CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Roll Number', 'Student Name', 'Section', 'Date', 'Status', 'Marked By'])
    
    # Apply same filters as report view
    attendances = Attendance.objects.select_related(
        'student', 'student__section', 'marked_by'
    ).all().order_by('-date', 'student__roll_number')
    
    section_id = request.GET.get('section')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if section_id:
        attendances = attendances.filter(student__section_id=section_id)
    if start_date:
        attendances = attendances.filter(date__gte=start_date)
    if end_date:
        attendances = attendances.filter(date__lte=end_date)
    
    for attendance in attendances:
        writer.writerow([
            attendance.student.roll_number,
            attendance.student.get_full_name(),
            attendance.student.section.name,
            attendance.date,
            attendance.get_status_display(),
            attendance.marked_by.username if attendance.marked_by else 'N/A'
        ])
    
    return response


def dashboard(request):
    """Dashboard with overall statistics"""
    # Overall statistics
    total_students = Student.objects.count()
    total_sections = Section.objects.count()
    total_attendance = Attendance.objects.count()
    
    # Today's attendance
    today = datetime.now().date()
    today_present = Attendance.objects.filter(date=today, status='P').count()
    today_absent = Attendance.objects.filter(date=today, status='A').count()
    today_total = today_present + today_absent
    
    # Section-wise statistics
    sections = Section.objects.annotate(
        student_count=Count('students')
    ).all()
    
    section_stats = []
    for section in sections:
        students = section.students.all()
        total_pct = 0
        count = 0
        for student in students:
            pct = student.get_attendance_percentage()
            if pct is not None:
                total_pct += pct
                count += 1
        
        avg_attendance = round(total_pct / count, 2) if count > 0 else 0
        
        section_stats.append({
            'section': section,
            'student_count': students.count(),
            'avg_attendance': avg_attendance
        })
    
    # Recent attendance records
    recent_attendance = Attendance.objects.select_related(
        'student', 'student__section'
    ).order_by('-created_at')[:10]
    
    context = {
        'total_students': total_students,
        'total_sections': total_sections,
        'total_attendance': total_attendance,
        'today_present': today_present,
        'today_absent': today_absent,
        'today_total': today_total,
        'today_percentage': round((today_present / today_total * 100), 2) if today_total > 0 else 0,
        'section_stats': section_stats,
        'recent_attendance': recent_attendance,
    }
    return render(request, 'attendance/dashboard.html', context)
