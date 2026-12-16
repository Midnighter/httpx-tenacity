# How-To Retry Concurrent Requests?

The asynchronous transport takes the same policy and transport options as the
synchronous one. One transport instance can retry many concurrent requests, because each
request gets its own retry state:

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
