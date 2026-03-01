from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'role', 'subscription',
                    'subscription_active', 'is_active', 'date_joined']
    list_filter = ['role', 'subscription', 'is_active']
    list_editable = ['role', 'subscription', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']

    actions = ['approve_as_instructor', 'revoke_instructor', 'activate_users', 'deactivate_users']

    @admin.action(description="✅ Approuver comme Formateur")
    def approve_as_instructor(self, request, queryset):
        count = queryset.update(role='formateur', is_active=True)
        self.message_user(request, f"{count} utilisateur(s) approuvé(s) comme formateur.")

    @admin.action(description="🚫 Révoquer le statut Formateur")
    def revoke_instructor(self, request, queryset):
        count = queryset.filter(role='formateur').update(role='apprenant')
        self.message_user(request, f"{count} formateur(s) rétrogradé(s) en apprenant.")

    @admin.action(description="✅ Activer les comptes")
    def activate_users(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="🚫 Désactiver les comptes")
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'avatar', 'bio', 'city', 'country')
        }),
        ('Rôle & Abonnement', {
            'fields': ('role', 'subscription', 'subscription_start', 'subscription_end'),
            'description': "Changez le rôle en 'Formateur' pour approuver un candidat formateur."
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        ('Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',),
        }),
    )
