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

"""The rhythm, lyrics, and cadence of Cadence's website."""

import logging
from typing import NamedTuple
from datetime import datetime, timezone

import requests
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.cache import cache

logger = logging.getLogger(__name__)


class NowPlayingData(NamedTuple):
    listenbrainz_url: str | None
    cover_url: str | None
    cover_full_size_url: str | None
    artist_name: str
    release_title: str
    track_title: str
    duration: str
    query_time: datetime


def get_what_cadence_is_blasting_in_her_ears(token: str | None = None) -> NowPlayingData | datetime:
    """Get the song Cadence is listening to from ListenBrainz.

    Raises:
        ImproperlyConfigured: If ``LISTENBRAINZ_USER_TOKEN`` isn't set
            in ``.env`` and ``token`` is not passed.

    Returns:
        The data from ListenBrainz. If Cadence is not listening to
        anything (as reported by ListenBrainz), the query time.
    """
    if token:
        token = token
    elif settings.LISTENBRAINZ_USER_TOKEN:
        token = settings.LISTENBRAINZ_USER_TOKEN
    else:
        raise ImproperlyConfigured('LISTENBRAINZ_USER_TOKEN must be set in'
                                   ' .env to use data from ListenBrainz, or'
                                   ' pass token for external use')

    session = requests.Session()
    session.headers.update({
        'Accept': 'application/json',
        'User-Agent': 'twonumorg/1.0 (webmaster@twonum.org)',
        'Authorization': f'Token {token}',
    })

    now_playing = session.get(
        'https://api.listenbrainz.org/1/user/twonum/playing-now'
    )
    now_playing.raise_for_status()
    # some bot verification thing the API implemented
    # I am very sure this is not intentional, considering the API is
    # publicly documented
    # even the ListenBrainz website broke, and this has been discussed
    # in the ListenBrainz room on Matrix/IRC
    if 'application/json' not in now_playing.headers['Content-Type']:
        logger.warning(
            "** OOPS! -- The ListenBrainz API didn't return JSON,"
            " possibly serving a bot challenge."
            " Continuing by returning an empty response.")
        return datetime.now(timezone.utc)

    np_data = now_playing.json()['payload']

    if not np_data['listens']:
        return datetime.now(timezone.utc)

    track_metadata = np_data['listens'][0]['track_metadata']
    additional_info = track_metadata['additional_info']

    if 'recording_mbid' in additional_info and 'release_mbid' in additional_info:
        cover_full_size_url = ('https://coverartarchive.org'
                               f'/release/{additional_info['release_mbid']}/front')
        cover_url = f'{cover_full_size_url}-250'
        listenbrainz_url = ('https://listenbrainz.org'
                            f'/track/{additional_info['release_mbid']}/')
    else:
        try:
            mb_resp = session.get(
                'https://api.listenbrainz.org/1/metadata/lookup/',
                params={
                    'artist_name': track_metadata['artist_name'],
                    'release_name': track_metadata['release_name'],
                    'recording_name': track_metadata['track_name'],
                    'metadata': True,
                    'inc': 'release',
                },
            )
            mb_resp.raise_for_status()
            # same bot verification used for now_playing
            if 'application/json' not in mb_resp.headers['Content-Type']:
                logger.warning(
                    "** OOPS! -- The MusicBrainz API didn't return JSON,"
                    " possibly serving a bot challenge."
                    " Continuing by returning an empty response.")
                return datetime.now(timezone.utc)

            mb_data = mb_resp.json()
            caa_mbid = mb_data['metadata']['release']['caa_release_mbid']
            recording_mbid = mb_data['recording_mbid']

            cover_full_size_url = f'https://coverartarchive.org/release/{caa_mbid}/front'
            cover_url = f'{cover_full_size_url}-250'
            listenbrainz_url = f'https://listenbrainz.org/track/{recording_mbid}/'
        except requests.exceptions.HTTPError, IndexError, KeyError, ValueError:
            cover_url = None
            cover_full_size_url = None
            listenbrainz_url = None

    duration_s = track_metadata['additional_info']['duration_ms'] // 1000
    m, s = divmod(duration_s, 60)
    duration = f"{m}:{s:02d}"

    data = NowPlayingData(
        listenbrainz_url=listenbrainz_url,
        cover_url=cover_url,
        cover_full_size_url=cover_full_size_url,
        artist_name=track_metadata['artist_name'],
        release_title=track_metadata['release_name'],
        track_title=track_metadata['track_name'],
        duration=duration,
        query_time=datetime.now(timezone.utc),
    )

    return data


def get_what_cadence_is_blasting_in_her_ears_but_cached() -> NowPlayingData | datetime:
    """Get the song Cadence is listening to, but cached.

    Raises:
        ImproperlyConfigured: If ``LISTENBRAINZ_USER_TOKEN`` isn't set
            in ``.env`` and ``token`` is not passed.

    Raises:
        ImproperlyConfigured: If ``LISTENBRAINZ_USER_TOKEN`` isn't set
            in ``.env`` and ``token`` is not passed.

    Returns:
        The data from ListenBrainz. If Cadence is not listening to
        anything (as reported by ListenBrainz), the query time.
    """
    cache_key = 'now_playing'

    data = cache.get(cache_key)
    if data is None:
        data = get_what_cadence_is_blasting_in_her_ears()
        cache.set(cache_key, data, timeout=30)

    return data
