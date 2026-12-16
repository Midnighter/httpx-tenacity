# How-To Use Tenacity Directly?

For full control, skip `create()` and the policy, and pass your own tenacity `Retrying`
instance to the transport's constructor together with the transport that sends the
requests. You then decide what to retry, so use the `RequestError` of your client:
`httpx.RequestError` and `httpx2.RequestError` are unrelated classes.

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
