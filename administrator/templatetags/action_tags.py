# administrator/templatetags/action_tags.py
from django import template
from administrator.utils import has_action_permission

register = template.Library()

@register.simple_tag
def check_action_permission(user, action, obj):
    return has_action_permission(user, action, obj)