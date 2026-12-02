from django.urls import path
from . import views


app_name = 'home'

urlpatterns = [
    path('', views.home, name='index'),
    path('products/', views.products, name='products'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
]