from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction as db_transaction
from django.contrib.auth import get_user_model

from mini_wallet.models import Wallet, Transaction
from mini_wallet.serializers import TransferSerializer

User = get_user_model()


class TransferView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = TransferSerializer(data=request.data)

        if serializer.is_valid():
            sender = request.user
            receiver_email = serializer.validated_data['receiver_email']
            amount = serializer.validated_data['amount']

            try:
                receiver = User.objects.get(email=receiver_email)
            except User.DoesNotExist:
                return Response({"error": "Receiver not found"}, status=404)

            sender_wallet = sender.wallet
            receiver_wallet = receiver.wallet

            if sender_wallet.balance < amount:
                return Response({"error": "Insufficient funds"}, status=400)

            # 🔐 Atomic transaction (VERY IMPORTANT)
            with db_transaction.atomic():
                sender_wallet.balance -= amount
                receiver_wallet.balance += amount

                sender_wallet.save()
                receiver_wallet.save()

                Transaction.objects.create(
                    sender=sender,
                    receiver=receiver,
                    amount=amount
                )

            return Response({"message": "Transfer successful"})

        return Response(serializer.errors, status=400)
    
class WalletView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wallet = request.user.wallet
        return Response({
            "balance": wallet.balance
        })
    
class TransactionHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        transactions = Transaction.objects.filter(sender=user) | Transaction.objects.filter(receiver=user)
        transactions = transactions.order_by('-created_at')

        data = [
            {
                "sender": t.sender.email,
                "receiver": t.receiver.email,
                "amount": t.amount,
                "date": t.created_at
            }
            for t in transactions
        ]

        return Response(data)
    
import uuid
from Mpesa.views import stk_push

class DepositView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        phone = request.data.get("phone_number")
        amount = request.data.get("amount")

        reference = str(uuid.uuid4())

        transaction = Transaction.objects.create(
            receiver=request.user,
            amount=amount,
            transaction_type='DEPOSIT',
            status='PENDING',
            reference=reference
        )

        response = stk_push(phone, amount, reference)
        checkout_id = response.get("CheckoutRequestID")

        transaction.mpesa_checkout_id = checkout_id
        transaction.save()

        return Response({
            "message": "STK Push sent",
            "mpesa_response": response,
            "reference": reference
        })
    
from rest_framework.decorators import api_view, permission_classes
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def manual_confirm(request, checkout_id):
    try:
        transaction = Transaction.objects.get(mpesa_checkout_id=checkout_id)

        # 🚨 Prevent double processing
        if transaction.status == 'SUCCESS':
            return Response({"message": "Already processed"})

        amount = transaction.amount  # fallback if callback didn't send metadata

        with db_transaction.atomic():
            wallet = transaction.receiver.wallet
            wallet.balance += amount
            wallet.save()

            transaction.status = 'SUCCESS'
            transaction.save()

        return Response({
            "message": "Transaction manually confirmed",
            "amount": amount
        })

    except Transaction.DoesNotExist:
        return Response({"error": "Transaction not found"}, status=404)

    except Exception as e:
        return Response({"error": str(e)}, status=500)