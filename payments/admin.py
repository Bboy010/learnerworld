from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'user', 'amount', 'subscription_type', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'subscription_type', 'payment_method']
    search_fields = ['transaction_id', 'user__username', 'user__email']
    readonly_fields = ['id', 'transaction_id', 'cinetpay_data', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
