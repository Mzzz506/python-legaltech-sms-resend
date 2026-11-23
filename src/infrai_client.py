import json
import os
import time
from dataclasses import dataclass
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass
class InfraiError(Exception):
    code: str
    detail: Mapping[str, Any]
    status: int

    def __str__(self) -> str:
        return f"{self.code} (HTTP {self.status})"


class InfraiSmsClient:
    def __init__(self, key: str | None = None, opener=urlopen) -> None:
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.opener = opener
        self.base_url = "https://api.infrai.cc"

    def _request(self, method: str, path: str) -> Mapping[str, Any]:
        for attempt in range(3):
            request = Request(
                self.base_url + path,
                method=method,
                headers={"Authorization": f"Bearer {self.key}"},
            )
            try:
                with self.opener(request) as response:
                    status = response.status
                    headers = response.headers
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                headers = error.headers
                envelope = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error

            if not envelope.get("ok"):
                detail = envelope.get("error") or {}
                if status == 429 and attempt < 2:
                    retry_after = headers.get("Retry-After") if headers else None
                    delay = float(retry_after) if retry_after else 2**attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(str(detail.get("code", "REQUEST_REJECTED")), detail, status)
            return envelope.get("data", {})
        raise RuntimeError("request retry limit reached")

    def resend(self, message_id: str) -> Mapping[str, Any]:
        return self._request("POST", f"/v1/sms/resend/{message_id}")

    def events(self, message_id: str) -> Mapping[str, Any]:
        return self._request("GET", f"/v1/sms/events/{message_id}")
