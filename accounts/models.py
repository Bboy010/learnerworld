"""
Modèles utilisateur pour Learnerworld
- 3 rôles : Admin, Formateur, Apprenant
- 3 tiers d'abonnement : Gratuit, Essentiel, Premium
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Modèle utilisateur personnalisé avec rôles et abonnement"""

    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        FORMATEUR = 'formateur', 'Formateur'
        APPRENANT = 'apprenant', 'Apprenant'

    class Subscription(models.TextChoices):
        GRATUIT = 'gratuit', 'Gratuit'
        ESSENTIEL = 'essentiel', 'Essentiel'
        PREMIUM = 'premium', 'Premium'

    # Profil
    role = models.CharField(
        max_length=20, choices=Role.choices, default=Role.APPRENANT,
        verbose_name="Rôle"
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    avatar = models.ImageField(upload_to='avatars/', blank=True, verbose_name="Photo de profil")
    bio = models.TextField(blank=True, verbose_name="Biographie")
    city = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    country = models.CharField(max_length=100, default="Côte d'Ivoire", verbose_name="Pays")

    # Abonnement
    subscription = models.CharField(
        max_length=20, choices=Subscription.choices, default=Subscription.GRATUIT,
        verbose_name="Abonnement"
    )
    subscription_start = models.DateTimeField(null=True, blank=True, verbose_name="Début abonnement")
    subscription_end = models.DateTimeField(null=True, blank=True, verbose_name="Fin abonnement")

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_premium(self):
        """Vérifie si l'utilisateur a un abonnement Premium actif"""
        if self.subscription != self.Subscription.PREMIUM:
            return False
        if self.subscription_end and self.subscription_end < timezone.now():
            return False
        return True

    @property
    def is_essentiel(self):
        """Vérifie si l'utilisateur a un abonnement Essentiel ou supérieur"""
        if self.subscription == self.Subscription.GRATUIT:
            return False
        if self.subscription_end and self.subscription_end < timezone.now():
            return False
        return True

    @property
    def is_formateur(self):
        return self.role == self.Role.FORMATEUR

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def subscription_active(self):
        """Vérifie si l'abonnement est actif"""
        if self.subscription == self.Subscription.GRATUIT:
            return True
        if not self.subscription_end:
            return False
        return self.subscription_end > timezone.now()

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/static/img/default-avatar.svg'
