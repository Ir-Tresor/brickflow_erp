from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('inventory/', views.inventory, name='inventory'),
    path('production/new/', views.create_production, name='create_production'),
    path('sale/new/', views.create_sale, name='create_sale'),
    path('expense/new/', views.create_expense, name='create_expense'),
    path('sale/<int:sale_id>/pdf/', views.export_delivery_note, name='export_delivery_note'),
    # Route de déconnexion
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('customer/new/', views.create_customer, name='create_customer'),
]