from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('memberships/add/', views.add_membership, name='add_membership'),
    path('memberships/update/', views.update_membership, name='update_membership'),
    path('memberships/<str:membership_number>/', views.membership_detail, name='membership_detail'),

    path('transactions/', views.transactions_list, name='transactions_list'),
    path('reports/', views.reports, name='reports'),
]

