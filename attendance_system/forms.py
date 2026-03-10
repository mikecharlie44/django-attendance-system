from django import forms
from .models import Section, Student, Attendance
from django.utils import timezone


class BulkAttendanceForm(forms.Form):
    """Form for marking attendance for entire section"""
    section = forms.ModelChoiceField(
        queryset=Section.objects.all(),
        empty_label="Select Section",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date = forms.DateField(
        initial=timezone.now().date,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    status = forms.ChoiceField(
        choices=[('P', 'Present'), ('A', 'Absent')],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )


class AttendanceFilterForm(forms.Form):
    """Form for filtering attendance records"""
    section = forms.ModelChoiceField(
        queryset=Section.objects.all(),
        required=False,
        empty_label="All Sections",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'placeholder': 'Start Date'
        })
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'placeholder': 'End Date'
        })
    )


class MarkAttendanceForm(forms.Form):
    """Form for marking attendance for individual students"""
    section = forms.ModelChoiceField(
        queryset=Section.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date = forms.DateField(
        initial=timezone.now().date,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add dynamic student fields based on section
        if 'section' in self.data:
            try:
                section_id = int(self.data.get('section'))
                students = Student.objects.filter(section_id=section_id).order_by('roll_number')
                for student in students:
                    field_name = f'student_{student.id}'
                    self.fields[field_name] = forms.ChoiceField(
                        choices=[('P', 'Present'), ('A', 'Absent')],
                        initial='P',
                        widget=forms.RadioSelect(attrs={'class': 'form-check-inline'}),
                        label=f"{student.roll_number} - {student.get_full_name()}"
                    )
            except (ValueError, TypeError):
                pass
