# administrator/templatetags/active_tags.py
from django import template
from django.forms.widgets import Select

register = template.Library()

@register.simple_tag
def administrator_active_list():
    return ['internationalregion', 'country', 'group', 'user', 'companysettings']

@register.simple_tag
def admin_active_list():
    return ['group', 'user', 'subscriptionplan', 'sitesettings', 'siteuser', 'logentry']

@register.simple_tag
def newleaf_active_list():
    return [
        'genericsettings', 'homeonebanner', 'homeoneaboutsection',
        'aboutcounter', 'aboutstory', 'aboutvalues', 'aboutoffer',
        'teammilestone', 'teamqualified',
        'gallerycategory', 'galleryimage',
        'faq', 'clientenquiry', 'openinghour',
        'branch', 'programstage', 'therapyservice', 'focusarea',
        'specialist', 'session', 'event', 'testimonial',
        'blogpost', 'partner', 'contactmessage', 'homepagetemplate',
    ]


@register.simple_tag
def newleaf_home_active_list():
    return [
        'genericsettings', 'iconasset', 'homeonebanner',
        'branch', 'programstage', 'therapyservice', 'focusarea',
        'specialist', 'session', 'event', 'testimonial',
        'homepagetemplate',
    ]


@register.simple_tag
def newleaf_about_active_list():
    return ['homeoneaboutsection', 'aboutcounter', 'aboutstory', 'aboutvalues', 'aboutoffer']


@register.simple_tag
def newleaf_team_active_list():
    return ['teammilestone', 'teamqualified']


@register.simple_tag
def newleaf_gallery_active_list():
    return ['gallerycategory', 'galleryimage']


@register.simple_tag
def newleaf_contact_active_list():
    return ['faq', 'contactmessage', 'clientenquiry', 'openinghour']

@register.filter
def is_select(field):
    return isinstance(field.field.widget, Select)

@register.filter
def is_allowed_admin(user_role):
    """Check if the user role is in the allowed roles."""
    allowed_roles = ['admin']
    return user_role in allowed_roles

@register.filter
def is_allowed_manager(user_role):
    """Check if the user role is in the allowed roles."""
    allowed_roles = ['manager', 'admin']
    return user_role in allowed_roles

@register.filter
def is_allowed_staff(user_role):
    """Check if the user role is in the allowed roles."""
    allowed_roles = ['staff', 'manager', 'admin']
    return user_role in allowed_roles

@register.filter
def is_allowed_system_admin(user_role):
    """Check if the user role is in the allowed roles."""
    allowed_roles = ['system_admin']
    return user_role in allowed_roles