import re
import logging
from datetime import datetime

from django.http import HttpResponse
from ipware import get_client_ip

from twonumorg import BLOCKED_USER_AGENTS

logger = logging.getLogger(__name__)


class BlockUserAgentsMiddleware:
    """Block access to twonum.org for user agents blocked in
    ``twonumorg.BLOCKED_USER_AGENTS``.

    A few pages are allowed, such as robots.txt and .well-known pages.
    All other pages return a 403 if accessed by a crawler.
    """

    HTTP_RESPONSE_TEXT = r"""403: Forbidden.

This crawler is not allowed to access twonum.org.
See <https://www.twonum.org/clankers.txt>.

© 2025-2026 Cadence (twonum.org).
"""
    ALLOWED_PATH_REGEX = re.compile(
        r"^/(?:robots\.txt|\.well-known/.*|clankers\.txt)$"
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user_agent = request.META.get("HTTP_USER_AGENT", "").lower()

        if (
            user_agent
            and any(ua.lower() in user_agent for ua in BLOCKED_USER_AGENTS)
            and not self.ALLOWED_PATH_REGEX.search(request.path)
        ):
            ip, __ = get_client_ip(request)
            now = datetime.now().strftime('%d/%b/%Y:%H:%M:%S %z')
            logger.info('AI bot blocked: '  # CLF-like format
                        f'{ip} - - [{now} "{request.method} {request.path} HTTP/1.1" 403 {len(self.HTTP_RESPONSE_TEXT)}')

            resp = HttpResponse(self.HTTP_RESPONSE_TEXT, status=403)
            resp["Content-Type"] = "text/plain; charset=utf-8"
            return resp

        return self.get_response(request)

