from django.urls import path
from accounting import views, ajax_views
from accounting.accounting_reports import (
    reports_dashboard, expense_report, payroll_summary_report,
    advance_report, salary_structure_report
)

urlpatterns = [
    # Dashboard
    path('accounting/dashboard/', views.accounting_dashboard, name='accounting_dashboard'),
    path('accounting/reports/', reports_dashboard, name='accounting_reports'),

    # Reports
    path('accounting/reports/expense/', expense_report, name='reports_expense'),
    path('accounting/reports/payroll-summary/', payroll_summary_report, name='reports_payroll_summary'),
    path('accounting/reports/advance/', advance_report, name='reports_advance'),
    path('accounting/reports/salary-structure/', salary_structure_report, name='reports_salary_structure'),

    path('employees/', views.list_employee, name='list_employee'),
    path('expense/', views.list_expense, name='list_expense'),
    path('expense/category/', views.list_expensecategory, name='list_expensecategory'),
    path('expense/<int:pk>/change-status/', ajax_views.change_expense_status, name='change_expense_status'),
    path('salary-structures/', views.list_salarystructure, name='list_salarystructure'),
    path('payroll/', views.list_payroll, name='list_payroll'),
    path('employee-advances/', views.list_employeeadvance, name='list_employeeadvance'),
    path('payroll/history/<int:employee_id>/<int:_pk>/', views.payroll_history, name='payroll_history'),
    path('payroll/spreadsheet/', views.payroll_spreadsheet, name='payroll_spreadsheet'),
    path('ajax/advance-balance/<int:employee_id>/', views.ajax_advance_balance, name='ajax_advance_balance'),
]