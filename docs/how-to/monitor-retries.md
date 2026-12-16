# How-To Monitor Retries?

Use this guide to see when the transports retry a request.

Retries are logged at DEBUG level. Enable debug logging to see retry activity:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

The transports log to loggers named after their modules, for example
`httpx_tenacity.httpx.tenacious_transport` and
`httpx_tenacity.httpx2.tenacious_transport`.
