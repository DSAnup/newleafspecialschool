def _site_id(request):
    """Return the integer site id for the current request."""
    return getattr(request.site, 'id', None)


def _set_create_fields(obj, request):
    obj.site       = _site_id(request)
    obj.created_by = request.user


def _set_update_fields(obj, request):
    obj.updated_by = request.user