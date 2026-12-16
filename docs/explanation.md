# About retry behavior

httpx-tenacity retries requests inside the transport, the layer that an HTTP client
hands each request to. Your client and calling code stay unchanged.

## One integration per client

HTTPX and HTTPX2 define separate, incompatible classes, so each has its own
integration, [`httpx_tenacity.httpx`][httpx_tenacity.httpx] and
[`httpx_tenacity.httpx2`][httpx_tenacity.httpx2], each with a synchronous
`TenaciousTransport` and an `AsyncTenaciousTransport`. All four behave the same. The
shared core holds the retry policies and imports no HTTP client, which is why
`tenacity` is the only required dependency
([ADR004](adr/adr004-provide-one-integration-per-http-client.md)).

## What gets retried

The default policy retries the client's own `RequestError`, such as a refused
connection, a DNS failure or a timeout, and responses with status 500 to 599 or 429.
Each transport passes its own client's `RequestError`, because `httpx.RequestError` and
`httpx2.RequestError` are unrelated classes. Every other exception and response goes
straight back to the caller: a 4xx means the request itself is wrong, except 429, which
asks the client to slow down. The transport handles every request the client sends,
including each hop of a redirect.

The policy ignores the HTTP method. A timeout can strike after the server has acted, so
a retried `POST` may arrive twice; handle that in a custom policy or on the server.

With HTTPX2, `client.websocket()` opens a session with an ordinary HTTP upgrade request,
so the transport retries that handshake. Messages after the upgrade bypass the
transport and are not retried. HTTPX has no built-in WebSocket support.

After the last of the five default attempts, a request error is raised again as is,
while a retried status raises tenacity's `RetryError` instead of returning the
response. Catch `RetryError` where you handle exhausted retries; its `last_attempt`
holds the final response.

## How long it waits

The policy builds a [`smart_wait`][httpx_tenacity.wait.smart_wait] strategy. If the
response has a status listed in `status_code` (default 429) and carries the `header`
(default `Retry-After`), the transport waits as long as the server asks, without the
`max_wait_seconds` cap. The header holds seconds or an HTTP-date. A date is measured
from the response's `Date` header, so a wrong client clock does not matter; the client
clock is the fallback when `Date` is missing. A past date means no wait, and an
unreadable value falls back to backoff.

Otherwise the wait is exponential backoff with full jitter: a random pause between
`min_wait_seconds` and a ceiling that doubles with each attempt (1, 2, 4 and 8 seconds
by default) up to `max_wait_seconds`. The randomness keeps many clients that failed
together from coming back together. Each pause is logged at DEBUG level to the
transport's module logger, such as `httpx_tenacity.httpx.tenacious_transport`.

## Policy and transport

A [`RetryPolicy`][httpx_tenacity.RetryPolicy] holds the rules and builds the tenacity
retrying instance; [`SmartRetryPolicy`][httpx_tenacity.SmartRetryPolicy] is the
default. The transport supplies what only it knows: the synchronous or asynchronous
retrying class, its client's request error and its logger. One policy therefore serves
both integrations and cannot be paired with the wrong client
([ADR003](adr/adr003-configure-retries-with-a-retry-policy-protocol.md)).

The transport wraps an inner transport instead of subclassing `HTTPTransport`
([ADR002](adr/adr002-use-composition-over-inheritance.md)), so the inner one can be the
default, a mock or another wrapper. It owns that inner transport and closes it with
itself. Each request runs on its own copy of the retrying instance, so concurrent
requests on one transport do not share retry state.

httpx-tenacity builds on tenacity
([ADR001](adr/adr001-adopt-tenacity-for-retrying.md)) and reimplements none of it. For
full control, pass a `tenacity.Retrying` or `tenacity.AsyncRetrying` instance and an
inner transport to the constructor and skip `create()`. A custom policy is the lighter
option: it replaces the rules and keeps everything `create()` sets up.
