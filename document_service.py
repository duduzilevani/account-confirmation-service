# document_service.py
import logging
from io import BytesIO
from pathlib import Path

import lxml.etree as ET


class DocumentServiceError(Exception):
    """Raised when document generation request preparation fails."""


class DocumentService:
    def __init__(self, endpoint: str, timeout: int, template_dir: str) -> None:
        self.endpoint = endpoint
        self.timeout = timeout
        self.template_dir = Path(template_dir)

    def get_endpoint(self) -> str:
        return self.endpoint

    def get_timeout(self) -> int:
        return self.timeout

    def prepare_request(
        self,
        encoded_input_data: str,
        template_filename: str = "document_request.xml",
        encoding: str = "utf-8",
    ) -> tuple[str, dict[str, str]]:
        values_map = {
            "design_name": "...",
            "output_type": "PDF",
            "output_name": "confirmation.pdf",
            "publish_directory": "/tmp",
            "message_id": "12345",
            "username": "service-user",
            "input_data": encoded_input_data,
        }

        try:
            template = self.replace_values_in_template(values_map, template_filename)
            template = template.replace("\n", "").replace("\r", "")
            soap_request = template.encode(encoding).decode(encoding)
            headers = {"Content-Type": f"text/xml; charset={encoding}"}
            return soap_request, headers
        except Exception as exc:
            raise DocumentServiceError(str(exc)) from exc

    def handle_response(self, response) -> str | None:
        try:
            tree = ET.parse(BytesIO(response.content))
            root = tree.getroot()

            namespaces = {
                "soapenv": "http://schemas.xmlsoap.org/soap/envelope/",
                "ns": "http://example.com/document-service",
            }

            error_code = root.xpath("//ns:ErrorCode/text()", namespaces=namespaces)
            return error_code[0] if error_code else None

        except (ET.XMLSyntaxError, IndexError, TypeError) as exc:
            logging.warning("Could not parse document service response: %s", exc)
            return None

    def replace_values_in_template(
        self,
        values_map: dict[str, str],
        template_filename: str,
    ) -> str:
        template_path = self.template_dir / template_filename

        try:
            with open(template_path, "r", encoding="utf-8") as file:
                template_content = file.read()

            for key, value in values_map.items():
                placeholder = "${" + key + "}"
                template_content = template_content.replace(placeholder, value or "")

            return template_content

        except FileNotFoundError as exc:
            raise RuntimeError(f"Template file not found: {template_filename}") from exc
        except Exception as exc:
            raise RuntimeError(f"Error while replacing template values: {exc}") from exc