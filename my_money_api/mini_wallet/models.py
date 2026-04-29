from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.user} - {self.balance}"
    
User = settings.AUTH_USER_MODEL

from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

TRANSACTION_TYPE = (
    ('TRANSFER', 'Transfer'),
    ('DEPOSIT', 'Deposit'),
)

STATUS_CHOICES = (
    ('PENDING', 'Pending'),
    ('SUCCESS', 'Success'),
    ('FAILED', 'Failed'),
)

class Transaction(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='sent_transactions')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_transactions')
    mpesa_checkout_id = models.CharField(max_length=100, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE , null=True, blank=True )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')

    reference = models.CharField(max_length=100, unique=True,null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"