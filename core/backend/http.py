from dataclasses import dataclass

from django.http import HttpRequest


@dataclass
class Context:
    """What a page loader receives. A loader returns the page's data; it is sent to the browser."""

    params: dict
    query: dict
    user: object
    request: HttpRequest


class PageError(Exception):
    """raise PageError(404) (or 401, 403) from a loader or API handler to show that error."""

    def __init__(self, status):
        super().__init__(f"Status {status}")
        self.status = status
