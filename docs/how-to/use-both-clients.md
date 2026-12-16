# How-To Use Both Clients Together?

Install both extras, `httpx-tenacity[httpx,httpx2]`, to use both integrations in one
process. A policy does not depend on the HTTP client, so both integrations can share
one. Transports cannot be shared: an `httpx_tenacity.httpx` transport does not work with
an `httpx2.Client`, and an `httpx_tenacity.httpx2` transport does not work with an
`httpx.Client`.

```python
import httpx
import httpx2
from httpx_tenacity import SmartRetryPolicy
from httpx_tenacity.httpx import TenaciousTransport as HTTPXTransport
from httpx_tenacity.httpx2 import TenaciousTransport as HTTPX2Transport

policy = SmartRetryPolicy(max_attempts=3)

with (
    httpx.Client(transport=HTTPXTransport.create(policy=policy)) as old,
    httpx2.Client(transport=HTTPX2Transport.create(policy=policy)) as new,
):
    first = old.get("https://api.example.com/data")  # an httpx.Response
    second = new.get("https://api.example.com/data")  # an httpx2.Response
```
