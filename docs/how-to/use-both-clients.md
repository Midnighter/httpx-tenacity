# How-To Use Both Clients Together?

Use this guide to run the HTTPX and the HTTPX2 integration in the same process.

You can install both extras, `httpx-tenacity[httpx,httpx2]`, and use both integrations
in the same process. The policy is independent of the HTTP client, so you may even share
one policy between them. The HTTP objects, however, are **not interchangeable**: an
`httpx_tenacity.httpx` transport cannot be used with an `httpx2.Client`, and an
`httpx_tenacity.httpx2` transport cannot be used with an `httpx.Client`.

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
