from django.contrib import admin
from django.utils.html import format_html
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Count, Q
from .models import Section, Student, Attendance
from .forms import BulkAttendanceForm
import csv
from django.http import HttpResponse


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'student_count', 'created_at']
    list_filter = ['teacher', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    
    def student_count(self, obj):
        count = obj.get_student_count()
        return format_html(
            '<span style="font-weight: bold; color: #0066cc;">{}</span>',
            count
        )
    student_count.short_description = 'Students'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(student_count=Count('students'))
        return qs


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'get_full_name', 'email', 'section', 'attendance_percentage']
    list_filter = ['section', 'date_joined']
    search_fields = ['roll_number', 'first_name', 'last_name', 'email']
    readonly_fields = ['date_joined']
    list_per_page = 50
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('roll_number', 'first_name', 'last_name', 'email')
        }),
        ('Section Details', {
            'fields': ('section', 'date_joined')
        }),
    )
    
    def attendance_percentage(self, obj):
        percentage = obj.get_attendance_percentage()
        if percentage is None:
            return format_html('<span style="color: #999;">No records</span>')
        
        # Color coding based on percentage
        if percentage >= 75:
            color = '#28a745'  # Green
        elif percentage >= 50:
            color = '#ffc107'  # Yellow
        else:
            color = '#dc3545'  # Red
        
        return format_html(
            '<span style="font-weight: bold; color: {};">{}%</span>',
            color,
            percentage
        )
    attendance_percentage.short_description = 'Attendance %'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student_roll', 'student_name', 'section', 'date', 'status_badge', 'marked_by']
    list_filter = ['status', 'date', 'student__section']
    search_fields = ['student__roll_number', 'student__first_name', 'student__last_name']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 100
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('student', 'date', 'status', 'remarks')
        }),
        ('Metadata', {
            'fields': ('marked_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def student_roll(self, obj):
        return obj.student.roll_number
    student_roll.short_description = 'Roll No'
    student_roll.admin_order_field = 'student__roll_number'
    
    def student_name(self, obj):
        return obj.student.get_full_name()
    student_name.short_description = 'Student Name'
    
    def section(self, obj):
        return obj.student.section.name
    section.short_description = 'Section'
    section.admin_order_field = 'student__section__name'
    
    def status_badge(self, obj):
        if obj.status == 'P':
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 3px;">Present</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 3px;">Absent</span>'
            )
    status_badge.short_description = 'Status'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only on creation
            obj.marked_by = request.user
        super().save_model(request, obj, form, change)
    
    # Custom admin URLs for bulk actions
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('bulk-mark/', self.admin_site.admin_view(self.bulk_mark_attendance), name='attendance_bulk_mark'),
            path('export-csv/', self.admin_site.admin_view(self.export_csv), name='attendance_export_csv'),
        ]
        return custom_urls + urls
    
    def bulk_mark_attendance(self, request):
        """Custom view for marking attendance for entire section"""
        if request.method == 'POST':
            form = BulkAttendanceForm(request.POST)
            if form.is_valid():
                section = form.cleaned_data['section']
                date = form.cleaned_data['date']
                status = form.cleaned_data['status']
                
                students = Student.objects.filter(section=section)
                created_count = 0
                skipped_count = 0
                
                for student in students:
                    # Check if attendance already exists
                    existing = Attendance.objects.filter(student=student, date=date).exists()
                    if not existing:
                        Attendance.objects.create(
                            student=student,
                            date=date,
                            status=status,
                            marked_by=request.user
                        )
                        created_count += 1
                    else:
                        skipped_count += 1
                
                messages.success(
                    request,
                    f'Marked attendance for {created_count} students. {skipped_count} already marked.'
                )
                return redirect('admin:attendance_system_attendance_changelist')
        else:
            form = BulkAttendanceForm()
        
        context = {
            'form': form,
            'title': 'Bulk Mark Attendance',
            'site_header': 'Attendance System',
            'has_permission': True,
        }
        return render(request, 'admin/bulk_attendance.html', context)
    
    def export_csv(self, request):
        """Export attendance records to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="attendance_export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Roll Number', 'Student Name', 'Section', 'Date', 'Status', 'Remarks'])
        
        attendances = Attendance.objects.select_related('student', 'student__section').all()
        
        # Apply filters from GET parameters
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
                attendance.remarks or ''
            ])
        
        return response


# Customize admin site
admin.site.site_header = "Attendance Management System"
admin.site.site_title = "Attendance Admin"
admin.site.index_title = "Welcome to Attendance Management"
