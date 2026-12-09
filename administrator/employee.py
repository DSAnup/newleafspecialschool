# administrator/employee.py

import re
from django import forms
from django.contrib.auth.models import User
from administrator.mixins import CustomWidgetMixin
from administrator.models import UserRole, SiteUser
from userprofile.models import Profile


class BaseUserCreationForm(CustomWidgetMixin, forms.ModelForm):
    """
    Lightweight base form — contains ONLY helpers and logic.
    No fields defined here. Subclasses declare exactly what they need.

    Helpers available:
        _generate_unique_username()
        _set_password()
        _assign_role()
        _create_site_user()
        _save_profile()
    """

    class Meta:
        model = User
        fields = []

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        # Edit mode — disable credentials if present
        if self.instance and self.instance.pk:
            if 'username' in self.fields:
                self.fields['username'].disabled = True
            if 'email' in self.fields:
                self.fields['email'].disabled = True
            if 'password' in self.fields:
                self.fields.pop('password')
            if 'password2' in self.fields:
                self.fields.pop('password2')

    # ── Username ───────────────────────────────────────────────────────
    def _generate_unique_username(self, base_username):
        base = re.sub(r'[^\w]', '_', base_username.lower().strip())
        username = base
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base}_{counter}"
            counter += 1
        return username

    def _save_profile(self, user, profile_data: dict, files=None):
        profile, _ = Profile.objects.get_or_create(user=user)
        for field, value in profile_data.items():
            if value is not None:
                setattr(profile, field, value)
        if files and files.get('profile_picture'):
            profile.profile_picture = files.get('profile_picture')
        if not profile.pk:
            profile.created_by = user
        else:
            profile.updated_by = user
        profile.save()
        return profile

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()

        # On edit — return existing username
        if self.instance and self.instance.pk:
            return self.instance.username

        # Build base from available data if username empty
        if not username:
            first_name = self.data.get('first_name', '').strip()
            last_name = self.data.get('last_name', '').strip()
            personal_phone = self.data.get('personal_phone', '').strip()

            if first_name and last_name:
                base = f"{first_name.lower()}.{last_name.lower()}"
            elif first_name:
                base = first_name.lower()
            elif personal_phone:
                base = personal_phone
            else:
                base = 'user'

            base = re.sub(r'[^\w]', '_', base)
            username = self._generate_unique_username(base)
        else:
            if User.objects.filter(username=username).exists():
                username = self._generate_unique_username(username)

        # Push back into data
        self.data = self.data.copy()
        self.data['username'] = username
        return username

    # ── Email (only called if subclass has email field) ────────────────
    def clean_email(self):
        data = self.cleaned_data.get('email')
        if not data:
            return data
        if not (self.instance and self.instance.pk):
            if User.objects.filter(email=data).exists():
                raise forms.ValidationError('Email already in use.')
        return data

    # ── Password (only called if subclass has password2 field) ─────────
    def clean_password2(self):
        cd = self.cleaned_data
        p1 = cd.get('password')
        p2 = cd.get('password2')
        if p1 or p2:
            if p1 != p2:
                raise forms.ValidationError("Passwords don't match.")
        return p2

    def clean(self):
        cleaned_data = super().clean()
        if self.instance and self.instance.pk:
            return cleaned_data
        if 'password' in self.fields:
            if not cleaned_data.get('password'):
                self.add_error('password', 'Password is required.')
        return cleaned_data

    # ── Save helpers ───────────────────────────────────────────────────
    def _set_password(self, user):
        if 'password' in self.cleaned_data and not self.instance.pk:
            user.set_password(self.cleaned_data['password'])

    def _assign_role(self, user, role_name):
        role, _ = UserRole.objects.get_or_create(user=user)
        role.role = role_name
        role.save()

    def _create_site_user(self, user):
        SiteUser.objects.get_or_create(
            user=user,
            defaults={
                'is_active': True,
                'created_by': self.request.user
            }
        )



class EmployeeForm(BaseUserCreationForm):
    """
    Employee creation form — auto-generates username and password.
    Sets user role to 'staff' and assigns branches.
    """

    # ── Account fields ────────────────────────────────────────────────
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'First name', 'class': 'form-control required'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Last name', 'class': 'form-control required'})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'placeholder': 'Email (optional)', 'class': 'form-control'})
    )

    # ── Role & Designation ─────────────────────────────────────────────
    designation = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Waiter, Chef', 'class': 'form-control required'})
    )
    role = forms.ChoiceField(
        choices=[x for x in UserRole.ROLE_CHOICES if x[0] not in ['system_admin', 'admin']],
        initial='staff',
        widget=forms.Select(attrs={'class': 'form-control required'})
    )

    # ── Profile fields ─────────────────────────────────────────────────
    personal_phone = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Personal phone', 'class': 'form-control'})
    )
    work_phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Work phone', 'class': 'form-control'})
    )
    sex = forms.ChoiceField(
        choices=[('', 'Select Gender'), ('M', 'Male'), ('F', 'Female'), ('O', 'Others')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    dob = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    profile_picture = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )
    joining_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    salary = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    national_id = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'National ID', 'class': 'form-control'})
    )
    blood_group = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Blood group', 'class': 'form-control'})
    )
    address = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Address', 'class': 'form-control'})
    )
    emergency_contact_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Emergency contact name', 'class': 'form-control'})
    )
    emergency_contact_phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Emergency contact phone', 'class': 'form-control'})
    )
    emergency_contact_relation = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Relation', 'class': 'form-control'})
    )

    class Meta(BaseUserCreationForm.Meta):
        fields = ['first_name', 'last_name', 'email', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove password fields — auto-generated
        if 'password' in self.fields:
            self.fields.pop('password')
        if 'password2' in self.fields:
            self.fields.pop('password2')


        # Pre-fill on edit
        if self.instance and self.instance.pk:
            # Pre-fill role
            try:
                user_role = self.instance.userrole
                self.fields['role'].initial = user_role.role
            except Exception:
                pass

            try:
                profile = self.instance.profile
                self.fields['designation'].initial = profile.designation
                self.fields['personal_phone'].initial = profile.personal_phone
                self.fields['work_phone'].initial = profile.work_phone
                self.fields['sex'].initial = profile.sex
                self.fields['dob'].initial = profile.dob
                self.fields['joining_date'].initial = profile.joining_date
                self.fields['salary'].initial = profile.salary
                self.fields['national_id'].initial = profile.national_id
                self.fields['blood_group'].initial = profile.blood_group
                self.fields['address'].initial = profile.address
                self.fields['emergency_contact_name'].initial = profile.emergency_contact_name
                self.fields['emergency_contact_phone'].initial = profile.emergency_contact_phone
                self.fields['emergency_contact_relation'].initial = profile.emergency_contact_relation
            except Profile.DoesNotExist:
                pass

    def clean(self):
        cleaned_data = super().clean()
        if self.instance and self.instance.pk:
            return cleaned_data
        if not cleaned_data.get('first_name'):
            self.add_error('first_name', 'First name is required.')
        if not cleaned_data.get('last_name'):
            self.add_error('last_name', 'Last name is required.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        # Auto-generate username
        if not user.pk:
            first_name = self.cleaned_data.get('first_name', '')
            last_name = self.cleaned_data.get('last_name', '')
            personal_phone = self.cleaned_data.get('personal_phone', '')
            if first_name and last_name:
                base = f"{first_name.lower()}.{last_name.lower()}"
            elif first_name:
                base = first_name.lower()
            elif personal_phone:
                base = personal_phone
            else:
                base = 'employee'
            user.username = self._generate_unique_username(base)

            # Auto-generate password
            raw_password = f"{user.username}@123456"
            user.set_password(raw_password)

        if commit:
            user.save()

            # Assign role
            role_name = self.cleaned_data.get('role', 'staff')
            self._assign_role(user, role_name)

            # Create site user link (auto-assign to current site)
            site = getattr(self.request, 'site', None)
            if site:
                SiteUser.objects.get_or_create(
                    user=user,
                    defaults={
                        'site': site,
                        'is_active': True,
                        'created_by': self.request.user,
                    }
                )

            # Save profile
            self._save_profile(user, {
                'personal_phone': self.cleaned_data.get('personal_phone'),
                'work_phone': self.cleaned_data.get('work_phone'),
                'sex': self.cleaned_data.get('sex'),
                'dob': self.cleaned_data.get('dob'),
                'designation': self.cleaned_data.get('designation'),
                'joining_date': self.cleaned_data.get('joining_date'),
                'salary': self.cleaned_data.get('salary'),
                'national_id': self.cleaned_data.get('national_id'),
                'blood_group': self.cleaned_data.get('blood_group'),
                'address': self.cleaned_data.get('address'),
                'emergency_contact_name': self.cleaned_data.get('emergency_contact_name'),
                'emergency_contact_phone': self.cleaned_data.get('emergency_contact_phone'),
                'emergency_contact_relation': self.cleaned_data.get('emergency_contact_relation'),
            }, files=self.request.FILES)

        return user
