# How-To Write a Retry Policy?

Use this guide to replace the default retry behavior with your own policy.

Any object with a `create()` method that matches the
[`RetryPolicy`][httpx_tenacity.RetryPolicy] protocol can replace the default
policy. The transport calls it with the tenacity retrying class it needs, its
HTTP client's request error, and its logger. Because the transport passes its own
client's `RequestError`, one policy serves the transports of both clients:

=== "HTTPX"

    ```python
    import logging

    import tenacity
    from httpx_tenacity import RetryingT
    from httpx_tenacity.httpx import TenaciousTransport


    class FixedRetryPolicy:
        def create(
            self,
            retrying_class: type[RetryingT],
            *,
            request_error: type[Exception],
            logger: logging.Logger,
        ) -> RetryingT:
            return retrying_class(
                retry=tenacity.retry_if_exception_type(request_error),
                stop=tenacity.stop_after_attempt(3),
                wait=tenacity.wait_fixed(1),
                before_sleep=tenacity.before_sleep_log(logger, logging.DEBUG),
                reraise=True,
            )


    transport = TenaciousTransport.create(policy=FixedRetryPolicy())
    ```

=== "HTTPX2"

    ```python
    import logging

    import tenacity
    from httpx_tenacity import RetryingT
    from httpx_tenacity.httpx2 import TenaciousTransport


    class FixedRetryPolicy:
        def create(
            self,
            retrying_class: type[RetryingT],
            *,
            request_error: type[Exception],
            logger: logging.Logger,
        ) -> RetryingT:
            return retrying_class(
                retry=tenacity.retry_if_exception_type(request_error),
                stop=tenacity.stop_after_attempt(3),
                wait=tenacity.wait_fixed(1),
                before_sleep=tenacity.before_sleep_log(logger, logging.DEBUG),
                reraise=True,
            )


    transport = TenaciousTransport.create(policy=FixedRetryPolicy())
    ```
