from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import AccessForm, CourseForm, SemesterForm, StudentProfileForm
from .models import Semester, StudentProfile


SESSION_KEYS = {
    'student': 'student_access_granted',
    'teacher': 'teacher_access_granted',
}


def login_portal(request):
    form = AccessForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        role = form.cleaned_data['role']
        entered_password = form.cleaned_data['password']

        expected_password = (
            settings.STUDENT_ACCESS_PASSWORD if role == 'student' else settings.TEACHER_ACCESS_PASSWORD
        )

        if entered_password == expected_password:
            request.session[SESSION_KEYS[role]] = True
            destination = 'student_gradebook' if role == 'student' else 'teacher_entry'
            return redirect(destination)

        messages.error(request, 'Invalid password for the selected page.')

    return render(request, 'grades/login.html', {'form': form})


def student_gradebook(request):
    if not request.session.get(SESSION_KEYS['student']):
        messages.error(request, 'Please login with the student password first.')
        return redirect('login_portal')

    student = StudentProfile.objects.first()
    return render(request, 'grades/student_gradebook.html', {'student': student})


def teacher_entry(request):
    if not request.session.get(SESSION_KEYS['teacher']):
        messages.error(request, 'Please login with the teacher password first.')
        return redirect('login_portal')

    student = StudentProfile.objects.first()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'save_student':
            student_form = StudentProfileForm(request.POST, instance=student)
            if student_form.is_valid():
                student = student_form.save()
                messages.success(request, 'Student profile saved.')
                return redirect('teacher_entry')

        elif action == 'add_semester' and student:
            semester_form = SemesterForm(request.POST)
            if semester_form.is_valid():
                semester = semester_form.save(commit=False)
                semester.student = student
                semester.save()
                messages.success(request, 'Semester added.')
                return redirect('teacher_entry')

        elif action == 'add_course' and student:
            course_form = CourseForm(request.POST)
            if course_form.is_valid():
                semester = course_form.cleaned_data['semester']
                if semester.student_id != student.id:
                    messages.error(request, 'Selected semester does not belong to the active student.')
                else:
                    course_form.save()
                    messages.success(request, 'Course added.')
                    return redirect('teacher_entry')

    student_form = StudentProfileForm(instance=student)
    semester_form = SemesterForm()
    course_form = CourseForm()
    if student:
        course_form.fields['semester'].queryset = Semester.objects.filter(student=student)
    else:
        course_form.fields['semester'].queryset = Semester.objects.none()

    context = {
        'student': student,
        'student_form': student_form,
        'semester_form': semester_form,
        'course_form': course_form,
    }
    return render(request, 'grades/teacher_entry.html', context)


def logout_view(request):
    request.session.flush()
    messages.info(request, 'You have been logged out.')
    return redirect('login_portal')
