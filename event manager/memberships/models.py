from django.db import models
from django.utils import timezone


class Membership(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_CANCELLED = 'cancelled'
    STATUS_EXPIRED = 'expired'

    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_CANCELLED, 'Cancelled'),
        (STATUS_EXPIRED, 'Expired'),
    ]

    membership_number = models.CharField(max_length=32, unique=True)
    member_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=32)

    plan_term_months = models.PositiveIntegerField()  # 6, 12, or 24
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_ACTIVE)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.membership_number} - {self.member_name}"


class MembershipTransaction(models.Model):
    TYPE_CREATE = 'create'
    TYPE_EXTEND = 'extend'
    TYPE_CANCEL = 'cancel'

    TYPE_CHOICES = [
        (TYPE_CREATE, 'Create'),
        (TYPE_EXTEND, 'Extend'),
        (TYPE_CANCEL, 'Cancel'),
    ]

    membership = models.ForeignKey(Membership, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    months_delta = models.IntegerField(default=0)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=32, blank=True)
    payment_status = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.membership.membership_number} - {self.transaction_type}"
