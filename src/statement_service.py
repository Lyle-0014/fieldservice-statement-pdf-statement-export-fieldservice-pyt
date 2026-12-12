"""Field-service statement export with a small, typed Infrai client."""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    """A business response or transport failure from Infrai."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class WorkOrder:
    work_order_id: str
    service_date: str
    description: str
    amount_usd: float
    dispatch_status: str
    technician_follow_up: str
    photo_count: int


@dataclass(frozen=True)
class AccountStatement:
    account_id: str
    period: str
    work_orders: list[WorkOrder]
    metered_units: float


class InfraiClient:
    """Plain REST client for the two capabilities used by this service."""

    def __init__(self, key: str, base_url: str = "https://api.infrai.cc") -> None:
        self.key = key
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None,
                query: dict[str, str] | None = None) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        body = json.dumps(payload).encode() if payload is not None else None
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(3):
            request = Request(url, data=body, headers=headers, method=method)
            try:
                with urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read()
                    retry_after = response.headers.get("Retry-After")
            except HTTPError as exc:
                status = exc.code
                raw = exc.read()
                retry_after = exc.headers.get("Retry-After")
            except URLError as exc:
                raise InfraiError("TRANSPORT_ERROR", str(exc.reason), 0) from exc

            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                code = str(error.get("code", "REQUEST_REJECTED"))
                if status == 429 and attempt < 2:
                    delay = float(retry_after) if retry_after else 2 ** attempt
                    time.sleep(delay)
                    continue
                raise InfraiError(code, error, status)
            if status >= 500:
                raise InfraiError("UPSTREAM_RESPONSE", envelope, status)
            return envelope
        raise InfraiError("REQUEST_REJECTED", "retry budget exhausted", 429)

    def generate_pdf(self, statement: AccountStatement) -> dict[str, Any]:
        html_rows = "".join(
            f"<tr><td>{item.work_order_id}</td><td>{item.service_date}</td>"
            f"<td>{item.description}</td><td>${item.amount_usd:.2f}</td>"
            f"<td>{item.dispatch_status}</td><td>{item.technician_follow_up}</td>"
            f"<td>{item.photo_count}</td></tr>"
            for item in statement.work_orders
        )
        html = (
            f"<h1>Account statement {statement.account_id}</h1>"
            f"<p>Period: {statement.period}</p>"
            "<table><tr><th>Work order</th><th>Date</th><th>Service</th>"
            "<th>Amount</th><th>Dispatch</th><th>Follow-up</th><th>Photos</th></tr>"
            f"{html_rows}</table><p>Metered units: {statement.metered_units:.2f}</p>"
        )
        return self.request("POST", "/v1/pdf/generate", {
            "html": html,
            "page_size": "A4",
            "orientation": "portrait",
            "store": True,
        })

    def usage_timeseries(self, account_id: str, period: str) -> dict[str, Any]:
        return self.request("GET", "/v1/account/usage/timeseries",
                            query={"account_id": account_id, "period": period})


def eligible_orders(orders: list[WorkOrder]) -> list[WorkOrder]:
    """Only dispatched work with technician follow-up enters the statement."""
    return [order for order in orders if order.dispatch_status == "dispatched" and order.technician_follow_up]


def load_client() -> InfraiClient:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    return InfraiClient(key)


def export_statement(account_id: str, period: str, orders: list[WorkOrder], client: InfraiClient) -> dict[str, Any]:
    usage = client.usage_timeseries(account_id, period)
    data = usage.get("data") or {}
    units = float(data.get("metered_units", 0))
    statement = AccountStatement(account_id, period, eligible_orders(orders), units)
    result = client.generate_pdf(statement)
    return {"statement": asdict(statement), "pdf": result.get("data")}
