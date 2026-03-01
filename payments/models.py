"""
Modèles de paiement — Abonnements via CinetPay
Supporte : Orange Money, Wave, MTN, Moov Money, Djamo, Visa
"""
from django.db import models
from django.conf import settings
import uuid


class Payment(models.Model):
    """Enregistrement d'un paiement"""

    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        COMPLETED = 'completed', 'Complété'
        FAILED = 'failed', 'Échoué'
        REFUNDED = 'refunded', 'Remboursé'

    class Method(models.TextChoices):
        ORANGE_MONEY = 'orange_money', 'Orange Money'
        WAVE = 'wave', 'Wave'
        MTN = 'mtn', 'MTN Mobile Money'
        MOOV = 'moov', 'Moov Money'
        DJAMO = 'djamo', 'Djamo'
        VISA = 'visa', 'Carte Visa'

    # Identifiants
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction_id = models.CharField(max_length=100, unique=True, verbose_name="ID Transaction CinetPay")

    # Relations
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')

    # Détails du paiement
    amount = models.PositiveIntegerField(verbose_name="Montant (FCFA)")
    subscription_type = models.CharField(
        max_length=20,
        choices=[('essentiel', 'Essentiel'), ('premium', 'Premium')],
        verbose_name="Type d'abonnement"
    )
    payment_method = models.CharField(max_length=20, choices=Method.choices, blank=True, verbose_name="Moyen de paiement")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name="Statut")

    # Métadonnées
    cinetpay_data = models.JSONField(default=dict, blank=True, verbose_name="Données CinetPay")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.amount} FCFA ({self.get_status_display()})"
