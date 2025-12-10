from functools import wraps
from django.shortcuts import redirect


def farmer_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        profile = getattr(request.user, 'profile', None)
        if profile and profile.role == 'farmer':
            return view_func(request, *args, **kwargs)
        return redirect('homepage')
    return _wrapped
