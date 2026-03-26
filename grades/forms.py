from django import forms

from .models import Course, Semester, StudentProfile


class AccessForm(forms.Form):
    role = forms.ChoiceField(choices=[('student', 'Student Gradebook'), ('teacher', 'Teacher Data Entry')])
    password = forms.CharField(widget=forms.PasswordInput)


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['full_name', 'student_id']


class SemesterForm(forms.ModelForm):
    class Meta:
        model = Semester
        fields = ['term_name']


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['semester', 'course_code', 'grade', 'credits']
