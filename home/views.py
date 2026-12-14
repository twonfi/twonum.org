from django.shortcuts import render
from django.db.models import Model
from django.utils.csp import CSP
from django.views.decorators.csp import csp_override
from django.conf import settings
from django.urls import reverse

import twonumorg.eastereggs
from home.models import Button


def _latest_or_none(model: type[Model], *args):
    try:
        m = model.objects.latest(*args)
    except model.DoesNotExist:
        return None
    else:
        return m


def index(request):
    context = {
        "title": "cadence of twonum's website",
        "show_site_name_in_title": False,
        "h1_from_title": False,
        "buttons": Button.objects.filter(
            featured_sortkey__isnull=False
        ).order_by("featured_sortkey"),
        "admin_url": reverse("admin:home_button_changelist"),
        "admin_name": "buttons",
    }

    return render(request, "home/index.html", context)
