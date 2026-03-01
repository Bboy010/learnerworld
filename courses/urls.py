from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_catalog, name='course_catalog'),
    path('tarifs/', views.pricing_view, name='pricing'),
    # Certificats
    path('certificat/<str:certificate_id>/', views.view_certificate, name='view_certificate'),
    path('certificat/<str:certificate_id>/telecharger/', views.download_certificate, name='download_certificate'),
    # Cours
    path('<slug:slug>/', views.course_detail, name='course_detail'),
    path('<slug:slug>/inscription/', views.enroll_course, name='enroll_course'),
    path('<slug:slug>/certificat/', views.request_certificate, name='request_certificate'),
    path('<slug:slug>/lecon/<int:lesson_id>/', views.lesson_view, name='lesson_view'),
    path('<slug:slug>/lecon/<int:lesson_id>/terminer/', views.mark_lesson_complete, name='complete_lesson'),
    # Subscribe
    path('tarifs/abonnement/<str:plan>/', views.subscribe_view, name='subscribe'),
]
