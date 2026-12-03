"""Generate sample successes, failures, and slow requests. No pip install needed."""

from urllib.error import HTTPError
from urllib.request import urlopen
from collections import Counter

routes = ["/ok", "/ok", "/ok", "/error", "/slow", "/missing"]
counts = Counter()
for _ in range(5):
    for route in routes:
        try:
            with urlopen("http://127.0.0.1:8000" + route, timeout=5) as response:
                counts[response.status] += 1
        except HTTPError as exc:
            counts[exc.code] += 1

print("Generated 30 requests. HTTP status counts:", dict(sorted(counts.items())))
