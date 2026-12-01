# blog/models.py
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image

class Photo(models.Model):
    image = models.ImageField()
    caption = models.CharField(max_length=128, blank=True, verbose_name='légende')
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reportage = models.ForeignKey(
        'Blog', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='gallery', verbose_name='reportage',
        help_text='Facultatif : ajoute la photo à la galerie d’un reportage.')
    date_created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_created']
    
    IMAGE_MAX_SIZE = (800, 800)
    
    def resize_image(self):
        img = Image.open(self.image)
        img.thumbnail(self.IMAGE_MAX_SIZE, Image.ANTIALIAS)
        img.save(self.image.path)
        
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.resize_image()

class Category(models.Model):
    """Type d'événement couvert par le photographe (Mariages, Entreprise…)."""
    name = models.CharField(max_length=64, unique=True, verbose_name='nom')
    slug = models.SlugField(
        max_length=64, unique=True, blank=True, verbose_name='adresse',
        help_text='Utilisée dans l’URL du portfolio (ex. « mariage »). Laissez vide pour la générer.')
    description = models.CharField(
        max_length=255, blank=True, verbose_name='description',
        help_text='Courte phrase affichée sur la page de la catégorie.')
    order = models.PositiveSmallIntegerField(
        default=0, verbose_name='ordre d’affichage',
        help_text='Les plus petits nombres apparaissent en premier.')

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'catégorie'
        verbose_name_plural = 'catégories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:64]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('portfolio_category', args=[self.slug])


class Blog(models.Model):
    photo = models.ForeignKey(Photo, null=True, on_delete=models.SET_NULL, blank=True)
    title = models.CharField(max_length=128, verbose_name='titre')
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name='reportages', verbose_name='catégorie')
    location = models.CharField(max_length=128, blank=True, verbose_name='lieu')
    event_date = models.DateField(null=True, blank=True, verbose_name='date de l’événement')
    content = models.CharField(max_length=5000, verbose_name='contenu')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True,blank=True)
    contributors = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through='BlogContributor', related_name='contributions')
    date_created = models.DateTimeField(auto_now_add=True)
    starred = models.BooleanField(default=False, verbose_name='à la une')
    word_count = models.IntegerField(null=True)

    class Meta:
        ordering = ['-date_created']

    def __str__(self):
        return self.title

    def _get_word_count(self):
        return len(self.content.split(' '))

    def save(self, *args, **kwargs):
        self.word_count = self._get_word_count()
        super().save(*args, **kwargs)
        
class BlogContributor(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE)
    contributor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    contribution = models.CharField(max_length=255, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('blog', 'contributor')
        verbose_name = "Blog Contributor"
        verbose_name_plural = "Blog Contributors"

    def __str__(self):
        return f"{self.contributor} → {self.blog}"


class QuoteRequest(models.Model):
    """Demande de devis envoyée depuis le site public."""
    name = models.CharField(max_length=128, verbose_name='nom')
    email = models.EmailField(verbose_name='e-mail')
    phone = models.CharField(max_length=32, blank=True, verbose_name='téléphone')
    category = models.ForeignKey(
        Category, null=True, on_delete=models.SET_NULL, related_name='quote_requests',
        verbose_name='type d’événement')
    event_date = models.DateField(null=True, blank=True, verbose_name='date de l’événement')
    location = models.CharField(max_length=128, blank=True, verbose_name='lieu')
    message = models.TextField(verbose_name='votre projet')
    date_created = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False, verbose_name='traitée')

    class Meta:
        ordering = ['handled', '-date_created']
        verbose_name = 'demande de devis'
        verbose_name_plural = 'demandes de devis'

    def __str__(self):
        return f'{self.name} – {self.category or "?"}'
