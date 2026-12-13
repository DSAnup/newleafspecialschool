from django.shortcuts import render

# Create your views here.

def coming_soon(request):
    return render(request, 'newleaf/coming_soon.html')

def home(request):
    return render(request, 'newleaf/home_one.html')

def about(request):
    return render(request, 'newleaf/about.html')

def contact(request):
    return render(request, 'newleaf/contact.html')
