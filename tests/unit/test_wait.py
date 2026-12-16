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


"""Test the expected functionality of the custom wait strategies."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest
import tenacity

from httpx_tenacity.wait import smart_wait


if TYPE_CHECKING:  # pragma: no cover
    from httpx_tenacity_test_types import HTTPBackend


def test_smart_wait_with_retry_after_header(http: HTTPBackend):
    """Test that the smart wait strategy returns the value from the response header."""
    state = tenacity.RetryCallState(
        tenacity.Retrying(),
        fn=None,
        args=None,
        kwargs=None,
    )
    state.set_result(
        http.client.Response(
            status_code=http.client.codes.TOO_MANY_REQUESTS,
            headers={"Retry-After": "104"},
        ),
    )
    strategy = smart_wait()

    assert strategy(state) == 104.0


def test_smart_wait_without_retry_after_header(http: HTTPBackend):
    """Test that the smart wait strategy returns a random exponential value."""
    state = tenacity.RetryCallState(
        tenacity.Retrying(),
        fn=None,
        args=None,
        kwargs=None,
    )
    state.set_result(http.client.Response(status_code=http.client.codes.OK))
    strategy = smart_wait(min=0, max=60)
    result = [strategy(state) for _ in range(100)]

    assert min(result) >= 0
    assert max(result) <= 60


def _retry_after_state(
    http: HTTPBackend,
    value: str,
    date: str | None = None,
) -> tenacity.RetryCallState:
    """Create a retry state whose response asks to retry after the given value."""
    state = tenacity.RetryCallState(
        tenacity.Retrying(),
        fn=None,
        args=None,
        kwargs=None,
    )
    headers = {"Retry-After": value}
    if date is not None:
        headers["Date"] = date
    state.set_result(
        http.client.Response(
            status_code=http.client.codes.TOO_MANY_REQUESTS,
            headers=headers,
        ),
    )
    return state


@pytest.mark.parametrize(
    "value",
    [
        "Wed, 21 Oct 2015 07:28:00 GMT",
        "Wednesday, 21-Oct-15 07:28:00 GMT",
        "Wed Oct 21 07:28:00 2015",
    ],
)
def test_smart_wait_with_retry_after_date_in_the_past(http: HTTPBackend, value: str):
    """Test that a Retry-After date in the past results in no wait."""
    strategy = smart_wait()

    assert strategy(_retry_after_state(http, value)) == 0.0


@pytest.mark.parametrize(
    "value",
    [
        # IMF-fixdate.
        "Sat, 01 Jan 2050 00:00:00 GMT",
        # Obsolete RFC 850 form.
        "Saturday, 01-Jan-50 00:00:00 GMT",
        # Obsolete asctime form, which parses to a naive datetime.
        "Sat Jan  1 00:00:00 2050",
    ],
)
def test_smart_wait_with_retry_after_date_in_the_future(
    http: HTTPBackend,
    value: str,
):
    """Test that a Retry-After date is converted to seconds from now in UTC."""
    strategy = smart_wait()

    before = (datetime(2050, 1, 1, tzinfo=UTC) - datetime.now(UTC)).total_seconds()
    result = strategy(_retry_after_state(http, value))
    after = (datetime(2050, 1, 1, tzinfo=UTC) - datetime.now(UTC)).total_seconds()

    assert after <= result <= before


@pytest.mark.parametrize(
    ("value", "date"),
    [
        # Both dates lie in the past, so the client's clock would give no wait.
        ("Wed, 21 Oct 2015 07:30:00 GMT", "Wed, 21 Oct 2015 07:28:00 GMT"),
        ("Wed Oct 21 07:30:00 2015", "Wednesday, 21-Oct-15 07:28:00 GMT"),
        # Both dates lie in the future, so the client's clock would give decades.
        ("Sat, 01 Jan 2050 00:02:00 GMT", "Sat, 01 Jan 2050 00:00:00 GMT"),
    ],
)
def test_smart_wait_measures_retry_after_date_from_date_header(
    http: HTTPBackend,
    value: str,
    date: str,
):
    """Test that a Retry-After date is measured from the response's Date header."""
    strategy = smart_wait()

    assert strategy(_retry_after_state(http, value, date)) == 120.0


def test_smart_wait_with_retry_after_date_before_date_header(http: HTTPBackend):
    """Test that a Retry-After date before the Date header results in no wait."""
    strategy = smart_wait()
    state = _retry_after_state(
        http,
        "Sat, 01 Jan 2050 00:00:00 GMT",
        "Sat, 01 Jan 2050 00:02:00 GMT",
    )

    assert strategy(state) == 0.0


def test_smart_wait_ignores_unparsable_date_header(http: HTTPBackend):
    """Test that an unparsable Date header falls back to the client's clock."""
    strategy = smart_wait()

    before = (datetime(2050, 1, 1, tzinfo=UTC) - datetime.now(UTC)).total_seconds()
    result = strategy(
        _retry_after_state(http, "Sat, 01 Jan 2050 00:00:00 GMT", "yesterday"),
    )
    after = (datetime(2050, 1, 1, tzinfo=UTC) - datetime.now(UTC)).total_seconds()

    assert after <= result <= before


def test_smart_wait_with_retry_after_seconds_ignores_date_header(http: HTTPBackend):
    """Test that a Retry-After number of seconds does not depend on the Date header."""
    strategy = smart_wait()

    assert (
        strategy(_retry_after_state(http, "30", "Wed, 21 Oct 2015 07:28:00 GMT"))
        == 30.0
    )


@pytest.mark.parametrize("value", ["soon", "", "Wed, 99 Foo 2015 07:28:00 GMT"])
def test_smart_wait_with_unparsable_retry_after_header(
    http: HTTPBackend,
    value: str,
):
    """Test that an unparsable Retry-After value falls back to random backoff."""
    strategy = smart_wait(min=0, max=60)
    result = [strategy(_retry_after_state(http, value)) for _ in range(100)]

    assert min(result) >= 0
    assert max(result) <= 60
    assert len(set(result)) > 1
