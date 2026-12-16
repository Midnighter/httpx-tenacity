# How-To Configure Retry Behavior?

Use this guide to change how many times a request is retried and how long the transport
waits between attempts.

Pass a configured policy when creating the transport:

=== "HTTPX"

    ```python
    import httpx
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx import TenaciousTransport

    transport = TenaciousTransport.create(
        policy=SmartRetryPolicy(
            max_attempts=10,  # Try up to 10 times
            multiplier=2,  # Exponential backoff multiplier
            min_wait_seconds=0.1,  # Minimum 0.1 second between retries
            max_wait_seconds=120,  # Maximum 2 minutes between retries
            exponent_base=2,  # Base for exponential calculation
            status_code=(429, 503),  # Responses whose header sets the wait time
            header="Retry-After",  # Header that holds the wait in seconds or as a date
        ),
    )
    client = httpx.Client(transport=transport)
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx2 import TenaciousTransport

    transport = TenaciousTransport.create(
        policy=SmartRetryPolicy(
            max_attempts=10,  # Try up to 10 times
            multiplier=2,  # Exponential backoff multiplier
            min_wait_seconds=0.1,  # Minimum 0.1 second between retries
            max_wait_seconds=120,  # Maximum 2 minutes between retries
            exponent_base=2,  # Base for exponential calculation
            status_code=(429, 503),  # Responses whose header sets the wait time
            header="Retry-After",  # Header that holds the wait in seconds or as a date
        ),
    )
    client = httpx2.Client(transport=transport)
    ```

A policy does not depend on the HTTP client. The same
[`SmartRetryPolicy`][httpx_tenacity.SmartRetryPolicy] works with the synchronous and the
asynchronous transport of both HTTPX and HTTPX2.
