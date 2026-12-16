# Copyright (c) 2026 Moritz E. Beber
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not
# use this file except in compliance with the License. You may obtain a copy of
# the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations under
# the License.


"""Provide custom wait functions."""

from __future__ import annotations

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from http import HTTPStatus
from typing import TYPE_CHECKING

from tenacity.wait import wait_random_exponential


if TYPE_CHECKING:  # pragma: no cover
    from datetime import timedelta

    import tenacity

    from httpx_tenacity._types import Response


def _parse_http_date(value: str) -> datetime | None:
    """Parse an HTTP-date into an aware datetime, or return None if it is not one."""
    try:
        date = parsedate_to_datetime(value)
    except ValueError:
        return None
    # HTTP-dates are always UTC, but the obsolete asctime form has no zone and
    # yields a naive datetime.
    return date.replace(tzinfo=UTC) if date.tzinfo is None else date


def _retry_after_seconds(value: str, sent: str | None) -> float | None:
    """
    Convert a `Retry-After` style header value to seconds.

    Args:
        value: Either a number of seconds or an HTTP-date.
        sent: The response's `Date` header, if any. A date in `value` is measured
            from it, so that the wait depends only on the server's clock. Without
            a valid `Date` header, the date is measured from the client's clock.

    Returns:
        The number of seconds to wait, which is 0 for a date in the past, or None
        when the value is neither a number nor a date.

    """
    try:
        return float(value)
    except ValueError:
        pass
    date = _parse_http_date(value)
    if date is None:
        return None
    now = (None if sent is None else _parse_http_date(sent)) or datetime.now(UTC)
    return max(0.0, (date - now).total_seconds())


# We follow tenacity's convention here to use lower snake-case class names for the wait
# strategies.
class smart_wait(wait_random_exponential):  # noqa: N801
    """
    Define a wait strategy that smartly backs-off.

    This strategy first checks HTTP responses for an expected status code (by
    default 429) that indicates that the server is busy. If the status code
    matches, it checks the response header (by default  'Retry-After') for a
    wait time indication, which is either a number of seconds or an HTTP-date.
    A date is measured from the response's 'Date' header, or from the client's
    clock when that header is missing or invalid, and a date in the past means
    no wait. Otherwise, including when the header value is neither a number nor
    a date, it uses random exponential backoff.

    """

    def __init__(
        self,
        multiplier: float = 1,
        max: timedelta | float = 60,  # noqa: A002
        exp_base: float = 2,
        min: timedelta | float = 0,  # noqa: A002
        status_code: int | tuple[int, ...] = HTTPStatus.TOO_MANY_REQUESTS,
        header: str = "Retry-After",
    ) -> None:
        super().__init__(
            multiplier=multiplier,
            max=max,
            exp_base=exp_base,
            min=min,
        )
        self._status_code = status_code
        if isinstance(self._status_code, tuple):
            self._check = self._check_one_of
        else:
            self._check = self._check_singular
        self._header = header

    def _check_singular(self, code: int) -> bool:
        """Check whether the given status code is an expected one."""
        return code == self._status_code

    def _check_one_of(self, code: int) -> bool:
        """Check whether the given status code is one of the expected ones."""
        # The assertion is needed for type checking.
        assert isinstance(self._status_code, tuple)  # noqa: S101
        return code in self._status_code

    def __call__(self, retry_state: tenacity.RetryCallState) -> float:
        """
        Return a wait time in seconds based on response headers or retry state.

        When we have a successful outcome, i.e., we received an HTTP response
        without encountering an exception, and the HTTP status code of the
        response matches the specified status code, check if the response header
        indicates a wait time, as seconds or as an HTTP-date; otherwise use the
        random exponential strategy to determine the wait time.

        """
        if retry_state.outcome and not retry_state.outcome.failed:
            wait = self._header_wait(retry_state.outcome.result())
            if wait is not None:
                return wait

        return super().__call__(retry_state=retry_state)

    def _header_wait(self, response: Response) -> float | None:
        """Return the wait time that the response header asks for, if any."""
        if not self._check(response.status_code):
            return None
        value = response.headers.get(self._header)
        if value is None:
            return None
        return _retry_after_seconds(value, response.headers.get("Date"))
