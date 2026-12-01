from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.forms import formset_factory
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from . import forms, models

# ---------------------------------------------------------------------------
# Site public
# ---------------------------------------------------------------------------

def site_home(request):
    reportages = models.Blog.objects.select_related('photo', 'category')
    featured = reportages.filter(starred=True).first() or reportages.first()
    latest = reportages.exclude(pk=featured.pk)[:6] if featured else []
    category_covers = [
        {'category': cat,
         'cover': reportages.filter(category=cat, photo__isnull=False).first()}
        for cat in models.Category.objects.all()
    ]
    return render(request, 'blog/public/home.html', {
        'featured': featured,
        'latest': latest,
        'category_covers': category_covers,
    })


def portfolio(request, category=None):
    reportages = models.Blog.objects.select_related('photo', 'category')
    current = None
    if category:
        current = get_object_or_404(models.Category, slug=category)
        reportages = reportages.filter(category=current)
    page_obj = Paginator(reportages, 9).get_page(request.GET.get('page'))
    return render(request, 'blog/public/portfolio.html', {
        'page_obj': page_obj,
        'current_category': current,
    })


def view_blog(request, blog_id):
    blog = get_object_or_404(models.Blog.objects.select_related('photo', 'category'), id=blog_id)
    gallery = blog.gallery.exclude(pk=blog.photo_id)
    related = (models.Blog.objects.filter(category=blog.category)
               .exclude(pk=blog.pk).select_related('photo', 'category')[:3])
    return render(request, 'blog/public/reportage.html', {
        'blog': blog, 'gallery': gallery, 'related': related,
    })


def about(request):
    return render(request, 'blog/public/about.html')


def contact(request):
    initial = {}
    category = models.Category.objects.filter(slug=request.GET.get('categorie')).first()
    if category:
        initial['category'] = category
    form = forms.QuoteRequestForm(initial=initial)
    if request.method == 'POST':
        form = forms.QuoteRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, 'Merci ! Votre demande a bien été envoyée, je vous réponds sous 48 h.')
            return redirect('contact')
    return render(request, 'blog/public/contact.html', {'form': form})


# ---------------------------------------------------------------------------
# Espace photographe (privé)
# ---------------------------------------------------------------------------

@login_required
@permission_required('blog.add_blog', raise_exception=True)
def home(request):
    """Tableau de bord du photographe."""
    reportages = models.Blog.objects.select_related('photo', 'category')
    page_obj = Paginator(reportages, 6).get_page(request.GET.get('page'))
    return render(request, 'blog/home.html', {
        'page_obj': page_obj,
        'stats': {
            'reportages': reportages.count(),
            'photos': models.Photo.objects.count(),
            'quotes_pending': models.QuoteRequest.objects.filter(handled=False).count(),
        },
        'recent_quotes': models.QuoteRequest.objects.filter(handled=False)[:3],
    })


@login_required
@permission_required('blog.add_photo', raise_exception=True)
def photo_upload(request):
    form = forms.PhotoForm(initial={'reportage': request.GET.get('reportage')})
    if request.method == 'POST':
        form = forms.PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.uploader = request.user
            photo.save()
            messages.success(request, 'Photo publiée.')
            if photo.reportage_id:
                return redirect('view_blog', photo.reportage_id)
            return redirect('home')
    return render(request, 'blog/photo_upload.html', context={'form': form})


@login_required
@permission_required('blog.add_photo', raise_exception=True)
@permission_required('blog.add_blog', raise_exception=True)
def blog_and_photo_upload(request):
    blog_form = forms.BlogForm()
    photo_form = forms.CoverPhotoForm()
    if request.method == 'POST':
        blog_form = forms.BlogForm(request.POST)
        photo_form = forms.CoverPhotoForm(request.POST, request.FILES)
        if all([blog_form.is_valid(), photo_form.is_valid()]):
            blog = blog_form.save(commit=False)
            blog.author = request.user
            blog.save()
            photo = photo_form.save(commit=False)
            photo.uploader = request.user
            photo.reportage = blog
            photo.save()
            blog.photo = photo
            blog.save()
            blog.contributors.add(request.user, through_defaults={'contribution': 'Auteur principal'})
            messages.success(request, 'Reportage publié. Ajoutez maintenant des photos à sa galerie.')
            return redirect('view_blog', blog.id)
    context = {'blog_form': blog_form, 'photo_form': photo_form}
    return render(request, 'blog/blog_and_photo_upload.html', context=context)


@login_required
@permission_required('blog.change_blog', raise_exception=True)
def edit_blog(request, blog_id):
    blog = get_object_or_404(models.Blog, id=blog_id)
    edit_form = forms.BlogForm(instance=blog)
    delete_form = forms.DeleteBlogForm()
    if request.method == 'POST':
        if 'edit_blog' in request.POST:
            edit_form = forms.BlogForm(request.POST, instance=blog)
            if edit_form.is_valid():
                edit_form.save()
                messages.success(request, 'Reportage mis à jour.')
                return redirect('view_blog', blog.id)
        if 'delete_blog' in request.POST:
            delete_form = forms.DeleteBlogForm(request.POST)
            if delete_form.is_valid():
                blog.delete()
                messages.success(request, 'Reportage supprimé.')
                return redirect('home')
    context = {
        'blog': blog,
        'edit_form': edit_form,
        'delete_form': delete_form,
    }
    return render(request, 'blog/edit_blog.html', context=context)


@login_required
@permission_required('blog.add_photo', raise_exception=True)
def create_multiple_photos(request):
    PhotoFormSet = formset_factory(forms.PhotoForm, extra=5)
    formset = PhotoFormSet()
    if request.method == 'POST':
        formset = PhotoFormSet(request.POST, request.FILES)
        if formset.is_valid():
            count = 0
            for form in formset:
                if form.cleaned_data:
                    photo = form.save(commit=False)
                    photo.uploader = request.user
                    photo.save()
                    count += 1
            messages.success(request, f'{count} photo(s) publiée(s).')
            return redirect('home')
    return render(request, 'blog/create_multiple_photos.html', {'formset': formset})


@login_required
@permission_required('blog.add_blog', raise_exception=True)
def quote_requests(request):
    if request.method == 'POST':
        quote = get_object_or_404(models.QuoteRequest, pk=request.POST.get('quote_id'))
        quote.handled = not quote.handled
        quote.save(update_fields=['handled'])
        return redirect('quote_requests')
    return render(request, 'blog/quote_requests.html', {
        'quotes': models.QuoteRequest.objects.select_related('category'),
    })


# ---------------------------------------------------------------------------
# Catégories (CRUD)
# ---------------------------------------------------------------------------

@login_required
@permission_required('blog.add_blog', raise_exception=True)
def category_list(request):
    categories = models.Category.objects.annotate(nb_reportages=Count('reportages'))
    return render(request, 'blog/categories/list.html', {'category_list': categories})


@login_required
@permission_required('blog.add_blog', raise_exception=True)
def category_form(request, category_id=None):
    category = get_object_or_404(models.Category, pk=category_id) if category_id else None
    form = forms.CategoryForm(instance=category)
    if request.method == 'POST':
        form = forms.CategoryForm(request.POST, instance=category)
        if form.is_valid():
            saved = form.save()
            verb = 'modifiée' if category else 'créée'
            messages.success(request, f'Catégorie « {saved.name} » {verb}.')
            return redirect('category_list')
    return render(request, 'blog/categories/form.html', {'form': form, 'category': category})


@login_required
@permission_required('blog.add_blog', raise_exception=True)
def category_delete(request, category_id):
    category = get_object_or_404(
        models.Category.objects.annotate(nb_reportages=Count('reportages')), pk=category_id)
    if request.method == 'POST' and not category.nb_reportages:
        name = category.name
        category.delete()
        messages.success(request, f'Catégorie « {name} » supprimée.')
        return redirect('category_list')
    return render(request, 'blog/categories/delete.html', {
        'category': category,
        'other_categories': models.Category.objects.exclude(pk=category.pk),
    })


# ---------------------------------------------------------------------------
# Paramètres du site (instance unique)
# ---------------------------------------------------------------------------

@login_required
@permission_required('blog.add_blog', raise_exception=True)
def site_settings(request):
    instance = models.SiteSettings.load()
    form = forms.SiteSettingsForm(instance=instance)
    if request.method == 'POST':
        form = forms.SiteSettingsForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paramètres du site enregistrés.')
            return redirect('site_settings')
    return render(request, 'blog/site_settings.html', {'form': form})
