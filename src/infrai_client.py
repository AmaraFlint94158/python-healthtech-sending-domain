"""Small typed HTTP client for the two calls used by this example."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


Transport = Callable[[Request], tuple[int, dict[str, str], bytes]]


def _network(request: Request) -> tuple[int, dict[str, str], bytes]:
    try:
        with urlopen(request, timeout=20) as response:
            return response.status, dict(response.headers), response.read()
    except HTTPError as error:
        return error.code, dict(error.headers), error.read()
    except URLError as error:
        raise RuntimeError(f"network request failed: {error.reason}") from error


class InfraiClient:
    base_url = "https://api.infrai.cc/v1"

    def __init__(self, api_key: str | None = None, transport: Transport = _network):
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")
        self.transport = transport

    def request(self, method: str, path: str, *, query: dict[str, str] | None = None,
                body: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        payload = None if body is None else json.dumps(body).encode()
        request = Request(url, data=payload, method=method, headers={
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })
        for attempt in range(4):
            status, headers, raw = self.transport(request)
            envelope = json.loads(raw)
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status == 429 and attempt < 3:
                retry_after = float(headers.get("Retry-After", "0"))
                time.sleep(max(retry_after, 2 ** attempt))
                continue
            if status >= 500:
                raise RuntimeError(f"Infrai transport status {status}")
            return envelope.get("data", {})
        raise RuntimeError("request retry budget exhausted")

    def domain_zone(self, domain: str) -> dict[str, Any]:
        return self.request("GET", "/dns/domain/get", query={"domain": domain})

    def upsert_record(self, record: dict[str, Any]) -> dict[str, Any]:
        return self.request("PUT", "/dns/record/upsert", body=record)

    def verify_domain(self, domain: str) -> dict[str, Any]:
        return self.request("POST", "/email/domain/verify", body={"domain": domain})

    def rotate_dkim(self, domain: str) -> dict[str, Any]:
        # Canonical usage: InfraiClient.rotate_dkim
        return self.request("POST", f"/email/domain/rotate_dkim/{quote(domain, safe='')}")

    def send_email(self, to: str, subject: str, body: str) -> dict[str, Any]:
        return self.request("POST", "/email/send", body={"to": to, "subject": subject, "body": body})
