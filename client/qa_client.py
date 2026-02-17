from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

import httpx


@dataclass
class QAClient:
    base_url: str

    def health(self) -> Dict[str, Any]:
        return self._get("/health")

    def list_tickets(self) -> Dict[str, Any]:
        return self._get("/tickets")

    def get_ticket(self, ticket_id: str) -> Dict[str, Any]:
        return self._get(f"/tickets/{ticket_id}")

    def create_ticket(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._post("/tickets", payload)

    def get_classification(self, ticket_id: str) -> Dict[str, Any]:
        return self._get(f"/tickets/{ticket_id}/classification")

    def get_duplicates(self, ticket_id: str) -> Dict[str, Any]:
        return self._get(f"/tickets/{ticket_id}/duplicates")

    def get_response(self, ticket_id: str) -> Dict[str, Any]:
        return self._get(f"/tickets/{ticket_id}/response")

    def index_historical(self, payload: list[dict]) -> Dict[str, Any]:
        return self._post("/workflow/index-historical", payload)

    def _get(self, path: str) -> Dict[str, Any]:
        with httpx.Client(timeout=20.0) as client:
            resp = client.get(f"{self.base_url}{path}")
            self._raise_friendly_error(resp)
            return resp.json()

    def _post(self, path: str, payload: Dict[str, Any] | list[dict]) -> Dict[str, Any]:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(f"{self.base_url}{path}", json=payload)
            self._raise_friendly_error(resp)
            return resp.json()

    def _raise_friendly_error(self, response: httpx.Response) -> None:
        if response.status_code < 400:
            return

        detail = ""
        try:
            body = response.json()
            detail = str(body.get("detail", "")).strip()
        except Exception:
            detail = ""

        if response.status_code == 404:
            lowered = detail.lower()
            if "ticket" in lowered:
                raise ValueError("Ticket not found")
            raise ValueError("Resource not found")

        if detail:
            raise ValueError(detail)

        raise ValueError(f"Request failed with status {response.status_code}")
