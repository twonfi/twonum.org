from django.urls import path
from django.core.exceptions import PermissionDenied

from tndebug import views
from core.views import error_401, error_500

app_name = "tndebug"


# noinspection unused-parameter
def http_403_test(request):
    raise PermissionDenied('tndebug test')

def http_401_test(request):
    return error_401(request, 'tndebug test')


urlpatterns = [
    path("form/", views.debug_form),
    path("http/401/", http_401_test),
    path("http/403/", http_403_test),
    path("http/500/", error_500),
]
