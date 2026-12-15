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

"""Admin actions for nackle."""

from mimetypes import guess_file_type

from django.contrib import admin
from django.contrib.auth import get_permission_codename

from nackle import models, RevokedError


@admin.register(models.Key)
class KeyAdmin(admin.ModelAdmin):
    list_display = ['id', 'owner', 'description', 'revoked']
    fields = ('creation_date', 'id', 'owner', 'description', 'revoked', 'revoker', 'revoke_reason')
    readonly_fields = fields
    actions = ['revoke']

    # noinspection unused-parameter
    @admin.action(permissions=['revoke'], description='Revoke selected keys')
    def revoke(self, request, queryset):
        for key in queryset:
            try:
                key.revoke()
            except RevokedError:
                continue

    def has_revoke_permission(self, request) -> bool:
        """Check if the user has the 'revoke' permission."""
        opts = self.opts
        codename = get_permission_codename('revoke', opts)
        return request.user.has_perm("%s.%s" % (opts.app_label, codename))

    def has_change_permission(self, *args, **kwargs):
        return False

    def has_delete_permission(self, *args, **kwargs):
        return False

    def has_add_permission(self, *args, **kwargs):
        return False

@admin.register(models.File)
class FileAdmin(admin.ModelAdmin):
    list_display = ('name', 'creation_date')

    def get_fields(self, request, obj=None):
        fields = ['name', 'file', 'content_type']
        if obj:
            fields += ['creator', 'creation_date']
        return fields

    def get_readonly_fields(self, request, obj=None):
        fields = ['creator', 'creation_date']
        if obj:
            fields += ['name']
        return fields

    def get_form(self, request, obj=None, change=False, **kwargs):
        form = super().get_form(request, obj, change, **kwargs)
        form.base_fields['content_type'].required = False
        return form

    def save_model(self, request, obj: models.File, form, change):
        obj.creator = request.user

        if not obj.content_type:
            guess = guess_file_type(obj.name)[0]
            obj.content_type = guess if guess else 'application/octet-stream'

        super().save_model(request, obj, form, change)
