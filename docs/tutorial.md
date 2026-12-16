## Overview

httpx-tenacity adds automatic retry logic to HTTPX and HTTPX2. For each of the two
HTTP clients, it provides two transport classes:

-   `TenaciousTransport`: Synchronous transport for blocking requests
-   `AsyncTenaciousTransport`: Asynchronous transport for async/await requests

You choose the integration explicitly by importing the transports from
[`httpx_tenacity.httpx`][httpx_tenacity.httpx] for HTTPX or from
[`httpx_tenacity.httpx2`][httpx_tenacity.httpx2] for HTTPX2. Each of them requires the
matching extra, `httpx` or `httpx2`.

Every example below is shown for both HTTP clients. Pick the tab that matches the
client you installed. Transports, clients, and responses must all come from the same
client: `httpx_tenacity.httpx` works with `httpx` and `httpx_tenacity.httpx2` works
with `httpx2`. Mixing them fails.

Both transports, when created with the default factory, automatically retry
requests when encountering server-side issues (HTTP 5xx errors and 429 Too Many
Requests responses) using exponential backoff with optional Retry-After header
support.

## Synchronous Usage

### Basic Setup

Create a client with automatic retry logic:

=== "HTTPX"

    ```python
    import httpx
    from httpx_tenacity.httpx import TenaciousTransport

    transport = TenaciousTransport.create()
    client = httpx.Client(transport=transport)

    response = client.get("https://api.example.com/data")
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from httpx_tenacity.httpx2 import TenaciousTransport

    transport = TenaciousTransport.create()
    client = httpx2.Client(transport=transport)

    response = client.get("https://api.example.com/data")
    ```

The `create()` method uses the default
[`SmartRetryPolicy`][httpx_tenacity.SmartRetryPolicy], which has sensible
defaults:

-   Maximum 5 retry attempts
-   Exponential backoff with base 2
-   Minimum wait of 0.02 seconds between retries
-   Maximum wait of 60 seconds between retries
-   The wait time from the Retry-After header of 429 Too Many Requests responses

The [how-to guides](how-to/configure-retries.md) show how to change this behavior and
how to solve other tasks, such as retrying concurrent requests with the asynchronous
transports.
