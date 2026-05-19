from django.urls import path
from .views import WalletView, TransferView, TransactionHistoryView, DepositView ,manual_confirm

urlpatterns = [
    path('balance/', WalletView.as_view()),
    path('transfer/', TransferView.as_view()),
    path('transactions/', TransactionHistoryView.as_view()),
    path('deposit/', DepositView.as_view()),
    path('confirm/<str:checkout_id>/', manual_confirm),
]