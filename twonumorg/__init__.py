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

"""twonum.org main plumbing."""
from typing import Literal

import ipware
from django.http import HttpRequest

# These user agents are disallowed in robots.txt and blocked by
# ``twonumorg.middleware.BlockUserAgentsMiddleware``.
BLOCKED_USER_AGENTS = (
    # AI training crawlers
    "Amazonbot",
    "Applebot-Extended",
    "Bytespider",
    "CCBot",
    "ClaudeBot",
    "anthropic-ai",
    "Google-Extended",
    "GoogleAgent-Mariner",
    "GPTBot",
    "OAI-SearchBot",
    "meta-externalagent",
    "PerplexityBot",
    "TikTokSpider",
    "Cohere",
    "MistralAI-User",
)


def get_client_ip(request: HttpRequest, *args, **kwargs):
    return ipware.get_client_ip(request, *args, **kwargs)


def get_environment() -> Literal['debug', 'prod']:
    """Get the current environment.

    Returns:
        Either 'debug' or 'prod'.
    """
    from django.conf import settings

    return 'debug' if settings.DEBUG else 'prod'
