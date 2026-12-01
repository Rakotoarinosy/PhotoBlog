# blog/forms.py
from django import forms
from django.utils.text import slugify

from . import models


class PhotoForm(forms.ModelForm):
    """Photo seule ou ajoutée à la galerie d'un reportage."""
    class Meta:
        model = models.Photo
        fields = ['image', 'caption', 'reportage']


class CoverPhotoForm(forms.ModelForm):
    """Photo de couverture créée en même temps qu'un reportage."""
    class Meta:
        model = models.Photo
        fields = ['image', 'caption']
        labels = {'image': 'Photo de couverture'}


class BlogForm(forms.ModelForm):
    edit_blog = forms.BooleanField(widget=forms.HiddenInput, initial=True)

    class Meta:
        model = models.Blog
        fields = ['title', 'category', 'location', 'event_date', 'content', 'starred']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'content': forms.Textarea(attrs={'rows': 8}),
        }
        labels = {'content': 'Récit du reportage'}
        help_texts = {'starred': 'Mis en avant en grand sur la page d’accueil.'}


class CategoryForm(forms.ModelForm):
    class Meta:
        model = models.Category
        fields = ['name', 'slug', 'description', 'order']

    def clean_slug(self):
        slug = slugify(self.cleaned_data.get('slug') or self.cleaned_data.get('name') or '')
        if slug and models.Category.objects.filter(slug=slug).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Cette adresse est déjà utilisée par une autre catégorie.')
        return slug


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = models.SiteSettings
        fields = ['brand', 'tagline', 'photographer', 'portrait', 'headline', 'intro', 'bio',
                  'city', 'email', 'phone', 'instagram', 'facebook']
        widgets = {
            'intro': forms.Textarea(attrs={'rows': 3}),
            'bio': forms.Textarea(attrs={'rows': 8}),
        }


class DeleteBlogForm(forms.Form):
    delete_blog = forms.BooleanField(widget=forms.HiddenInput, initial=True)


class QuoteRequestForm(forms.ModelForm):
    class Meta:
        model = models.QuoteRequest
        fields = ['name', 'email', 'phone', 'category', 'event_date', 'location', 'message']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}),
            'message': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Parlez-moi de votre événement : nombre d’invités, '
                               'déroulé, ambiance souhaitée…'}),
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'phone': forms.TextInput(attrs={'autocomplete': 'tel'}),
        }
