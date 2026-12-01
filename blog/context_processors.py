from django.conf import settings

from .models import Category


def site_info(request):
    """Rend l'identité du photographe et les catégories disponibles dans tous les templates."""
    return {
        'site': settings.SITE_INFO,
        'categories': Category.objects.all(),
    }
