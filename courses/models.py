"""
Modèles pour la gestion des cours
Hiérarchie : Catégorie → Cours → Module → Leçon
+ Suivi de progression par apprenant
"""
from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    """Catégorie de cours (ex: Informatique, Statistiques, IA)"""
    name = models.CharField(max_length=100, verbose_name="Nom")
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, verbose_name="Description")
    icon = models.CharField(max_length=50, blank=True, help_text="Classe d'icône (ex: fa-laptop-code)")
    color = models.CharField(max_length=7, default='#2D8C4E', help_text="Couleur hex (ex: #2D8C4E)")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def course_count(self):
        return self.courses.filter(is_published=True).count()


class Course(models.Model):
    """Cours complet avec métadonnées"""

    class Level(models.TextChoices):
        DEBUTANT = 'debutant', 'Débutant'
        INTERMEDIAIRE = 'intermediaire', 'Intermédiaire'
        AVANCE = 'avance', 'Avancé'

    # Informations de base
    title = models.CharField(max_length=200, verbose_name="Titre")
    slug = models.SlugField(unique=True)
    description = models.TextField(verbose_name="Description")
    short_description = models.CharField(max_length=300, blank=True, verbose_name="Description courte")
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, verbose_name="Miniature")

    # Relations
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='courses', verbose_name="Catégorie")
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='taught_courses', verbose_name="Formateur",
        limit_choices_to={'role': 'formateur'}
    )

    # Métadonnées
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.DEBUTANT, verbose_name="Niveau")
    duration_weeks = models.PositiveIntegerField(default=4, verbose_name="Durée (semaines)")
    is_published = models.BooleanField(default=False, verbose_name="Publié")
    is_free = models.BooleanField(default=False, verbose_name="Gratuit", help_text="Accessible sans abonnement")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Compétences acquises (séparées par des virgules)
    skills = models.TextField(blank=True, verbose_name="Compétences", help_text="Séparées par des virgules")
    # Programme détaillé du cours (affiché sur la page de présentation)
    programme = models.TextField(
        blank=True, verbose_name="Programme détaillé",
        help_text="Points clés du programme, un par ligne. Affiché dans la section Présentation du cours."
    )
    # Vidéo de présentation
    promo_video_url = models.URLField(
        blank=True, verbose_name="Vidéo de présentation",
        help_text="URL YouTube de la vidéo de présentation du cours"
    )

    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('course_detail', kwargs={'slug': self.slug})

    @property
    def skills_list(self):
        """Retourne les compétences sous forme de liste"""
        if self.skills:
            return [s.strip() for s in self.skills.split(',') if s.strip()]
        return []

    @property
    def programme_list(self):
        """Retourne le programme sous forme de liste"""
        if self.programme:
            return [p.strip() for p in self.programme.split('\n') if p.strip()]
        return []

    @property
    def promo_video_embed(self):
        """URL d'intégration de la vidéo de présentation"""
        url = self.promo_video_url
        if not url:
            return ''
        if 'youtube.com/watch' in url:
            video_id = url.split('v=')[1].split('&')[0]
            return f'https://www.youtube.com/embed/{video_id}'
        if 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[1].split('?')[0]
            return f'https://www.youtube.com/embed/{video_id}'
        return url

    @property
    def total_lessons(self):
        return Lesson.objects.filter(module__course=self).count()

    @property
    def total_modules(self):
        return self.modules.count()

    @property
    def enrolled_count(self):
        return self.enrollments.count()

    def get_user_progress(self, user):
        """Calcule le % de progression d'un utilisateur"""
        if not user.is_authenticated:
            return 0
        total = self.total_lessons
        if total == 0:
            return 0
        completed = LessonProgress.objects.filter(
            user=user, lesson__module__course=self, completed=True
        ).count()
        return int((completed / total) * 100)


class Module(models.Model):
    """Module (chapitre) d'un cours"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules', verbose_name="Cours")
    title = models.CharField(max_length=200, verbose_name="Titre du module")
    description = models.TextField(blank=True, verbose_name="Description")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")

    class Meta:
        verbose_name = "Module"
        verbose_name_plural = "Modules"
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    @property
    def lesson_count(self):
        return self.lessons.count()


class Lesson(models.Model):
    """Leçon individuelle dans un module"""

    class ContentType(models.TextChoices):
        VIDEO = 'video', 'Vidéo'
        TEXT = 'text', 'Article texte'
        PDF = 'pdf', 'Document PDF'
        SLIDES = 'slides', 'Diapositives'

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons', verbose_name="Module")
    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(blank=True, verbose_name="Mini-description",
                                   help_text="Courte description affichée sous le titre de la leçon")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")

    # Contenu — un seul type par leçon
    content_type = models.CharField(
        max_length=20, choices=ContentType.choices, default=ContentType.VIDEO,
        verbose_name="Type de contenu"
    )
    # Pour les vidéos YouTube/Vimeo
    video_url = models.URLField(blank=True, verbose_name="URL vidéo", help_text="Lien YouTube ou Vimeo")
    # Pour le texte
    text_content = models.TextField(blank=True, verbose_name="Contenu texte")
    # Pour les fichiers PDF/slides
    file = models.FileField(upload_to='courses/lessons/', blank=True, verbose_name="Fichier")
    # Durée estimée en minutes
    duration_minutes = models.PositiveIntegerField(default=3, verbose_name="Durée (minutes)")
    # Accès libre ou pas
    is_preview = models.BooleanField(default=False, verbose_name="Aperçu gratuit")

    class Meta:
        verbose_name = "Leçon"
        verbose_name_plural = "Leçons"
        ordering = ['order']

    def __str__(self):
        return f"{self.module.title} - {self.title}"

    @property
    def video_embed_url(self):
        """Convertit une URL YouTube/Vimeo en URL d'intégration"""
        url = self.video_url
        if not url:
            return ''
        # YouTube
        if 'youtube.com/watch' in url:
            video_id = url.split('v=')[1].split('&')[0]
            return f'https://www.youtube.com/embed/{video_id}'
        if 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[1].split('?')[0]
            return f'https://www.youtube.com/embed/{video_id}'
        # Vimeo
        if 'vimeo.com/' in url:
            video_id = url.split('vimeo.com/')[1].split('?')[0]
            return f'https://player.vimeo.com/video/{video_id}'
        return url


class Enrollment(models.Model):
    """Inscription d'un apprenant à un cours"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'inscription")
    completed = models.BooleanField(default=False, verbose_name="Terminé")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Date de complétion")

    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ['user', 'course']

    def __str__(self):
        return f"{self.user.username} → {self.course.title}"

    @property
    def progress(self):
        return self.course.get_user_progress(self.user)


class LessonProgress(models.Model):
    """Suivi de progression par leçon"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Progression"
        verbose_name_plural = "Progressions"
        unique_together = ['user', 'lesson']

    def __str__(self):
        status = "✓" if self.completed else "○"
        return f"{status} {self.user.username} - {self.lesson.title}"


class Certificate(models.Model):
    """
    Certificat de complétion — généré automatiquement quand un apprenant Premium
    termine tous les modules d'un cours (100% progression + tous les quiz réussis)
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates')
    certificate_id = models.CharField(max_length=20, unique=True, verbose_name="N° certificat")
    issued_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'émission")
    pdf_file = models.FileField(upload_to='certificates/', blank=True, verbose_name="Fichier PDF")

    class Meta:
        verbose_name = "Certificat"
        verbose_name_plural = "Certificats"
        unique_together = ['user', 'course']

    def __str__(self):
        return f"Certificat {self.certificate_id} — {self.user.get_full_name()} — {self.course.title}"

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            import random
            import string
            # Générer un ID unique : LW-XXXX-XXXX
            chars = string.ascii_uppercase + string.digits
            code = ''.join(random.choices(chars, k=8))
            self.certificate_id = f"LW-{code[:4]}-{code[4:]}"
        super().save(*args, **kwargs)
