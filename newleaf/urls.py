from django.urls import path, include
from django.conf import settings
from newleaf import views

urlpatterns = [
    path('', views.home, name='home'),
]