from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q, Count
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse
import csv

from administrator.decorators import manager_only, accounting_enabled
from administrator.helpers import _site_id
from .models import ExpenseCategory, Expense, SalaryStructure, EmployeeAdvance, Payroll


@login_required
@accounting_enabled
@manager_only
def reports_dashboard(request):
    context = {
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Reports'}],
    }
    return render(request, 'accounting/reports_dashboard.html', context)


@login_required
@accounting_enabled
@manager_only
def expense_report(request):
    site_id = _site_id(request)
    expenses = Expense.objects.filter(site=site_id).select_related('category').order_by('-expense_date')

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        query = Q()
        for field in ['title', 'notes']:
            query |= Q(**{f'{field}__icontains': q})
        expenses = expenses.filter(query)

    # Category filter
    category_id = request.GET.get('category', '').strip()
    if category_id:
        expenses = expenses.filter(category_id=category_id)

    # Status filter
    status = request.GET.get('status', '').strip()
    if status:
        expenses = expenses.filter(status=status)

    # Date range filter
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    if start_date:
        expenses = expenses.filter(expense_date__gte=start_date)
    if end_date:
        expenses = expenses.filter(expense_date__lte=end_date)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="expense_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Date', 'Category', 'Title', 'Amount', 'Status', 'Notes'])
        for e in expenses:
            writer.writerow([
                e.expense_date.strftime('%Y-%m-%d'),
                e.category.name,
                e.title,
                e.amount,
                e.get_status_display(),
                e.notes or ''
            ])
        return response

    context = {
        'expenses': expenses,
        'total_expense': sum(e.amount for e in expenses),
        'categories': ExpenseCategory.objects.filter(site=site_id, is_active=True),
        'status_choices': Expense.STATUS,
        'filters': {'q': q, 'category': category_id, 'status': status, 'start_date': start_date, 'end_date': end_date},
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Reports'}, {'label': 'Expense Report'}],
    }
    return render(request, 'accounting/reports/expense_report.html', context)


@login_required
@accounting_enabled
@manager_only
def payroll_summary_report(request):
    site_id = _site_id(request)
    today = timezone.now().date()
    first_day = today.replace(day=1)

    # Date range filter (default to current year)
    year = request.GET.get('year', '').strip()
    if not year:
        year = str(today.year)

    payrolls = Payroll.objects.filter(site=site_id, year=year).select_related('salary_structure__employee')

    # Month filter
    month = request.GET.get('month', '').strip()
    if month:
        payrolls = payrolls.filter(month=month)

    # Status filter
    status = request.GET.get('status', '').strip()
    if status:
        payrolls = payrolls.filter(payment_status=status)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="payroll_summary_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Employee', 'Month', 'Basic', 'H/A', 'M/A', 'T/A', 'Gross', 'Overtime', 'Bonus', 'Deductions', 'Net Salary', 'Status'])
        for p in payrolls:
            writer.writerow([
                p.salary_structure.employee.get_full_name() or p.salary_structure.employee.username,
                f"{p.month}/{p.year}",
                p.basic_salary,
                p.house_allowance,
                p.medical_allowance,
                p.transport_allowance,
                p.gross_salary,
                p.overtime_amount,
                p.bonus,
                p.advance_deduction + p.other_deductions,
                p.net_salary,
                p.get_payment_status_display()
            ])
        return response

    summary = payrolls.aggregate(
        total_gross=Sum('gross_salary'),
        total_net=Sum('net_salary'),
        total_advance=Sum('advance_deduction'),
        total_other=Sum('other_deductions'),
        total_bonus=Sum('bonus'),
        total_ot=Sum('overtime_amount'),
        count=Count('id'),
    )

    context = {
        'payrolls': payrolls,
        'summary': summary,
        'year_choices': range(today.year - 2, today.year + 2),
        'month_choices': Payroll.objects.filter(site=site_id).values_list('month', flat=True).distinct().order_by('month'),
        'year': year,
        'month': month,
        'status_choices': [('PENDING', 'Pending'), ('PAID', 'Paid')],
        'filters': {'year': year, 'month': month, 'status': status},
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Reports'}, {'label': 'Payroll Summary'}],
    }
    return render(request, 'accounting/reports/payroll_summary_report.html', context)


@login_required
@accounting_enabled
@manager_only
def advance_report(request):
    site_id = _site_id(request)
    advances = EmployeeAdvance.objects.filter(site=site_id).select_related('salary_structure__employee').order_by('-given_date')

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        query = Q()
        for field in ['salary_structure__employee__first_name', 'salary_structure__employee__username', 'note']:
            query |= Q(**{f'{field}__icontains': q})
        advances = advances.filter(query)

    # Date range filter
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()
    if start_date:
        advances = advances.filter(given_date__gte=start_date)
    if end_date:
        advances = advances.filter(given_date__lte=end_date)

    # Active filter
    is_active = request.GET.get('is_active', '').strip()
    if is_active == 'true':
        advances = advances.filter(is_active=True)
    elif is_active == 'false':
        advances = advances.filter(is_active=False)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="advance_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Employee', 'Amount', 'Given Date', 'Active', 'Notes'])
        for a in advances:
            writer.writerow([
                a.salary_structure.employee.get_full_name() or a.salary_structure.employee.username,
                a.amount,
                a.given_date.strftime('%Y-%m-%d'),
                'Yes' if a.is_active else 'No',
                a.note or ''
            ])
        return response

    context = {
        'advances': advances,
        'total_advance': sum(a.amount for a in advances),
        'filters': {'q': q, 'start_date': start_date, 'end_date': end_date, 'is_active': is_active},
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Reports'}, {'label': 'Advance Report'}],
    }
    return render(request, 'accounting/reports/advance_report.html', context)


@login_required
@accounting_enabled
@manager_only
def salary_structure_report(request):
    site_id = _site_id(request)
    structures = SalaryStructure.objects.filter(site=site_id, is_active=True).select_related('employee').order_by('employee__first_name')

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        query = Q()
        for field in ['employee__first_name', 'employee__username']:
            query |= Q(**{f'{field}__icontains': q})
        structures = structures.filter(query)

    # CSV export
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="salary_structure_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Employee', 'Basic Salary', 'House Allowance', 'Medical Allowance', 'Transport Allowance', 'Gross Salary', 'Overtime Rate', 'Effective Date'])
        for s in structures:
            writer.writerow([
                s.employee.get_full_name() or s.employee.username,
                s.basic_salary,
                s.house_allowance,
                s.medical_allowance,
                s.transport_allowance,
                s.gross_salary,
                s.overtime_hourly_rate,
                s.effective_date.strftime('%Y-%m-%d') if s.effective_date else ''
            ])
        return response

    context = {
        'structures': structures,
        'total_gross': sum(s.gross_salary for s in structures),
        'filters': {'q': q},
        'breadcrumbs': [{'label': 'Accounting'}, {'label': 'Reports'}, {'label': 'Salary Structure Report'}],
    }
    return render(request, 'accounting/reports/salary_structure_report.html', context)