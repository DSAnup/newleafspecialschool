from django.urls import path, include
from django.conf import settings
from newleaf import views

urlpatterns = [
    path('coming_soon/', views.coming_soon, name='coming_soon'),
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('team/', views.team, name='team'),
    path('gallery/', views.gallery, name='gallery'),
    path('contact/', views.contact, name='contact'),
]