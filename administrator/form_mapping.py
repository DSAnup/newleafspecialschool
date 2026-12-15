# administrator/form_mapping.py
from accounting.forms import EmployeeAdvanceForm, ExpenseCategoryForm, PayrollForm, ExpenseForm, SalaryStructureForm
from administrator.employee import EmployeeForm
from administrator.forms import GroupForm, GroupFormSuper, CountryForm, InternationalregionForm, SiteSettingsForm, SiteUserForm, SubscriptionPlanForm, UserForm, UserFormSuper
from newleaf.form_mapping import NEWLEAF_FORM_MAPPING

REQUEST_AWARE_MODELS = [
    'user', 'sitesettings', 'employee'
]

MODEL_FORM_MAPPING = {
    'group': GroupForm,
    'groupsuper': GroupFormSuper,
    'internationalregion': InternationalregionForm,
    'country': CountryForm,
    'usersuper': UserFormSuper,
    'user': UserForm,
    'sitesettings': SiteSettingsForm,
    'siteuser': SiteUserForm,
    'subscriptionplan': SubscriptionPlanForm,

    'employee': EmployeeForm,
    'employeeadvance': EmployeeAdvanceForm,
    'salarystructure': SalaryStructureForm,
    'payroll': PayrollForm,
    'expensecategory': ExpenseCategoryForm,
    'expense': ExpenseForm,
    **NEWLEAF_FORM_MAPPING,
}