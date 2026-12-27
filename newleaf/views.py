from django.db.models import Count, Q
from django.shortcuts import render
from newleaf.models import Specialist, GenericSettings, HomeOneBanner, ProgramStage, TherapyService, FocusArea, Testimonial, HomeOneAboutSection, Event, AboutCounter, AboutStory, AboutValues, AboutOffer, Branch, TeamMilestone, TeamQualified, GalleryCategory, GalleryImage

# Create your views here.

def coming_soon(request):
    return render(request, 'newleaf/coming_soon.html')

def home(request):
    settings_obj = GenericSettings.objects.first()
    # Default: keep existing static promo banner/content when no record exists.
    promo_banner = {
        "enabled": True,
        "image_url": "newleaf/assets/images/banner/adminision.jpeg",
        "alt": "New Leaf Special School admission announcement",
        "is_static": True,
    }
    meta_title = "New Leaf Special School | Autism & Speech Therapy"
    meta_keywords = "New Leaf Special School, autism school, special school, speech therapy, occupational therapy, child development, Dhaka, Cumilla"
    meta_description = "New Leaf Special School provides autism-friendly education, speech therapy, and occupational therapy to help every child thrive."

    if settings_obj:
        if settings_obj.modal_image:
            promo_banner = {
                "enabled": bool(settings_obj.modal_open),
                "image_url": settings_obj.modal_image.url,
                "alt": "New Leaf Special School admission announcement",
                "is_static": False,
            }
        elif not settings_obj.modal_open:
            promo_banner["enabled"] = False

        if getattr(settings_obj, "meta_title", "") and settings_obj.meta_title.strip():
            meta_title = settings_obj.meta_title.strip()
        if getattr(settings_obj, "meta_keywords", "") and settings_obj.meta_keywords.strip():
            meta_keywords = settings_obj.meta_keywords.strip()
        if getattr(settings_obj, "meta_description", "") and settings_obj.meta_description.strip():
            meta_description = settings_obj.meta_description.strip()

    banner_one = HomeOneBanner.objects.filter(is_active=True).order_by("order", "id").first()
    about_section = HomeOneAboutSection.objects.first()
    program_stages = ProgramStage.objects.filter(is_active=True).order_by("order")
    therapy_services = TherapyService.objects.filter(is_active=True).order_by("order")
    focus_areas = FocusArea.objects.filter(is_active=True).order_by("order")
    specialists = Specialist.objects.filter(is_active=True).order_by("order", "name")[:6]
    events = Event.objects.filter(is_active=True).order_by("order", "start_date")[:4]
    testimonials = Testimonial.objects.filter(is_active=True).order_by("order", "id")[:4]


    context = {
        "promo_banner": promo_banner,
        "meta_title": meta_title,
        "meta_keywords": meta_keywords,
        "meta_description": meta_description,
        "banner_one": banner_one,
        "about_section": about_section,
        "program_stages": program_stages,
        "therapy_services": therapy_services,
        "focus_areas": focus_areas,
        "specialists": specialists,
        "events": events,
        "testimonials": testimonials,
    }
    return render(request, 'newleaf/home_one.html', context)

def about(request):
    settings_obj = GenericSettings.objects.first()
    about_banner_url = settings_obj.about_banner.url if settings_obj and settings_obj.about_banner else None

    specialists = Specialist.objects.filter(is_active=True).order_by("order", "name")[:6]
    about_counters = AboutCounter.objects.filter(is_active=True).order_by("order", "id")
    about_stories = AboutStory.objects.filter(is_active=True).order_by("id")
    about_values = AboutValues.objects.filter(is_active=True).order_by("id")
    about_offers = AboutOffer.objects.filter(is_active=True).order_by("id")
    branches = Branch.objects.filter(is_active=True).order_by("name")
    context = {
        "about_banner_url": about_banner_url,
        "specialists": specialists,
        "about_counter": about_counters.first(),
        "about_counters": about_counters,
        "about_stories": about_stories,
        "about_values": about_values,
        "about_offers": about_offers,
        "branches": branches,
    }
    return render(request, 'newleaf/about.html', context)

def contact(request):
    return render(request, 'newleaf/contact.html')

def team(request):
    settings_obj = GenericSettings.objects.first()
    team_banner_url = settings_obj.team_banner.url if settings_obj and settings_obj.team_banner else None
    specialists = Specialist.objects.filter(is_active=True).select_related("branch").order_by("order", "name")
    milestones = TeamMilestone.objects.filter(is_active=True).order_by("id")
    qualified = TeamQualified.objects.filter(is_active=True).order_by("id")
    context = {
        "team_banner_url": team_banner_url,
        "specialists": specialists,
        "milestones": milestones,
        "qualified": qualified,
    }
    return render(request, 'newleaf/team.html', context)

def gallery(request):
    settings_obj = GenericSettings.objects.first()
    gallery_banner_url = settings_obj.gallery_banner.url if settings_obj and settings_obj.gallery_banner else None
    categories = GalleryCategory.objects.filter(is_active=True).annotate(
        image_count=Count("images", filter=Q(images__is_active=True))
    ).order_by("id")
    images = GalleryImage.objects.filter(is_active=True).select_related("category").order_by("id")
    context = {
        "gallery_banner_url": gallery_banner_url,
        "categories": categories,
        "images": images,
        "total_images": images.count(),
    }
    return render(request, 'newleaf/gallery.html', context)
