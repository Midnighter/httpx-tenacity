# How-To Pass Transport Configuration?

Use this guide to set connection options, such as SSL verification or connection limits,
on the transport that sends the requests.

Additional keyword arguments are passed to the underlying transport of the selected
client. The accepted keywords are described by
[`HTTPXHTTPTransportKeywordArguments`][httpx_tenacity.httpx.HTTPXHTTPTransportKeywordArguments]
and
[`HTTPX2HTTPTransportKeywordArguments`][httpx_tenacity.httpx2.HTTPX2HTTPTransportKeywordArguments].
Types such as `Limits` and `Proxy` must come from the selected client.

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
