# About retry behavior

httpx-tenacity adds retries to an HTTP client by wrapping one of its transports. Knowing
what the wrapper retries and how long it waits helps you judge whether the defaults suit
your service.

## Retries live in the transport

An HTTP client hands each request to a transport, which sends it and returns a
response. httpx-tenacity provides a transport that sits in front of another one and
sends the request again when the first attempt fails in a way that is worth retrying.
The client and your calling code stay unchanged.

HTTPX and HTTPX2 define separate classes for requests, responses, transports and
errors, and the two clients do not interoperate. For that reason each client has its
own integration, [`httpx_tenacity.httpx`][httpx_tenacity.httpx] or
[`httpx_tenacity.httpx2`][httpx_tenacity.httpx2], and each integration has a
synchronous and an asynchronous transport:

-   [`TenaciousTransport`][httpx_tenacity.httpx.TenaciousTransport] for
    `httpx.Client`
-   [`AsyncTenaciousTransport`][httpx_tenacity.httpx.AsyncTenaciousTransport] for
    `httpx.AsyncClient`
-   [`TenaciousTransport`][httpx_tenacity.httpx2.TenaciousTransport] for
    `httpx2.Client`
-   [`AsyncTenaciousTransport`][httpx_tenacity.httpx2.AsyncTenaciousTransport] for
    `httpx2.AsyncClient`

The four behave the same way. Choose the integration for the client you use and the
transport for whether your code is synchronous or asynchronous. Only the core, which
holds the retry policies, is shared. It imports no HTTP client, which is why
`tenacity` is the only required dependency.
[ADR004](adr/adr004-provide-one-integration-per-http-client.md) records why the
library is split this way.

## What triggers a retry

The default policy retries when the client raises its request error or when the server
answers with a status that signals a temporary problem. For request errors, each
transport passes its own client's `RequestError` to the policy, so `httpx.RequestError`
triggers retries in the HTTPX transports and `httpx2.RequestError` in the HTTPX2
transports. The two are unrelated classes, and a transport does not retry the other
client's error. The error covers failures such as refused connections, DNS failures and
timeouts. Any other exception passes through at once.

For responses, the policy retries status codes from 500 to 599 and 429 (Too Many
Requests), and returns every other response to the caller at once, including redirects
and client errors such as 404. A 4xx status means the request itself is wrong, so
sending it again would get the same answer. 429 is the exception: the request is fine,
but the server wants the client to slow down.

The policy does not look at the HTTP method. A read timeout can happen after the
server has started to act on a request, so a retried `POST` may reach the server more
than once. If that matters for your service, decide it in a custom policy or in the
service's own idempotency handling.

Because the transport sits below the client, it handles every request the client
sends, including each hop of a redirect chain.

## WebSockets retry their opening handshake

HTTPX2 can also open WebSocket sessions with `client.websocket()`. A WebSocket starts
as an ordinary HTTP request that asks the server to upgrade the connection, and that
request goes through the client's transport like any other. The retrying transport
therefore retries the opening handshake: when the server answers with 503 or the
connection fails, the transport tries again, and the session opens once the server
accepts the upgrade.

After the upgrade, messages travel over the open connection and no longer pass through
the transport. A message that fails or a connection that drops during the session is
not retried; reconnecting is up to your code. HTTPX itself has no built-in WebSocket
support.

## What happens when the attempts run out

By default a request gets five attempts in total. When the last attempt fails, the
caller sees one of two outcomes:

-   After a request error, the transport raises that last error again, so your
    existing error handling for `RequestError` keeps working.
-   After a retried status code, the transport raises tenacity's `RetryError`
    instead of returning the final response. The response is still available from the
    error's `last_attempt`.

The second outcome is easy to miss, because the request fails with an exception even
though the server did answer. Catch `tenacity.RetryError` where you need to handle
exhausted retries.

## How the wait is chosen

The policy builds a [`smart_wait`][httpx_tenacity.wait.smart_wait] strategy, which
chooses between two sources for the pause before the next attempt.

When the response has a status code listed in the policy's `status_code` and carries the
header named by its `header`, the header decides. By default `status_code` is 429 only
and `header` is `Retry-After`. The server knows when it will be ready, so the transport
follows the header, and `max_wait_seconds` does not cap it: when the server asks for an
hour, the transport waits an hour. Add more codes to `status_code`, for example
`(429, 503)`, when your service also sends the header with other statuses; under the
defaults, a 503 with a `Retry-After` header falls back to backoff.

The header holds either a number of seconds or an HTTP-date. The transport measures a
date from the response's `Date` header, so both timestamps come from the server's clock
and a wrong clock on the client does not change the wait. It uses its own clock only
when `Date` is missing or invalid. A date in the past means no wait, and a value that is
neither a number nor a date falls back to backoff.

In every other case, including request errors, the wait uses random exponential backoff.
The window for the pause grows with each attempt, from `multiplier` times
`exponent_base` to the power of the attempt number minus one, up to `max_wait_seconds`.
With the defaults that is 1, 2, 4 and 8 seconds for the first four retries. The actual
pause is a random point between `min_wait_seconds` and the top of that window. When many
clients fail at the same moment, for example because a server restarted, fixed delays
would bring them all back together and overload the server again; random delays spread
them out. This method is called exponential backoff with full jitter.

Each pause is logged at DEBUG level to the transport's own logger, named after its
module, such as `httpx_tenacity.httpx.tenacious_transport`, so the retries of the two
clients appear under different names.

## The retry policy decides, the transport applies

The transport does not hold retry rules itself. A
[`RetryPolicy`][httpx_tenacity.RetryPolicy] builds the tenacity retrying instance, and
the `policy` argument of `create()` selects it. Without one, `create()` uses
[`SmartRetryPolicy`][httpx_tenacity.SmartRetryPolicy], which holds the settings
described above: the number of attempts, the backoff parameters, and the `status_code`
and `header` that let a response set the wait.

The transport calls the policy with what it knows and you should not have to supply: the
retrying class for its mode (synchronous or asynchronous), its client's request error
and its logger. That is why one policy object configures the transports of both
integrations and cannot be paired with the wrong client.
[ADR003](adr/adr003-configure-retries-with-a-retry-policy-protocol.md) records the
alternatives that were considered.

## Why the transport wraps another transport

Each transport subclasses only its client's abstract base transport and holds an
inner transport that sends the requests. It does not subclass the client's
`HTTPTransport`. Retrying is therefore independent of how a request is sent: the inner
transport can be the default one, a mock transport in tests, or another wrapper such
as a cache, and you can stack the wrappers in the order you need.
[ADR002](adr/adr002-use-composition-over-inheritance.md) records the trade-offs.

When you do not pass an inner transport to `create()`, it builds the client's
`HTTPTransport` from the extra keyword arguments. The retrying transport owns its
inner transport, including one you pass in. Entering, exiting or closing the
retrying transport does the same to the inner one, which is how a client treats its
transport.

Every request runs on its own copy of the retrying instance. Attempt counts and
the timing of the next attempt belong to that one request, so requests that share a
transport, from several threads or concurrent tasks, do not affect each other's
retries.

## Relationship to tenacity

httpx-tenacity is a thin adapter between the transport interface of an HTTP client
and the retry primitives of tenacity. It does not reimplement stop conditions, wait
strategies or logging hooks. [ADR001](adr/adr001-adopt-tenacity-for-retrying.md)
explains why the library builds on tenacity.

A transport's constructor takes a ready-made `tenacity.Retrying` or
`tenacity.AsyncRetrying` instance and an inner transport, so you can bypass `create()`
and the policy and use everything tenacity offers. A custom policy changes less: it
keeps `create()` and the retrying class, request error and logger that the transport
supplies, and replaces only the rules.