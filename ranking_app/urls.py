from django.urls import path
from . import views

urlpatterns = [
    path('', views.ranking_view, name='ranking'),
    path('lesson/<int:lesson_id>/attendance/', views.lesson_attendance_view, name='lesson_attendance'),
    path('lesson/<int:lesson_id>/homework/', views.lesson_homework_view, name='lesson_homework'),
]