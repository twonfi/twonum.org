[![Django CI](https://github.com/twonfi/twonum.org/actions/workflows/django.yml/badge.svg)](https://github.com/twonfi/twonum.org/actions/workflows/django.yml)
[![license | AGPLv3](https://img.shields.io/badge/license-AGPLv3-purple)](https://www.gnu.org/licenses/agpl-3.0.html)

# twonum.org
This is the personal website server software. [See it for yourself.](https://www.twonum.org)

The codebase is a mess, so I'm not explaining it, but do email me if you dig around the code and find some interesting things.

## Cookies
- A `csrftoken` is set for every user using twonum.org for security purposes (to prevent cross-site request forgery attacks). This is set by the Django security middleware.
- A `sessionid` is set by the authentication system whenever it needs to identify users. Users shouldn't touch the admin/login system, so this is mostly not an issue.
- Login attempts are logged by allauth and IP addresses may be collected. Again, login is admin-only, so you shouldn't be digging around the auth anyway.

## Contributions and AI
**twonum.org is 100% Cadence-written code and no generative "artificial intelligence" was used.** In fact, the twonum.org software attempts to block obvious AI crawler attempts and robots.txt is enforced.

Due to the nature of the project, unless the fix is a serious security issue, please do not try to contribute any code. If you have something, please [contact me](https://www.twonum.org/contact/) (does not include any guest blog posts).

## License
Please see [COPYING](COPYING).

