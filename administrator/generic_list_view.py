# administrator/generic_list_view.py
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.template.loader import render_to_string


def generic_list_view(
    request,
    *,
    queryset,
    template='generic/generic_list.html',

    # ── Page meta ────────────────────────────────────────────────────────
    page_title='',
    model_name='',
    app_name='',
    breadcrumbs=None,           # [{'label': 'X', 'url': '/x/'}, {'label': 'Y'}]
    columns=4,                # for responsive table layout

    # ── Add button ───────────────────────────────────────────────────────
    add_url=None,               # reverse('add_something')
    add_button_name='Add',
    add_buttons=None,

    # ── Search ───────────────────────────────────────────────────────────
    search_fields=None,         # ['name', 'email', 'related__field']
    search_placeholder='Search...',

    # ── Filters ──────────────────────────────────────────────────────────
    show_filters=True,
    status_filter=False,        # adds active/inactive dropdown
    status_field='is_active',   # model field to filter by status
    extra_filters=None,         # see docs below

    # ── Table columns ────────────────────────────────────────────────────
    table_columns=None,

    # ── Row actions ──────────────────────────────────────────────────────
    show_actions=True,
    row_actions=None,

    # ── Bulk actions ─────────────────────────────────────────────────────
    show_bulk_actions=False,
    show_qr_print=False,

    # ── Import ───────────────────────────────────────────────────────────
    show_import=False,

    # ── Pagination ───────────────────────────────────────────────────────
    show_pagination=True,
    default_per_page=25,
    per_page_options='10,25,50,100',

    # ── Extra context ────────────────────────────────────────────────────
    extra_context=None,
    enable_ajax_table=False,
    quick_add=True,
):

    # ── Search ───────────────────────────────────────────────────────────
    q = request.GET.get('q', '').strip()
    if q and search_fields:
        query = Q()
        for field in search_fields:
            lookup = field.replace('.', '__')
            query |= Q(**{f'{lookup}__icontains': q})
        queryset = queryset.filter(query)

    # ── Status filter ────────────────────────────────────────────────────
    status_val = request.GET.get('status', '').strip()
    if status_val and status_filter:
        if status_val == 'active':
            queryset = queryset.filter(**{status_field: True})
        elif status_val == 'inactive':
            queryset = queryset.filter(**{status_field: False})

    # ── Extra filters ────────────────────────────────────────────────────
    resolved_extra_filters = []
    if extra_filters:
        for f in extra_filters:
            val = request.GET.get(f['name'], '').strip()
            if val and f.get('filter_field'):
                queryset = queryset.filter(**{f['filter_field']: val})

            # Build options list for the template
            options = []
            if 'queryset' in f:
                for obj in f['queryset']:
                    options.append({'value': obj.pk, 'label': str(obj)})
            elif 'options' in f:
                options = f['options']

            resolved_extra_filters.append({
                'label': f['label'],
                'name': f['name'],
                'options': options,
            })

    # ── Pagination ───────────────────────────────────────────────────────
    page_obj = None
    object_list = queryset

    if show_pagination:
        try:
            per_page = int(request.GET.get('per_page', default_per_page))
        except (ValueError, TypeError):
            per_page = default_per_page

        paginator = Paginator(queryset, per_page)
        page_number = request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        object_list = page_obj

    # ── Defaults ─────────────────────────────────────────────────────────
    if breadcrumbs is None:
        breadcrumbs = [{'label': page_title or model_name.capitalize()}]

    if table_columns is None:
        table_columns = []

    if row_actions is None:
        row_actions = [
            {'type': 'edit',   'url_name': f'update_{model_name}'},
            {'type': 'delete'},
        ]

    # ── Context ──────────────────────────────────────────────────────────
    context = {
        # page meta
        'page_title':       page_title or model_name.capitalize(),
        'model_name':       model_name,
        'app_name':         app_name,
        'breadcrumbs':      breadcrumbs,

        # add button
        'add_url':          add_url,
        'add_buttons':      add_buttons,
        'columns':          columns,
        'add_button_name':  add_button_name,

        # search
        'search_placeholder': search_placeholder,

        # filters
        'show_filters':     show_filters,
        'status_filter':    status_filter,
        'extra_filters':    resolved_extra_filters,

        # table
        'table_columns':    table_columns,
        'object_list':      object_list,

        # actions
        'show_actions':     show_actions,
        'row_actions':      row_actions,

        # bulk
        'show_bulk_actions': show_bulk_actions,
        'show_qr_print':    show_qr_print,

        # import
        'show_import':      show_import,

        # pagination
        'show_pagination':  show_pagination,
        'page_obj':         page_obj,
        'per_page_options': per_page_options,

        # reset url
        'reset_url':        request.path,
        'enable_ajax_table': enable_ajax_table,
        'quick_add': quick_add,
    }

    if extra_context:
        context.update(extra_context)

    if (
        enable_ajax_table and
        request.headers.get('x-requested-with') == 'XMLHttpRequest'
    ):

        html = render_to_string(
            'generic/partials/generic_table_rows.html',
            context,
            request=request
        )

        return JsonResponse({
            'success': True,
            'html': html,
            'count': (
                page_obj.paginator.count
                if page_obj else queryset.count()
            )
        })

    return render(request, template, context)
