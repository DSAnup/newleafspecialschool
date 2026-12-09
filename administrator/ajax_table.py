from django.http import JsonResponse
from django.template.loader import render_to_string


def ajax_table_response(
    request,
    queryset,
    context,
    row_template,
    table_id='ajax-table-body'
):
    """
    Generic reusable AJAX table response.
    """

    context.update({
        'object_list': queryset,
        'row_template': row_template,
        'table_id': table_id,
    })

    html = render_to_string(
        row_template,
        context,
        request=request
    )

    return JsonResponse({
        'success': True,
        'html': html,
        'count': queryset.paginator.count if hasattr(queryset, 'paginator') else queryset.count(),
    })