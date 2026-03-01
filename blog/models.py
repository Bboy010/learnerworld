"""
Blog LearnerWorld — Articles, tutoriels et actualités
"""
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.urls import reverse


class ArticleCategory(models.Model):
    """Catégorie d'article de blog"""
    name = models.CharField(max_length=100, verbose_name="Nom")
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = "Catégorie blog"
        verbose_name_plural = "Catégories blog"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Article(models.Model):
    """Article de blog"""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Brouillon'
        PUBLISHED = 'published', 'Publié'

    title = models.CharField(max_length=250, verbose_name="Titre")
    slug = models.SlugField(max_length=250, unique=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='articles', verbose_name="Auteur"
    )
    category = models.ForeignKey(
        ArticleCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='articles', verbose_name="Catégorie"
    )

    # Contenu
    excerpt = models.TextField(max_length=500, blank=True, verbose_name="Extrait",
                               help_text="Résumé affiché dans la liste des articles")
    content = models.TextField(verbose_name="Contenu",
                               help_text="Contenu de l'article en HTML ou texte")
    cover_image = models.ImageField(upload_to='blog/covers/', blank=True, verbose_name="Image de couverture")

    # Meta
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, verbose_name="Statut")
    featured = models.BooleanField(default=False, verbose_name="Mis en avant")
    read_time_minutes = models.PositiveIntegerField(default=5, verbose_name="Temps de lecture (min)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True, verbose_name="Date de publication")

    class Meta:
        verbose_name = "Article"
        verbose_name_plural = "Articles"
        ordering = ['-published_at', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        # Auto-set published_at when first published
        if self.status == self.Status.PUBLISHED and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog_article', kwargs={'slug': self.slug})
