"""
Vues de paiement — Intégration CinetPay
Gère mensuel et annuel (-30%)
"""
import uuid
import json
import requests
from datetime import timedelta

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.conf import settings

from .models import Payment
from accounts.models import User


@login_required
def initiate_payment(request):
    """Initier un paiement via CinetPay"""
    if request.method != 'POST':
        return redirect('pricing')

    subscription_type = request.POST.get('subscription_type')
    if subscription_type not in ['essentiel', 'premium']:
        messages.error(request, "Type d'abonnement invalide.")
        return redirect('pricing')

    pricing = settings.PRICING.get(subscription_type)
    if not pricing:
        messages.error(request, "Tarif non trouvé.")
        return redirect('pricing')

    period = request.POST.get('period', 'monthly')
    is_annual = period == 'annual'

    if is_annual and 'price_annual' in pricing:
        amount = pricing['price_annual']
    else:
        amount = pricing['price']

    transaction_id = f"LW-{uuid.uuid4().hex[:12].upper()}"

    payment = Payment.objects.create(
        transaction_id=transaction_id,
        user=request.user,
        amount=amount,
        subscription_type=subscription_type,
        status=Payment.Status.PENDING,
        cinetpay_data={'period': period},
    )

    if settings.CINETPAY_API_KEY:
        try:
            payload = {
                'apikey': settings.CINETPAY_API_KEY,
                'site_id': settings.CINETPAY_SITE_ID,
                'transaction_id': transaction_id,
                'amount': amount,
                'currency': 'XOF',
                'description': f"Abonnement {pricing['name']} {'annuel' if is_annual else 'mensuel'} LearnerWorld",
                'return_url': request.build_absolute_uri('/paiement/retour/'),
                'notify_url': request.build_absolute_uri('/paiement/webhook/'),
                'channels': 'ALL',
                'lang': 'FR',
                'customer_name': request.user.last_name or request.user.username,
                'customer_surname': request.user.first_name or '',
                'customer_email': request.user.email,
                'customer_phone_number': request.user.phone or '',
                'customer_city': request.user.city or 'Abidjan',
                'customer_country': 'CI',
            }
            response = requests.post(settings.CINETPAY_BASE_URL, json=payload, timeout=30)
            data = response.json()

            if data.get('code') == '201':
                payment_url = data['data']['payment_url']
                payment.cinetpay_data.update(data)
                payment.save()
                return redirect(payment_url)
            else:
                payment.status = Payment.Status.FAILED
                payment.cinetpay_data.update(data)
                payment.save()
                messages.error(request, f"Erreur CinetPay: {data.get('message', 'Erreur inconnue')}")
                return redirect('pricing')
        except Exception as e:
            payment.status = Payment.Status.FAILED
            payment.save()
            messages.error(request, f"Erreur de connexion: {str(e)}")
            return redirect('pricing')
    else:
        # Mode développement — simuler
        payment.status = Payment.Status.COMPLETED
        payment.payment_method = 'orange_money'
        payment.save()
        _activate_subscription(request.user, subscription_type, is_annual)
        messages.success(
            request,
            f"[MODE DEV] Abonnement {pricing['name']} {'annuel' if is_annual else 'mensuel'} activé ! "
            f"En production, vous seriez redirigé vers CinetPay."
        )
        return redirect('dashboard')


@csrf_exempt
@require_POST
def payment_webhook(request):
    """Webhook CinetPay"""
    try:
        data = json.loads(request.body) if request.body else request.POST.dict()
        transaction_id = data.get('cpm_trans_id') or data.get('transaction_id')
        if not transaction_id:
            return HttpResponse('Missing transaction_id', status=400)

        try:
            payment = Payment.objects.get(transaction_id=transaction_id)
        except Payment.DoesNotExist:
            return HttpResponse('Payment not found', status=404)

        if settings.CINETPAY_API_KEY:
            check_payload = {
                'apikey': settings.CINETPAY_API_KEY,
                'site_id': settings.CINETPAY_SITE_ID,
                'transaction_id': transaction_id,
            }
            response = requests.post(settings.CINETPAY_CHECK_URL, json=check_payload, timeout=30)
            result = response.json()
            payment.cinetpay_data.update(result)

            if result.get('code') == '00':
                payment.status = Payment.Status.COMPLETED
                payment.payment_method = result.get('data', {}).get('payment_method', '')
                payment.save()
                is_annual = payment.cinetpay_data.get('period') == 'annual'
                _activate_subscription(payment.user, payment.subscription_type, is_annual)
                return HttpResponse('OK', status=200)
            else:
                payment.status = Payment.Status.FAILED
                payment.save()
                return HttpResponse('Payment failed', status=200)
        else:
            return HttpResponse('CinetPay not configured', status=200)
    except Exception as e:
        return HttpResponse(f'Error: {str(e)}', status=500)


@login_required
def payment_return(request):
    """Page de retour après paiement CinetPay"""
    latest_payment = Payment.objects.filter(user=request.user).order_by('-created_at').first()
    if latest_payment and latest_payment.status == Payment.Status.COMPLETED:
        messages.success(request, "Paiement réussi ! Votre abonnement est maintenant actif.")
    elif latest_payment and latest_payment.status == Payment.Status.PENDING:
        messages.info(request, "Votre paiement est en cours de traitement.")
    else:
        messages.warning(request, "Le paiement n'a pas abouti. Veuillez réessayer.")
    return redirect('dashboard')


@login_required
def payment_history(request):
    """Historique des paiements"""
    payments = Payment.objects.filter(user=request.user)
    return render(request, 'payments/history.html', {'payments': payments})


def _activate_subscription(user, subscription_type, is_annual=False):
    """Active l'abonnement — 30 jours (mensuel) ou 365 jours (annuel)"""
    user.subscription = subscription_type
    user.subscription_start = timezone.now()
    if is_annual:
        user.subscription_end = timezone.now() + timedelta(days=365)
    else:
        user.subscription_end = timezone.now() + timedelta(days=30)
    user.save()
