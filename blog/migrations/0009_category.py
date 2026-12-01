"""Remplace les catégories écrites en dur par un modèle Category éditable."""
import django.db.models.deletion
from django.db import migrations, models

INITIAL = [
    # (ancienne valeur, nom, slug, ordre)
    ('MARIAGE', 'Mariages', 'mariage', 1),
    ('PORTRAIT', 'Portraits & familles', 'portrait', 2),
    ('ENTREPRISE', 'Entreprise', 'entreprise', 3),
]


def forwards(apps, schema_editor):
    Category = apps.get_model('blog', 'Category')
    Blog = apps.get_model('blog', 'Blog')
    QuoteRequest = apps.get_model('blog', 'QuoteRequest')
    by_code = {}
    for code, name, slug, order in INITIAL:
        by_code[code] = Category.objects.create(name=name, slug=slug, order=order)
    for model in (Blog, QuoteRequest):
        for obj in model.objects.all():
            obj.category_fk = by_code.get(obj.category, by_code['MARIAGE'])
            obj.save(update_fields=['category_fk'])


def backwards(apps, schema_editor):
    Blog = apps.get_model('blog', 'Blog')
    QuoteRequest = apps.get_model('blog', 'QuoteRequest')
    by_slug = {slug: code for code, _, slug, _ in INITIAL}
    for model in (Blog, QuoteRequest):
        for obj in model.objects.select_related('category_fk'):
            slug = obj.category_fk.slug if obj.category_fk else 'mariage'
            obj.category = by_slug.get(slug, 'MARIAGE')
            obj.save(update_fields=['category'])


class Migration(migrations.Migration):

    dependencies = [
        ('blog', '0008_quoterequest_alter_blog_options_alter_photo_options_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=64, unique=True, verbose_name='nom')),
                ('slug', models.SlugField(blank=True, help_text='Utilisée dans l’URL du portfolio (ex. « mariage »). Laissez vide pour la générer.', max_length=64, unique=True, verbose_name='adresse')),
                ('description', models.CharField(blank=True, help_text='Courte phrase affichée sur la page de la catégorie.', max_length=255, verbose_name='description')),
                ('order', models.PositiveSmallIntegerField(default=0, help_text='Les plus petits nombres apparaissent en premier.', verbose_name='ordre d’affichage')),
            ],
            options={'verbose_name': 'catégorie', 'verbose_name_plural': 'catégories', 'ordering': ['order', 'name']},
        ),
        migrations.AddField(
            model_name='blog', name='category_fk',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='blog.category'),
        ),
        migrations.AddField(
            model_name='quoterequest', name='category_fk',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='blog.category'),
        ),
        migrations.RunPython(forwards, backwards),
        migrations.RemoveField(model_name='blog', name='category'),
        migrations.RemoveField(model_name='quoterequest', name='category'),
        migrations.RenameField(model_name='blog', old_name='category_fk', new_name='category'),
        migrations.RenameField(model_name='quoterequest', old_name='category_fk', new_name='category'),
        migrations.AlterField(
            model_name='blog', name='category',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='reportages', to='blog.category', verbose_name='catégorie'),
        ),
        migrations.AlterField(
            model_name='quoterequest', name='category',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='quote_requests', to='blog.category', verbose_name='type d’événement'),
        ),
    ]
