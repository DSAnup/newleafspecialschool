# administrator/generic.py

import os
import datetime
import json
import traceback
from django.apps import apps
from django.core.management import call_command
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.models import ADDITION, CHANGE, DELETION
from django.contrib.contenttypes.models import ContentType
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render, HttpResponse
from django.urls import NoReverseMatch, reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from urllib.parse import urlencode
from administrator.decorators import admin_only, staff_only, manager_only
from administrator.form_mapping import MODEL_FORM_MAPPING
from administrator.utils import log_admin_action
from adminsettings import settings

timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

add_request_model = ['user', 'sitesettings', 'employee', 'salarystructure', 'payroll', 'expense']


def resolve_list_url(model_name, fk_id=None):
    name = str(model_name).lower()
    candidates = [f'newleaf_admin:list_{name}', f'list_{name}']
    for view_name in candidates:
        try:
            if fk_id is not None:
                return reverse(view_name, kwargs={'fk_id': fk_id})
            return reverse(view_name)
        except NoReverseMatch:
            continue
    return reverse(f'list_{name}') if fk_id is None else reverse(f'list_{name}', kwargs={'fk_id': fk_id})

@login_required
@staff_only
def add(request, model_name, columns, m2m=None, add_caption=None):
    model_name_lower = model_name.lower()
    if request.user.is_superuser and model_name_lower == 'user':
        form_class = MODEL_FORM_MAPPING.get('usersuper')
    elif request.user.is_superuser and model_name == 'group':
        form_class = MODEL_FORM_MAPPING.get('groupsuper')
    else:
        form_class = MODEL_FORM_MAPPING.get(model_name_lower)

    initial_data = {}
    if request.method == 'GET':
        for key, value in request.GET.items():
            initial_data[key] = value

    allowed_apps = ['accounting']
    find_model = ContentType.objects.filter(model=model_name_lower, app_label__in=allowed_apps)
    

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if request.method == 'POST':
        if model_name_lower in add_request_model:
            form = form_class(request.POST, request.FILES if request.FILES else None, request=request)
        else:
            form = form_class(request.POST, request.FILES if request.FILES else None)
        if form.is_valid():
            if model_name_lower == 'user':
                created_record = form.save()
            elif model_name_lower == 'group':
                group = form.save()
                permissions = form.cleaned_data['permissions']
                group.permissions.set(permissions)
            elif model_name_lower == 'employee':
                # EmployeeForm.save() handles User + SiteUser + Role + Profile
                created_record = form.save()
            else:
                created_record = form.save(commit=False)
                if hasattr(created_record, 'created_by') and not created_record.created_by_id:
                    created_record.created_by = request.user
                if find_model and hasattr(created_record, 'site'):
                    created_record.site = request.site.id
                created_record.save()
                if m2m is not None:
                    form.save_m2m()
                log_admin_action(request.user, created_record, ADDITION, f"Added {created_record}")
            if is_ajax:
                return JsonResponse({
                    'status': 'success',
                    'message': f'The {model_name} record has been created successfully!',
                    'record_id': created_record.pk
                })
            messages.success(request, f'{model_name.capitalize()} Records created successfully.')

            view_name = f'list_{model_name_lower}'
            view_name = f'list_{model_name_lower}'
            try:
                base_url = resolve_list_url(model_name_lower)
            except NoReverseMatch:
                base_url = f'/{model_name_lower}/'

            params = {}
            if params:
                query_string = urlencode(params)
                return redirect(f"{base_url}?{query_string}")

            return redirect(base_url)
        elif is_ajax:
            # Form is invalid — return rendered form with errors
            from django.template.loader import render_to_string
            try:
                try:
                    model_list_url = resolve_list_url(model_name_lower)
                except Exception:
                    model_list_url = None
                html = render_to_string('generic/form_snippet_add.html', {
                    'form': form,
                    'model_name': model_name,
                    'model_list_url': model_list_url,
                    'page_label': 'add',
                    'add_caption': add_caption,
                }, request=request)
            except Exception:
                return JsonResponse({'status': 'error', 'message': 'Form validation failed. Please check your input.'})
            return JsonResponse({'status': 'error', 'html': html})
    else:
        if model_name_lower in add_request_model:      
            form = form_class(initial=initial_data, request=request)
        else:
            form = form_class(initial=initial_data)

    try:
        model_list_url = resolve_list_url(model_name_lower)
    except Exception:
        model_list_url = None
    context = {
        'form': form,
        'model_name': model_name,
        'model_list_url': model_list_url,
        'page_label': 'add',
        'add_caption': add_caption,
    }

    if is_ajax:
        return render(request, 'generic/form_snippet_add.html', context)
    if columns == 1:
        return render(request, 'generic/generic_forms.html', context)
    elif columns == 2:
        return render(request, 'generic/generic_forms2.html', context)
    elif columns == 3:
        return render(request, 'generic/generic_forms2.html', context)
    elif columns == 4:
        return render(request, 'generic/generic_forms_new.html', context)
    else:
        return render(request, 'generic/generic_forms.html', context)

@login_required
@staff_only
def add_fk(request, model_name, app_name, field_name, fk_id, m2m=None):
    model_name_lower = model_name.lower()
    form_class = MODEL_FORM_MAPPING.get(model_name_lower)
    if request.method == 'POST':
        form = form_class(request.POST, request.FILES if request.FILES else None)
        if form.is_valid():
            created_record = form.save(commit=False)
            if hasattr(created_record, 'created_by') and not created_record.created_by_id:
                created_record.created_by = request.user
            related_model = apps.get_model(app_label=app_name, model_name=field_name.capitalize())
            fk_instance = related_model.objects.get(pk=fk_id)
            setattr(created_record, field_name, fk_instance)
            if hasattr(created_record, 'owner_user'):
                created_record.owner_user = request.user
            created_record.save()
            if m2m is not None:
                form.save_m2m()
            log_admin_action(request.user, created_record, ADDITION, f"Added Foreign Key {created_record}")
            messages.success(request, f'{model_name.capitalize()} Records created successfully.')
            return redirect(resolve_list_url(model_name_lower, fk_id=fk_id))
    else:
        form = form_class()
            
    try:
        model_list_url = resolve_list_url(model_name_lower, fk_id=fk_id)
    except Exception:
        model_list_url = None
    context = {
        'form': form, 
        'model_name': model_name,
        'model_list_url': model_list_url,
        'fk_id': fk_id,
        'page_label': 'add_fk',
    }
    return render(request, 'generic/generic_forms_fk.html', context)
    
@login_required
@staff_only
def change(request, id, app_name, model_name, columns, m2m=None):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        # 'employee' is a virtual model — SiteUser pk → User for EmployeeForm
        from administrator.models import SiteUser
        site_user = get_object_or_404(SiteUser, pk=id)
        record = site_user.user
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    if request.user.is_superuser and model_name_lower == 'user':
        form_class = MODEL_FORM_MAPPING.get('usersuper')
    elif request.user.is_superuser and model_name == 'group':
        form_class = MODEL_FORM_MAPPING.get('groupsuper')
    else:
        form_class = MODEL_FORM_MAPPING.get(model_name_lower)

    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if request.method == 'POST':
        if model_name_lower == 'sitesettings':
            form = form_class(request.POST, request.FILES if request.FILES else None, request=request, instance=record)
        elif model_name_lower in add_request_model:
            form = form_class(request.POST, request.FILES if request.FILES else None, request=request, instance=record)
        else:
            form = form_class(request.POST, request.FILES if request.FILES else None, instance=record)
        if form.is_valid():
            if model_name_lower == 'group':
                group = form.save()
                permissions = form.cleaned_data['permissions']
                group.permissions.set(permissions)
            elif model_name_lower == 'employee':
                # EmployeeForm.save() handles User + SiteUser + Role + Profile
                update_record = form.save()
                log_admin_action(request.user, update_record, CHANGE, f"Changed {update_record}")
            else:
                update_record = form.save(commit=False)
                if hasattr(update_record, 'updated_by'):
                    update_record.updated_by = request.user
                update_record.save()
                if m2m is not None:
                    form.save_m2m()
                log_admin_action(request.user, update_record, CHANGE, f"Changed {update_record}")
            if is_ajax:
                return JsonResponse({
                    'status': 'success', 
                    'message': f'The {model_name} record has been updated successfully!',
                    'record_id': record.pk
                })
            messages.success(request, f'{record} updated successfully.')
            
            try:
                base_url = resolve_list_url(model_name_lower)
            except NoReverseMatch:
                base_url = f'/{model_name_lower}/'
                
            params = {}
            if params:
                query_string = urlencode(params)
                return redirect(f"{base_url}?{query_string}")

            return redirect(base_url)
        else:
            if is_ajax:
                # Form is invalid — return rendered form with errors
                from django.template.loader import render_to_string
                try:
                    try:
                        model_list_url = resolve_list_url(model_name_lower)
                    except Exception:
                        model_list_url = None
                    html = render_to_string('generic/form_snippet.html', {
                        'form': form,
                        'model_name': model_name,
                        'model_list_url': model_list_url,
                        'page_label': 'change',
                    }, request=request)
                except Exception:
                    return JsonResponse({'status': 'error', 'message': 'Form validation failed. Please check your input.'}, status=400)
                return JsonResponse({'status': 'error', 'html': html})
    else:
        if model_name_lower == 'sitesettings':
            form = form_class(instance=record, request=request)
        elif model_name_lower in add_request_model:
            form = form_class(instance=record, request=request)
        else:
            form = form_class(instance=record)

    try:
        model_list_url = resolve_list_url(model_name_lower)
    except Exception:
        model_list_url = None
    context = {
        'form': form, 
        'model_name': model_name,
        'model_list_url': model_list_url,
        'page_label': 'change',
    }
    
    if is_ajax:
        return render(request, 'generic/form_snippet.html', context)
    if columns == 1:
        return render(request, 'generic/generic_forms.html', context)
    elif columns == 2:
        return render(request, 'generic/generic_forms2.html', context)
    elif columns == 3:
        return render(request, 'generic/generic_forms2.html', context)
    elif columns == 4:
        return render(request, 'generic/generic_forms_new.html', context)
    else:
        return render(request, 'generic/generic_forms.html', context)

@login_required
@staff_only
def change_fk(request, id,  app_name,  model_name, fk_id):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        site_user = get_object_or_404(SiteUser, pk=id)
        record = site_user.user
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    form_class = MODEL_FORM_MAPPING.get(model_name_lower)
    if request.method == 'POST':
        form = form_class(request.POST, request.FILES if request.FILES else None, instance=record)
        if form.is_valid():
            update_record = form.save(commit=False)
            if hasattr(update_record, 'updated_by'):
                update_record.updated_by = request.user
            update_record.save()
            log_admin_action(request.user, update_record, CHANGE, f"Changed Foreign Key {update_record}")
            messages.success(request, f'{record} updated successfully.')
            return redirect(resolve_list_url(model_name_lower, fk_id=fk_id))
    else:
        form = form_class(instance=record)

    try:
        model_list_url = resolve_list_url(model_name_lower, fk_id=fk_id)
    except Exception:
        model_list_url = None
    context = {
        'form': form, 
        'model_name': model_name,
        'model_list_url': model_list_url,
        'fk_id': fk_id,
        'page_label': 'change',
    }
    return render(request, 'generic/generic_forms_fk.html', context)

@login_required
@staff_only
def view(request, id,  app_name,  model_name, columns, m2m=None):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        site_user = get_object_or_404(SiteUser, pk=id)
        record = site_user.user
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    if request.user.is_superuser and model_name_lower == 'user':
        form_class = MODEL_FORM_MAPPING.get('usersuper')
    else:
        form_class = MODEL_FORM_MAPPING.get(model_name_lower)
        
    if model_name_lower == 'expense':
        form = form_class(instance=record, user=request.user)
    else:
        form = form_class(instance=record)

    try:
        model_list_url = resolve_list_url(model_name_lower)
    except Exception:
        model_list_url = None
    context = {
        'form': form, 
        'model_name': model_name,
        'model_list_url': model_list_url,
        'page_label': 'view',
    }

    return render(request, 'generic/generic_forms_view.html', context)


@login_required
@staff_only
def view_fk(request, id,  app_name,  model_name, fk_id):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        site_user = get_object_or_404(SiteUser, pk=id)
        record = site_user.user
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    model_name_lower = model_name.lower()
    if request.user.is_superuser and model_name_lower == 'user':
        form_class = MODEL_FORM_MAPPING.get('usersuper')
    else:
        form_class = MODEL_FORM_MAPPING.get(model_name_lower)
        
    if model_name_lower == 'expense':
        form = form_class(instance=record, user=request.user)
    else:
        form = form_class(instance=record)

    try:
        model_list_url = resolve_list_url(model_name_lower, fk_id=fk_id)
    except Exception:
        model_list_url = None
    context = {
        'form': form, 
        'model_name': model_name,
        'model_list_url': model_list_url,
        'fk_id': fk_id,
        'page_label': 'view',
    }

    return render(request, 'generic/generic_forms_view_fk.html', context)

@login_required
@admin_only
def delete(request, id, app_name,  model_name):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        record = get_object_or_404(SiteUser, pk=id)
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    record.delete()
    log_admin_action(request.user, record, DELETION, f"Deleted {record}")
    messages.success(request, f"Record '{record}' has been successfully deleted.")
    return redirect(resolve_list_url(model_name_lower))

@login_required
@staff_only
def custom_delete(request, id, app_name,  model_name, url=None):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        record = get_object_or_404(SiteUser, pk=id)
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    log_admin_action(request.user, record, DELETION, f"Deleted {record}")
    messages.success(request, f"Record '{record}' has been successfully deleted.")
    if url:
        return redirect(url)
    return redirect(resolve_list_url(model_name_lower))


@login_required
@admin_only
def delete_fk(request, id, app_name,  model_name, fk_id):
    model_name_lower = model_name.lower()
    if model_name_lower == 'employee':
        from administrator.models import SiteUser
        record = get_object_or_404(SiteUser, pk=id)
    else:
        model_class = apps.get_model(app_name, model_name)
        record = get_object_or_404(model_class, pk=id)
    record.delete()
    log_admin_action(request.user, record, DELETION, f"Deleted Foreign Key {record}")
    messages.success(request, f"Record '{record}' has been successfully deleted.")
    return redirect(resolve_list_url(model_name_lower, fk_id=fk_id))


@csrf_exempt
def delete_multiple(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        ids = data.get('selected_ids')
        model = data.get('model_name')
        app_lebel = data.get('app_name')
        if model == 'employee':
            from administrator.models import SiteUser
            model_class = SiteUser
        else:
            model_class = apps.get_model(app_lebel, model)
        model_class.objects.filter(id__in=ids).delete()
        messages.success(request, "Record's has been successfully deleted.")
        response_data = {
            'message': 'success'
        }
        return JsonResponse(response_data)
    return JsonResponse({'error': 'Invalid request'}, status=400)



def backup_database(request):
    try:
        call_command('backup_db')
    except Exception as e:
        error_message = traceback.format_exc()
        # Log to file for debugging
        with open('database/backup_error.log', 'w') as f:
            f.write(error_message)
        return HttpResponse("Backup failed. Check server logs.", status=500)

    # Get DB config
    db_settings = settings.DATABASES['default']
    db_engine = db_settings['ENGINE']
    db_name = db_settings['NAME']

    # Determine expected backup file path
    if 'sqlite3' in db_engine:
        backup_filename = f"{os.path.basename(db_name)}_backup.sql"
    else:
        backup_filename = f"{db_name}_backup.sql"

    backup_path = os.path.join('database', backup_filename)

    # Ensure the backup file exists
    if os.path.exists(backup_path):
        with open(backup_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/sql')
            response['Content-Disposition'] = f'attachment; filename="{backup_filename}"'
            return response
    else:
        return HttpResponse('Backup file not found.', status=404)
    

   
@login_required
@require_POST
def toggle_active_status(request):
    """
    Generic is_active toggler for any model.
    Expects JSON body: { app_label, model_name, pk }
    Only admin / manager roles may call this.
    """
    import json
    try:
        data       = json.loads(request.body)
        app_label  = data['app_label']
        model_name = data['model_name']
        pk         = int(data['pk'])
    except (KeyError, ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Invalid payload'}, status=400)

    # Role guard — only admin / manager
    role = getattr(getattr(request.user, 'userrole', None), 'role', None)
    if not (request.user.is_superuser or request.user.is_staff or role in ('admin', 'manager')):
        return JsonResponse({'error': 'Permission denied'}, status=403)

    try:
        if model_name == 'employee':
            from administrator.models import SiteUser
            Model = SiteUser
        else:
            Model = apps.get_model(app_label, model_name)
    except LookupError:
        return JsonResponse({'error': 'Model not found'}, status=404)

    if not hasattr(Model, 'is_active'):
        return JsonResponse({'error': 'Model has no is_active field'}, status=400)

    try:
        obj = Model.objects.get(pk=pk)
    except Model.DoesNotExist:
        return JsonResponse({'error': 'Object not found'}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    return JsonResponse({
        'is_active': obj.is_active,
        'label':     'Active' if obj.is_active else 'Inactive',
    })