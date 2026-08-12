from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.home, name='home'),
    path('provider/<int:pk>/', views.provider_detail, name='provider_detail'),
    path('bookings/', views.my_bookings, name='my_bookings'),
    path('bookings/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('login/', views.account_login, name='login'),
    path('logout/', views.account_logout, name='logout'),
    path('register/customer/', views.register_customer, name='register_customer'),
    path('register/worker/', views.register_worker, name='register_worker'),
    path('worker/dashboard/', views.worker_dashboard, name='worker_dashboard'),
]
