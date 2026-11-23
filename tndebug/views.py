from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.conf import settings

from tndebug.forms import DebugForm


def prod_error(request):
    raise PermissionDenied('This realm exists for debugging.'
                           '\nIt contains unsafe features'
                           ' and is disabled in production.')


def debug_form(request):
    if not settings.DEBUG:
        raise PermissionDenied

    form = DebugForm()

    context = {
        "title": "Debug form",
        "form": form,
    }

    return render(request, "debug/form.html", context)
