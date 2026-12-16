# Make your first retrying request

In this tutorial, we will add automatic retries to an HTTP client and watch them
happen. By the end, you will have a client that survives a server that fails twice
before it answers, and you will have seen each retry in your terminal.

We work offline. Instead of a real server, we use a small stand-in that we control, so
that you see the same output every time you run the code.

## Before you begin

You need Python 3.11 or later and the HTTP client of your choice. Install
httpx-tenacity with the extra that matches your client:

=== "HTTPX"

    ```sh
    pip install 'httpx-tenacity[httpx]'
    ```

=== "HTTPX2"

    ```sh
    pip install 'httpx-tenacity[httpx2]'
    ```

Pick the matching tab in every step below and stay with it. Each code block is a
complete script. Save it in a file, for example `retry.py`, and run it with
`python retry.py`.

## Step 1: Create a retrying client

First, we create a client with a retrying transport. The stand-in server is a
`MockTransport` that answers every request with status 200.

=== "HTTPX"

    ```python
    import httpx
    from httpx_tenacity.httpx import TenaciousTransport


    def stand_in_server(request):
        return httpx.Response(200, request=request)


    transport = TenaciousTransport.create(
        transport=httpx.MockTransport(stand_in_server),
    )

    with httpx.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from httpx_tenacity.httpx2 import TenaciousTransport


    def stand_in_server(request):
        return httpx2.Response(200, request=request)


    transport = TenaciousTransport.create(
        transport=httpx2.MockTransport(stand_in_server),
    )

    with httpx2.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
    ```

You should see:

```text
200
```

The server answered on the first attempt, so nothing was retried. Notice that the
client is a normal one. No other code needs to know about the retry layer.
`TenaciousTransport.create()` wraps the transport that handles the requests, here our
stand-in server, and the `with` statement closes the client when we are done.

## Step 2: Make the server fail

Now we make the stand-in server fail. It answers with status 503, Service Unavailable,
the first two times and with 200 from then on. It also counts how often it was asked.

We also pass a retry policy that shortens the waits between attempts to a few
hundredths of a second, so that the lesson runs quickly.

=== "HTTPX"

    ```python
    import httpx
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx import TenaciousTransport

    calls = []


    def stand_in_server(request):
        calls.append(request)
        status = 503 if len(calls) <= 2 else 200
        return httpx.Response(status, request=request)


    policy = SmartRetryPolicy(min_wait_seconds=0.01, max_wait_seconds=0.05)
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx.MockTransport(stand_in_server),
    )

    with httpx.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
        print(f"The server answered {len(calls)} times")
    ```

=== "HTTPX2"

    ```python
    import httpx2
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx2 import TenaciousTransport

    calls = []


    def stand_in_server(request):
        calls.append(request)
        status = 503 if len(calls) <= 2 else 200
        return httpx2.Response(status, request=request)


    policy = SmartRetryPolicy(min_wait_seconds=0.01, max_wait_seconds=0.05)
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx2.MockTransport(stand_in_server),
    )

    with httpx2.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
        print(f"The server answered {len(calls)} times")
    ```

You should see:

```text
200
The server answered 3 times
```

Notice what happened. We asked once, and the server failed twice, but our code got a
200 response. The transport retried the request twice behind the scenes. The default
[`SmartRetryPolicy`][httpx_tenacity.SmartRetryPolicy] retries server errors (HTTP 5xx)
and 429 Too Many Requests responses.

## Step 3: Watch the retries

The transport logs each retry at DEBUG level. We switch on debug logging to see them.
The script is the one from the previous step with two more lines at the top.

=== "HTTPX"

    ```python
    import logging

    import httpx
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx import TenaciousTransport

    logging.basicConfig(level=logging.DEBUG)

    calls = []


    def stand_in_server(request):
        calls.append(request)
        status = 503 if len(calls) <= 2 else 200
        return httpx.Response(status, request=request)


    policy = SmartRetryPolicy(min_wait_seconds=0.01, max_wait_seconds=0.05)
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx.MockTransport(stand_in_server),
    )

    with httpx.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
        print(f"The server answered {len(calls)} times")
    ```

=== "HTTPX2"

    ```python
    import logging

    import httpx2
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx2 import TenaciousTransport

    logging.basicConfig(level=logging.DEBUG)

    calls = []


    def stand_in_server(request):
        calls.append(request)
        status = 503 if len(calls) <= 2 else 200
        return httpx2.Response(status, request=request)


    policy = SmartRetryPolicy(min_wait_seconds=0.01, max_wait_seconds=0.05)
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx2.MockTransport(stand_in_server),
    )

    with httpx2.Client(transport=transport) as client:
        response = client.get("https://api.example.com/data")
        print(response.status_code)
        print(f"The server answered {len(calls)} times")
    ```

You should see something like this. The waits differ from run to run because the
backoff is random:

=== "HTTPX"

    ```text
    DEBUG:httpx_tenacity.httpx.tenacious_transport:Retrying httpx._transports.mock.MockTransport.handle_request in 0.0433 seconds as it returned <Response [503 Service Unavailable]>.
    DEBUG:httpx_tenacity.httpx.tenacious_transport:Retrying httpx._transports.mock.MockTransport.handle_request in 0.0495 seconds as it returned <Response [503 Service Unavailable]>.
    INFO:httpx:HTTP Request: GET https://api.example.com/data "HTTP/1.1 200 OK"
    200
    The server answered 3 times
    ```

=== "HTTPX2"

    ```text
    DEBUG:httpx_tenacity.httpx2.tenacious_transport:Retrying httpx2._transports.mock.MockTransport.handle_request in 0.0154 seconds as it returned <Response [503 Service Unavailable]>.
    DEBUG:httpx_tenacity.httpx2.tenacious_transport:Retrying httpx2._transports.mock.MockTransport.handle_request in 0.0262 seconds as it returned <Response [503 Service Unavailable]>.
    INFO:httpx2:HTTP Request: GET https://api.example.com/data "HTTP/1.1 200 OK"
    200
    The server answered 3 times
    ```

Notice the two `Retrying` lines. Each one names the call that is retried, here the
`handle_request` method of our stand-in server, says that a response with status 503
came back, and says how long the transport waits before it asks again. The `INFO` line
comes from the HTTP client itself and appears only once, after the request finally
succeeded.

## Step 4: Run out of attempts

The transport does not retry forever. By default, the policy makes five attempts. We
now lower this to two with `max_attempts=2` and point the client at a server that
never recovers.

=== "HTTPX"

    ```python
    import logging

    import httpx
    import tenacity
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx import TenaciousTransport

    logging.basicConfig(level=logging.DEBUG)


    def broken_server(request):
        return httpx.Response(503, request=request)


    policy = SmartRetryPolicy(
        max_attempts=2,
        min_wait_seconds=0.01,
        max_wait_seconds=0.05,
    )
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx.MockTransport(broken_server),
    )

    with httpx.Client(transport=transport) as client:
        try:
            client.get("https://api.example.com/data")
        except tenacity.RetryError:
            print("All retry attempts exhausted")
    ```

=== "HTTPX2"

    ```python
    import logging

    import httpx2
    import tenacity
    from httpx_tenacity import SmartRetryPolicy
    from httpx_tenacity.httpx2 import TenaciousTransport

    logging.basicConfig(level=logging.DEBUG)


    def broken_server(request):
        return httpx2.Response(503, request=request)


    policy = SmartRetryPolicy(
        max_attempts=2,
        min_wait_seconds=0.01,
        max_wait_seconds=0.05,
    )
    transport = TenaciousTransport.create(
        policy=policy,
        transport=httpx2.MockTransport(broken_server),
    )

    with httpx2.Client(transport=transport) as client:
        try:
            client.get("https://api.example.com/data")
        except tenacity.RetryError:
            print("All retry attempts exhausted")
    ```

You should see something like:

=== "HTTPX"

    ```text
    DEBUG:httpx_tenacity.httpx.tenacious_transport:Retrying httpx._transports.mock.MockTransport.handle_request in 0.0318 seconds as it returned <Response [503 Service Unavailable]>.
    All retry attempts exhausted
    ```

=== "HTTPX2"

    ```text
    DEBUG:httpx_tenacity.httpx2.tenacious_transport:Retrying httpx2._transports.mock.MockTransport.handle_request in 0.0245 seconds as it returned <Response [503 Service Unavailable]>.
    All retry attempts exhausted
    ```

Notice that there is only one `Retrying` line this time. The second attempt was the
last one, so the transport had nothing left to wait for. Instead, tenacity raised
`RetryError` to tell your code that the request could not be completed.

## What you've built

You created a client that retries a failing server on its own, and you saw both
endings: the request that succeeded after two retries and the one that gave up. The
retry layer stays out of your way. You use the client exactly as you would use one
without httpx-tenacity.

## Next steps

-   [How to configure retry behavior](how-to/configure-retries.md): change the number
    of attempts and the backoff.
-   [How to monitor retries](how-to/monitor-retries.md): follow the retries in your own
    logs.
-   [How to retry concurrent requests](how-to/retry-concurrent-requests.md): use the
    asynchronous transport.
-   [About retry behavior](explanation.md): understand what triggers a retry and why
    the transports work the way they do.
-   [API reference](api.md): look up every class and parameter.
