import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404

from accounting.models import Expense
@login_required
@require_POST
def change_expense_status(request, pk):
    try:
        data       = json.loads(request.body)
        new_status = data.get('status', '').strip().upper()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Invalid payload'}, status=400)

    valid = {s[0] for s in Expense.STATUS}
    if new_status not in valid:
        return JsonResponse({'error': 'Invalid status'}, status=400)

    expense = get_object_or_404(Expense, pk=pk)

    expense.status = new_status
    expense.updated_by = request.user

    if new_status == 'APPROVED':
        expense.approved_by = request.user
    elif new_status in ('DRAFT', 'CANCELLED'):
        expense.approved_by = None

    # auto_now fields (approved_at, updated_at) update themselves on save
    # do NOT include them in update_fields — Django ignores auto_now in update_fields
    expense.save(update_fields=['status', 'approved_by', 'updated_by'])

    badge_map = {
        'DRAFT':     ('bg-secondary-lt', 'Draft'),
        'APPROVED':  ('bg-success-lt',   'Approved'),
        'PAID':      ('bg-blue-lt',       'Paid'),
        'CANCELLED': ('bg-danger-lt',     'Cancelled'),
    }
    badge_class, label = badge_map.get(new_status, ('bg-secondary-lt', new_status))

    return JsonResponse({
        'status':      new_status,
        'label':       label,
        'badge_class': badge_class,
        'approved_by': expense.approved_by.username if expense.approved_by else '—',
        'updated_by':  request.user.username,
    })