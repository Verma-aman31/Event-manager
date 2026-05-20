from django.contrib import admin
from .models import Membership, MembershipTransaction


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('membership_number', 'member_name', 'status', 'start_date', 'end_date')
    search_fields = ('membership_number', 'member_name', 'email')
    list_filter = ('status',)


@admin.register(MembershipTransaction)
class MembershipTransactionAdmin(admin.ModelAdmin):
    list_display = ('membership', 'transaction_type', 'months_delta', 'amount', 'created_at')
    list_filter = ('transaction_type',)
