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

from django.contrib.auth import get_user_model
from rest_framework import authentication, exceptions

from nackle.models import Key

User = get_user_model()


class NaclstackKeyAuthentication(authentication.BaseAuthentication):
    """Authentication relying on nackle keys."""

    @staticmethod
    def authenticate_header(*args, **kwargs):
        return 'Bearer'

    def authenticate(self, request):
        header = request.headers.get('Authorization')
        if not header:
            return None

        header_parts = header.split(' ', maxsplit=2)
        if len(header_parts) == 2 and header_parts[0].lower() == 'bearer':
            result = Key.authenticate(header_parts[1])

            if result:
                return result.owner, result
        raise exceptions.AuthenticationFailed(
            'nackle key authentication failed')
