from django.urls import path, include
from django.conf import settings
from newleaf import views

urlpatterns = [
    path('', views.coming_soon, name='coming_soon'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]