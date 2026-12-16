# How-To Use Tenacity Directly?

Use this guide to build the transport from your own tenacity `Retrying` instance instead
of a retry policy.

For full control over retry behavior, provide a custom tenacity
`Retrying` instance together with the transport that handles the requests. In that
case, you decide what to retry, so use the `RequestError` of the selected client:
`httpx.RequestError` is not a subclass of `httpx2.RequestError`, and the other way
around.

=== "HTTPX"

    ```python
    import httpx
    from tenacity import Retrying, retry_if_exception_type, stop_after_attempt, wait_fixed
    from httpx_tenacity.httpx import TenaciousTransport

    transport = TenaciousTransport(
        retry=Retrying(
            retry=retry_if_exception_type(httpx.RequestError),
            stop=stop_after_attempt(3),
            wait=wait_fixed(1),
        ),
        transport=httpx.HTTPTransport(),
    )
    client = httpx.Client(transport=transport)
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from tenacity import Retrying, retry_if_exception_type, stop_after_attempt, wait_fixed
    from httpx_tenacity.httpx2 import TenaciousTransport

    transport = TenaciousTransport(
        retry=Retrying(
            retry=retry_if_exception_type(httpx2.RequestError),
            stop=stop_after_attempt(3),
            wait=wait_fixed(1),
        ),
        transport=httpx2.HTTPTransport(),
    )
    client = httpx2.Client(transport=transport)
    ```
