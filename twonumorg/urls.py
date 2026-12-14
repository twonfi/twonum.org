#  Copyright (C) 2026 twonum.org, otherwise known as Cadence A.
#  <https://www.twonum.org/>
#
#  This file is part of the twonum.org software.
#
#  twonum.org is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  twonum.org is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public
#  License along with twonum.org.  If not, see
#  <https://www.gnu.org/licenses/>.

from django.contrib import admin
from django.urls import path, include, re_path
from django.views.i18n import JavaScriptCatalog
from django.contrib.sitemaps.views import index, sitemap
from allauth.account.decorators import secure_admin_login
from django.views.decorators.csrf import csrf_exempt
from django.views.generic.base import RedirectView
from django.templatetags.static import static
from django.conf.urls.static import static as static_path
from django.conf import settings
from graphene_django.views import GraphQLView

import core.views
from doublefloat.sitemaps import DoubleFloatSitemap
from projects.sitemaps import ProjectsSitemap
from tndebug.views import prod_error

admin.site.site_header = "twonum.org administration"
admin.site.site_title = "Administration – twonum.org"  # En dash

admin.autodiscover()
admin.site.login = secure_admin_login(admin.site.login)

sitemaps = {
    "doublefloat": DoubleFloatSitemap,
    "projects": ProjectsSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    path("jsi18n/", JavaScriptCatalog.as_view(), name="javascript-catalog"),
    # path("comments/", include("django_comments_xtd.urls")),
    path("_tz_detect/", include("tz_detect.urls")),
    path("accounts/", include("allauth.urls")),
    path("_martor/", include("martor.urls")),
    # rest_framework
    path("api/", include("twonumorg.api_urls", namespace="api")),
    # GraqhQL (graphene_django)
    re_path(r"graphql/?", csrf_exempt(GraphQLView.as_view(graphiql=True))),
    # Sitemaps
    path("sitemap.xml", index, {"sitemaps": sitemaps}),
    path(
        "sitemap.xml/<section>.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    # Misc controls
    path("robots.txt", core.views.robots_txt),
    path("clankers.txt", core.views.clankers_txt),
    path(
        "favicon.ico",
        RedirectView.as_view(
            url=static("favicons/favicon.ico"), permanent=True
        ),
    ),
    path("ping/", core.views.ping),
    # twonum.org
    path("blog/", include("doublefloat.urls")),
    re_path(
        r"^doublefloat/(?P<path>.*)$",
        RedirectView.as_view(
            url="/blog/%(path)s", permanent=True, query_string=True
        ),
        name="root-redirect",
    ),
    path("projects/", include("projects.urls")),
    path("contact/", include("about.urls")),
    path(
        "about/",
        RedirectView.as_view(url="/contact/", permanent=True),
        name="root-redirect",
    ),
    path("pronums/", include("pronums.urls")),
    path("music/", include("music.urls")),
    path("folks/", include("cityfolk.urls")),
    path("nackle/", include("nackle.urls")),
    path("n/", include("nackle.nacl_urls")),
    path("easteregg/", core.views.pokemon_easter_egg),
    path("", include("home.urls")),
]

if settings.DEBUG:
    urlpatterns.append(path("tndebug/", include("tndebug.urls")))
else:
    urlpatterns.append(re_path(r'tndebug/.*', prod_error))

# Handle media files in development
if settings.DEBUG:
    urlpatterns += static_path(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )

# Custom error pages
handler403 = "core.views.error_403"
handler404 = "core.views.error_404"
handler500 = "core.views.error_500"
