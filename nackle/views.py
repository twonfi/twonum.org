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

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse

from nackle.forms import GenerateKeyForm
from nackle.models import Key, File


@login_required
def generate_key(request):
    if request.method == 'POST':
        form = GenerateKeyForm(request.POST)

        if form.is_valid():
            description = form.cleaned_data['description']

            key, token = Key.generate(request.user, description)
            key.save()

            context = {
                'bare': True,
                'title': 'got your key!',
                'key': key,
                'token': token,
            }

            return render(request, 'nackle/key_generated.html', context)
    else:
        form = GenerateKeyForm()

    context = {
        'bare': True,
        'title': 'nackle: generate key',
        'form': form,
    }

    return render(request, 'nackle/generate_key.html', context)


def file_path(request, name: str):
    file = get_object_or_404(File, name=name)
    filename = file.name.rsplit('/', 1)[-1]

    if not file.file.name:
        raise ValueError('file.file.name is somehow none??')

    # prepare the response
    resp = HttpResponse()
    resp['C3-Proxy-File'] = file.file.name
    resp['Content-Type'] = file.content_type
    resp['Allow'] = 'GET, HEAD, OPTIONS'
    # resp['Content-Disposition'] = f'inline; filename="{filename}'

    return resp
