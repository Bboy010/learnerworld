"""URLs comptes — Inscription, connexion, dashboards, gestion cours"""
from django.urls import path
from . import views

urlpatterns = [
    path('inscription/', views.register_view, name='register'),
    path('connexion/', views.login_view, name='login'),
    path('deconnexion/', views.logout_view, name='logout'),
    path('tableau-de-bord/', views.dashboard_view, name='dashboard'),
    path('profil/', views.profile_view, name='profile'),
    path('devenir-formateur/', views.apply_instructor, name='apply_instructor'),
    # Gestion cours (formateur + admin)
    path('cours/ajouter/', views.instructor_add_course, name='instructor_add_course'),
    path('cours/<int:course_id>/modifier/', views.instructor_edit_course, name='instructor_edit_course'),
    path('cours/<int:course_id>/supprimer/', views.instructor_delete_course, name='instructor_delete_course'),
    # Admin uniquement
    path('admin/formateur/<int:user_id>/', views.admin_approve_instructor, name='admin_approve_instructor'),
    path('admin/cours/<int:course_id>/', views.admin_toggle_course, name='admin_toggle_course'),
]
