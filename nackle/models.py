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

"""Models (keys, files) for nackle."""

from hashlib import sha256
from secrets import compare_digest
import string

from django.db import models
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from django.core.exceptions import ValidationError

from twonumorg import get_environment
from nackle import RevokedError

User = get_user_model()

# Note to future Cadence:
# If you change this, make sure to check where the file model is used
# (like the nackle views)!
FILENAME_VALID_CHARS = string.ascii_letters + string.digits + '_.-/'


class Key(models.Model):
    """An access token, called a key.

    Although keys are part of nackle, they do not exclusively grant
    access to it.  Other APIs defined by the twonum.org software
    (Pronums, Music, Pokémon) can also use keys.

    Keys refer to the authentication object.
    Tokens refer to the secret string.

    Keys should never be created directly.
    ``Key.generate()`` should always be used.

    SHA-256 is used.  ``make_password()`` is not used as it is too slow
    for hashing key tokens.  SHA-3 is not used as the server's CPU isn't
    hardware-accelerated to run SHA-3.  This could be implemented in the
    future as version 2 keys.
    """

    id = models.CharField('Unique identifier', primary_key=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='keys'
    )
    creation_date = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=512, null=True, blank=True)
    revoked = models.BooleanField(default=False)
    revoke_reason = models.CharField(max_length=512, null=True, blank=True)
    revoker = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='revoked_keys',
        null=True,
        blank=True
    )
    token_hash = models.BinaryField()

    class Meta:
        default_permissions = ('view',)
        permissions = [
            ('revoke', "Can revoke others' keys"),
        ]

    def __str__(self) -> str:
        return self.id

    @staticmethod
    def hash_token(token: str, ver: str = '1') -> bytes:
        """Hash a secret token.

        Args:
            token: The secret token.
            ver: The token version.

        Returns:
            The binary hashed token.

        Raises:
            ValueError: If ``ver`` is not a valid version.
        """
        match ver:
            case '1':
                return sha256(token.encode(encoding='utf-8')).digest()
            case _:
                raise ValueError(f'{ver} is not a valid token version')

    @classmethod
    def generate(cls, owner: User, description: str | None = None) -> tuple[Key, str]:
        """Generate a nackle key.

        Args:
            owner: The owner of the key.
            description: An optional description for the key.

        Returns:
            An unsaved key and the secret token.
            The secret token is hashed and should only ever be shown
            once.  The key must be saved first.
        """
        # 'twonumorg_nackle', env, version, public, secret
        public_part = get_random_string(16)
        secret_part = get_random_string(64)
        env = get_environment()

        key_id = f'twonumorg_nackle_{env}_1_{public_part}'
        del public_part, env

        secret_token = f'{key_id}_{secret_part}'
        del secret_part

        token_hash = cls.hash_token(secret_token)

        key = cls(
            id=key_id,
            owner=owner,
            description=description,
            revoked=False,
            token_hash=token_hash,
        )

        return key, secret_token

    @classmethod
    def authenticate(cls, token: str) -> Key | False:
        """Authenticate and identify a user from a token string.

        Args:
            token: The secret token.

        Returns:
            Either the key if authenticated successfully or False if
            failed.
        """
        try:
            # Version 1 keys cannot be this long
            if len(token) > 255:
                return False

            split = token.split('_', 5)
            if len(split) != 6:
                return False

            twonumorg, scope, env, ver, public_part, secret_part = split

            if twonumorg != 'twonumorg' or scope != 'nackle':
                return False

            current_env = get_environment()
            if env != current_env:
                return False

            try:
                key = cls.objects.get(id=f'twonumorg_nackle_{env}_{ver}_{public_part}')
            except cls.DoesNotExist:
                return False

            if not key.revoked and compare_digest(cls.hash_token(token, ver), key.token_hash):
                return key
            else:
                return False
        except ValueError:
            return False

    def revoke(self, reason: str | None = None, revoker: User | None = None) -> None:
        """Revoke the key.  The key is automatically saved.

        Args:
            reason: The reason for the recovation.
            revoker: The user who revoked the key. Defaults to its
                owner.
        
        Raises:
            nackle.RevokedError: If the key is already revoked.
        """
        if self.revoked:
            raise RevokedError(f'This key has already been revoked')

        self.revoked = True
        self.revoker = revoker if revoker else self.owner
        self.revoke_reason = reason
        self.save()


def validate_file_name(name: str) -> None:
    errors = []

    last = ''
    for i, char in enumerate(name):
        if char == '/' and last == '/':
            errors += ValidationError(
                'Position %(i)i: Name must not contain consecutive slashes.',
                code='consecutive_slashes',
                params={'i': i + 1},
            )

        if char == '.' and (i == 0 or last == '/'):
            errors += ValidationError(
                'Position %(i)i: Name must not contain a dot at the start or after a slash.',
                code='part_starts_with_dot',
                params={'i': i + 1},
            )

        if char not in FILENAME_VALID_CHARS:
            errors += ValidationError(
                f'Position %(i)i: The character %(char)s is not allowed.',
                code='disallowed_character',
                params={'i': i + 1, 'char': char},
            )

        if char == '/' and (i == 0 or i == len(name) - 1):
            errors += ValidationError(
                'Position %(i)i: Name must not start or end with a slash.',
                code='slash_prefix_or_suffix',
                params={'i': i + 1},
            )

        last = char

    if errors:
        raise ValidationError(errors)


def get_file_filename(instance: File, filename: str) -> str:  # noqa
    name_parts = instance.name.rsplit('.', 1)
    name = f'naclstack/{name_parts[0]}.{get_random_string(16)}'

    if len(name_parts) == 2:
        name += f'.{name_parts[1]}'

    return name


def validate_file_size(file):
    max_size = 100 * 1024 * 1024  # 100 MB
    if file.size > max_size:
        raise ValidationError('File size cannot exceed 100 MB.')


class File(models.Model):
    """A file, stored using Django's media file framework."""

    name = models.CharField(
        primary_key=True,
        max_length=448,
        validators=[validate_file_name],
        help_text="Cannot be changed after creation.",
    )
    file = models.FileField(
        upload_to=get_file_filename,
        max_length=512,
        validators=[validate_file_size],
    )
    creator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    creation_date = models.DateTimeField(auto_now_add=True)
    content_type = models.CharField(max_length=50)

    def __str__(self) -> str:
        return self.name
