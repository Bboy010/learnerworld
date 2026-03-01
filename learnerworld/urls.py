"""
URLs principales de Learnerworld
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from courses.views import home, about_view, contact_view, instructor_profile, verify_certificate

urlpatterns = [
    # Admin Django
    path('admin/', admin.site.urls),
    # Page d'accueil
    path('', home, name='home'),
    # Pages statiques
    path('a-propos/', about_view, name='about'),
    path('contact/', contact_view, name='contact'),
    # Vérification publique de certificat
    path('certificat/<str:certificate_id>/', verify_certificate, name='verify_certificate'),
    # Profil formateur
    path('formateur/<str:username>/', instructor_profile, name='instructor_profile'),
    # Applications
    path('compte/', include('accounts.urls')),
    path('cours/', include('courses.urls')),
    path('quiz/', include('quizzes.urls')),
    path('paiement/', include('payments.urls')),
    path('blog/', include('blog.urls')),
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Personnalisation de l'admin Django
admin.site.site_header = "LearnerWorld Administration"
admin.site.site_title = "LearnerWorld Admin"
admin.site.index_title = "Tableau de bord"
