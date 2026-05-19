import requests
from django.conf import settings
from Mpesa.utils import get_access_token, generate_password
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction as db_transaction
from mini_wallet.models import Transaction

def stk_push(phone_number, amount, reference):
    access_token = get_access_token()
    password, timestamp = generate_password()

    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    payload = {
        "BusinessShortCode": settings.MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": phone_number,
        "PartyB": settings.MPESA_SHORTCODE,
        "PhoneNumber": phone_number,
        "CallBackURL": settings.MPESA_CALLBACK_URL,
        "AccountReference": reference,
        "TransactionDesc": "Wallet Deposit"
    }

    response = requests.post(url, json=payload, headers=headers)

    return response.json()



@csrf_exempt
@api_view(['POST'])
def mpesa_callback(request):
    data = request.data

    try:
        callback = data['Body']['stkCallback']
        result_code = int(callback['ResultCode'])
        checkout_id = callback['CheckoutRequestID']

        transaction = Transaction.objects.get(mpesa_checkout_id=checkout_id)

        if result_code == 0:

            metadata = callback.get('CallbackMetadata', {}).get('Item', [])

            amount = 0
            for item in metadata:
                if item['Name'] == 'Amount':
                    amount = item['Value']

            with db_transaction.atomic():
                wallet = transaction.receiver.wallet
                wallet.balance += amount
                wallet.save()

                transaction.status = 'SUCCESS'
                transaction.save()

        else:
            transaction.status = 'FAILED'
            transaction.save()

            print("Payment failed:", callback.get('ResultDesc'))

    except Transaction.DoesNotExist:
        print("Transaction not found for checkout ID")

    except Exception as e:
        print("Callback error:", e)

    return Response({"ResultCode": 0, "ResultDesc": "Accepted"})