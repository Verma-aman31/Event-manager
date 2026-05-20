from datetime import date
from dateutil.relativedelta import relativedelta
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Membership, MembershipTransaction


def is_admin(user) -> bool:
    return user.is_superuser or user.is_staff


def is_user(user) -> bool:
    return user.is_authenticated


@login_required
def home(request: HttpRequest) -> HttpResponse:
    return render(request, 'home.html')


@login_required
@user_passes_test(is_admin)
def add_membership(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        member_name = request.POST.get('member_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        term = int(request.POST.get('term', '6'))

        errors = []
        if not member_name:
            errors.append('Member name is required.')
        if not email:
            errors.append('Email is required.')
        if not phone:
            errors.append('Phone is required.')
        if term not in (6, 12, 24):
            errors.append('Invalid term selected.')

        if not errors:
            today = date.today()
            end_date = today + relativedelta(months=term)
            # simple membership number generation
            next_number = f"MBR{int(date.today().strftime('%y%m%d'))}{Membership.objects.count()+1:04d}"
            m = Membership.objects.create(
                membership_number=next_number,
                member_name=member_name,
                email=email,
                phone=phone,
                plan_term_months=term,
                start_date=today,
                end_date=end_date,
            )
            MembershipTransaction.objects.create(
                membership=m,
                transaction_type=MembershipTransaction.TYPE_CREATE,
                months_delta=term,
            )
            return redirect('membership_detail', membership_number=m.membership_number)

        return render(request, 'memberships/add.html', {'errors': errors})

    return render(request, 'memberships/add.html')


@login_required
@user_passes_test(is_admin)
def update_membership(request: HttpRequest) -> HttpResponse:
    membership_number = request.GET.get('membership_number') or request.POST.get('membership_number')
    membership = None
    if membership_number:
        membership = Membership.objects.filter(membership_number=membership_number).first()

    if request.method == 'POST' and membership:
        action = request.POST.get('action')
        if action == 'extend':
            months = int(request.POST.get('months', '6'))
            from_date = membership.end_date if membership.status == Membership.STATUS_ACTIVE and membership.end_date >= date.today() else date.today()
            membership.end_date = from_date + relativedelta(months=months)
            membership.plan_term_months = months
            membership.status = Membership.STATUS_ACTIVE
            membership.save()
            MembershipTransaction.objects.create(
                membership=membership,
                transaction_type=MembershipTransaction.TYPE_EXTEND,
                months_delta=months,
            )
            return redirect('membership_detail', membership_number=membership.membership_number)
        elif action == 'cancel':
            membership.status = Membership.STATUS_CANCELLED
            membership.save()
            MembershipTransaction.objects.create(
                membership=membership,
                transaction_type=MembershipTransaction.TYPE_CANCEL,
            )
            return redirect('membership_detail', membership_number=membership.membership_number)

    return render(request, 'memberships/update.html', {'membership': membership})


@login_required
def membership_detail(request: HttpRequest, membership_number: str) -> HttpResponse:
    membership = get_object_or_404(Membership, membership_number=membership_number)
    return render(request, 'memberships/detail.html', {'membership': membership})


@login_required
def transactions_list(request: HttpRequest) -> HttpResponse:
    qs = MembershipTransaction.objects.select_related('membership').order_by('-created_at')
    return render(request, 'transactions/list.html', {'transactions': qs})


@login_required
def reports(request: HttpRequest) -> HttpResponse:
    # Simple report: expiring within 30 days and active count
    today = date.today()
    expiring = Membership.objects.filter(status=Membership.STATUS_ACTIVE, end_date__lte=today + relativedelta(days=30))
    totals = {
        'active': Membership.objects.filter(status=Membership.STATUS_ACTIVE).count(),
        'expired': Membership.objects.filter(status=Membership.STATUS_EXPIRED).count(),
        'cancelled': Membership.objects.filter(status=Membership.STATUS_CANCELLED).count(),
        'expiring_soon': expiring.count(),
    }
    return render(request, 'reports/overview.html', {'totals': totals, 'expiring': expiring})

# Create your views here.
