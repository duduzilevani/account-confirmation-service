#request_source
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class RequestItem:
    item_id: str
    status: str
    payload: dict[str, Any]


class RequestSource:
    """
    Generic request source abstraction.

    In a real implementation, this could read from:
    - SharePoint
    - a database
    - an API
    - a queue
    """

    def __init__(self, use_mock_data: bool = False) -> None:
        self.use_mock_data = use_mock_data
        self._items: list[dict[str, Any]] = []

        if self.use_mock_data:
            self._items = [
                {
                    "id": "1",
                    "status": "Pending",
                    "account_number": "123456789",
                    "consultant_name": "Jane Doe",
                    "consultant_email": "consultant@example.com",
                    "customer_email": "customer@example.com",
                    "reference_number": "REF-001",
                    "application_id": "APP-001",
                }
            ]

    def authenticate(self) -> None:
        """
        Placeholder authentication step.
        Keep this method if you want to demonstrate adapter structure.
        """
        if self.use_mock_data:
            return

    def get_pending_items(self) -> list[dict[str, Any]]:
        """Return items that are not yet processed."""
        self.authenticate()

        if self.use_mock_data:
            return [item for item in self._items if item.get("status") != "Processed"]

        return []

    def update_item_status(
        self,
        item_id: str,
        status: str,
        error_message: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        record_uuid: str | None = None,
        run_status: str | None = None,
    ) -> None:
        """Update the status of an item in the source system."""
        self.authenticate()

        if self.use_mock_data:
            for item in self._items:
                if item.get("id") == item_id:
                    item["status"] = status
                    item["start_time"] = start_time or datetime.now().isoformat()
                    item["end_time"] = end_time or datetime.now().isoformat()
                    item["record_uuid"] = record_uuid
                    item["run_status"] = run_status or status
                    item["error_message"] = error_message
                    break

    @staticmethod
    def get_field(item: dict[str, Any], name: str) -> Any:
        """Safely retrieve a field from a generic item dictionary."""
        return item.get(name)