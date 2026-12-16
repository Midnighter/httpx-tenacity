# How-To Migrate from Versions Before 0.3?

Use this guide to update code that uses a version before 0.3.

The transports moved out of the package root and `httpx` is no longer a required
dependency. Install `httpx-tenacity[httpx]` instead of `httpx-tenacity` and change your
imports. `RetryPolicy`, `SmartRetryPolicy`, and `RetryingT` keep their import paths.

```diff
-from httpx_tenacity import TenaciousTransport
+from httpx_tenacity.httpx import TenaciousTransport
```

The same applies to `AsyncTenaciousTransport` and
`HTTPXHTTPTransportKeywordArguments`. For HTTPX2, import them from
`httpx_tenacity.httpx2` instead.

Additionally, `create()` takes a `policy` instead of the `max_attempts`, `multiplier`,
`max_wait_seconds`, `min_wait_seconds`, and `exponent_base` arguments.

```diff
-transport = TenaciousTransport.create(max_attempts=3)
+transport = TenaciousTransport.create(policy=SmartRetryPolicy(max_attempts=3))
```
