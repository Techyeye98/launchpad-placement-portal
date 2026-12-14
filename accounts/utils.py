from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(role):
    """@role_required("STUDENT") -> only that role may open the page (others get 403)."""
    def deco(view):
        @login_required
        @wraps(view)
        def inner(request, *a, **kw):
            if request.user.role != role and not (role == "TPO" and request.user.is_superuser):
                raise PermissionDenied
            return view(request, *a, **kw)
        return inner
    return deco
