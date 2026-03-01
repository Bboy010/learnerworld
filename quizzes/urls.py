from django.urls import path
from . import views

urlpatterns = [
    path('<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('<int:quiz_id>/soumettre/', views.submit_quiz, name='submit_quiz'),
    path('<int:quiz_id>/resultats/', views.quiz_results, name='quiz_results'),
    path('tentative/<int:attempt_id>/', views.quiz_result_detail, name='quiz_result_detail'),
]
