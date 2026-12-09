# administrator/templatetags/generic_tags.py
from multiprocessing.managers import BaseManager
from django import template

register = template.Library()

@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter"""
    return value.split(delimiter)


@register.filter
def get_nested_attr(obj, attr_path):
    """
    Resolve dot-notation paths like 'profile.student_id' or 'get_full_name'
    Usage: {{ obj|get_nested_attr:'profile.student_id' }}
    """
    if not attr_path:
        return None
    parts = attr_path.split('.')
    value = obj
    for part in parts:
        try:
            # Try attribute access
            value = getattr(value, part, None)
            # If it's callable (like get_full_name), call it
            if callable(value) and not isinstance(value, BaseManager):
                value = value()
        except Exception:
            return None
        if value is None:
            return None
    return value


@register.filter
def get_item(dictionary, key):
    """Get dict item by key — useful for request.GET lookups in template"""
    return dictionary.get(key, '')


@register.filter
def str_default(obj, default='—'):
    """Return str(obj) or default if empty"""
    val = str(obj) if obj else ''
    return val if val else default

@register.filter
def render_attrs(value):
    """Render a list, dict, or string as HTML attributes.

    - list:   ['a', 'b']      → 'a b'        (bare attributes)
    - dict:   {'a': 'v'}      → 'a="v"'
    - string: 'a="v" c="d"'   → 'a="v" c="d"' (passed through)
    """
    if isinstance(value, dict):
        return ' '.join(f'{k}="{v}"' for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return ' '.join(str(v) for v in value)
    return str(value)