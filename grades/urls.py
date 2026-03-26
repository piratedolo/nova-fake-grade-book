from django.urls import path

from . import views

urlpatterns = [
    path('', views.login_portal, name='login_portal'),
    path('student/', views.student_gradebook, name='student_gradebook'),
    path('teacher/', views.teacher_entry, name='teacher_entry'),
    path('logout/', views.logout_view, name='logout'),
]
