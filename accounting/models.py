#accounting/models.py
from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal

from administrator.models import CommonFields
# Create your models here.

class ExpenseCategory(CommonFields):
    name = models.CharField(max_length=100, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    def __str__(self):
        return f"{self.name}"
    
class Expense(CommonFields):
    STATUS = (
        ("DRAFT", "Draft"),
        ("APPROVED", "Approved"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    )
    category = models.ForeignKey(ExpenseCategory, on_delete=models.CASCADE, related_name='expense_category')
    title = models.CharField(max_length=150)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_date = models.DateField(db_index=True)
    attachment = models.FileField(upload_to='expenses/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='DRAFT', db_index=True)
    notes = models.TextField(null=True, blank=True)
    approved_by = models.ForeignKey(
        'auth.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='%(class)s_approved'
    )
    approved_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['category', 'expense_date'], name='idx_expense_cat_date'),
            models.Index(fields=['site', 'expense_date'], name='idx_expense_site_date'),
            models.Index(fields=['site', 'status'], name='idx_expense_site_status'),
        ]

    def __str__(self):
        return f"{self.category} - {self.amount} ({self.expense_date})"

def get_pending_advance_balance(employee):
    """Utility to calculate total advance minus deductions for a user."""
    total_given = EmployeeAdvance.objects.filter(
        salary_structure__employee=employee, is_active=True
    ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')
    total_deducted = Payroll.objects.filter(
        salary_structure__employee=employee
    ).aggregate(total=models.Sum('advance_deduction'))['total'] or Decimal('0.00')
    return max(total_given - total_deducted, Decimal('0.00'))

class SalaryStructure(CommonFields):
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='salary_structures')
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    house_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    medical_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transport_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    has_overtime_eligibility = models.BooleanField(default=False)
    overtime_hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    effective_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=['employee', 'is_active'], name='idx_salary_employee_active'),
        ]

    def __str__(self):
        return f"Salary: {self.employee.username}"

    @property
    def gross_salary(self):
        return self.basic_salary + self.house_allowance + self.medical_allowance + self.transport_allowance

class EmployeeAdvance(CommonFields):
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.CASCADE, related_name='advances')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    given_date = models.DateField(db_index=True)
    note = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True, db_index=True)

    @property
    def employee(self):
        """Backward-compatible property to get employee from salary_structure."""
        return self.salary_structure.employee

    def __str__(self):
        return f"Advance: {self.salary_structure.employee.username} - {self.amount}"

    class Meta:
        ordering = ['-given_date']
        indexes = [
            models.Index(fields=['salary_structure', 'is_active'], name='idx_advance_ss_active'),
        ]

class Payroll(CommonFields):
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.CASCADE, related_name='payrolls')
    month = models.PositiveSmallIntegerField()
    year = models.PositiveIntegerField()
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    house_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    medical_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    transport_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    overtime_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    advance_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    other_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2)
    payment_status = models.CharField(max_length=10, choices=[('PENDING', 'Pending'), ('PAID', 'Paid')], default='PENDING', db_index=True)

    @property
    def employee(self):
        """Backward-compatible property to get employee from salary_structure."""
        return self.salary_structure.employee

    class Meta:
        unique_together = ('salary_structure', 'month', 'year')
        indexes = [
            models.Index(fields=['site', 'payment_status'], name='idx_payroll_site_status'),
            models.Index(fields=['salary_structure', 'payment_status'], name='idx_payroll_ss_status'),
        ]

    def __str__(self):
        return f"Payroll {self.month}/{self.year} - {self.salary_structure.employee.username}"

    def calculate_net(self):
        return (self.gross_salary + self.overtime_amount + self.bonus) - self.advance_deduction - self.other_deductions