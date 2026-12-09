import json
from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse
from django.db.models import Sum, Count
from django.http import JsonResponse
from accounting.forms import PayrollPeriodForm
from administrator.decorators import manager_only, accounting_enabled
from administrator.generic_list_view import generic_list_view
from administrator.helpers import _site_id
from administrator.mixins import get_app_name
from accounting.models import EmployeeAdvance, ExpenseCategory, Expense, Payroll, SalaryStructure, get_pending_advance_balance
from administrator.models import SiteUser


# Create your views here.
@login_required
@manager_only
def list_expensecategory(request):
    qs = ExpenseCategory.objects.order_by('-created_at')
    site_id = _site_id(request)
    if site_id:
        qs = qs.filter(site=site_id)
    return generic_list_view(
        request, queryset=qs,
        page_title='Expense Category', model_name='expensecategory',
        app_name=get_app_name(list_expensecategory),
        add_url=reverse('add', args=['expensecategory', 4, 'Expense Category']),
        search_fields=['name'],
        enable_ajax_table=True,
        table_columns=[
            {'label': 'Name ', 'field': 'name', 'type': 'text'},
            {'label': 'Status', 'field': 'is_active', 'type': 'status'},
            {'label': 'Created At', 'field': 'created_at', 'type': 'datetime'},
        ],
        row_actions=[
            {'type': 'quick_change', 'url_name': 'change'},
        ],
        breadcrumbs=[{'label': 'Expense'}],
    )

@login_required
@manager_only
def list_expense(request):
    qs = Expense.objects.select_related('category').order_by('-created_at')
    site_id = _site_id(request)
    if site_id:
        qs = qs.filter(site=site_id)
    return generic_list_view(
        request, queryset=qs,
        page_title='Expense', model_name='expense',
        app_name=get_app_name(list_expense),
        search_fields=['name', 'notes'],
        add_url=reverse('add', args=['expense', 4, 'Expense']),
        enable_ajax_table=True,
        extra_filters=[
            {'label': 'Category', 'name': 'category', 'filter_field': 'category_id',
             'queryset': ExpenseCategory.objects.filter(is_active=True, site=site_id)},
            {'label': 'Status', 'name': 'status', 'filter_field': 'status',
             'options': [
            (value, label)
            for value, label in Expense.STATUS
            ]},
        ],
        table_columns=[
            {'label': 'Category ', 'field': 'category.name', 'type': 'text'},
            {'label': 'Title ', 'field': 'title', 'type': 'text'},
            {'label': 'Amount ', 'field': 'amount', 'type': 'currency'},
            {'label': 'Expense Date ', 'field': 'expense_date', 'type': 'date'},
            {'label': 'Approved By', 'field': 'updated_by.username', 'type': 'code'},
            {'label': 'Status', 'field': 'status', 'type': 'expense_status'},
            {'label': 'Updated By', 'field': 'updated_by.username', 'type': 'code'},
        ],
        row_actions=[
            {'type': 'quick_change', 'url_name': 'change'},
            {'type': 'delete'},
        ],
        breadcrumbs=[{'label': 'Expense'}],
    )


@login_required
@accounting_enabled
@manager_only
def list_employee(request):
    """List employees (SiteUser records) for the current site."""
    site_id = _site_id(request)
    qs = SiteUser.objects.filter(site_id=site_id).select_related(
        'user', 'user__userrole', 'user__profile', 'created_by'
    ).order_by('user__first_name')

    return generic_list_view(
        request,
        queryset=qs,
        page_title='Employees',
        model_name='employee',
        app_name='administrator',
        add_url=reverse('add', args=['employee', 4, 'Add Employee']),
        columns=4,
        search_fields=[
            'user__first_name',
            'user__last_name',
            'user__username',
            'user__email',
        ],
        search_placeholder='Search employee name, username, email...',
        enable_ajax_table=True,
        show_filters=True,
        status_filter=True,
        status_field='is_active',
        table_columns=[
            {
                'label': 'Employee',
                'field': 'user.get_full_name',
                'type': 'avatar',
                'image_field': 'user.profile.profile_picture.url',
                'subtitle_field': 'user.username',
            },
            {'label': 'Designation', 'field': 'user.profile.designation', 'type': 'text'},
            {'label': 'Phone', 'field': 'user.profile.personal_phone', 'type': 'text'},
            {'label': 'Role', 'field': 'user.userrole.role', 'type': 'badge'},
            {'label': 'Active', 'field': 'is_active', 'type': 'status'},
            {'label': 'Created At', 'field': 'created_at', 'type': 'datetime'},
        ],
        row_actions=[
            {'type': 'quick_change', 'url_name': 'change'},
            {'type': 'delete', 'url_name': 'delete'},
        ],
        breadcrumbs=[{'label': 'Employees'}],
    )


@login_required
@accounting_enabled
@manager_only
def list_salarystructure(request):
    qs = SalaryStructure.objects.select_related('employee').filter(is_active=True).order_by('employee')
    site_id = _site_id(request)
    if site_id:
        qs = qs.filter(site=site_id)
    return generic_list_view(
        request,
        queryset=qs,
        page_title='Salary Structures',
        model_name='salarystructure',
        app_name='accounting',
        add_url=reverse('add', args=['salarystructure', 4, 'Salary Structure']),
        columns=4,
        add_button_name='Set Salary',
        search_fields=['employee__user__first_name'],
        quick_add=False,
        enable_ajax_table=True,
        table_columns=[
            {'label': 'Employee', 'field': 'employee.get_full_name', 'type': 'text'},
            {'label': 'Basic', 'field': 'basic_salary', 'type': 'currency'},
            {'label': 'H/A', 'field': 'house_allowance', 'type': 'currency'}, # Simplified
            {'label': 'M/A', 'field': 'medical_allowance', 'type': 'currency'}, # Simplified
            {'label': 'T/A', 'field': 'transport_allowance', 'type': 'currency'}, # Simplified
            {'label': 'Gross Salary', 'field': 'gross_salary', 'type': 'currency'}, # Calculated field
            {'label': 'Overtime/Hrs', 'field': 'overtime_hourly_rate', 'type': 'currency'}, # Calculated field
            {'label': 'Effective Date', 'field': 'effective_date', 'type': 'date'},
        ],
        row_actions=[{'type': 'quick_change', 'url_name': 'change'}, {'type': 'delete', 'url_name': 'delete'}],
        breadcrumbs=[{'label': 'Accounting'}, {'label': 'Salary Structures'}],
    )


@login_required
@accounting_enabled
@manager_only
def list_employeeadvance(request):
    site_id = _site_id(request)
    qs = EmployeeAdvance.objects.select_related('salary_structure__employee').filter(site=site_id).order_by('-given_date')
    return generic_list_view(
        request,
        queryset=qs,
        page_title='Employee Advances',
        model_name='employeeadvance',
        app_name='accounting',
        add_url=reverse('add', args=['employeeadvance', 4, 'Employee Advance']),
        columns=4,
        add_button_name='Give Advance',
        search_fields=['salary_structure__employee__first_name', 'note'],
        quick_add=False,
        enable_ajax_table=True,
        table_columns=[
            {'label': 'Employee', 'field': 'salary_structure.employee.get_full_name', 'type': 'text'},
            {'label': 'Amount', 'field': 'amount', 'type': 'currency'},
            {'label': 'Date', 'field': 'given_date', 'type': 'date'},
            {'label': 'Note', 'field': 'note', 'type': 'text'},
            {'label': 'Active', 'field': 'is_active', 'type': 'status'},
        ],
        row_actions=[
            {'type': 'quick_change', 'url_name': 'change'},
            {'type': 'delete', 'url_name': 'delete'},
        ],
        breadcrumbs=[{'label': 'Accounting'}, {'label': 'Advances'}],
    )


@login_required
@accounting_enabled
@manager_only
def list_payroll(request):
    site_id = _site_id(request)
    qs = Payroll.objects.select_related('salary_structure__employee').filter(site=site_id).order_by('-year', '-month')
    return generic_list_view(
        request,
        queryset=qs,
        page_title='Monthly Payroll',
        model_name='payroll',
        app_name='accounting',
        add_url=reverse('payroll_spreadsheet'),
        columns=4,
        add_button_name='Generate Payroll',
        search_fields=['salary_structure__employee__first_name'],
        quick_add=False,
        enable_ajax_table=True,
        table_columns=[
            {'label': 'Employee', 'field': 'salary_structure.employee.get_full_name', 'type': 'text'},
            {'label': 'Period', 'field': 'month', 'type': 'month'},
            {'label': 'Net Salary', 'field': 'net_salary', 'type': 'currency'},
            {'label': 'Status', 'field': 'payment_status', 'type': 'badge'},
        ],
        row_actions=[{
            'type':      'custom',
            'url_name':  'payroll_history',
            'extra_field': 'salary_structure.employee.id',
            'label':     'History',
            'icon':      'bi bi-clock-history',
            'css_class': 'btn-action-history',}
        ],
        breadcrumbs=[{'label': 'Accounting'}, {'label': 'Payroll'}],
    )


@login_required
@accounting_enabled
@manager_only
def payroll_spreadsheet(request):
    """
    GET  → show period selector + empty grid (or filled grid if month/year passed)
    POST → bulk-save / update all payroll rows
    """
    site_id = _site_id(request)
    period_form = PayrollPeriodForm(request.GET or None)
 
    rows = []
    month = year = None
 
    if request.method == 'GET' and period_form.is_valid():
        month = int(period_form.cleaned_data['month'])
        year = int(period_form.cleaned_data['year'])
        rows = _build_spreadsheet_rows(request, month, year)
 
    if request.method == 'POST':
        month = int(request.POST.get('month', 0))
        year = int(request.POST.get('year', 0))
 
        if not month or not year:
            messages.error(request, 'Invalid period.')
            return redirect('payroll_spreadsheet')
 
        saved = 0
        errors = []
 
        payload = json.loads(request.POST.get('payroll_data', '[]'))
        
        for row in payload:
            try:
                emp = User.objects.get(pk=row['employee_id'])
                gross = Decimal(str(row['gross_salary']))
                ot_hours = Decimal(str(row.get('overtime_hours', 0)))
                ot_amount = Decimal(str(row.get('overtime_amount', 0)))
                bonus = Decimal(str(row.get('bonus', 0)))
                advance_ded = Decimal(str(row.get('advance_deduction', 0)))
                other_ded = Decimal(str(row.get('other_deductions', 0)))
                net = gross + ot_amount + bonus - advance_ded - other_ded
                status = row.get('payment_status', 'PENDING')
 
                # Salary breakdown (stored individually now)
                basic = Decimal(str(row.get('basic_salary', 0)))
                house = Decimal(str(row.get('house_allowance', 0)))
                medical = Decimal(str(row.get('medical_allowance', 0)))
                transport = Decimal(str(row.get('transport_allowance', 0)))
 
                # Get the salary structure for this employee (must have one for payroll)
                salary_structure = SalaryStructure.objects.filter(
                    employee=emp, is_active=True
                ).order_by('-effective_date').first()
                if not salary_structure:
                    errors.append(f"No active salary structure for employee {emp.username}")
                    continue

                obj, created = Payroll.objects.update_or_create(
                    salary_structure=salary_structure,
                    month=month,
                    year=year,
                    defaults=dict(
                        basic_salary=basic,
                        house_allowance=house,
                        medical_allowance=medical,
                        transport_allowance=transport,
                        gross_salary=gross,
                        bonus=bonus,
                        overtime_hours=ot_hours,
                        overtime_amount=ot_amount,
                        advance_deduction=advance_ded,
                        other_deductions=other_ded,
                        net_salary=net,
                        payment_status=status,
                        site=site_id,
                        created_by=request.user,
                        updated_by=request.user,
                    ),
                )
                saved += 1
            except Exception as e:
                errors.append(str(e))
 
        if errors:
            messages.warning(request, f'Saved {saved} rows. Errors: {"; ".join(errors)}')
        else:
            messages.success(request, f'Payroll for {month}/{year} saved — {saved} records.')
 
        return redirect(f'{reverse("payroll_spreadsheet")}?month={month}&year={year}')
 
    return render(request, 'accounting/payroll_spreadsheet.html', {
        'period_form': period_form,
        'rows': rows,
        'month': month,
        'year': year,
        'model_name': 'spreadsheet',
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Payroll Spreadsheet'}],
    })
 
 
def _build_spreadsheet_rows(request, month, year):
    site_id = _site_id(request)

    # Only include employees who joined on or before the end of the selected period
    import calendar
    from datetime import date as dt_date
    last_day = calendar.monthrange(year, month)[1]
    period_end = dt_date(year, month, last_day)

    employees = (
        User.objects
        .filter(
            site_user__site=site_id,
            site_user__is_active=True,
            is_active=True,
            is_superuser=False,
            site_user__created_at__date__lte=period_end,
        )
        .select_related("userrole", "profile")
        .prefetch_related("salary_structures")
        .order_by("first_name", "username")
    )
 
    rows = []
    for emp in employees:
        # Latest active salary structure
        salary = emp.salary_structures.filter(is_active=True).order_by('-effective_date').first()
        if not salary:
            continue  # skip employees with no salary structure
 
        # Existing payroll record for this period (if any)
        existing = salary.payrolls.filter(month=month, year=year).first()
 
        # Pending advance balance
        advance_balance = get_pending_advance_balance(emp)
 
        rows.append({
            'employee_id': emp.pk,
            'employee_code': f"#{emp.pk}",
            'employee_name': emp.get_full_name() or emp.username,
            'designation': emp.profile.designation if getattr(emp, 'profile', None) and emp.profile.designation else '',
 
            # Salary structure defaults
            'basic_salary': float(existing.basic_salary if existing else salary.basic_salary),
            'house_allowance': float(existing.house_allowance if existing else salary.house_allowance),
            'medical_allowance': float(existing.medical_allowance if existing else salary.medical_allowance),
            'transport_allowance': float(existing.transport_allowance if existing else salary.transport_allowance),
            'gross_salary': float(existing.gross_salary if existing else salary.gross_salary),
 
            'has_overtime': salary.has_overtime_eligibility,
            'overtime_hourly_rate': float(salary.overtime_hourly_rate),
            'overtime_hours': float(existing.overtime_hours if existing else 0),
            'overtime_amount': float(existing.overtime_amount if existing else 0),
            'bonus': float(existing.bonus if existing else 0),
            'advance_balance': float(advance_balance),
            'advance_deduction': float(existing.advance_deduction if existing else 0),
            'other_deductions': float(existing.other_deductions if existing else 0),
 
            'net_salary': float(existing.net_salary if existing else salary.gross_salary),
            'payment_status': existing.payment_status if existing else 'PENDING',
            'is_saved': existing is not None,
        })
 
    return rows
 
 
# ── AJAX: get advance balance for one employee ───────────────────────────────
 
@login_required
def ajax_advance_balance(request, employee_id):
    try:
        emp = User.objects.get(pk=employee_id)
        return JsonResponse({'balance': float(get_pending_advance_balance(emp))})
    except User.DoesNotExist:
        return JsonResponse({'balance': 0})

# ── Dashboard ─────────────────────────────────────────────────────────────
@login_required
@accounting_enabled
@manager_only
def accounting_dashboard(request):
    from django.utils import timezone
    site_id = _site_id(request)
    today = timezone.now().date()

    # Total expenses by status
    total_expense = Expense.objects.filter(site=site_id).aggregate(total=Sum('amount'))['total'] or 0
    paid_expense = Expense.objects.filter(site=site_id, status='PAID').aggregate(total=Sum('amount'))['total'] or 0
    pending_expense = Expense.objects.filter(site=site_id, status__in=['DRAFT', 'APPROVED']).aggregate(total=Sum('amount'))['total'] or 0

    # Monthly expenses
    monthly_expense = Expense.objects.filter(
        site=site_id,
        expense_date__year=today.year,
        expense_date__month=today.month
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Payroll stats
    monthly_payroll = Payroll.objects.filter(
        site=site_id,
        year=today.year,
        month=today.month
    ).aggregate(total=Sum('net_salary'))['total'] or 0

    pending_payroll = Payroll.objects.filter(site=site_id, payment_status='PENDING').count()

    # Employee advances
    total_advance = EmployeeAdvance.objects.filter(site=site_id, is_active=True).aggregate(total=Sum('amount'))['total'] or 0

    # Active salary structures
    active_structures = SalaryStructure.objects.filter(site=site_id, is_active=True).count()

    # Employees
    employee_count = User.objects.filter(
        is_active=True,
        site_user__site=site_id
    ).count()

    context = {
        'total_expense': total_expense,
        'paid_expense': paid_expense,
        'pending_expense': pending_expense,
        'monthly_expense': monthly_expense,
        'monthly_payroll': monthly_payroll,
        'pending_payroll': pending_payroll,
        'total_advance': total_advance,
        'active_structures': active_structures,
        'employee_count': employee_count,
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Dashboard'}],
    }
    return render(request, 'accounting/dashboard.html', context)


MONTH_NAMES = {
    1: 'January', 2: 'February', 3: 'March', 4: 'April',
    5: 'May', 6: 'June', 7: 'July', 8: 'August',
    9: 'September', 10: 'October', 11: 'November', 12: 'December',
}

@login_required
@accounting_enabled
@manager_only
def payroll_history(request, employee_id, _pk=None):
    site_id = _site_id(request)

    employee = get_object_or_404(
        SiteUser.objects.select_related('user', 'user__userrole', 'user__profile'),
        user_id=employee_id,
        site=site_id,
        is_active=True,
    )

    payrolls = (
        Payroll.objects
        .filter(salary_structure__employee_id=employee_id)
        .select_related('salary_structure')
        .order_by('-year', '-month')
    )

    # Group payrolls by year
    years = {}
    for payroll in payrolls:
        payroll.month_name = MONTH_NAMES.get(payroll.month, str(payroll.month))
        years.setdefault(payroll.year, []).append(payroll)

    # Career totals
    summary = payrolls.aggregate(
        total_gross=Sum('gross_salary'),
        total_net=Sum('net_salary'),
        total_advance=Sum('advance_deduction'),
        total_other=Sum('other_deductions'),
        total_bonus=Sum('bonus'),
        total_ot=Sum('overtime_amount'),
        count=Count('id'),
    )

    # Current salary structure
    latest_salary = (
        employee.user.salary_structures
        .filter(is_active=True)
        .order_by('-effective_date')
        .first()
    )

    context = {
        'employee': employee,
        'years': years,
        'summary': summary,
        'latest_salary': latest_salary,
        'breadcrumbs': [
            {'label': 'Accounting'},
            {'label': 'Payroll', 'url': reverse('list_payroll')},
            {'label': f'{employee.user.get_full_name() or employee.user.username} — History'},
        ],
    }

    return render(
        request,
        'accounting/payroll_history.html',
        context,
    )