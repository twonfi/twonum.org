#  Copyright (C) 2026 twonum.org, otherwise known as Cadence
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

from django.core.exceptions import PermissionDenied
from django.http.request import HttpRequest
from django.http.response import HttpResponse
from django.shortcuts import render
from django.db import transaction
from django.views.decorators.cache import cache_page
from rest_framework.decorators import api_view
from rest_framework.response import Response

from music import get_what_cadence_is_blasting_in_her_ears, \
    get_what_cadence_is_blasting_in_her_ears_but_cached
from music.forms import TrackAdderForm
from music.models import Track
from core.views import error_401


def track_adder(request):
    if not request.user.is_authenticated:
        return error_401(request)

    if not request.user.is_staff or not request.user.has_perm(
        "music.add_track"
    ):
        raise PermissionDenied

    if request.method == "POST":
        form = TrackAdderForm(request.POST)

        if form.is_valid():
            # Transactions are simple
            try:
                with transaction.atomic():
                    text = form.cleaned_data["text"].strip().splitlines()

                    for i, track in enumerate(text):
                        ln = i + 1
                        track = track.strip()

                        if not track:
                            continue

                        try:
                            number, title = track.split(maxsplit=1)
                        except ValueError as e:
                            raise ValueError(
                                f"Line {ln}: Number or title not present."
                            ) from e

                        release = form.cleaned_data["release"]

                        try:
                            number = int(number.strip())
                        except ValueError as e:
                            raise ValueError(
                                f"Line {ln}: Number must be a number."
                            ) from e
                        # 0 is allowed here for singles and other
                        # non-standard album labels
                        if not (0 <= number <= 4096):
                            raise ValueError(
                                f"Line {ln}: Number must not be outrageous."
                            )

                        title = title.strip()
                        if len(title) > 255:
                            raise ValueError(
                                f"Line {ln}: Title must be less than 256 characters."
                            )

                        if Track.objects.filter(
                            release=release, number=number
                        ).exists():
                            raise ValueError(
                                f"Line {ln}: Track {number} for release {release} already exists."
                            )

                        track = Track()
                        track.release = release
                        track.number = number
                        track.title = title
                        track.save()
            except ValueError as e:
                form.add_error("text", str(e))
            else:
                return HttpResponse("Done.", content_type="text/plain")
    else:
        form = TrackAdderForm()

    context = {
        "title": "Track adder",
        "form": form,
        "bare": True,
    }

    return render(request, "music/track_adder.html", context)


@api_view(['GET'])
def now_playing(request: HttpRequest) -> Response:
    """I wonder what Cadence is listening to?

    This is what she's enjoying at the moment!

    Returns:
        The data, or False if Cadence is not listening to anything.
        It's False because None (null) doesn't work.
    """
    data = get_what_cadence_is_blasting_in_her_ears_but_cached()

    if data is None:
        return Response(False)
    return Response(data._asdict())
