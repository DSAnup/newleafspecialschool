from django.shortcuts import render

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
    return render(request, 'newleaf/about.html')

def contact(request):
    return render(request, 'newleaf/contact.html')

def team(request):
    return render(request, 'newleaf/team.html')

def gallery(request):
    return render(request, 'newleaf/gallery.html')
