from django.urls import path
from . import views

urlpatterns = [
    path('initier/', views.initiate_payment, name='initiate_payment'),
    path('webhook/', views.payment_webhook, name='payment_webhook'),
    path('retour/', views.payment_return, name='payment_return'),
    path('historique/', views.payment_history, name='payment_history'),
]
