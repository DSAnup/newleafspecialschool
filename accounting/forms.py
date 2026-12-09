# accounting/forms.py

from django.utils import timezone
from django import forms
from django.contrib.auth.models import User
from administrator.mixins import CustomWidgetMixin
from accounting.models import ExpenseCategory, Expense
from accounting.models import SalaryStructure, EmployeeAdvance, Payroll
from administrator.models import SiteUser

COMMON_EXCLUDE = ['created_by', 'created_at', 'updated_by', 'updated_at']
EMPLOYEE_ROLES = ['manager', 'chef', 'waiter', 'staff']

class EmployeeChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        full_name = obj.get_full_name().strip()
        return full_name if full_name else obj.username


class SalaryStructureChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        emp = obj.employee
        full_name = emp.get_full_name().strip() or emp.username
        return f"{full_name} (৳{obj.gross_salary})"


class ExpenseCategoryForm(CustomWidgetMixin, forms.ModelForm):
    class Meta:
        model = ExpenseCategory
        fields = ['name', 'is_active']

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)


class ExpenseForm(CustomWidgetMixin, forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=ExpenseCategory.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-control required', 'id': 'select-states1'})
    )
    expense_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    
    class Meta:
        model = Expense
        fields = ['category', 'title', 'amount', 'expense_date', 'attachment', 'notes']

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        site_id = getattr(self.request, 'site', None) if self.request else None
        if site_id:
            site_id = site_id.id if hasattr(site_id, 'id') else site_id
            self.fields['category'].queryset = ExpenseCategory.objects.filter(is_active=True, site=site_id)
        

class SalaryStructureForm(CustomWidgetMixin, forms.ModelForm):
    employee = EmployeeChoiceField(
        queryset=User.objects.filter(is_superuser=False).order_by('username'),
        widget=forms.Select(attrs={
            'class': 'form-control required',
            'id': 'select-states1',
            'placeholder': 'Select Employee'
        })
    )

    class Meta:
        model = SalaryStructure
        fields = [
            'employee', 'basic_salary', 'house_allowance', 'medical_allowance',
            'transport_allowance', 'has_overtime_eligibility', 'overtime_hourly_rate',
            'effective_date', 'is_active'
        ]
        widgets = {
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'house_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'medical_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'transport_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'has_overtime_eligibility': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'overtime_hourly_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        site = getattr(self.request, 'site', None) if self.request else None
        if site:
            site_id = site.id if hasattr(site, 'id') else site
            user_ids = SiteUser.objects.filter(site=site_id, is_active=True).values_list('user_id', flat=True)
            qs = User.objects.filter(id__in=user_ids).select_related('userrole').order_by('username')
            self.fields['employee'].queryset = qs

        
    def clean(self):
        cleaned_data = super().clean()
        employee = cleaned_data.get('employee')

        if employee:
            exists = SalaryStructure.objects.filter(employee=employee).exclude(pk=self.instance.pk).exists()
            
            if exists:
                self.add_error('employee', 'This employee already has a salary structure assigned.')

        return cleaned_data


class EmployeeAdvanceForm(CustomWidgetMixin, forms.ModelForm):
    salary_structure = SalaryStructureChoiceField(
        queryset=SalaryStructure.objects.filter(is_active=True),
        widget=forms.Select(attrs={
            'class': 'form-control required',
            'id': 'select-states1',
            'placeholder': 'Select Employee'
        })
    )

    class Meta:
        model = EmployeeAdvance
        fields = ['salary_structure', 'amount', 'given_date', 'note', 'is_active']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'given_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        site = getattr(self.request, 'site', None) if self.request else None
        if site:
            site_id = site.id if hasattr(site, 'id') else site
            self.fields['salary_structure'].queryset = SalaryStructure.objects.filter(
                is_active=True, site=site_id
            ).select_related('employee').order_by('employee__first_name')


class PayrollForm(CustomWidgetMixin, forms.ModelForm):
    salary_structure = SalaryStructureChoiceField(
        queryset=SalaryStructure.objects.filter(is_active=True),
        widget=forms.Select(attrs={
            'class': 'form-control required',
            'id': 'select-states1',
            'placeholder': 'Select Employee'
        })
    )

    class Meta:
        model = Payroll
        fields = [
            'salary_structure', 'month', 'year',
            'basic_salary', 'house_allowance', 'medical_allowance', 'transport_allowance',
            'gross_salary', 'overtime_hours', 'overtime_amount', 'bonus',
            'advance_deduction', 'other_deductions', 'net_salary', 'payment_status'
        ]
        widgets = {
            'month': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '12'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'min': '2000', 'max': '2100'}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'house_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'medical_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'transport_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'gross_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'readonly': 'readonly'}),
            'overtime_hours': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'overtime_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'bonus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'advance_deduction': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'other_deductions': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'net_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'readonly': 'readonly'}),
            'payment_status': forms.Select(attrs={'class': 'form-control required'}),
        }

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        site = getattr(self.request, 'site', None) if self.request else None
        if site:
            site_id = site.id if hasattr(site, 'id') else site
            self.fields['salary_structure'].queryset = SalaryStructure.objects.filter(
                is_active=True, site=site_id
            ).select_related('employee').order_by('employee__first_name')

MONTH_CHOICES = [
    (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
    (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
    (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
]

class PayrollPeriodForm(forms.Form):
    month = forms.ChoiceField(
        choices=MONTH_CHOICES,
        initial=timezone.now().month,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    year = forms.IntegerField(
        initial=timezone.now().year,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 2020, 'max': 2099}),
    )