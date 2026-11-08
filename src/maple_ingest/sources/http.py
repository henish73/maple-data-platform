from __future__ import annotations

import time

import httpx

UA = "maple-data-platform/0.1 (portfolio project; open-data client)"


def get(url: str, *, params: dict | None = None, retries: int = 3, timeout: float = 120.0):
    last: Exception | None = None
    for attempt in range(retries):
        try:
            r = httpx.get(
                url, params=params, timeout=timeout, headers={"User-Agent": UA},
                follow_redirects=True,
            )
            r.raise_for_status()
            return r
        except httpx.HTTPError as exc:
            last = exc
            time.sleep(2**attempt)
    raise RuntimeError(f"GET {url} failed after {retries} attempts: {last}")
