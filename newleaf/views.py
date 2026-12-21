from django.shortcuts import render
from newleaf.models import Specialist

# Create your views here.

def coming_soon(request):
    return render(request, 'newleaf/coming_soon.html')

def home(request):
    context = {
        # Future: populate from admin-managed PromoBanner model.
        "promo_banner": {
            "enabled": True,
            "image": "newleaf/assets/images/banner/adminision.jpeg",
            "alt": "New Leaf Special School admission announcement",
        }
    }
    return render(request, 'newleaf/home_one.html', context)

def about(request):
    specialists = Specialist.objects.filter(is_active=True).order_by("order", "name")
    return render(request, 'newleaf/about.html', {"specialists": specialists})

def contact(request):
    return render(request, 'newleaf/contact.html')

def team(request):
    specialists = Specialist.objects.filter(is_active=True).select_related("branch").order_by("order", "name")
    return render(request, 'newleaf/team.html', {"specialists": specialists})

def gallery(request):
    return render(request, 'newleaf/gallery.html')
