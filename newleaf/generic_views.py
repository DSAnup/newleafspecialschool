# newleaf/generic_views.py
from django.urls import reverse
from django.utils.text import slugify
from newleaf.models import Branch  # only used for filter dropdowns


def build_list_context(request, *,
                       page_obj,
                       page_title,
                       model_name,
                       app_name="newleaf",
                       columns=4,
                       search_placeholder="Search...",
                       table_columns=None,
                       row_actions=None,
                       extra_filters=None,
                       breadcrumbs=None,
                       show_actions=True,
                       show_bulk_actions=True,
                       show_pagination=True,
                       show_filters=True,
                       show_import=False,
                       show_qr_print=False,
                       add_url=None,
                       reset_url_name=None,
                       add_caption=None,
                       **extra):
    """
    Return a generic_list.html context dict — mirrors what
    administrator/views.py builds for its list_* views.
    """
    if add_url is None:
        args = [model_name, columns]
        if add_caption:
            args.append(add_caption)
        add_url = reverse("add", args=args)

    if reset_url_name is None:
        reset_url_name = f"newleaf_admin:list_{model_name}"

    ctx = {
        "object_list":       page_obj,
        "page_obj":          page_obj,
        "page_title":        page_title,
        "model_name":        model_name,
        "app_name":          app_name,
        "columns":           columns,
        "add_url":           add_url,
        "reset_url":         reverse(reset_url_name),
        "show_filters":      show_filters,
        "show_pagination":   show_pagination,
        "show_bulk_actions": show_bulk_actions,
        "show_actions":      show_actions,
        "show_import":       show_import,
        "show_qr_print":     show_qr_print,
        "search_placeholder": search_placeholder,
        "table_columns":     table_columns or [],
        "row_actions":       row_actions or [],
        "extra_filters":     extra_filters or [],
        "breadcrumbs":       breadcrumbs or [{"label": page_title}],
    }
    ctx.update(extra)
    return ctx


def branch_filter():
    """Dropdown options for the branch filter."""
    return {
        "label": "Branch",
        "name":  "branch",
        "options": [
            {"value": "",  "label": "All Branches"},
            *[
                {"value": b.pk, "label": b.name}
                for b in Branch.objects.filter(is_active=True)
            ],
        ],
    }


def active_status_filter():
    return {
        "label": "Status",
        "name":  "status",
        "options": [
            {"value": "",         "label": "All"},
            {"value": "active",   "label": "Active"},
            {"value": "inactive", "label": "Inactive"},
        ],
    }