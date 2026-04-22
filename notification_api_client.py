# notification_api_client.py
import json
import uuid
import requests


class ApiClientError(Exception):
    """Raised when an API request fails."""


class NotificationApiClient:
    """Generic client for posting JSON requests to an external notification service."""

    def __init__(
        self,
        base_url: str,
        client_id: str,
        client_secret: str,
        certificate_path: str | None = None,
        verify_ssl: bool = True,
    ) -> None:
        self.base_url = base_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.certificate_path = certificate_path
        self.verify_ssl = verify_ssl

    def post_message(self, request_str: str, access_token: str) -> tuple[requests.Response, str]:
        try:
            request_body = json.loads(request_str)
            request_id = str(uuid.uuid4())

            headers = {
                "X-Client-Id": self.client_id,
                "X-Client-Secret": self.client_secret,
                "Authorization": access_token,
                "X-Request-Id": request_id,
                "Content-Type": "application/json",
                "Accept": "application/json",
            }

            response = requests.post(
                self.base_url,
                data=json.dumps(request_body),
                headers=headers,
                cert=self.certificate_path,
                verify=self.verify_ssl,
                timeout=30,
            )
            response.raise_for_status()
            return response, request_id

        except Exception as exc:
            raise ApiClientError(str(exc)) from exc