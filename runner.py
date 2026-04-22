# runner.py
import base64
import logging
import os
import re
import tempfile
from datetime import datetime
from xml.etree import ElementTree as ET

import requests
from PyPDF2 import PdfReader, PdfWriter

from document_payload_builder import AccountConfirmationData, DocumentPayloadBuilder
from document_service import DocumentService
from email_client import EmailClient
from request_processor import process_initial_data


class ConfirmationRunner:
    def __init__(
        self,
        request_source,
        email_client: EmailClient,
        document_service: DocumentService,
        payload_builder: DocumentPayloadBuilder,
        account_api_url: str,
        api_client_id: str,
        api_client_secret: str,
        access_token: str,
        sender_email: str,
        support_email: str,
        opened_date_lookup_func,
    ) -> None:
        self.request_source = request_source
        self.email_client = email_client
        self.document_service = document_service
        self.payload_builder = payload_builder
        self.account_api_url = account_api_url
        self.api_client_id = api_client_id
        self.api_client_secret = api_client_secret
        self.access_token = access_token
        self.sender_email = sender_email
        self.support_email = support_email
        self.opened_date_lookup_func = opened_date_lookup_func
        self.logger = logging.getLogger(__name__)

    def extract_document_data(self, soap_response: str) -> str:
        namespaces = {
            "soap": "http://schemas.xmlsoap.org/soap/envelope/",
            "doc": "http://example.com/document-service",
            "rt": "http://example.com/document-types",
        }

        root = ET.fromstring(soap_response)
        data_element = root.find(".//rt:Data", namespaces)

        if data_element is None or not data_element.text:
            raise ValueError("Document data not found in SOAP response")

        return data_element.text

    def generate_password_protected_pdf(self, base64_data: str, password: str, output_name: str) -> str:
        raw_pdf_path = os.path.join(tempfile.gettempdir(), f"raw_{output_name}")
        protected_pdf_path = os.path.join(tempfile.gettempdir(), output_name)

        os.makedirs(os.path.dirname(raw_pdf_path), exist_ok=True)

        clean_data = re.sub(r"\s+", "", base64_data)
        with open(raw_pdf_path, "wb") as file_handle:
            file_handle.write(base64.b64decode(clean_data))

        reader = PdfReader(raw_pdf_path)
        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        writer.encrypt(password)

        with open(protected_pdf_path, "wb") as file_handle:
            writer.write(file_handle)

        return protected_pdf_path

    def generate_document(self, record) -> str:
        input_data = AccountConfirmationData(
            customer_name=record.customer_name or "",
            account_number=record.account_number or "",
            account_type=record.account_type or "",
            branch_name=record.branch_name or "",
            branch_code=record.branch_code or "",
            opened_date=record.opened_date or "",
            consultant_name=record.consultant_name or "",
        )

        encoded_string = self.payload_builder.get_encoded_string(input_data)

        soap_request, headers = self.document_service.prepare_request(
            encoded_input_data=encoded_string,
            design_name="account-confirmation",
            output_type="PDF",
            message_id="sample-message-id",
            username="service-user",
        )

        response = requests.post(
            self.document_service.get_endpoint(),
            data=soap_request,
            headers=headers,
            verify=False,
            timeout=self.document_service.get_timeout(),
        )
        response.raise_for_status()
        return response.text

    def send_confirmation_email(self, record, attachment_path: str) -> None:
        subject = f"{record.reference_number} - Account Confirmation"
        body = (
            "Good day,<br><br>"
            "Please find the attached confirmation letter. "
            "Use the account number as the document password.<br><br>"
            f"For queries, please contact {self.support_email} and include reference "
            f"{record.reference_number}.<br><br>"
            "Kind regards"
        )

        recipient = record.consultant_email or record.customer_email
        if not recipient:
            raise ValueError("No recipient email address available")

        self.email_client.send_email(
            sender=self.sender_email,
            recipient=recipient,
            subject=subject,
            body_html=body,
            image_path=None,
        )

        record.document_emailed = True

    def perform(self, item: dict) -> None:
        self.logger.info("Starting request processing for item: %s", item.get("id"))

        record = process_initial_data(
            item=item,
            access_token=self.access_token,
            account_api_url=self.account_api_url,
            client_id=self.api_client_id,
            client_secret=self.api_client_secret,
            opened_date_lookup_func=self.opened_date_lookup_func,
        )

        if not record:
            self.logger.warning("Skipping item due to incomplete or failed processing")
            return

        try:
            soap_response = self.generate_document(record)
            record.document_response = soap_response

            encoded_pdf_data = self.extract_document_data(soap_response)
            account_number = record.account_number or "000000000"
            file_suffix = account_number[-4:]
            filename = f"account_confirmation_{file_suffix}.pdf"

            protected_pdf_path = self.generate_password_protected_pdf(
                base64_data=encoded_pdf_data,
                password=account_number,
                output_name=filename,
            )

            self.send_confirmation_email(record, protected_pdf_path)
            record.run_status = "Successful"

            self.logger.info("Successfully processed item: %s", item.get("id"))

        except Exception as exc:
            record.run_status = "Failed"
            record.error_message = str(exc)
            self.logger.exception("Failed to process item %s: %s", item.get("id"), exc)

    def run(self) -> None:
        self.logger.info("Process starting")

        data = self.request_source.get_pending_items()
        if not data:
            self.logger.info("No new data to process")
            return

        for item in data:
            if item.get("status") == "Processed":
                continue

            self.perform(item)