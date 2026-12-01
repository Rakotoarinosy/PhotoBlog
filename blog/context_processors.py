from .models import Category, SiteSettings


def site_info(request):
    """Rend l'identité du photographe et les catégories disponibles dans tous les templates."""
    return {
        'site': SiteSettings.load(),
        'categories': Category.objects.all(),
    }
