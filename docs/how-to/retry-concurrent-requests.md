# How-To Retry Concurrent Requests?

Use this guide to retry many requests at once with the asynchronous transport.

The asynchronous transport takes the same policy and transport configuration as the
synchronous one. Retrying also works with concurrent requests over the same transport
instance.

=== "HTTPX"

    ```python
    import anyio
    import httpx
    from httpx_tenacity.httpx import AsyncTenaciousTransport


    async def main():
        async with (
            httpx.AsyncClient(transport=AsyncTenaciousTransport.create()) as client,
            anyio.create_task_group() as tg,
        ):
            tg.start_soon(client.get, "https://api.example.com/data")
            tg.start_soon(client.post, "https://api.example.com/data")


    anyio.run(main)
    ```

=== "HTTPX2"

    ```python
    import anyio
    import httpx2
    from httpx_tenacity.httpx2 import AsyncTenaciousTransport


    async def main():
        async with (
            httpx2.AsyncClient(transport=AsyncTenaciousTransport.create()) as client,
            anyio.create_task_group() as tg,
        ):
            tg.start_soon(client.get, "https://api.example.com/data")
            tg.start_soon(client.post, "https://api.example.com/data")


    anyio.run(main)
    ```
