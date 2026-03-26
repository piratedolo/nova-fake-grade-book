from decimal import Decimal

from django.db import models

GRADE_POINTS = {
    'A': Decimal('4.0'),
    'A-': Decimal('3.7'),
    'B+': Decimal('3.3'),
    'B': Decimal('3.0'),
    'B-': Decimal('2.7'),
    'C+': Decimal('2.3'),
    'C': Decimal('2.0'),
    'C-': Decimal('1.7'),
    'D+': Decimal('1.3'),
    'D': Decimal('1.0'),
    'F': Decimal('0.0'),
}

GRADE_CHOICES = [(value, value) for value in GRADE_POINTS]

COURSE_CATALOG = [
    ('ENG 111', 'College Composition I'),
    ('ENG 112', 'College Composition II'),
    ('MTH 154', 'Quantitative Reasoning'),
    ('MTH 161', 'Precalculus I'),
    ('MTH 263', 'Calculus I'),
    ('CSC 201', 'Computer Science I'),
    ('CSC 202', 'Computer Science II'),
    ('ITE 115', 'Introduction to Computer Applications and Concepts'),
    ('HIS 121', 'United States History I'),
    ('PSY 200', 'Principles of Psychology'),
    ('BIO 101', 'General Biology I'),
]


class StudentProfile(models.Model):
    full_name = models.CharField(max_length=120)
    student_id = models.CharField(max_length=30, unique=True)

    def __str__(self) -> str:
        return f'{self.full_name} ({self.student_id})'

    @property
    def cumulative_gpa(self) -> Decimal:
        courses = Course.objects.filter(semester__student=self)
        return calculate_gpa(courses)


class Semester(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='semesters')
    term_name = models.CharField(max_length=60)

    class Meta:
        ordering = ['id']

    def __str__(self) -> str:
        return f'{self.term_name} - {self.student.full_name}'

    @property
    def semester_gpa(self) -> Decimal:
        return calculate_gpa(self.courses.all())


class Course(models.Model):
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='courses')
    course_code = models.CharField(max_length=20, choices=COURSE_CATALOG)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES)
    credits = models.DecimalField(max_digits=4, decimal_places=2, default=Decimal('3.00'))

    class Meta:
        ordering = ['id']

    def __str__(self) -> str:
        return f'{self.course_code} ({self.grade})'


def calculate_gpa(courses) -> Decimal:
    total_points = Decimal('0.0')
    total_credits = Decimal('0.0')
    for course in courses:
        credits = course.credits
        total_credits += credits
        total_points += GRADE_POINTS[course.grade] * credits

    if not total_credits:
        return Decimal('0.00')
    return (total_points / total_credits).quantize(Decimal('0.01'))
