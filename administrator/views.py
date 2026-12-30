# administrator/views.py
import os
from smtplib import SMTPException
from django.contrib import messages
from django.contrib.admin.models import LogEntry
from django.contrib.auth import authenticate, login, update_session_auth_hash, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse, HttpResponse
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User, Group
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.models import Site
from django.core.exceptions import ValidationError
from django.core.mail import send_mail, BadHeaderError
from django.db.models.query_utils import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.cache import never_cache
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from administrator.decorators import staff_or_permission_required
from administrator.forms import CompanySettingsFormSuperUser, PasswordResetEmailForm, UserPasswordUpdateForm, UserRegistrationForm, CompanySettingsForm, AccessModelNameForm
from administrator.mixins import get_app_name
from administrator.models import Internationalregion, Country, CompanySettings, AccessModelName, SiteSettings, SiteUser, SubscriptionPlan
from administrator.utils import log_admin_action, paginate
from django.contrib.admin.models import ADDITION, CHANGE, DELETION
from adminsettings import commonsettings
from adminsettings.settings import DJANGO_ENV
from django.utils.timezone import now
from django.db.models import F, Q, Count, DateTimeField, OuterRef, Subquery, Sum

@never_cache
@never_cache
def user_login(request):
    config = commonsettings.DASHBOARD_CONFIG
    login_template = 'registration/login.html' if config == 'web' else 'registration/login_soft.html'

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')
        
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.is_active:
                messages.error(request, 'Disabled account.')
                return render(request, login_template)

            # ✅ Check role
            user_role = getattr(user, 'userrole', None)
            is_system_admin = user_role and user_role.role == 'system_admin'

            # ✅ BYPASS for system admin / superuser
            if user.is_superuser or is_system_admin:
                login(request, user)

                if remember_me == 'on':
                    request.session.set_expiry(60 * 60 * 24 * 30)
                else:
                    request.session.set_expiry(0)

                messages.success(request, 'Admin login successful.')
                return redirect('dashboard')

            # ✅ Normal users → enforce site rules
            site_user = (
                SiteUser.objects
                .filter(user=user, is_active=True)
                .select_related('site')
                .first()
            )

            if not site_user:
                messages.error(request, 'No site assigned to this user.')
                return render(request, login_template)

            site = site_user.site

            if not site:
                messages.error(request, 'User has no valid site.')
                return render(request, login_template)

            if not site.is_active:
                messages.error(request, 'This site is currently inactive.')
                return render(request, login_template)

            if not site.is_subscription_active:
                messages.error(request, 'Subscription expired. Please contact admin.')
                return render(request, login_template)

            # ✅ LOGIN
            login(request, user)

            # attach site to session
            request.session['site_id'] = site.id

            # remember me
            if remember_me == 'on':
                request.session.set_expiry(60 * 60 * 24 * 30)
            else:
                request.session.set_expiry(0)

            messages.success(request, 'Authentication successful.')
            return redirect('dashboard')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, login_template)
    
def user_logout(request):
    user = request.user
    logout(request)
    log_admin_action(user, user, DELETION, f'Logout Successful {user.username}')
    return redirect('login')

def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
            return render(request, 'registration/signup_complete.html', {'new_user': new_user})
    else:
        user_form = UserRegistrationForm()
    return render(request, 'registration/signup.html', {'form': user_form})

def password_reset_request(request):

    domain_name = request.get_host()
    if request.is_secure():
        protocol_use = 'https'
    else:
        protocol_use = 'http'

    try:
        company = CompanySettings.objects.get(pk=1)
        company_name = company.company_name
        company_email = company.company_email
    except CompanySettings.DoesNotExist:
        company_name = 'WAPS SOULUTIONS'
        company_email = 'no-reply@wapssolution.com'
        
    if company_email == None:
        company_email = 'no-reply@wapssolution.com'

    if request.method == 'POST':
        password_form = PasswordResetEmailForm(request.POST)
        if password_form.is_valid():
            data = password_form.cleaned_data.get('email')
            user_email = User.objects.filter(Q(email=data))
            if user_email.exists():
                for user in user_email:
                    subject = 'Password Reset Request'
                    email_template_name = 'registration/password_reset_email.html'
                    parameters = {
                        'email': user.email,
                        'domain': domain_name,
                        'site_name': company_name,
                        'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                        'token': default_token_generator.make_token(user),
                        'protocol': protocol_use
                    }
                    email_body = render_to_string(email_template_name, parameters)
                    try:
                        send_mail(subject, email_body, company_email, [user.email], fail_silently=False)
                    except BadHeaderError:
                        return HttpResponse("Invalid header found.")
                    except SMTPException as e:
                        return HttpResponse(f"SMTP error occurred: {e}")
                    except ValidationError as e:
                        return HttpResponse(f"Validation error: {e}")
                    except Exception as e:
                        return HttpResponse(f'Invalid exception: {e}')
                    log_admin_action(request.user, user, CHANGE, f'Password Reset Request {request.user}')
                    return redirect('password_reset_done')
    else:
        password_form = PasswordResetEmailForm()
    context = {
        'password_form': password_form, 
    }
    return render(request, 'registration/password_reset.html', context)

@login_required
def password_change_request(request):
    if request.method == 'POST':
        form = UserPasswordUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user) 
            log_admin_action(request.user, user, CHANGE, f'Password Changed {request.user}')
            messages.success(request, 'Your password has been changed.')
        else:
            messages.error(request, 'Please correct the errors.')
    else:
        form = UserPasswordUpdateForm()
    context = {
        'form': form, 
    }
    return render(request, 'administrator/password_change_form.html', context)

@login_required
@staff_or_permission_required('auth.view_user')
def list_user(request):
    app_name = get_app_name(list_user)
    user_role = getattr(request.user, 'userrole', None)
    is_system_admin = user_role and user_role.role == 'system_admin'

    if request.user.is_superuser:
        qs = User.objects.exclude(id=request.user.id).select_related(
            'userrole', 'profile'
        ).prefetch_related('user_permissions', 'groups')
    elif is_system_admin:
            qs = User.objects.exclude(id=request.user.id).filter(is_superuser=False).select_related(
                'userrole', 'profile'
            ).prefetch_related('user_permissions', 'groups')
    else:
        siteuser_ids = SiteUser.objects.filter(
            site=request.site, is_active=True
        ).values_list('user', flat=True)
        qs = User.objects.exclude(
            id=request.user.id
        ).filter(
            is_superuser=False,
            id__in=siteuser_ids
        ).select_related('userrole', 'profile')

    qs = qs.order_by('-id')

    # ── Filters ────────────────────────────────────────────────────────
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(username__icontains=q)       |
            Q(first_name__icontains=q)     |
            Q(last_name__icontains=q)      |
            Q(email__icontains=q)
        )

    status = request.GET.get('status', '')
    if status == 'active':
        qs = qs.filter(is_active=True)
    elif status == 'inactive':
        qs = qs.filter(is_active=False)

    role_filter = request.GET.get('role', '')
    if role_filter:
        qs = qs.filter(userrole__role=role_filter)

    staff_filter = request.GET.get('staff', '')
    if staff_filter == 'yes':
        qs = qs.filter(is_staff=True)
    elif staff_filter == 'no':
        qs = qs.filter(is_staff=False)

    page_obj = paginate(request, qs)

    # ── Role choices for filter dropdown ──────────────────────────────
    role_choices = [
        {'value': 'admin',   'label': 'Admin'},
        {'value': 'manager', 'label': 'Manager'},
        {'value': 'teacher', 'label': 'Teacher'},
        {'value': 'student', 'label': 'Student'},
    ]

    context = {
        'object_list':       page_obj,
        'page_obj':          page_obj,
        'page_title':        'Users',
        'model_name':        'user',
        'app_name':          'auth',
        'columns':           4,
        'add_url':           reverse('add', args=['user', 4, 'User']),
        'reset_url':         reverse('list_user'),
        'show_filters':      True,
        'show_pagination':   True,
        'show_bulk_actions': True,
        'show_actions':      True,
        'show_import':       False,
        'show_qr_print':     False,
        'enable_ajax_table': True,
        'search_placeholder': 'Username, name, email...',
        'breadcrumbs': [
            {'label': 'Users'},
        ],
        'extra_filters': [
            {
                'name':        'role',
                'placeholder': 'All Roles',
                'options':     role_choices,
            },
            {
                'name':        'staff',
                'placeholder': 'Staff Status',
                'options': [
                    {'value': 'yes', 'label': 'Staff'},
                    {'value': 'no',  'label': 'Non-Staff'},
                ],
            },
        ],
        'table_columns': [
            {
                'label':          'User',
                'field':          'get_full_name',
                'type':           'avatar',
                'image_field':    'profile.profile_picture.url',
                'subtitle_field': 'username',
            },
            {
                'label': 'Email',
                'field': 'email',
                'type':  'email',
            },
            {
                'label': 'Role',
                'field': 'userrole.get_role_display',
                'type':  'text',
            },
            {
                'label': 'Active',
                'field': 'is_active',
                'type':  'status',
            },
        ],
        'row_actions': [
            {
                'type': 'custom',
                'url_name': 'impersonate_user',
                'icon': 'bi bi-box-arrow-in-right',
                'label': 'Impersonate',
                'btn_class': 'btn-primary',
                'permission': 'impersonate'
            },
            {
                'type': 'custom',
                'url_name': 'profile_pdf',
                'icon': 'bi bi-file-earmark-pdf',
                'label': 'Profile PDF',
                'btn_class': 'btn-danger',
                'permission': 'staff_or_superuser'
            },
            {
                'type': 'custom',
                'url_name': 'admin_change_user_password',
                'icon': 'bi bi-key',
                'label': 'Change Password',
                'btn_class': 'btn-warning',
                'permission': 'admin'
            },
            {'type': 'edit', 'url_name': 'change', 'label': 'Edit', 'icon': 'bi bi-pencil', 'btn_class': 'btn-info'},
            {'type': 'quick_change',   'url_name': 'change'},
            {'type': 'delete', 'url_name': 'delete', 'label': 'Delete', 'icon': 'bi bi-trash', 'btn_class': 'btn-danger', 'permission': 'superuser'},
        ],
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        html = render_to_string(
            'generic/partials/generic_table_rows.html',
            context,
            request=request
        )

        return JsonResponse({
            'html': html
        })
    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('auth.view_user')
def list_usersuper(request):
    app_name = get_app_name(list_usersuper)

    # ── Base queryset ──────────────────────────────────────────────────
    if request.user.is_superuser:
        qs = User.objects.exclude(id=request.user.id).select_related(
            'userrole', 'profile'
        ).prefetch_related('user_permissions', 'groups')
    else:
        siteuser_ids = SiteUser.objects.filter(
            site=request.site, is_active=True
        ).values_list('user', flat=True)
        qs = User.objects.exclude(
            id=request.user.id
        ).filter(
            is_superuser=False,
            id__in=siteuser_ids
        ).select_related('userrole', 'profile')

    qs = qs.order_by('-id')

    # ── Filters ────────────────────────────────────────────────────────
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(username__icontains=q)       |
            Q(first_name__icontains=q)     |
            Q(last_name__icontains=q)      |
            Q(email__icontains=q)
        )

    status = request.GET.get('status', '')
    if status == 'active':
        qs = qs.filter(is_active=True)
    elif status == 'inactive':
        qs = qs.filter(is_active=False)

    role_filter = request.GET.get('role', '')
    if role_filter:
        qs = qs.filter(userrole__role=role_filter)

    staff_filter = request.GET.get('staff', '')
    if staff_filter == 'yes':
        qs = qs.filter(is_staff=True)
    elif staff_filter == 'no':
        qs = qs.filter(is_staff=False)

    page_obj = paginate(request, qs)

    # ── Role choices for filter dropdown ──────────────────────────────
    role_choices = [
        {'value': 'admin',   'label': 'Admin'},
        {'value': 'manager', 'label': 'Manager'},
        {'value': 'teacher', 'label': 'Teacher'},
        {'value': 'student', 'label': 'Student'},
    ]

    context = {
        'object_list':       page_obj,
        'page_obj':          page_obj,
        'page_title':        'Users',
        'model_name':        'user',
        'app_name':          'auth',
        'columns':           4,
        'add_url':           reverse('add', args=['usersuper', 4, 'User']),
        'reset_url':         reverse('list_usersuper'),
        'show_filters':      True,
        'show_pagination':   True,
        'show_bulk_actions': True,
        'show_actions':      True,
        'show_import':       False,
        'show_qr_print':     False,
        'search_placeholder': 'Username, name, email...',
        'breadcrumbs': [
            {'label': 'Users'},
        ],
        'extra_filters': [
            {
                'name':        'role',
                'placeholder': 'All Roles',
                'options':     role_choices,
            },
            {
                'name':        'staff',
                'placeholder': 'Staff Status',
                'options': [
                    {'value': 'yes', 'label': 'Staff'},
                    {'value': 'no',  'label': 'Non-Staff'},
                ],
            },
        ],
        'table_columns': [
            {
                'label':          'User',
                'field':          'get_full_name',
                'type':           'avatar',
                'image_field':    'profile.profile_picture.url',
                'subtitle_field': 'username',
            },
            {
                'label': 'Email',
                'field': 'email',
                'type':  'email',
            },
            {
                'label': 'Role',
                'field': 'userrole.get_role_display',
                'type':  'text',
            },
            {
                'label': 'Active',
                'field': 'is_active',
                'type':  'status',
            },
        ],
        'row_actions': [
            {
                'type': 'custom',
                'url_name': 'impersonate_user',
                'icon': 'bi bi-box-arrow-in-right',
                'label': 'Impersonate',
                'btn_class': 'btn-primary',
                'permission': 'impersonate'
            },
            {
                'type': 'custom',
                'url_name': 'profile_pdf',
                'icon': 'bi bi-file-earmark-pdf',
                'label': 'Profile PDF',
                'btn_class': 'btn-danger',
                'permission': 'staff_or_superuser'
            },
            {
                'type': 'custom',
                'url_name': 'admin_change_user_password',
                'icon': 'bi bi-key',
                'label': 'Change Password',
                'btn_class': 'btn-warning',
                'permission': 'admin'
            },
            {'type': 'edit', 'url_name': 'change', 'label': 'Edit', 'icon': 'bi bi-pencil', 'btn_class': 'btn-info'},
            {'type': 'delete', 'url_name': 'delete', 'label': 'Delete', 'icon': 'bi bi-trash', 'btn_class': 'btn-danger', 'permission': 'superuser'},
        ],
    }
    return render(request, 'generic/generic_list.html', context)

@login_required
def admin_change_user_password(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)

    # 🔐 Role check
    user_role = getattr(request.user, 'userrole', None)
    is_system_admin = user_role and user_role.role == 'system_admin'

    if not (request.user.is_superuser or is_system_admin):
        return HttpResponseForbidden("You are not allowed")

    if request.method == 'POST':
        form = UserPasswordUpdateForm(request.POST, instance=target_user)
        if form.is_valid():
            form.save()
            log_admin_action(request.user, target_user, CHANGE, f'Password changed for {target_user}')
            messages.success(request, f'Password updated for {target_user.username}')
            return redirect('list_user')
        else:
            messages.error(request, 'Please correct the errors.')
    else:
        form = UserPasswordUpdateForm(instance=target_user)

    return render(request, 'administrator/password_change_form.html', {
        'form': form,
        'target_user': target_user
    })

@login_required
@staff_or_permission_required('auth.view_group')
def list_group(request):
    qs = Group.objects.all().order_by('name')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q)
        )

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Groups',
        'model_name': 'group',
        'app_name': 'auth',
        'add_url': reverse('add', args=['group', 4, 'Add Group']),
        'reset_url': reverse('list_group'),
        'columns': 4,
        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search group name...',

        'extra_filters': [
            # Optional future filters
        ],

        'breadcrumbs': [
            {'label': 'Groups'},
        ],

        'table_columns': [
            {'label': 'Group Name', 'field': 'name', 'type': 'text'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete', 'url_name': 'delete', 'permission': 'superuser'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('admin.view_logentry')
def list_logentry(request):

    qs = LogEntry.objects.all().select_related('user', 'content_type').order_by('-action_time')
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(
            Q(user__username__icontains=q) |
            Q(content_type__app_label__icontains=q) 
        )
    action_type = request.GET.get('action_type', '')
    if action_type:
        qs = qs.filter(action_flag=action_type)
    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Log Entries',
        'model_name': 'logentry',
        'app_name': get_app_name(list_logentry),
        # 'add_url': reverse('add', args=['logentry', 4, 'Add Student']),
        'columns': 4,
        'reset_url': reverse('list_logentry'),
        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': True,
        'search_placeholder': 'username...',
        'extra_filters': [
            {
                'label': 'Action Type',
                'name': 'action_type',
                'options': [
                    {'value': '', 'label': 'All'},
                    {'value': 1, 'label': 'Addition'},
                    {'value': 2, 'label': 'Change'},
                    {'value': 3, 'label': 'Deletion'},
                ],
            },
        ],
        'breadcrumbs': [
            {'label': 'Log Entries'},
        ],
        'table_columns': [
            {'label': 'Action Time',   'field': 'action_time',      'type': 'datetime'},
            {'label': 'User',          'field': 'user',             'type': 'code'},
            {'label': 'Action Type', 'field': 'action_type', 'type': 'badge', 'badge_class': 'bg-blue-lt'},
            {'label': 'Content Type',  'field': 'content_type',     'type': 'text'},
            {'label': 'Object',        'field': 'object_repr',      'type': 'text'},
            {'label': 'Change Message','field': 'change_message',   'type': 'text'},
        ],
        'row_actions': [
            {'type': 'delete'},
        ],
    }
    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('administrator.view_country')
def list_country(request):
    qs = Country.objects.select_related(
        'international_region', 'created_by', 'updated_by'
    ).order_by('country_name')

    q = request.GET.get('q', '').strip()
    region = request.GET.get('international_region_name')

    if q:
        qs = qs.filter(
            Q(country_name__icontains=q) |
            Q(long_country_name__icontains=q) |
            Q(iso2__icontains=q) |
            Q(iso3__icontains=q) |
            Q(calling_code__icontains=q)
        )

    if region:
        qs = qs.filter(international_region_id=region)

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Countries',
        'model_name': 'country',
        'app_name': get_app_name(list_country),

        'add_url': reverse('add', args=['country', 4, 'Country']),
        'reset_url': reverse('list_country'),

        'columns': 4,

        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': False,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search country, ISO, calling code...',

        'extra_filters': [
            {
                'label': 'Region',
                'name': 'international_region_name',
                'options': [
                    {'value': r.pk, 'label': r.international_region_name}
                    for r in Internationalregion.objects.all()
                ],
            },
        ],

        'breadcrumbs': [
            {'label': 'Countries'},
        ],

        'table_columns': [
            {'label': 'Country',        'field': 'country_name',         'type': 'text'},
            {'label': 'ISO2',           'field': 'iso2',                 'type': 'code'},
            {'label': 'ISO3',           'field': 'iso3',                 'type': 'code'},
            {'label': 'Calling Code',   'field': 'calling_code',         'type': 'text'},
            {'label': 'Region',         'field': 'international_region.international_region_name', 'type': 'badge', 'badge_class': 'bg-azure-lt'},
            {'label': 'Created By',     'field': 'created_by',           'type': 'text'},
            {'label': 'Created At',     'field': 'created_at',           'type': 'datetime'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('administrator.view_internationalregion')
def list_internationalregion(request):
    qs = Internationalregion.objects.select_related(
        'created_by', 'updated_by'
    ).order_by('international_region_name')

    q = request.GET.get('q', '').strip()

    if q:
        qs = qs.filter(
            Q(international_region_name__icontains=q)
        )

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'International Regions',
        'model_name': 'internationalregion',
        'app_name': get_app_name(list_internationalregion),

        'add_url': reverse('add', args=['internationalregion', 4, 'Region']),
        'reset_url': reverse('list_internationalregion'),

        'columns': 4,

        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search region name...',

        'extra_filters': [
            # Add later if needed
        ],

        'breadcrumbs': [
            {'label': 'International Regions'},
        ],

        'table_columns': [
            {'label': 'Region Name', 'field': 'international_region_name', 'type': 'text'},
            {'label': 'Created By',  'field': 'created_by',                'type': 'text'},
            {'label': 'Created At',  'field': 'created_at',                'type': 'datetime'},
            {'label': 'Updated By',  'field': 'updated_by',                'type': 'text'},
            {'label': 'Updated At',  'field': 'updated_at',                'type': 'datetime'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('administrator.view_companysettings')
def company_settings(request):
    company_default_settings, created = CompanySettings.objects.get_or_create(owner=request.user)
    remove_picture = request.POST.get('company_logo-clear')
    if request.method == 'POST':
        if request.user.is_superuser:
            form = CompanySettingsFormSuperUser(request.POST, instance=company_default_settings, files=request.FILES)
        else:
            form = CompanySettingsForm(request.POST, instance=company_default_settings, files=request.FILES)
        if company_default_settings.company_logo:
            image_path = company_default_settings.company_logo.path
        if form.is_valid():
            company_form = form.save(commit=False)
            if company_default_settings.created_by:
                company_form.updated_by = request.user
            else:
                company_form.created_by = request.user

            if remove_picture == 'on':
                if os.path.exists(image_path):
                    os.remove(image_path)
            company_form.save()
            messages.success(request, 'Company settings has been updated.')
            log_admin_action(request, company_form, CHANGE, f'Company settings updated {company_form}')
            return redirect('company_settings') 
    else:
        if request.user.is_superuser:
            form = CompanySettingsFormSuperUser(instance=company_default_settings)
        else:
            form = CompanySettingsForm(instance=company_default_settings)

    app_name = get_app_name(company_settings)
    context = {
        'model_name': 'companysettings',
        'app_name' : app_name,
        'form': form,
    }

    return render(request, 'administrator/company_settings.html', context)

@login_required
@staff_or_permission_required('administrator.view_accessmodelname')
def access_model_add(request):
    access_model_record, created = AccessModelName.objects.get_or_create(identifier_name='default')
    
    if request.method == 'POST':
        form = AccessModelNameForm(request.POST, instance=access_model_record)
        if form.is_valid():
            access_model_form = form.save(commit=False)
            if access_model_record.created_by:
                access_model_form.updated_by = request.user
            else:
                access_model_form.created_by = request.user
            access_model_form.save()
            form.save_m2m()
            messages.success(request, 'Access model settings has been updated.')
            return redirect('access_model_settings') 
    else:
        form = AccessModelNameForm(instance=access_model_record)

    app_name = get_app_name(access_model_add)
    context = {
        'model_name': 'accessmodelname',
        'app_name' : app_name,
        'form': form,
    }

    return render(request, 'administrator/access_model_settings.html', context)

@login_required
@require_POST
def toggle_user_active_status(request):
    user_id = request.POST.get("user_id")
    user = get_object_or_404(User, id=user_id)
    user.is_active = not user.is_active
    user.save()
    log_admin_action(request.user, user, CHANGE, f"User active status changed {user}")
    return JsonResponse({"is_active": user.is_active})

@login_required
@require_POST
def toggle_user_admin_status(request):
    user_id = request.POST.get("user_id")
    user = get_object_or_404(User, id=user_id)
    user.is_staff = not user.is_staff
    user.save()
    log_admin_action(request.user, user, CHANGE, f"User admin status changed {user}")
    return JsonResponse({"is_staff": user.is_staff})
@login_required
@staff_or_permission_required('administrator.view_subscriptionplan')
def list_subscriptionplan(request):
    qs = SubscriptionPlan.objects.select_related(
        'created_by', 'updated_by'
    ).order_by('plan_name')

    q = request.GET.get('q', '').strip()

    if q:
        qs = qs.filter(
            Q(plan_name__icontains=q) |
            Q(plan_description__icontains=q)
        )

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Subscription Plans',
        'model_name': 'subscriptionplan',
        'app_name': get_app_name(list_subscriptionplan),

        'add_url': reverse('add', args=['subscriptionplan', 4, 'Add Subscription Plan']),
        'reset_url': reverse('list_subscriptionplan'),

        'columns': 4,

        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search plan name or description...',

        'extra_filters': [
            # You can add filters later if needed
        ],

        'breadcrumbs': [
            {'label': 'Subscription Plans'},
        ],

        'table_columns': [
            {'label': 'Plan Name',     'field': 'plan_name',        'type': 'text'},
            {'label': 'User Limit',   'field': 'user_limit',       'type': 'text'},
            {'label': 'Description', 'field': 'plan_description', 'type': 'text'},
            {'label': 'Created By',  'field': 'created_by',       'type': 'text'},
            {'label': 'Created At',  'field': 'created_at',       'type': 'datetime'},
            {'label': 'Updated At',  'field': 'updated_at',       'type': 'datetime'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('administrator.view_sitesettings')
def list_sitesettings(request):
    user_role = getattr(request.user, 'userrole', None)
    is_system_admin = user_role and user_role.role == 'system_admin'
    if request.user.is_superuser or is_system_admin:
        qs = SiteSettings.objects.exclude(pk=1).select_related(
            'subscription_plan', 'created_by', 'updated_by'
        )
    else:
        qs = SiteSettings.objects.select_related(
            'subscription_plan', 'created_by', 'updated_by'
        ).filter(created_by=request.user)

    q = request.GET.get('q', '').strip()
    plan = request.GET.get('plan')

    if q:
        qs = qs.filter(
            Q(site_name__icontains=q) |
            Q(site_title__icontains=q) |
            Q(site_email__icontains=q) |
            Q(site_owner__icontains=q)
        )

    if plan:
        qs = qs.filter(subscription_plan_id=plan)

    qs = qs.order_by('-created_at')

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Site Settings',
        'model_name': 'sitesettings',
        'app_name': get_app_name(list_sitesettings),

        'add_url': reverse('add', args=['sitesettings', 4, 'Add Site Settings']),
        'reset_url': reverse('list_sitesettings'),

        'columns': 4,

        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search site name, email, owner...',

        'extra_filters': [
            {
                'label': 'Subscription Plan',
                'name': 'plan',
                'options': [
                    {'value': p.pk, 'label': p.plan_name}
                    for p in SubscriptionPlan.objects.all()
                ],
            },
        ],

        'breadcrumbs': [
            {'label': 'Site Settings'},
        ],

        'table_columns': [
            {'label': 'Site Name',     'field': 'site_name',             'type': 'text'},
            {'label': 'Title',         'field': 'site_title',            'type': 'text'},
            {'label': 'Owner',         'field': 'site_owner',            'type': 'text'},
            {'label': 'Email',         'field': 'site_email',            'type': 'text'},
            {'label': 'Phone',         'field': 'site_owner_phone',      'type': 'phone'},
            {'label': 'Plan',          'field': 'subscription_plan.plan_name', 'type': 'badge', 'badge_class': 'bg-green-lt'},
            {'label': 'Expiry Date',   'field': 'expired_date',          'type': 'date'},
            {'label': 'Active',        'field': 'is_active',             'type': 'status'},
            {'label': 'Created At',    'field': 'created_at',            'type': 'datetime'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@login_required
@staff_or_permission_required('administrator.view_siteuser')
def list_siteuser(request):
    user_role = getattr(request.user, 'userrole', None)
    is_system_admin = user_role and user_role.role == 'system_admin'
    if request.user.is_superuser or is_system_admin:
        qs = SiteUser.objects.exclude(site=1).select_related(
            'user', 'site', 'created_by', 'updated_by'
        )
    else:
        qs = SiteUser.objects.select_related(
            'user', 'site', 'created_by', 'updated_by'
        ).filter(site__created_by=request.user)

    q = request.GET.get('q', '').strip()
    site = request.GET.get('site')
    status = request.GET.get('status')

    if q:
        qs = qs.filter(
            Q(user__username__icontains=q) |
            Q(site__site_name__icontains=q)
        )

    if site:
        qs = qs.filter(site_id=site)

    if status:
        qs = qs.filter(is_active=status)

    qs = qs.order_by('-created_at')

    page_obj = paginate(request, qs)

    context = {
        'object_list': page_obj,
        'page_obj': page_obj,
        'page_title': 'Site Users',
        'model_name': 'siteuser',
        'app_name': get_app_name(list_siteuser),

        'add_url': reverse('add', args=['siteuser', 4, 'Add Site User']),
        'reset_url': reverse('list_siteuser'),

        'columns': 4,

        'show_filters': True,
        'show_pagination': True,
        'show_bulk_actions': True,
        'show_actions': True,
        'show_import': False,
        'show_qr_print': False,

        'search_placeholder': 'Search username or site...',

        'extra_filters': [
            {
                'label': 'Site',
                'name': 'site',
                'options': [
                    {'value': s.pk, 'label': s.site_name}
                    for s in SiteSettings.objects.all()
                ],
            },
            {
                'label': 'Status',
                'name': 'status',
                'options': [
                    {'value': '', 'label': 'All'},
                    {'value': 'True', 'label': 'Active'},
                    {'value': 'False', 'label': 'Inactive'},
                ],
            },
        ],

        'breadcrumbs': [
            {'label': 'Site Users'},
        ],

        'table_columns': [
            {'label': 'Username',    'field': 'user.username',     'type': 'code'},
            {'label': 'Site',        'field': 'site.site_name',    'type': 'badge', 'badge_class': 'bg-azure-lt'},
            {'label': 'Status',      'field': 'is_active',         'type': 'status'},
            {'label': 'Created By',  'field': 'created_by',        'type': 'text'},
            {'label': 'Created At',  'field': 'created_at',        'type': 'datetime'},
        ],

        'row_actions': [
            {'type': 'edit', 'url_name': 'change'},
            {'type': 'delete'},
        ],
    }

    return render(request, 'generic/generic_list.html', context)

@never_cache
def service_worker(request):
    content = """
    const CACHE_NAME = 'wpos-v3';

    const CORE_ASSETS = [
      '/',
      '/manifest.json'
    ];

    self.addEventListener('install', event => {
      event.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(CORE_ASSETS))
      );
      self.skipWaiting();
    });

    self.addEventListener('activate', event => {
      event.waitUntil(self.clients.claim());
    });

    self.addEventListener('fetch', event => {
      if (event.request.method !== 'GET') return;

      event.respondWith(
        fetch(event.request)
          .then(response => {
            return response;
          })
          .catch(() => {
            return caches.match(event.request) || caches.match('/');
          })
      );
    });
    """
    response = HttpResponse(content, content_type='application/javascript')
    response['Service-Worker-Allowed'] = '/'
    return response

LOG_FILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs', 'django_error.log')

@login_required
def view_log_file(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Access denied.")

    log_content = ""
    log_size = 0

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "clear":
            try:
                open(LOG_FILE_PATH, 'w').close()
                messages.success(request, "Log file cleared successfully.")
            except Exception as e:
                messages.error(request, f"Failed to clear log: {e}")
            return redirect('view_log_file')

    try:
        with open(LOG_FILE_PATH, 'r') as f:
            log_content = f.read()
            log_size = os.path.getsize(LOG_FILE_PATH)
    except FileNotFoundError:
        log_content = "Log file not found."
    except Exception as e:
        log_content = f"Error reading log: {e}"

    return render(request, 'log_viewer.html', {
        'log_content': log_content,
        'log_size': round(log_size / 1024, 2),  # KB
        'log_path': LOG_FILE_PATH,
        'model_name': 'logfile',
    })

@login_required
def dashboard(request):
    user_role = getattr(request.user, 'userrole', None)
    is_system_admin = user_role and user_role.role == 'system_admin'
    if is_system_admin or request.user.is_superuser:
        today = now().date()

        last_login_subquery = (
            SiteUser.objects
            .filter(site=OuterRef('pk'), is_active=True)
            .select_related('user')
            .order_by('-user__last_login')
            .values('user__last_login')[:1]
        )

        # Last stock movement timestamp per site
        # last_movement_subquery = (
        #     StockMovement.objects
        #     .filter(site=OuterRef('pk'))
        #     .order_by('-created_at')
        #     .values('created_at')[:1]
        # )


        # User count per site via SiteUser
        user_count_subquery = (
            SiteUser.objects
            .filter(site=OuterRef('pk'), is_active=True)
            .values('site')
            .annotate(c=Count('id'))
            .values('c')
        )

        sites = (
            SiteSettings.objects
            .select_related('subscription_plan')
            .annotate(
                user_count=Subquery(user_count_subquery),
                last_login=Subquery(last_login_subquery, output_field=DateTimeField()),
            )
            .order_by('-last_login')
        )

        # Platform-wide KPI totals
        total_sites      = SiteSettings.objects.count()
        active_sites     = SiteSettings.objects.filter(is_active=True).count()
        expired_sites    = SiteSettings.objects.filter(Q(is_subscription_active=False) | Q(is_active=False)).count()
        total_users      = SiteUser.objects.filter(is_active=True).count()

        return render(request, 'administrator/dashboard_normal.html', {
            'sites'               : sites,
            'total_sites'         : total_sites,
            'active_sites'        : active_sites,
            'expired_sites'       : expired_sites,
            'total_users'         : total_users,
        })
    else:
        from newleaf.models import (
            ClientEnquiry, ContactMessage, Branch, Specialist, Session, Event,
            Testimonial, GalleryImage, FAQ, TherapyService, ProgramStage, OpeningHour
        )

        today = now().date()
        enquiries = ClientEnquiry.objects.all()
        messages_qs = ContactMessage.objects.all()

        context = {
            'enquiries_total': enquiries.count(),
            'enquiries_new': enquiries.filter(status=ClientEnquiry.Status.NEW).count(),
            'enquiries_follow_up': enquiries.filter(status=ClientEnquiry.Status.FOLLOW_UP).count(),
            'enquiries_converted': enquiries.filter(status=ClientEnquiry.Status.CONVERTED).count(),
            'enquiries_due': enquiries.filter(
                next_follow_up__isnull=False,
                next_follow_up__lte=today,
            ).exclude(status__in=[ClientEnquiry.Status.CLOSED, ClientEnquiry.Status.CONVERTED]).count(),
            'messages_total': messages_qs.count(),
            'messages_unread': messages_qs.filter(is_read=False).count(),
            'branches_count': Branch.objects.filter(is_active=True).count(),
            'specialists_count': Specialist.objects.filter(is_active=True).count(),
            'sessions_count': Session.objects.filter(is_active=True).count(),
            'events_count': Event.objects.filter(is_active=True).count(),
            'gallery_count': GalleryImage.objects.filter(is_active=True).count(),
            'testimonials_count': Testimonial.objects.filter(is_active=True).count(),
            'faqs_count': FAQ.objects.filter(is_active=True).count(),
            'services_count': TherapyService.objects.filter(is_active=True).count(),
            'programs_count': ProgramStage.objects.filter(is_active=True).count(),
            'opening_hours_count': OpeningHour.objects.filter(is_active=True).count(),
            'recent_enquiries': ClientEnquiry.objects.select_related('branch', 'assigned_to').order_by('-created_at')[:8],
            'recent_messages': ContactMessage.objects.select_related('branch').order_by('-created_at')[:6],
            'upcoming_events': Event.objects.filter(is_active=True, start_date__gte=today).order_by('start_date', 'order')[:5],
            'today': today,
        }
        return render(request, 'administrator/dashboard.html', context)