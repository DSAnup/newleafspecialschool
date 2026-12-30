# newleaf/views.py — ADMIN LIST VIEWS (append to the end)

import os
from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.html import format_html

from administrator.decorators import staff_or_permission_required
from administrator.mixins import get_app_name
from administrator.utils import paginate

from newleaf.generic_views import (
    build_list_context, branch_filter, active_status_filter,
)
from newleaf.models import (
    Branch, ProgramStage, TherapyService, FocusArea,
    Specialist, Session, Event, Testimonial,
    ContactMessage, HomePageTemplate, GenericSettings,
    HomeOneBanner, HomeOneAboutSection,
    AboutCounter, AboutStory, AboutValues, AboutOffer,
    TeamMilestone, TeamQualified,
    GalleryCategory, GalleryImage,
    FAQ, ClientEnquiry, ClientEnquiryFollowUp, OpeningHour,
)
from newleaf.forms import (
    GenericSettingsForm, HomeOneBannerForm, HomeOneAboutSectionForm,
    AboutCounterForm,
)


# ═══════════════════════════════════════════════════════
#  Branch
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_branch")
def list_branch(request):
    qs = Branch.objects.all().order_by("order", "name")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q)    |
            Q(address__icontains=q) |
            Q(phone__icontains=q)   |
            Q(email__icontains=q)
        )

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Branches",
        model_name      = "branch",
        app_name        = get_app_name(list_branch),
        search_placeholder = "Search name, address, phone, email…",
        add_caption     = "Branch",
        table_columns=[
            {"label": "Name",     "field": "name",     "type": "text"},
            {"label": "Address",  "field": "address",  "type": "text"},
            {"label": "Phone",    "field": "phone",    "type": "phone"},
            {"label": "Email",    "field": "email",    "type": "email"},
            {"label": "Main",     "field": "is_main",  "type": "status"},
            {"label": "Active",   "field": "is_active","type": "status"},
            {"label": "Order",    "field": "order",    "type": "text"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Branches"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({
            "html": render_to_string(
                "generic/partials/generic_table_rows.html",
                context, request=request)
        })
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Program Stage
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_programstage")
def list_programstage(request):
    qs = ProgramStage.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(age_range__icontains=q) |
            Q(description__icontains=q)
        )

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Program Stages",
        model_name      = "programstage",
        app_name        = get_app_name(list_programstage),
        search_placeholder = "Search title or age range…",
        add_caption     = "Stage",
        table_columns=[
            {"label": "Title",     "field": "title",     "type": "text"},
            {"label": "Age Range", "field": "age_range", "type": "text"},
            {"label": "Variant",   "field": "variant",   "type": "text"},
            {"label": "Order",     "field": "order",     "type": "text"},
            {"label": "Active",    "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Program Stages"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Therapy Service
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_therapyservice")
def list_therapyservice(request):
    qs = TherapyService.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(description__icontains=q)
        )

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Therapy Services",
        model_name      = "therapyservice",
        app_name        = get_app_name(list_therapyservice),
        search_placeholder = "Search service title or description…",
        add_caption     = "Service",
        table_columns=[
            {"label": "Title",     "field": "title",     "type": "text"},
            {"label": "Feature 1", "field": "feature_1", "type": "text"},
            {"label": "Feature 2", "field": "feature_2", "type": "text"},
            {"label": "Order",     "field": "order",     "type": "text"},
            {"label": "Active",    "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Therapy Services"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Focus Area
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_focusarea")
def list_focusarea(request):
    qs = FocusArea.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q: qs = qs.filter(title__icontains=q)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Focus Areas",
        model_name      = "focusarea",
        app_name        = get_app_name(list_focusarea),
        search_placeholder = "Search title…",
        add_caption     = "Focus Area",
        table_columns=[
            {"label": "Title",   "field": "title",     "type": "text"},
            {"label": "Variant", "field": "variant",   "type": "text"},
            {"label": "Order",   "field": "order",     "type": "text"},
            {"label": "Active",  "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Focus Areas"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Specialist / Teacher
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_specialist")
def list_specialist(request):
    qs = Specialist.objects.select_related("branch").order_by("order", "name")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q) | Q(designation__icontains=q) |
            Q(bio__icontains=q)
        )

    branch = request.GET.get("branch")
    if branch: qs = qs.filter(branch_id=branch)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Specialists",
        model_name      = "specialist",
        app_name        = get_app_name(list_specialist),
        search_placeholder = "Search name, designation, bio…",
        add_caption     = "Specialist",
        table_columns=[
            {"label": "Name",        "field": "name",        "type": "text"},
            {"label": "Designation", "field": "designation", "type": "text"},
            {"label": "Branch",      "field": "branch.name", "type": "badge",
             "badge_class": "bg-azure-lt"},
            {"label": "Order",       "field": "order",       "type": "text"},
            {"label": "Active",      "field": "is_active",   "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[branch_filter(), active_status_filter()],
        breadcrumbs=[{"label": "Specialists"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Session
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_session")
def list_session(request):
    qs = Session.objects.select_related("specialist", "branch").order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(age_range__icontains=q)
        )

    branch = request.GET.get("branch")
    if branch: qs = qs.filter(branch_id=branch)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Sessions",
        model_name      = "session",
        app_name        = get_app_name(list_session),
        search_placeholder = "Search title or age range…",
        add_caption     = "Session",
        table_columns=[
            {"label": "Title",     "field": "title",             "type": "text"},
            {"label": "Age",       "field": "age_range",         "type": "text"},
            {"label": "Duration",  "field": "duration",          "type": "text"},
            {"label": "Price",     "field": "price",             "type": "text"},
            {"label": "Specialist","field": "specialist.name",   "type": "text"},
            {"label": "Branch",    "field": "branch.name",       "type": "badge",
             "badge_class": "bg-azure-lt"},
            {"label": "Featured",  "field": "is_featured",       "type": "status"},
            {"label": "Active",    "field": "is_active",         "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[branch_filter(), active_status_filter()],
        breadcrumbs=[{"label": "Sessions"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Event
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_event")
def list_event(request):
    qs = Event.objects.select_related("branch").order_by("start_date", "order")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(location__icontains=q) |
            Q(description__icontains=q)
        )

    branch = request.GET.get("branch")
    if branch: qs = qs.filter(branch_id=branch)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Events",
        model_name      = "event",
        app_name        = get_app_name(list_event),
        search_placeholder = "Search title, location, description…",
        add_caption     = "Event",
        table_columns=[
            {"label": "Title",   "field": "title",      "type": "text"},
            {"label": "Date",    "field": "start_date", "type": "date"},
            {"label": "Time",    "field": "time_text",  "type": "text"},
            {"label": "Location","field": "location",   "type": "text"},
            {"label": "Branch",  "field": "branch.name","type": "badge",
             "badge_class": "bg-azure-lt"},
            {"label": "Active",  "field": "is_active",  "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[branch_filter(), active_status_filter()],
        breadcrumbs=[{"label": "Events"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Testimonial
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_testimonial")
def list_testimonial(request):
    qs = Testimonial.objects.select_related("branch").order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(author__icontains=q) | Q(designation__icontains=q) |
            Q(message__icontains=q)
        )

    branch = request.GET.get("branch")
    if branch: qs = qs.filter(branch_id=branch)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Testimonials",
        model_name      = "testimonial",
        app_name        = get_app_name(list_testimonial),
        search_placeholder = "Search author or message…",
        add_caption     = "Testimonial",
        table_columns=[
            {"label": "Author",      "field": "author",      "type": "text"},
            {"label": "Designation", "field": "designation", "type": "text"},
            {"label": "Rating",      "field": "rating",      "type": "text"},
            {"label": "Branch",      "field": "branch.name", "type": "badge",
             "badge_class": "bg-azure-lt"},
            {"label": "Order",       "field": "order",       "type": "text"},
            {"label": "Active",      "field": "is_active",   "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[branch_filter(), active_status_filter()],
        breadcrumbs=[{"label": "Testimonials"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)

# ═══════════════════════════════════════════════════════
#  Contact Messages
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_contactmessage")
def list_contactmessage(request):
    qs = ContactMessage.objects.select_related("branch").order_by("-created_at")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(full_name__icontains=q) | Q(email__icontains=q) |
            Q(phone__icontains=q)     | Q(subject__icontains=q) |
            Q(message__icontains=q)
        )

    branch = request.GET.get("branch")
    if branch: qs = qs.filter(branch_id=branch)

    is_read = request.GET.get("is_read", "")
    if is_read == "yes": qs = qs.filter(is_read=True)
    if is_read == "no":  qs = qs.filter(is_read=False)

    page_obj = paginate(request, qs)

    read_filter = {
        "label": "Status",
        "name":  "is_read",
        "options": [
            {"value": "",    "label": "All"},
            {"value": "no",  "label": "Unread"},
            {"value": "yes", "label": "Read"},
        ],
    }

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Contact Messages",
        model_name      = "contactmessage",
        app_name        = get_app_name(list_contactmessage),
        search_placeholder = "Search name, email, messageâ€¦",
        add_caption     = None,                # contact form submissions aren't added here
        show_actions    = True,
        table_columns=[
            {"label": "Name",    "field": "full_name",  "type": "text"},
            {"label": "Email",   "field": "email",      "type": "email"},
            {"label": "Phone",   "field": "phone",      "type": "phone"},
            {"label": "Subject", "field": "subject",    "type": "text"},
            {"label": "Branch",  "field": "branch.name","type": "badge",
             "badge_class": "bg-azure-lt"},
            {"label": "Read",    "field": "is_read",    "type": "status"},
            {"label": "Sent",    "field": "created_at", "type": "datetime"},
        ],
        row_actions=[
            {"type": "modal_view", "url_name": "newleaf_admin:view_contactmessage", "label": "View", "icon": "bi bi-eye"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[branch_filter(), read_filter],
        breadcrumbs=[{"label": "Contact Messages"}],
    )
    context["add_url"] = None                # hide the "+ Add" button

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Home Page Template Selector
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_homepagetemplate")
def list_homepagetemplate(request):
    qs = HomePageTemplate.objects.all().order_by("id")

    q = request.GET.get("q", "").strip()
    if q: qs = qs.filter(title__icontains=q)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Home Page Templates",
        model_name      = "homepagetemplate",
        app_name        = get_app_name(list_homepagetemplate),
        search_placeholder = "Search template title…",
        add_caption     = "Template",
        table_columns=[
            {"label": "Title",    "field": "title",           "type": "text"},
            {"label": "Template", "field": "template",        "type": "code"},
            {"label": "Active",   "field": "is_active",       "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Home Page Templates"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)
# ═══════════════════════════════════════════════════════
#  Generic Settings (single-record create/update)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_genericsettings")
def generic_settings(request):
    record = GenericSettings.objects.first()
    if record is None:
        record = GenericSettings.objects.create()

    if request.method == "POST":
        if not request.user.has_perm("newleaf.change_genericsettings") and not request.user.is_staff:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        form = GenericSettingsForm(request.POST, request.FILES or None, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Generic settings updated successfully.")
            return redirect("newleaf_admin:generic_settings")
    else:
        form = GenericSettingsForm(instance=record)

    context = {
        "form": form,
        "page_title": "Generic Settings",
        "model_name": "genericsettings",
        "app_name": get_app_name(generic_settings),
        "breadcrumbs": [{"label": "Generic Settings"}],
    }
    return render(request, "newleaf/admin/generic_settings.html", context)

@login_required
@staff_or_permission_required("newleaf.view_homeonebanner")
def home_one_banner_settings(request):
    record = HomeOneBanner.objects.first()
    if record is None:
        record = HomeOneBanner.objects.create(title="Home Banner")

    if request.method == "POST":
        if not request.user.has_perm("newleaf.change_homeonebanner") and not request.user.is_staff:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        form = HomeOneBannerForm(request.POST, request.FILES or None, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Home banner updated successfully.")
            return redirect("newleaf_admin:home_one_banner_settings")
    else:
        form = HomeOneBannerForm(instance=record)

    context = {
        "form": form,
        "page_title": "Home One Banner",
        "model_name": "homeonebanner",
        "app_name": get_app_name(home_one_banner_settings),
        "breadcrumbs": [{"label": "Home One Banner"}],
    }
    return render(request, "newleaf/admin/generic_settings.html", context)


@login_required
@staff_or_permission_required("newleaf.view_homeoneaboutsection")
def home_one_about_settings(request):
    record = HomeOneAboutSection.objects.first()
    if record is None:
        record = HomeOneAboutSection.objects.create(title="About Section")

    if request.method == "POST":
        if not request.user.has_perm("newleaf.change_homeoneaboutsection") and not request.user.is_staff:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        form = HomeOneAboutSectionForm(request.POST, request.FILES or None, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Home about section updated successfully.")
            return redirect("newleaf_admin:home_one_about_settings")
    else:
        form = HomeOneAboutSectionForm(instance=record)

    context = {
        "form": form,
        "page_title": "Home One About Section",
        "model_name": "homeoneaboutsection",
        "app_name": get_app_name(home_one_about_settings),
        "breadcrumbs": [{"label": "Home One About Section"}],
    }
    return render(request, "newleaf/admin/generic_settings.html", context)

@login_required
@staff_or_permission_required("newleaf.view_aboutcounter")
def list_aboutcounter(request):
    qs = AboutCounter.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="About Counters",
        model_name="aboutcounter",
        app_name=get_app_name(list_aboutcounter),
        search_placeholder="Search title...",
        add_caption="Counter",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Count", "field": "count", "type": "text"},
            {"label": "Order", "field": "order", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "About Counters"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  About Story (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_aboutstory")
def list_aboutstory(request):
    qs = AboutStory.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="About Stories",
        model_name="aboutstory",
        app_name=get_app_name(list_aboutstory),
        search_placeholder="Search title or description...",
        add_caption="Story",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Description", "field": "description", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "About Stories"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  About Values (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_aboutvalues")
def list_aboutvalues(request):
    qs = AboutValues.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="About Values",
        model_name="aboutvalues",
        app_name=get_app_name(list_aboutvalues),
        search_placeholder="Search title or description...",
        add_caption="Value",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Description", "field": "description", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "About Values"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  About Offer (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_aboutoffer")
def list_aboutoffer(request):
    qs = AboutOffer.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="About Offers",
        model_name="aboutoffer",
        app_name=get_app_name(list_aboutoffer),
        search_placeholder="Search title or description...",
        add_caption="Offer",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Description", "field": "description", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "About Offers"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

# ═══════════════════════════════════════════════════════
#  Team Milestone (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_teammilestone")
def list_teammilestone(request):
    qs = TeamMilestone.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(subtitle__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Team Milestones",
        model_name="teammilestone",
        app_name=get_app_name(list_teammilestone),
        search_placeholder="Search title or subtitle...",
        add_caption="Milestone",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Subtitle", "field": "subtitle", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Team Milestones"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Team Qualified (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_teamqualified")
def list_teamqualified(request):
    qs = TeamQualified.objects.all().order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(subtitle__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Team Qualified",
        model_name="teamqualified",
        app_name=get_app_name(list_teamqualified),
        search_placeholder="Search title or subtitle...",
        add_caption="Qualified Item",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Subtitle", "field": "subtitle", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Team Qualified"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

# ═══════════════════════════════════════════════════════
#  Gallery Category (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_gallerycategory")
def list_gallerycategory(request):
    qs = GalleryCategory.objects.all().order_by("title", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(title__icontains=q)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Gallery Categories",
        model_name="gallerycategory",
        app_name=get_app_name(list_gallerycategory),
        search_placeholder="Search title...",
        add_caption="Category",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Gallery Categories"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Gallery Image (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_galleryimage")
def list_galleryimage(request):
    qs = GalleryImage.objects.select_related("category").order_by("-id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(subtitle__icontains=q) | Q(category__title__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    category = request.GET.get("category", "")
    if category:
        qs = qs.filter(category_id=category)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Gallery Images",
        model_name="galleryimage",
        app_name=get_app_name(list_galleryimage),
        search_placeholder="Search title, subtitle, category...",
        add_caption="Image",
        table_columns=[
            {"label": "Title", "field": "title", "type": "text"},
            {"label": "Subtitle", "field": "subtitle", "type": "text"},
            {"label": "Category", "field": "category.title", "type": "badge", "badge_class": "bg-azure-lt"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[
            {
                "label": "Category",
                "name": "category",
                "options": [
                    {"value": "", "label": "All Categories"},
                    *[{"value": c.pk, "label": c.title} for c in GalleryCategory.objects.filter(is_active=True).order_by("title")],
                ],
            },
            active_status_filter(),
        ],
        breadcrumbs=[{"label": "Gallery Images"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

# ═══════════════════════════════════════════════════════
#  FAQ (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_faq")

@login_required
@staff_or_permission_required("newleaf.view_openinghour")
def list_openinghour(request):
    qs = OpeningHour.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(day_label__icontains=q) | Q(time_text__icontains=q) | Q(note__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Opening Hours",
        model_name="openinghour",
        app_name=get_app_name(list_openinghour),
        search_placeholder="Search day, time, note...",
        add_caption="Opening Hour",
        table_columns=[
            {"label": "Day / Label", "field": "day_label", "type": "text"},
            {"label": "Time", "field": "time_text", "type": "text"},
            {"label": "Note", "field": "note", "type": "text"},
            {"label": "Order", "field": "order", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Opening Hours"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

def list_faq(request):
    qs = FAQ.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(question__icontains=q) | Q(answer__icontains=q))

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="FAQs",
        model_name="faq",
        app_name=get_app_name(list_faq),
        search_placeholder="Search question or answer...",
        add_caption="FAQ",
        table_columns=[
            {"label": "Question", "field": "question", "type": "text"},
            {"label": "Order", "field": "order", "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "FAQs"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

@login_required
@staff_or_permission_required("newleaf.view_contactmessage")
def view_contactmessage(request, pk):
    obj = get_object_or_404(ContactMessage.objects.select_related("branch"), pk=pk)
    if not obj.is_read:
        obj.is_read = True
        obj.save(update_fields=["is_read"])
    return render(request, "newleaf/admin/partials/contact_message_detail.html", {"obj": obj})

# ═══════════════════════════════════════════════════════
#  Client Enquiry / Lead (list)
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_clientenquiry")
def list_clientenquiry(request):
    qs = ClientEnquiry.objects.select_related("branch", "assigned_to").order_by("-created_at")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(full_name__icontains=q) | Q(phone__icontains=q) |
            Q(email__icontains=q) | Q(interested_in__icontains=q) |
            Q(message__icontains=q) | Q(notes__icontains=q)
        )

    status = request.GET.get("status", "")
    if status:
        qs = qs.filter(status=status)

    source = request.GET.get("source", "")
    if source:
        qs = qs.filter(source=source)

    branch = request.GET.get("branch")
    if branch:
        qs = qs.filter(branch_id=branch)

    page_obj = paginate(request, qs)
    context = build_list_context(
        request,
        page_obj=page_obj,
        page_title="Client Enquiries",
        model_name="clientenquiry",
        app_name=get_app_name(list_clientenquiry),
        search_placeholder="Search name, phone, email, notes...",
        add_caption="Enquiry",
        table_columns=[
            {"label": "Name", "field": "full_name", "type": "text"},
            {"label": "Phone", "field": "phone", "type": "phone"},
            {"label": "Source", "field": "get_source_display", "type": "badge", "badge_class": "bg-blue-lt"},
            {"label": "Status", "field": "get_status_display", "type": "badge", "badge_class": "bg-azure-lt"},
            {"label": "Branch", "field": "branch.name", "type": "badge", "badge_class": "bg-secondary-lt"},
            {"label": "Follow Up", "field": "next_follow_up", "type": "date"},
            {"label": "Assigned", "field": "assigned_to.username", "type": "text"},
            {"label": "Created", "field": "created_at", "type": "datetime"},
        ],
        row_actions=[
            {"type": "modal_view", "url_name": "newleaf_admin:view_clientenquiry", "label": "View", "icon": "bi bi-eye"},
            {"type": "modal_view", "url_name": "newleaf_admin:followup_clientenquiry", "label": "Follow Up", "icon": "bi bi-telephone-plus", "btn_class": "btn-ghost-success"},
            {"type": "modal_view", "url_name": "newleaf_admin:history_clientenquiry", "label": "History", "icon": "bi bi-clock-history", "btn_class": "btn-ghost-secondary"},
            {"type": "edit", "url_name": "change"},
            {"type": "delete", "url_name": "delete", "permission": "superuser"},
        ],
        extra_filters=[
            {
                "label": "Status",
                "name": "status",
                "options": [{"value": "", "label": "All Status"}] + [{"value": k, "label": v} for k, v in ClientEnquiry.Status.choices],
            },
            {
                "label": "Source",
                "name": "source",
                "options": [{"value": "", "label": "All Sources"}] + [{"value": k, "label": v} for k, v in ClientEnquiry.Source.choices],
            },
            branch_filter(),
        ],
        breadcrumbs=[{"label": "Client Enquiries"}],
    )
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string("generic/partials/generic_table_rows.html", context, request=request)})
    return render(request, "generic/generic_list.html", context)

@login_required
@staff_or_permission_required("newleaf.view_clientenquiry")
def view_clientenquiry(request, pk):
    obj = get_object_or_404(ClientEnquiry.objects.select_related("branch", "assigned_to"), pk=pk)
    recent = obj.followups.select_related("created_by")[:5]
    return render(request, "newleaf/admin/partials/client_enquiry_detail.html", {"obj": obj, "recent_followups": recent})


@login_required
@staff_or_permission_required("newleaf.change_clientenquiry")
def followup_clientenquiry(request, pk):
    obj = get_object_or_404(ClientEnquiry.objects.select_related("branch", "assigned_to"), pk=pk)
    if request.method == "POST":
        status = request.POST.get("status") or obj.status
        note = (request.POST.get("note") or "").strip()
        next_follow_up = request.POST.get("next_follow_up") or None
        contacted_at_raw = (request.POST.get("contacted_at") or "").strip()
        contacted_at = timezone.now()
        if contacted_at_raw:
            dt = timezone.datetime.fromisoformat(contacted_at_raw)
            if timezone.is_naive(dt):
                contacted_at = timezone.make_aware(dt) if timezone.is_aware(timezone.now()) else dt
            else:
                contacted_at = dt

        valid_status = {k for k, _ in ClientEnquiry.Status.choices}
        if status not in valid_status:
            status = obj.status

        ClientEnquiryFollowUp.objects.create(
            enquiry=obj,
            status=status,
            note=note,
            next_follow_up=next_follow_up or None,
            contacted_at=contacted_at,
            created_by=request.user if request.user.is_authenticated else None,
        )
        obj.status = status
        obj.next_follow_up = next_follow_up or None
        obj.last_contacted_at = contacted_at
        if note:
            stamp_dt = timezone.localtime(contacted_at) if timezone.is_aware(contacted_at) else contacted_at
            stamp = stamp_dt.strftime("%Y-%m-%d %H:%M")
            line = f"[{stamp}] {request.user}: {note}"
            obj.notes = (line + "\n" + obj.notes).strip() if obj.notes else line
        obj.save(update_fields=["status", "next_follow_up", "last_contacted_at", "notes", "updated_at"])

        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            from django.http import JsonResponse
            return JsonResponse({"ok": True, "message": "Follow-up saved."})
        messages.success(request, "Follow-up saved.")
        return redirect("newleaf_admin:list_clientenquiry")

    return render(request, "newleaf/admin/partials/client_enquiry_followup.html", {
        "obj": obj,
        "status_choices": ClientEnquiry.Status.choices,
        "now_value": timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M") if timezone.is_aware(timezone.now()) else timezone.now().strftime("%Y-%m-%dT%H:%M"),
    })


@login_required
@staff_or_permission_required("newleaf.view_clientenquiry")
def history_clientenquiry(request, pk):
    obj = get_object_or_404(ClientEnquiry.objects.select_related("branch", "assigned_to"), pk=pk)
    history = obj.followups.select_related("created_by").all()
    return render(request, "newleaf/admin/partials/client_enquiry_history.html", {"obj": obj, "history": history})
# -------------------------------------------------------
#  Icon Assets (file-based, no DB)
# -------------------------------------------------------
ICON_DIR = os.path.join(settings.BASE_DIR, "static", "newleaf", "assets", "images", "icon")
ICON_STATIC_PREFIX = "newleaf/assets/images/icon/"
ICON_ALLOWED_EXTENSIONS = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"}


def _icon_files():
    os.makedirs(ICON_DIR, exist_ok=True)
    files = []
    for name in os.listdir(ICON_DIR):
        path = os.path.join(ICON_DIR, name)
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(name)[1].lower()
        if ext not in ICON_ALLOWED_EXTENSIONS:
            continue
        stat = os.stat(path)
        files.append({
            "name": name,
            "ext": ext.lstrip("."),
            "size_kb": round(stat.st_size / 1024, 1),
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "static_path": ICON_STATIC_PREFIX + name,
            "copy_path": "/" + ICON_STATIC_PREFIX + name,
            "url": settings.STATIC_URL.rstrip("/") + "/" + ICON_STATIC_PREFIX + name,
        })
    files.sort(key=lambda x: x["name"].lower())
    return files


@login_required
@staff_or_permission_required("newleaf.view_genericsettings")
def icon_assets(request):
    if request.method == "POST":
        if not request.user.has_perm("newleaf.change_genericsettings") and not request.user.is_staff:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        uploads = request.FILES.getlist("icons")
        if not uploads:
            messages.error(request, "Select one or more icon files to upload.")
            return redirect("newleaf_admin:icon_assets")

        os.makedirs(ICON_DIR, exist_ok=True)
        storage = FileSystemStorage(location=ICON_DIR)
        saved, skipped = 0, []
        for f in uploads:
            ext = os.path.splitext(f.name)[1].lower()
            if ext not in ICON_ALLOWED_EXTENSIONS:
                skipped.append(f.name)
                continue
            name = os.path.basename(f.name)
            if storage.exists(name):
                name = storage.get_available_name(name)
            storage.save(name, f)
            saved += 1

        if saved:
            messages.success(request, f"{saved} icon(s) uploaded successfully.")
        if skipped:
            messages.warning(request, "Skipped unsupported file(s): " + ", ".join(skipped))
        return redirect("newleaf_admin:icon_assets")

    icons = _icon_files()
    q = (request.GET.get("q") or "").strip().lower()
    if q:
        icons = [i for i in icons if q in i["name"].lower()]

    context = {
        "page_title": "Icon Assets",
        "model_name": "iconasset",
        "app_name": get_app_name(icon_assets),
        "icons": icons,
        "q": q,
        "icon_dir": ICON_STATIC_PREFIX,
        "allowed_extensions": ", ".join(sorted(ICON_ALLOWED_EXTENSIONS)),
    }
    return render(request, "newleaf/admin/icon_assets.html", context)
