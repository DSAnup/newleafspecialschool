# administrator/utils.py
import uuid
from django.core.paginator import Paginator
from django.contrib.admin.models import LogEntry
from django.contrib.contenttypes.models import ContentType
from django.urls import NoReverseMatch, reverse


def resolve_model_list_url(model_name, fk_id=None):
    """Resolve list URL for a model, supporting namespaced admin modules."""
    name = str(model_name).lower()
    candidates = [f"newleaf_admin:list_{name}", f"list_{name}"]
    for view_name in candidates:
        try:
            if fk_id is not None:
                return reverse(view_name, kwargs={"fk_id": fk_id})
            return reverse(view_name)
        except NoReverseMatch:
            continue
    # Fallback to default name to preserve existing error behavior.
    if fk_id is not None:
        return reverse(f"list_{name}", kwargs={"fk_id": fk_id})
    return reverse(f"list_{name}")

def log_admin_action(user, obj, action_flag, message=""):
    """
    Logs admin actions safely using Django 6+ API (log_actions).
    """
    if not user or not obj:
        return
    try:
        LogEntry.objects.create(
            user_id=user.pk,
            content_type_id=ContentType.objects.get_for_model(obj).pk,
            object_id=str(obj.pk),
            object_repr=str(obj),
            action_flag=action_flag,
            change_message=message,
        )

    except Exception as e:
        print("Admin logging failed:", e)

def generate_unique_code(model, field_name, prefix_text=None, length=5):
    prefix = prefix_text[:3].upper() if prefix_text else 'COD'

    while True:
        random_part = uuid.uuid4().hex[:length].upper()
        base_code = f"{prefix}-{random_part}"

        if not model.objects.filter(**{field_name: base_code}).exists():
            return base_code

def has_action_permission(user, action, obj=None):
    """
    Returns True/False based on action permission rules
    Supports:
    - string permission codename
    - dict action config
    """

    role = getattr(getattr(user, 'userrole', None), 'role', '')

    # ---------------------------
    # Normalize action input
    # ---------------------------
    if isinstance(action, str):
        permission = action
    elif isinstance(action, dict):
        permission = action.get('permission')
    else:
        permission = None

    # No permission means allow
    if not permission:
        return True

    # ---------------------------
    # Special rules
    # ---------------------------
    if permission == 'impersonate':
        return user.is_superuser and user.id != getattr(obj, 'pk', None)

    if permission == 'staff_or_superuser':
        return user.is_superuser or user.is_staff

    if permission == 'superuser':
        return user.is_superuser

    if permission == 'system_admin':
        return user.is_superuser or role in ['superuser', 'system_admin']

    if permission == 'admin':
        return user.is_superuser or role in ['superuser', 'system_admin', 'admin']

    if permission == 'manager':
        return user.is_superuser or role in [
            'superuser', 'system_admin', 'admin', 'manager'
        ]

    return False

def paginate(request, queryset, default=10):
    per_page = request.GET.get('per_page', default)
    try:
        per_page = int(per_page)
        if per_page not in [10, 25, 50, 100]:
            per_page = default
    except (ValueError, TypeError):
        per_page = default
    
    # Ensure consistent ordering
    if not queryset.query.order_by:
        queryset = queryset.order_by('-id')
    
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get('page', 1))