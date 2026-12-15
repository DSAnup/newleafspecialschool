# newleaf/views.py — ADMIN LIST VIEWS (append to the end)

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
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
    BlogPost, Partner, ContactMessage, HomePageTemplate,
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
#  Blog Post
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_blogpost")
def list_blogpost(request):
    qs = BlogPost.objects.select_related("author").order_by("-published_at")

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(excerpt__icontains=q) |
            Q(content__icontains=q)
        )

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Blog Posts",
        model_name      = "blogpost",
        app_name        = get_app_name(list_blogpost),
        search_placeholder = "Search title or excerpt…",
        add_caption     = "Post",
        table_columns=[
            {"label": "Title",        "field": "title",          "type": "text"},
            {"label": "Author",       "field": "author.name",    "type": "text"},
            {"label": "Published",    "field": "published_at",   "type": "date"},
            {"label": "Views",        "field": "views",          "type": "text"},
            {"label": "Active",       "field": "is_active",      "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Blog Posts"}],
    )

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        from django.template.loader import render_to_string
        from django.http import JsonResponse
        return JsonResponse({"html": render_to_string(
            "generic/partials/generic_table_rows.html",
            context, request=request)})
    return render(request, "generic/generic_list.html", context)


# ═══════════════════════════════════════════════════════
#  Partner
# ═══════════════════════════════════════════════════════
@login_required
@staff_or_permission_required("newleaf.view_partner")
def list_partner(request):
    qs = Partner.objects.all().order_by("order", "id")

    q = request.GET.get("q", "").strip()
    if q: qs = qs.filter(name__icontains=q)

    status = request.GET.get("status", "")
    if status == "active":   qs = qs.filter(is_active=True)
    if status == "inactive": qs = qs.filter(is_active=False)

    page_obj = paginate(request, qs)

    context = build_list_context(
        request,
        page_obj        = page_obj,
        page_title      = "Partners",
        model_name      = "partner",
        app_name        = get_app_name(list_partner),
        search_placeholder = "Search partner name…",
        add_caption     = "Partner",
        table_columns=[
            {"label": "Name",   "field": "name",      "type": "text"},
            {"label": "URL",    "field": "url",       "type": "text"},
            {"label": "Order",  "field": "order",     "type": "text"},
            {"label": "Active", "field": "is_active", "type": "status"},
        ],
        row_actions=[
            {"type": "edit",   "url_name": "change"},
            {"type": "delete", "url_name": "delete",
             "permission": "superuser"},
        ],
        extra_filters=[active_status_filter()],
        breadcrumbs=[{"label": "Partners"}],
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
        search_placeholder = "Search name, email, message…",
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
            {"type": "edit",   "url_name": "change"},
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