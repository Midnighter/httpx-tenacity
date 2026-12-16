# How-To Monitor Retries?

The transports log each retry at DEBUG level. Enable debug logging to see them:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

The transports log to loggers named after their modules, for example
`httpx_tenacity.httpx.tenacious_transport` and
`httpx_tenacity.httpx2.tenacious_transport`.
