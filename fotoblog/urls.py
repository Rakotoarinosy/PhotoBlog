from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordChangeView, PasswordChangeDoneView)
from django.urls import path
import authentication.views
import blog.views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Site public
    path('', blog.views.site_home, name='site_home'),
    path('portfolio/', blog.views.portfolio, name='portfolio'),
    path('portfolio/<slug:category>/', blog.views.portfolio, name='portfolio_category'),
    path('reportage/<int:blog_id>/', blog.views.view_blog, name='view_blog'),
    path('a-propos/', blog.views.about, name='about'),
    path('contact/', blog.views.contact, name='contact'),

    # Authentification
    path('connexion/', LoginView.as_view(
        template_name='authentication/login.html',
        redirect_authenticated_user=True),
         name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('change-password/', PasswordChangeView.as_view(
        template_name='authentication/password_change_form.html'),
         name='password_change'),
    path('change-password-done/', PasswordChangeDoneView.as_view(
        template_name='authentication/password_change_done.html'),
         name='password_change_done'),
    path('profile-photo/upload', authentication.views.upload_profile_photo,
         name='upload_profile_photo'),

    # Espace photographe
    path('espace/', blog.views.home, name='home'),
    path('espace/reportage/nouveau/', blog.views.blog_and_photo_upload, name='blog_create'),
    path('espace/reportage/<int:blog_id>/modifier/', blog.views.edit_blog, name='edit_blog'),
    path('espace/photo/nouvelle/', blog.views.photo_upload, name='photo_upload'),
    path('espace/photos/', blog.views.create_multiple_photos, name='create_multiple_photos'),
    path('espace/devis/', blog.views.quote_requests, name='quote_requests'),
    path('espace/parametres/', blog.views.site_settings, name='site_settings'),
    path('espace/categories/', blog.views.category_list, name='category_list'),
    path('espace/categories/nouvelle/', blog.views.category_form, name='category_create'),
    path('espace/categories/<int:category_id>/modifier/', blog.views.category_form, name='category_edit'),
    path('espace/categories/<int:category_id>/supprimer/', blog.views.category_delete, name='category_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)