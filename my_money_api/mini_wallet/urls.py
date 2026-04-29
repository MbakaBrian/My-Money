from django.urls import path
from .views import WalletView, TransferView, TransactionHistoryView, DepositView

urlpatterns = [
    path('balance/', WalletView.as_view()),
    path('transfer/', TransferView.as_view()),
    path('transactions/', TransactionHistoryView.as_view()),
    path('deposit/', DepositView.as_view()),
]