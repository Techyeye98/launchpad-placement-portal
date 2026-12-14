from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def to_int(value, default=None):
    """Safe int() for values that come from forms or the URL (bad input -> default, never a crash)."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def user_role(user):
    """A superuser made with createsuperuser is treated as the placement cell (TPO)."""
    return "TPO" if user.is_superuser else user.role


def role_required(role):
    """@role_required("STUDENT") -> only that role may open the page (others get 403).
    A student or recruiter account created from the admin panel gets its empty profile / company here,
    so the page never crashes on a missing related row."""
    def deco(view):
        @login_required
        @wraps(view)
        def inner(request, *a, **kw):
            if user_role(request.user) != role:
                raise PermissionDenied
            if role == "STUDENT":
                from students.models import StudentProfile
                StudentProfile.objects.get_or_create(user=request.user)
            elif role == "RECRUITER":
                from recruiters.models import Company
                Company.objects.get_or_create(user=request.user,
                                              defaults={"name": request.user.get_full_name() or request.user.username})
            return view(request, *a, **kw)
        return inner
    return deco
