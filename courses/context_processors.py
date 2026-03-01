"""
Context processor — données disponibles dans tous les templates
"""
from django.conf import settings as django_settings
from .models import Category


def site_context(request):
    return {
        'site_name': 'LearnerWorld',
        'site_tagline': 'Apprenez sans limites',
        'all_categories': Category.objects.all()[:8],
        'social_links': getattr(django_settings, 'SOCIAL_LINKS', {}),
    }
