from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone


class Section(models.Model):
    """Represents a class/section"""
    name = models.CharField(max_length=100, unique=True)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sections')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_student_count(self):
        return self.students.count()
    
    def get_attendance_percentage(self, start_date=None, end_date=None):
        """Calculate overall attendance percentage for the section"""
        students = self.students.all()
        if not students:
            return 0
        
        total_present = 0
        total_records = 0
        
        for student in students:
            percentage = student.get_attendance_percentage(start_date, end_date)
            if percentage is not None:
                total_present += percentage
                total_records += 1
        
        return round(total_present / total_records, 2) if total_records > 0 else 0


class Student(models.Model):
    """Represents a student in a section"""
    roll_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='students')
    date_joined = models.DateField(default=timezone.now)
    
    class Meta:
        ordering = ['roll_number']
        unique_together = [['roll_number', 'section']]
    
    def __str__(self):
        return f"{self.roll_number} - {self.get_full_name()}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_attendance_percentage(self, start_date=None, end_date=None):
        """Calculate attendance percentage for a student"""
        attendances = self.attendances.all()
        
        if start_date:
            attendances = attendances.filter(date__gte=start_date)
        if end_date:
            attendances = attendances.filter(date__lte=end_date)
        
        total = attendances.count()
        if total == 0:
            return None
        
        present = attendances.filter(status='P').count()
        return round((present / total) * 100, 2)


class Attendance(models.Model):
    """Represents daily attendance record"""
    STATUS_CHOICES = [
        ('P', 'Present'),
        ('A', 'Absent'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')
    remarks = models.TextField(blank=True, null=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', 'student__roll_number']
        unique_together = [['student', 'date']]
        verbose_name_plural = 'Attendances'
    
    def __str__(self):
        return f"{self.student.roll_number} - {self.date} - {self.get_status_display()}"
    
    def clean(self):
        """Validate that no duplicate attendance exists"""
        if self.pk is None:  # Only for new records
            existing = Attendance.objects.filter(
                student=self.student,
                date=self.date
            ).exists()
            if existing:
                raise ValidationError(
                    f"Attendance for {self.student} on {self.date} already exists."
                )
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
