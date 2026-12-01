from django.contrib import admin

from . import models


@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(models.Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'location', 'event_date', 'starred', 'date_created')
    list_filter = ('category', 'starred')
    search_fields = ('title', 'content', 'location')


@admin.register(models.Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'caption', 'reportage', 'date_created')
    list_filter = ('reportage',)


@admin.register(models.QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'category', 'event_date', 'handled', 'date_created')
    list_filter = ('handled', 'category')
    list_editable = ('handled',)
    search_fields = ('name', 'email', 'message')


@admin.register(models.SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not models.SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
