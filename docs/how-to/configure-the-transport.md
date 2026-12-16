# How-To Pass Transport Configuration?

To set connection options such as SSL verification or connection limits, pass them to
`create()` as keyword arguments. The transport hands them to the `HTTPTransport` of its
client. The accepted keywords are listed in
[`HTTPXHTTPTransportKeywordArguments`][httpx_tenacity.httpx.HTTPXHTTPTransportKeywordArguments]
and
[`HTTPX2HTTPTransportKeywordArguments`][httpx_tenacity.httpx2.HTTPX2HTTPTransportKeywordArguments].
Types such as `Limits` and `Proxy` must come from the same client.

=== "HTTPX"

    ```python
    import httpx
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx import TenaciousTransport

    transport = TenaciousTransport.create(
        policy=SmartRetryPolicy(max_attempts=5),
        verify=False,  # Disable SSL verification
        limits=httpx.Limits(max_connections=10),
    )
    client = httpx.Client(transport=transport)
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx2 import TenaciousTransport

    transport = TenaciousTransport.create(
        policy=SmartRetryPolicy(max_attempts=5),
        verify=False,  # Disable SSL verification
        limits=httpx2.Limits(max_connections=10),
    )
    client = httpx2.Client(transport=transport)
    ```
