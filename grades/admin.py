from django.contrib import admin

from .models import Course, Semester, StudentProfile

admin.site.register(StudentProfile)
admin.site.register(Semester)
admin.site.register(Course)
