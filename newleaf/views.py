from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from newleaf.forms import ContactMessageForm
from newleaf.models import Specialist, GenericSettings, HomeOneBanner, ProgramStage, TherapyService, FocusArea, Testimonial, HomeOneAboutSection, Event, AboutCounter, AboutStory, AboutValues, AboutOffer, Branch, TeamMilestone, TeamQualified, GalleryCategory, GalleryImage, FAQ, ContactMessage, OpeningHour, Session

# Create your views here.

def _newleaf_common():
    settings_obj = GenericSettings.objects.first()
    branches = Branch.objects.filter(is_active=True).order_by("order", "name")
    main_branch = Branch.objects.filter(is_active=True, is_main=True).order_by("order", "name").first() or branches.first()
    return settings_obj, branches, main_branch


def coming_soon(request):
    settings_obj, branches, main_branch = _newleaf_common()
    return render(request, 'newleaf/coming_soon.html', {
        "generic_settings": settings_obj,
        "branches": branches,
        "main_branch": main_branch,
    })

def home(request):
    settings_obj, branches, main_branch = _newleaf_common()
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
    featured_sessions = Session.objects.filter(is_active=True, is_featured=True).select_related("specialist", "branch").order_by("order", "id")[:8]
    events = Event.objects.filter(is_active=True).order_by("order", "start_date")[:4]
    testimonials = Testimonial.objects.filter(is_active=True).order_by("order", "id")[:4]


    context = {
        "generic_settings": settings_obj,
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
        "featured_sessions": featured_sessions,
        "events": events,
        "testimonials": testimonials,
        "branches": branches,
        "main_branch": main_branch,
    }
    return render(request, 'newleaf/home_one.html', context)

def about(request):
    settings_obj, branches, main_branch = _newleaf_common()
    about_banner_url = settings_obj.about_banner.url if settings_obj and settings_obj.about_banner else None

    specialists = Specialist.objects.filter(is_active=True).order_by("order", "name")[:6]
    about_counters = AboutCounter.objects.filter(is_active=True).order_by("order", "id")
    about_stories = AboutStory.objects.filter(is_active=True).order_by("id")
    about_values = AboutValues.objects.filter(is_active=True).order_by("id")
    about_offers = AboutOffer.objects.filter(is_active=True).order_by("id")
    context = {
        "generic_settings": settings_obj,
        "about_banner_url": about_banner_url,
        "specialists": specialists,
        "about_counter": about_counters.first(),
        "about_counters": about_counters,
        "about_stories": about_stories,
        "about_values": about_values,
        "about_offers": about_offers,
        "branches": branches,
        "main_branch": main_branch,
    }
    return render(request, 'newleaf/about.html', context)

def contact(request):
    settings_obj, branches, main_branch = _newleaf_common()
    contact_banner_url = settings_obj.contact_banner.url if settings_obj and settings_obj.contact_banner else None
    faqs = FAQ.objects.filter(is_active=True).order_by("id")[:5]
    opening_hours = OpeningHour.objects.filter(is_active=True).order_by("order", "id")
    selected_branch = request.GET.get("branch", "")

    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            success_message = "Thank you for reaching out. Your message has been received and our team will contact you within 24 hours."
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({"ok": True, "message": success_message})
            messages.success(request, success_message)
            return redirect("contact")
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    else:
        form = ContactMessageForm()

    context = {
        "generic_settings": settings_obj,
        "contact_banner_url": contact_banner_url,
        "branches": branches,
        "main_branch": main_branch,
        "faqs": faqs,
        "opening_hours": opening_hours,
        "form": form,
        "selected_branch": selected_branch,
    }
    return render(request, 'newleaf/contact.html', context)

def team(request):
    settings_obj, branches, main_branch = _newleaf_common()
    team_banner_url = settings_obj.team_banner.url if settings_obj and settings_obj.team_banner else None
    specialists = Specialist.objects.filter(is_active=True).select_related("branch").order_by("order", "name")
    milestones = TeamMilestone.objects.filter(is_active=True).order_by("id")
    qualified = TeamQualified.objects.filter(is_active=True).order_by("id")
    context = {
        "generic_settings": settings_obj,
        "team_banner_url": team_banner_url,
        "specialists": specialists,
        "milestones": milestones,
        "qualified": qualified,
        "branches": branches,
        "main_branch": main_branch,
    }
    return render(request, 'newleaf/team.html', context)

def gallery(request):
    settings_obj, branches, main_branch = _newleaf_common()
    gallery_banner_url = settings_obj.gallery_banner.url if settings_obj and settings_obj.gallery_banner else None
    categories = GalleryCategory.objects.filter(is_active=True).annotate(
        image_count=Count("images", filter=Q(images__is_active=True))
    ).order_by("id")
    images = GalleryImage.objects.filter(is_active=True).select_related("category").order_by("id")
    context = {
        "generic_settings": settings_obj,
        "gallery_banner_url": gallery_banner_url,
        "categories": categories,
        "images": images,
        "total_images": images.count(),
        "branches": branches,
        "main_branch": main_branch,
    }
    return render(request, 'newleaf/gallery.html', context)
